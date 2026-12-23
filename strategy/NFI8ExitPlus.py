"""NFI8ExitPlus: NostalgiaForInfinityX8 with a profit lock and an ATR trailing exit.

NFI8's own profit trail (exit_profit_target) is loose: it sells only after the
profit has fallen 2-7.5 % (price) from its peak. This subclass adds a tighter
exit on top of every NFI8 exit:

1. Activation: once the best closed 5m candle since the last entry is at least
   ``activation`` above the average entry (price move, unleveraged), the trade
   is "armed".
2. ATR trail: an armed trade exits when a closed 5m candle falls more than
   ``atr_mult x ATR(14, 1h)`` below that best close. The distance is clamped to
   [min_trail, max_trail] and tightened by ``tighten`` once the best close is
   ``2 x activation`` in profit.
3. Profit lock: an armed trade also exits when its profit falls back to
   ``floor``, so it never turns into a loss.

Shorts are mirrored. Only closed candles are used, so live (decision at the
candle close, order right after) and backtest (decision on the previous
candle, fill at this candle's open) see the same signal.

Parameters come from the config key ``exit_plus`` (see DEFAULTS); with
``"enabled": false`` the strategy behaves exactly like NFI8.

Shadow (log only): the same rules are also evaluated on the live price instead
of closed candles. When that shadow version would have exited, it is written
once per trade to user_data/e1-shadow.jsonl. It never changes a decision.

News shadow (log only): user_data/news/locks.json holds the coins NFIForge/BTCGate
has locked (hack, delisting, exchange tag/warning), refreshed every 5 minutes by
~/bin/news-locks.py. Entries and rebuys the bot makes in a locked coin, and open
trades in a coin that gets locked, are written to user_data/news/shadow.jsonl.
It never changes a decision.
"""

import json
import logging
import sys
import time
from datetime import datetime
from typing import Any
from pathlib import Path

import talib.abstract as ta
from pandas import DataFrame

sys.path.append(str(Path(__file__).parent))

from freqtrade.persistence import Trade  # noqa: E402
from freqtrade.strategy import merge_informative_pair  # noqa: E402
from NostalgiaForInfinityX8 import NostalgiaForInfinityX8  # noqa: E402


log = logging.getLogger(__name__)

DEFAULTS = {
  "enabled": True,
  "activation": 0.02,  # best close vs average entry, price move
  "atr_mult": 2.0,  # trail distance in ATR(14, 1h)
  "min_trail": 0.0075,
  "max_trail": 0.03,
  "tighten": 0.6,  # multiplier on the distance once best >= 2 x activation
  "floor": 0.005,  # profit lock once armed; null disables it
}


class NFI8ExitPlus(NostalgiaForInfinityX8):
  def __init__(self, config: dict) -> None:
    super().__init__(config)
    params = dict(DEFAULTS)
    params.update(config.get("exit_plus", {}))
    self.xp = params
    self._xp_best: dict[int, tuple[int, float]] = {}
    self._xp_live_best: dict[int, tuple[int, float]] = {}
    self._xp_shadow_done: set[int] = set()
    self._news_locks: dict[str, str] = {}
    self._news_read_at = 0.0
    self._news_stale_logged = False
    self._news_seen: set[tuple] = set()
    log.info(f"NFI8ExitPlus parameters: {params}")

  def informative_pairs(self):
    pairs = super().informative_pairs()
    whitelist = self.dp.current_whitelist() if self.dp else []
    pairs += [(pair, "1h") for pair in whitelist if (pair, "1h") not in pairs]
    return pairs

  def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
    df = super().populate_indicators(df, metadata)
    info = self.dp.get_pair_dataframe(pair=metadata["pair"], timeframe="1h")
    if info is None or info.empty:
      df["xp_atr_1h"] = float("nan")
      return df
    info = info[["date", "open", "high", "low", "close", "volume"]].copy()
    info["xp_atr"] = ta.ATR(info, timeperiod=14)
    merged = merge_informative_pair(df[["date"]].copy(), info[["date", "xp_atr"]], self.timeframe, "1h", ffill=True)
    df["xp_atr_1h"] = merged["xp_atr_1h"].to_numpy()
    return df

  def _xp_best_close(self, trade: Trade, df: DataFrame, last_close: float) -> float:
    """Best closed 5m candle since the last filled entry.

    A new entry (DCA/grind) moves the average entry price, so the extreme is reset:
    an old high must not count as profit against the new, lower average.
    """
    n_entries = trade.nr_of_successful_entries
    state = self._xp_best.get(trade.id)
    if state is None or state[0] != n_entries:
      # First sight (new trade, new entry or bot restart): rebuild from the closed
      # candles opened at/after the last filled entry.
      fills = trade.select_filled_orders(trade.entry_side)
      since_ts = fills[-1].order_filled_utc if fills and fills[-1].order_filled_date else trade.open_date_utc
      since = df.loc[df["date"] >= since_ts, "close"]
      best = last_close if since.empty else float(since.min() if trade.is_short else since.max())
    else:
      best = state[1]
    best = min(best, last_close) if trade.is_short else max(best, last_close)
    self._xp_best[trade.id] = (n_entries, best)
    return best

  def _xp_exit(self, pair: str, trade: Trade) -> str | None:
    xp = self.xp
    if not xp.get("enabled", True):
      return None
    df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
    if df is None or len(df) < 2:
      return None
    last = df.iloc[-1]
    close = float(last["close"])
    entry = float(trade.open_rate)
    if entry <= 0 or close <= 0:
      return None
    best = self._xp_best_close(trade, df, close)
    if trade.is_short:
      best_profit = entry / best - 1.0
      profit = entry / close - 1.0
      pullback = close / best - 1.0
    else:
      best_profit = best / entry - 1.0
      profit = close / entry - 1.0
      pullback = 1.0 - close / best
    activation = xp["activation"]
    if best_profit < activation:
      return None
    floor = xp.get("floor")
    if floor is not None and profit <= floor:
      return "exit_xp_lock"
    atr = last.get("xp_atr_1h")
    mult = xp.get("atr_mult")
    if mult is None or atr is None or not atr == atr:  # NaN check
      return None
    dist = mult * float(atr) / close
    if best_profit >= 2.0 * activation:
      dist *= xp["tighten"]
    dist = min(max(dist, xp["min_trail"]), xp["max_trail"])
    if pullback >= dist:
      return "exit_xp_trail"
    return None

  def _xp_shadow(self, pair: str, trade: Trade, current_time: datetime, current_rate: float) -> None:
    """Log-only: would E1 have exited on the live price? Never affects trading."""
    xp = self.xp
    if not xp.get("enabled", True) or trade.id in self._xp_shadow_done or current_rate <= 0:
      return
    df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
    if df is None or len(df) < 2:
      return
    n_entries = trade.nr_of_successful_entries
    state = self._xp_live_best.get(trade.id)
    if state is None or state[0] != n_entries:
      # Start from the candle wicks since the last entry: what a live price watcher could have seen
      fills = trade.select_filled_orders(trade.entry_side)
      since_ts = fills[-1].order_filled_utc if fills and fills[-1].order_filled_date else trade.open_date_utc
      since = df.loc[df["date"] >= since_ts]
      if since.empty:
        best = current_rate
      else:
        best = float(since["low"].min() if trade.is_short else since["high"].max())
    else:
      best = state[1]
    best = min(best, current_rate) if trade.is_short else max(best, current_rate)
    self._xp_live_best[trade.id] = (n_entries, best)
    entry = float(trade.open_rate)
    if entry <= 0:
      return
    if trade.is_short:
      best_profit, profit, pullback = entry / best - 1.0, entry / current_rate - 1.0, current_rate / best - 1.0
    else:
      best_profit, profit, pullback = best / entry - 1.0, current_rate / entry - 1.0, 1.0 - current_rate / best
    activation = xp["activation"]
    if best_profit < activation:
      return
    reason, dist = None, None
    floor = xp.get("floor")
    if floor is not None and profit <= floor:
      reason = "exit_xp_lock"
    else:
      atr = df.iloc[-1].get("xp_atr_1h")
      mult = xp.get("atr_mult")
      if mult is not None and atr is not None and atr == atr:
        dist = mult * float(atr) / current_rate
        if best_profit >= 2.0 * activation:
          dist *= xp["tighten"]
        dist = min(max(dist, xp["min_trail"]), xp["max_trail"])
        if pullback >= dist:
          reason = "exit_xp_trail"
    if reason is None:
      return
    self._xp_shadow_done.add(trade.id)
    rec = {
      "time": current_time.isoformat(timespec="seconds"),
      "trade_id": trade.id,
      "pair": pair,
      "short": trade.is_short,
      "reason": reason,
      "rate": current_rate,
      "open_rate": entry,
      "best": best,
      "price_move": round(profit, 5),
      "best_move": round(best_profit, 5),
      "trail": None if dist is None else round(dist, 5),
    }
    log.info(f"E1 shadow (live price, log only): {rec}")
    if self.dp.runmode.value in ("live", "dry_run"):
      path = Path(self.config["user_data_dir"]) / "e1-shadow.jsonl"
      with path.open("a") as f:
        f.write(json.dumps(rec) + "\n")

  # ---- News shadow (log only) ----

  NEWS_MAX_AGE = 3600  # locks older than this are not trusted

  def _news_active(self) -> bool:
    return self.dp is not None and self.dp.runmode.value in ("live", "dry_run")

  def _news_lock(self, pair: str) -> str | None:
    """Lock kind for pair from user_data/news/locks.json (re-read at most once a minute), or None."""
    now = time.time()
    if now - self._news_read_at > 60:
      self._news_read_at = now
      path = Path(self.config["user_data_dir"]) / "news" / "locks.json"
      try:
        data = json.loads(path.read_text())
        age = now - float(data.get("source_time") or 0)
        if age > self.NEWS_MAX_AGE:
          if not self._news_stale_logged:
            log.warning(f"News shadow: locks are {age / 60:.0f} min old, ignoring them")
            self._news_stale_logged = True
          self._news_locks = {}
        else:
          self._news_stale_logged = False
          self._news_locks = dict(data.get("locks") or {})
      except (OSError, ValueError) as e:
        if not self._news_stale_logged:
          log.warning(f"News shadow: cannot read {path}: {e}")
          self._news_stale_logged = True
        self._news_locks = {}
    return self._news_locks.get(pair)

  def _news_record(self, event: str, pair: str, kind: str, current_time: datetime, **extra: Any) -> None:
    rec = {"time": current_time.isoformat(timespec="seconds"), "event": event, "pair": pair, "lock": kind, **extra}
    log.info(f"News shadow (log only): {rec}")
    path = Path(self.config["user_data_dir"]) / "news" / "shadow.jsonl"
    with path.open("a") as f:
      f.write(json.dumps(rec, default=str) + "\n")

  def confirm_trade_entry(
    self,
    pair: str,
    order_type: str,
    amount: float,
    rate: float,
    time_in_force: str,
    current_time: datetime,
    entry_tag: str | None,
    side: str,
    **kwargs,
  ) -> bool:
    ok = super().confirm_trade_entry(
      pair, order_type, amount, rate, time_in_force, current_time, entry_tag, side, **kwargs
    )
    try:
      if ok and self._news_active():
        kind = self._news_lock(pair)
        if kind:
          self._news_record(
            "entry_would_be_blocked", pair, kind, current_time, side=side, tag=entry_tag, rate=rate,
            value=round(amount * rate, 2),
          )
    except Exception as e:  # the shadow must never disturb trading
      log.warning(f"News shadow failed for {pair}: {e}")
    return ok

  def adjust_trade_position(self, trade: Trade, current_time: datetime, *args, **kwargs):
    result = super().adjust_trade_position(trade, current_time, *args, **kwargs)
    try:
      stake = result[0] if isinstance(result, tuple) else result
      if stake is not None and stake > 0 and self._news_active():
        kind = self._news_lock(trade.pair)
        key = ("rebuy", trade.id, trade.nr_of_successful_entries)
        if kind and key not in self._news_seen:
          self._news_seen.add(key)
          self._news_record(
            "rebuy_would_be_blocked", trade.pair, kind, current_time, trade_id=trade.id,
            stake=round(float(stake), 2), entries=trade.nr_of_successful_entries,
          )
    except Exception as e:  # the shadow must never disturb trading
      log.warning(f"News shadow failed for {trade.pair}: {e}")
    return result

  def custom_exit(
    self, pair: str, trade: Trade, current_time: datetime, current_rate: float, current_profit: float, **kwargs
  ):
    try:
      self._xp_shadow(pair, trade, current_time, current_rate)
    except Exception as e:  # the shadow must never disturb trading
      log.warning(f"E1 shadow failed for {pair}: {e}")
    reason = self._xp_exit(pair, trade)
    if reason is not None:
      tag = (trade.enter_tag or "").strip()
      return f"{reason} ( {tag})"
    return super().custom_exit(pair, trade, current_time, current_rate, current_profit, **kwargs)

  def bot_loop_start(self, current_time: datetime, **kwargs) -> None:
    super().bot_loop_start(current_time, **kwargs)
    try:
      if self._news_active():
        for t in Trade.get_trades_proxy(is_open=True):
          kind = self._news_lock(t.pair)
          key = ("open", t.id, kind)
          if kind and key not in self._news_seen:
            self._news_seen.add(key)
            self._news_record("open_trade_in_locked_coin", t.pair, kind, current_time, trade_id=t.id)
    except Exception as e:  # the shadow must never disturb trading
      log.warning(f"News shadow failed: {e}")
    if len(self._xp_best) > 500:
      open_ids = {t.id for t in Trade.get_trades_proxy(is_open=True)}
      self._xp_best = {k: v for k, v in self._xp_best.items() if k in open_ids}
    if len(self._xp_live_best) > 500:
      open_ids = {t.id for t in Trade.get_trades_proxy(is_open=True)}
      self._xp_live_best = {k: v for k, v in self._xp_live_best.items() if k in open_ids}
      self._xp_shadow_done &= open_ids
