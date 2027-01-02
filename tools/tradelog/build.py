"""Build the trade log pages (run inside the freqtrade image).

Usage: build.py <trades.sqlite> <datadir> <inddir> <repo_root> [--force]

Step 1 (facts): for every trade without a facts file (and for every open trade), compute
the facts from the DB, the candles and NFI8's indicators, and store them in
data/tradelog/<id>.json. Closed trades are frozen after that, because Hyperliquid only
serves ~17 days of 5m candles.
Step 2 (pages): render docs/tradelog/*.md from all facts files.
"""

import json
import math
import sqlite3
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import talib

sys.path.insert(0, str(Path(__file__).parent))
from rules import ENTRY, explain_exit, mode_of  # noqa: E402

E1_LIVE = pd.Timestamp("2026-12-17 17:07", tz="UTC")
E1 = {"activation": 0.01, "atr_mult": 1.5, "min_trail": 0.005, "max_trail": 0.02, "tighten": 0.6, "floor": 0.003}
DOOM = 0.40
# NFI8 exit_profit_target give-back per profit band [0.1-1 %, 1-2 %, ..., 11-12 %, >= 12 %]
GIVEBACK = {"scalp": [0.008, 0.01, 0.01, 0.015, 0.015, 0.015, 0.015, 0.02, 0.02, 0.02, 0.025, 0.025, 0.025],
            "other": [0.020, 0.025, 0.025, 0.030, 0.035, 0.040, 0.045, 0.050, 0.055, 0.060, 0.065, 0.070, 0.075]}


def nfi_trail_level(peak, scalp):
    """Highest profit (vs first entry) at which NFI8's profit trail sells, given the recorded peak."""
    g = GIVEBACK["scalp" if scalp else "other"]
    p = peak
    while p >= 0.001:
        band = min(int(p * 100), 12)
        if p < peak - g[band]:
            return p
        p -= 0.0001
    return None


# ----------------------------------------------------------------------------- data
def load_raw(ddir, coin, tf):
    f = Path(ddir) / "hyperliquid" / "futures" / f"{coin}_USDC_USDC-{tf}-futures.feather"
    return pd.read_feather(f) if f.exists() else None


def ts(x):
    return pd.Timestamp(x, tz="UTC") if pd.Timestamp(x).tzinfo is None else pd.Timestamp(x)


def fnum(x, nd=2):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return None
    return round(float(x), nd)


def trades_from_db(db):
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    trades = [dict(r) for r in con.execute("select * from trades order by id")]
    for t in trades:
        t["orders"] = [dict(o) for o in con.execute(
            "select ft_order_side, status, average, price, filled, cost, order_filled_date, ft_order_tag "
            "from orders where ft_trade_id = ? and filled > 0 and order_filled_date is not null "
            "order by order_filled_date", (t["id"],))]
    return trades


# ----------------------------------------------------------------------------- facts
def position_path(t, closes):
    """Profit path on closed 5m candles: profit vs first entry notional (NFI8's profit_init_ratio)
    and price move vs the running average entry."""
    short = bool(t["is_short"])
    entry_side = "sell" if short else "buy"
    fills = [(ts(o["order_filled_date"]), o["ft_order_side"] == entry_side, float(o["filled"]), float(o["average"] or o["price"]))
             for o in t["orders"]]
    first = next(f for f in fills if f[1])
    first_notional = first[2] * first[3]
    out = []
    for date, close in closes:
        amount = cost = realized = 0.0
        for fdate, is_entry, q, px in fills:
            if fdate > date + timedelta(minutes=5):
                break
            if is_entry:
                cost += q * px
                amount += q
            elif amount > 0:
                avg = cost / amount
                realized += (q * (avg - px)) if short else (q * (px - avg))
                cost -= q * avg
                amount -= q
        if amount <= 1e-12:
            continue
        avg = cost / amount
        unreal = amount * ((avg - close) if short else (close - avg))
        move = (avg / close - 1) if short else (close / avg - 1)
        out.append((date, (realized + unreal) / first_notional, move, avg))
    return out


def simulate_e1(t, ind, h1):
    """What NFI8ExitPlus E1 would have done (closed 5m candles from the last entry fill)."""
    short = bool(t["is_short"])
    entry_side = "sell" if short else "buy"
    entries = [o for o in t["orders"] if o["ft_order_side"] == entry_side]
    last_fill = ts(entries[-1]["order_filled_date"])
    end = ts(t["close_date"]) if t["close_date"] else ind["date"].iloc[-1]
    atr = pd.Series(talib.ATR(h1["high"], h1["low"], h1["close"], 14).values, index=h1["date"] + pd.Timedelta(hours=1))
    w = ind[(ind["date"] + pd.Timedelta(minutes=5) > last_fill) & (ind["date"] < end)]
    best = None
    path = position_path(t, list(zip(w["date"], w["close"])))
    for (date, _, move, avg), close in zip(path, w["close"]):
        best = close if best is None else (min(best, close) if short else max(best, close))
        best_move = (avg / best - 1) if short else (best / avg - 1)
        if best_move < E1["activation"]:
            continue
        if move <= E1["floor"]:
            return {"date": str(date + pd.Timedelta(minutes=5)), "price": fnum(close, 6), "move": fnum(100 * move), "kind": "lock"}
        a = atr[atr.index <= date + pd.Timedelta(minutes=5)]
        dist = E1["atr_mult"] * (a.iloc[-1] if len(a) else 0) / close
        if best_move >= 2 * E1["activation"]:
            dist *= E1["tighten"]
        dist = min(max(dist, E1["min_trail"]), E1["max_trail"])
        pull = (close / best - 1) if short else (1 - close / best)
        if pull >= dist:
            return {"date": str(date + pd.Timedelta(minutes=5)), "price": fnum(close, 6), "move": fnum(100 * move), "kind": "trail"}
    return None


def market(coin_raw_1h, coin_raw_1d, at):
    def chg(df, hours):
        before = df[df["date"] <= at - pd.Timedelta(hours=hours)]
        now = df[df["date"] <= at]
        if before.empty or now.empty:
            return None
        return fnum(100 * (now["close"].iloc[-1] / before["close"].iloc[-1] - 1), 1)

    h = coin_raw_1h[coin_raw_1h["date"] + pd.Timedelta(hours=1) <= at]
    d = coin_raw_1d[coin_raw_1d["date"] + pd.Timedelta(days=1) <= at]
    ema200d = talib.EMA(d["close"], 200).iloc[-1] if len(d) >= 200 else (talib.EMA(d["close"], 50).iloc[-1] if len(d) >= 50 else None)
    atr = talib.ATR(h["high"], h["low"], h["close"], 14).iloc[-1]
    rsi = talib.RSI(h["close"], 14).iloc[-1]
    last = h["close"].iloc[-1]
    return {
        "chg_24h": chg(h, 24), "chg_7d": chg(h, 24 * 7),
        "vs_ema200d": fnum(100 * (last / ema200d - 1), 1) if ema200d else None,
        "ema_len": 200 if len(d) >= 200 else 50,
        "atr_pct_1h": fnum(100 * atr / last, 2), "rsi_1h": fnum(rsi, 0),
    }


def facts_for(t, ddir, inddir):
    coin = t["pair"].split("/")[0]
    short = bool(t["is_short"])
    tag_s = (t["enter_tag"] or "").split()
    tags = [int(x) for x in tag_s if x.isdigit()]
    ind = pd.read_feather(Path(inddir) / f"{coin}-5m-ind.feather")
    h1, d1 = load_raw(ddir, coin, "1h"), load_raw(ddir, coin, "1d")
    b1, bd = load_raw(ddir, "BTC", "1h"), load_raw(ddir, "BTC", "1d")
    opened = ts(t["open_date"])
    closed = ts(t["close_date"]) if t["close_date"] else None
    f = {"id": t["id"], "pair": t["pair"], "coin": coin, "side": "short" if short else "long", "tags": tags,
         "open": str(opened), "close": str(closed) if closed else None, "is_open": bool(t["is_open"]),
         "leverage": t["leverage"], "stake": fnum(t["stake_amount"]), "max_stake": fnum(t["max_stake_amount"]),
         "open_rate": fnum(t["open_rate"], 6), "close_rate": fnum(t["close_rate"], 6),
         "profit_abs": fnum(t["close_profit_abs"]), "profit_pct": fnum(100 * t["close_profit"]) if t["close_profit"] is not None else None,
         "exit_reason": t["exit_reason"], "strategy": t["strategy"], "funding": fnum(t["funding_fees"], 2)}

    # entry candle: the last closed 5m candle before the trade opened
    sig_date = opened.floor("5min") - pd.Timedelta(minutes=5)
    rows = ind[ind["date"] <= sig_date]
    f["entry_rules"] = []
    if len(rows) >= 2:
        r, p = rows.iloc[-1].to_dict(), rows.iloc[-2].to_dict()
        f["signal_candle"] = str(r["date"])
        f["signal_tag_in_data"] = (r.get("enter_tag") or "").strip() or None
        for tag in tags:
            if tag not in ENTRY:
                f["entry_rules"].append({"tag": tag, "title": f"Condition #{tag}", "rules": None})
                continue
            title, rules = ENTRY[tag]
            out = []
            for label, val, op, thr, meaning in rules:
                try:
                    v, th = val(r, p, rows), thr(r, p, rows)
                except (KeyError, TypeError):
                    v, th = None, None
                ok = None
                if v is not None and th is not None:
                    if op == "between":
                        ok = th[0] < v < th[1]
                    else:
                        ok = {"<": v < th, ">": v > th, "≤": v <= th, "≥": v >= th}[op]
                out.append({"label": label, "op": op, "value": None if v is None else float(v),
                            "threshold": list(th) if isinstance(th, tuple) else (None if th is None else float(th)),
                            "ok": None if ok is None else bool(ok), "meaning": meaning})
            f["entry_rules"].append({"tag": tag, "title": title, "rules": out})
    f["market_coin"] = market(h1, d1, opened)
    f["market_btc"] = market(b1, bd, opened) if coin != "BTC" else None

    # course of the trade
    entry_side = "sell" if short else "buy"
    f["orders"] = [{"date": str(ts(o["order_filled_date"])), "entry": o["ft_order_side"] == entry_side,
                    "price": fnum(o["average"] or o["price"], 6), "amount": fnum(o["filled"], 6),
                    "value": fnum((o["average"] or o["price"]) * o["filled"], 2), "tag": (o["ft_order_tag"] or "").strip()}
                   for o in t["orders"]]
    end = closed or ind["date"].iloc[-1] + pd.Timedelta(minutes=5)
    w = ind[(ind["date"] + pd.Timedelta(minutes=5) > opened) & (ind["date"] + pd.Timedelta(minutes=5) <= end)]
    path = position_path(t, list(zip(w["date"], w["close"])))
    if path:
        best = max(path, key=lambda x: x[2])
        worst = min(path, key=lambda x: x[2])
        peak_init = max(path, key=lambda x: x[1])
        f["best"] = {"date": str(best[0] + pd.Timedelta(minutes=5)), "move": fnum(100 * best[2])}
        f["worst"] = {"date": str(worst[0] + pd.Timedelta(minutes=5)), "move": fnum(100 * worst[2])}
        f["peak_profit_init"] = fnum(100 * peak_init[1])
        # best price the bot itself saw, also within candles (not corrected for additional entries)
        seen = t["min_rate"] if short else t["max_rate"]
        if seen and len([o for o in f["orders"] if o["entry"]]) == 1:
            f["best_seen"] = fnum(100 * ((t["open_rate"] / seen - 1) if short else (seen / t["open_rate"] - 1)))
        f["last_move"] = fnum(100 * path[-1][2])
        scalp = any(161 <= x < 200 or 661 <= x < 672 for x in tags)
        lvl = nfi_trail_level(peak_init[1], scalp) if peak_init[1] >= 0.005 else None
        f["nfi_trail_level"] = fnum(100 * lvl) if lvl is not None else None
    # chart data: closes from 6 h before to 6 h after (1h candles for long trades)
    span = end - opened
    if span > pd.Timedelta(days=3):
        src, step = h1, pd.Timedelta(hours=1)
    else:
        src, step = ind[["date", "close"]], pd.Timedelta(minutes=5)
    pad = max(pd.Timedelta(hours=6), span * 0.25)
    cw = src[(src["date"] >= opened - pad) & (src["date"] <= end + pad)]
    f["chart"] = {"step_min": int(step.total_seconds() // 60),
                  "t": [str(x + step) for x in cw["date"]], "c": [fnum(x, 6) for x in cw["close"]]}
    # avg entry and doom price
    ent = [o for o in f["orders"] if o["entry"]]
    if ent:
        first = ent[0]
        doom_move = DOOM / t["leverage"]
        f["doom_price"] = fnum(first["price"] * (1 + doom_move if short else 1 - doom_move), 6)
    f["e1"] = simulate_e1(t, ind, h1) if (closed is None or closed <= E1_LIVE or (t["exit_reason"] or "").startswith("exit_xp")) else None
    f["e1_live"] = opened >= E1_LIVE
    return f


# ----------------------------------------------------------------------------- rendering
ACCENT, INK, SOFT, HAIR = "#7b2335", "#1c1c1e", "#8a8a8f", "#e6e4df"


def svg_chart(f):
    t = [pd.Timestamp(x) for x in f["chart"]["t"]]
    c = f["chart"]["c"]
    if len(c) < 3:
        return ""
    W, H, L, R, T, B = 680, 210, 8, 64, 12, 26
    lo, hi = min(c), max(c)
    for o in f["orders"]:
        lo, hi = min(lo, o["price"]), max(hi, o["price"])
    padv = (hi - lo) * 0.08 or hi * 0.01
    lo, hi = lo - padv, hi + padv
    t0, t1 = t[0], t[-1]

    def x(tt):
        return L + (W - L - R) * ((tt - t0) / (t1 - t0))

    def y(v):
        return T + (H - T - B) * (1 - (v - lo) / (hi - lo))

    op, cl = pd.Timestamp(f["open"]), pd.Timestamp(f["close"]) if f["close"] else t1
    pts = " ".join(f"{x(tt):.1f},{y(v):.1f}" for tt, v in zip(t, c))
    s = [f'<svg class="tl-chart" viewBox="0 0 {W} {H}" role="img" aria-label="Price of {f["coin"]} around the trade">']
    s.append(f'<rect x="{x(max(op, t0)):.1f}" y="{T}" width="{max(x(min(cl, t1)) - x(max(op, t0)), 1):.1f}" height="{H - T - B}" fill="#f7eff0"/>')
    dlo, dhi = lo + padv, hi - padv
    for v in (dlo, (dlo + dhi) / 2, dhi):
        v = float(f"{v:.4g}")
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{HAIR}" stroke-width="1"/>')
        s.append(f'<text x="{W - R + 6}" y="{y(v) + 3:.1f}" font-size="10" fill="{SOFT}">{v:.6g}</text>')
    s.append(f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>')
    for o in f["orders"]:
        ot = pd.Timestamp(o["date"])
        if not (t0 <= ot <= t1):
            continue
        if o["entry"]:
            s.append(f'<circle cx="{x(ot):.1f}" cy="{y(o["price"]):.1f}" r="4" fill="{ACCENT}"><title>Entry {o["price"]}</title></circle>')
        else:
            s.append(f'<rect x="{x(ot) - 4:.1f}" y="{y(o["price"]) - 4:.1f}" width="8" height="8" fill="#fff" stroke="{ACCENT}" stroke-width="1.6"><title>Exit {o["price"]}</title></rect>')
    days = pd.date_range(t0.ceil("D"), t1, freq="D")
    if len(days) > 6:
        days = days[:: math.ceil(len(days) / 6)]
    if len(days) < 2:
        days = pd.date_range(t0.ceil("6h"), t1, freq="6h")
    for d in days:
        lab = d.strftime("%d %b") if d.hour == 0 else d.strftime("%H:%M")
        s.append(f'<text x="{x(d):.1f}" y="{H - 8}" font-size="10" fill="{SOFT}" text-anchor="middle">{lab}</text>')
    s.append("</svg>")
    return "".join(s)


def pct(v, nd=1, sign=True):
    if v is None:
        return "–"
    return (f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}") + "\u00a0%"


def num(v):
    if v is None:
        return "–"
    a = abs(v)
    return f"{v:.2f}" if a >= 100 else (f"{v:.4g}" if a >= 1 else f"{v:.4g}")


def dur(a, b):
    d = pd.Timestamp(b) - pd.Timestamp(a)
    h = d.total_seconds() / 3600
    if h < 1:
        return f"{int(d.total_seconds() // 60)} min"
    if h < 48:
        return f"{h:.1f} h"
    return f"{h / 24:.1f} days"


def when(x):
    return pd.Timestamp(x).strftime("%d %b %H:%M")


def trend_word(m, side):
    if not m or m.get("vs_ema200d") is None:
        return "unknown"
    up = m["vs_ema200d"] > 0
    return "above its long-term average (uptrend)" if up else "below its long-term average (downtrend)"


def evaluation(f):
    obs, ideas = [], []
    side = f["side"]
    title, _ = explain_exit(f["exit_reason"] or "")
    best, worst = (f.get("best") or {}).get("move"), (f.get("worst") or {}).get("move")
    res_move = None
    if f["profit_pct"] is not None and f["leverage"]:
        res_move = f["profit_pct"] / f["leverage"]
    if best is not None and res_move is not None:
        seen = f.get("best_seen")
        if res_move > best and seen and seen >= res_move:
            obs.append(f"The peak fell within a candle: the bot saw {pct(seen)}, while the best 5-minute close was {pct(best)}. The trade kept {pct(res_move)}, about {100 * res_move / seen:.0f} % of the peak.")
        elif best >= 0.5:
            cap = 100 * res_move / best
            if res_move < 0:
                obs.append(f"Best moment {pct(best)} (price, vs average entry), yet the trade closed at {pct(res_move)}: the whole gain was given back and more.")
            else:
                obs.append(f"Best moment {pct(best)} (price, vs average entry); the trade kept {pct(res_move)}, about {cap:.0f} % of that move.")
        else:
            obs.append(f"The trade never got going: the best moment was only {pct(best)}.")
    if worst is not None and worst <= -3:
        obs.append(f"It first went {pct(worst)} against the position before turning.")
    mc, mb = f.get("market_coin") or {}, f.get("market_btc") or {}
    if mc.get("vs_ema200d") is not None:
        against = (side == "long" and mc["vs_ema200d"] < 0) or (side == "short" and mc["vs_ema200d"] > 0)
        obs.append(f"{'Against' if against else 'With'} the long-term trend of {f['coin']} ({pct(mc['vs_ema200d'])} vs its {mc['ema_len']}-day average).")
    if mb and mb.get("chg_7d") is not None:
        if side == "short" and mb["chg_7d"] > 5:
            obs.append(f"Short while BTC was up {pct(mb['chg_7d'])} in a week.")
        if side == "long" and mb["chg_7d"] < -5:
            obs.append(f"Long while BTC was down {pct(mb['chg_7d'])} in a week.")
    e1 = f.get("e1")
    if e1 and not f["e1_live"] and res_move is not None:
        diff = e1["move"] - res_move
        obs.append(f"E1 (simulated) would have sold on {when(e1['date'])} at {num(e1['price'])} ({pct(e1['move'])} price, "
                   f"{'better' if diff > 0.05 else 'worse' if diff < -0.05 else 'about the same'} than the actual {pct(res_move)}).")
    elif not e1 and not f["e1_live"] and not f["is_open"] and best is not None:
        obs.append("E1 (simulated) would not have sold earlier: " + ("the trade never reached its +1 % activation." if best < 1 else "the price did not fall back far enough from its best close."))
    elif f["e1_live"]:
        obs.append("E1 (NFI8ExitPlus) was live for this trade.")
    # improvement ideas for NFI8
    if title.startswith("Profit trail") and best is not None and res_move is not None and best > 0 and res_move < best * 0.5:
        ideas.append("NFI8's profit trail gave back more than half of the best move. A tighter trail (like E1) keeps more.")
    if title == "Doom stop":
        if best is not None and best < 0.5:
            ideas.append("The trade was never in profit, so no exit could have saved it; the question is the entry. "
                         "Check whether this condition should be blocked in this market (trend filter, BTC filter).")
        else:
            ideas.append("The trade was in profit before it reached the doom stop: a profit lock would have closed it near break-even.")
    if title == "Closed by hand":
        lvl = f.get("nfi_trail_level")
        extra = (f" NFI8's own profit trail (peak {pct(f['peak_profit_init'])} of the first entry) would have sold once the profit fell to about {pct(lvl)}." if lvl else "")
        ideas.append("Closed by hand, so the strategy's own exit was not tested." + extra)
    if worst is not None and worst <= -3 and title != "Doom stop":
        ideas.append(f"Entry came early in the move: the price kept {'falling' if side == 'long' else 'rising'} after the signal. "
                     "A confirmation candle could give a better price, at the cost of missing some trades.")
    if not ideas:
        ideas.append("Nothing stands out: the rules did what they are designed to do.")
    return obs, ideas


SET = {"label": "dry-run (paper money)", "icons": "../", "now": None}


def now_or_frozen():
    return SET["now"] if SET["now"] is not None else pd.Timestamp.now(tz="UTC")


def page(f, notes):
    mode, what = mode_of(f["tags"][0]) if f["tags"] else ("Unknown mode", "")
    title, meaning = explain_exit(f["exit_reason"] or "") if not f["is_open"] else ("Still open", "The trade is still open.")
    icon = f'<img class="tl-icon-lg" src="../{SET["icons"]}assets/coins/{f["coin"]}.svg" alt="">'
    res = "open" if f["is_open"] else f"{f['profit_abs']:+.2f} USDC"
    L = [f'# {icon} {f["coin"]} {f["side"]} · {res}', "",
         f'*Trade {f["id"]} · tag {" ".join(map(str, f["tags"]))} · {mode} · {f["leverage"]:.0f}x · {SET["label"]}*', ""]
    price_move = (f["profit_pct"] / f["leverage"]) if (f["profit_pct"] is not None and f["leverage"]) else None
    L += ["| Result | Price move | On stake | Duration | Exit |", "|---|---|---|---|---|",
          f"| {res} | {pct(price_move)} | {pct(f['profit_pct'])} | {dur(f['open'], f['close'] or now_or_frozen())} | {title} |", ""]
    L += ['<div class="tl-figure">', svg_chart(f),
          '<p class="tl-legend"><span class="dot"></span> entry &nbsp; <span class="sq"></span> exit &nbsp; <span class="band"></span> trade open</p></div>', ""]

    L += ["## Why the trade was taken", "",
          f"**{mode}** — {what}. NFI8 opens a {f['side']} when all rules of one entry condition are true on a closed 5-minute candle"
          f" (here the candle of {when(f.get('signal_candle', f['open']))} UTC). The tables show the core rules with the values"
          " recomputed from the candles with NFI8's own indicator code. Each condition also has a long list of protections"
          " (do-not-enter filters) that are not listed here.", ""]
    for block in f["entry_rules"]:
        L.append(f"**{block['title']}**")
        L.append("")
        if not block["rules"]:
            L += ["This condition is not described yet.", ""]
            continue
        L += ["| Rule | Needed | At entry | | Meaning |", "|---|---|---|---|---|"]
        for r in block["rules"]:
            th = r["threshold"]
            need = f"{r['op']} {num(th)}" if not isinstance(th, list) else f"{num(th[0])} – {num(th[1])}"
            mark = "✓" if r["ok"] else ("✗" if r["ok"] is False else "–")
            L.append(f"| {r['label']} | {need} | {num(r['value'])} | {mark} | {r['meaning']} |")
        L.append("")
    if any(b["rules"] and any(r["ok"] is False for r in b["rules"]) for b in f["entry_rules"]):
        L += ["*A ✗ means the recomputed value misses the rule by a little: candles from the exchange can differ slightly"
              " from what the bot saw at that moment.*", ""]

    mc, mb = f.get("market_coin") or {}, f.get("market_btc")
    L += ["## Market conditions", "", f"At the moment of entry ({when(f['open'])} UTC):", ""]
    if mb:
        L += [f"| | {f['coin']} | BTC |", "|---|---|---|"]
        rows = [("Change last 24 h", "chg_24h", pct), ("Change last 7 days", "chg_7d", pct),
                ("Versus long-term average (daily EMA)", "vs_ema200d", pct),
                ("Hourly volatility (ATR 14)", "atr_pct_1h", lambda v: pct(v, 2, False)), ("Hourly RSI (14)", "rsi_1h", lambda v: num(v))]
        for lab, key, fmt in rows:
            L.append(f"| {lab} | {fmt(mc.get(key))} | {fmt(mb.get(key))} |")
    else:
        L += ["| | BTC |", "|---|---|"]
        for lab, key, fmt in [("Change last 24 h", "chg_24h", pct), ("Change last 7 days", "chg_7d", pct),
                              ("Versus long-term average (daily EMA)", "vs_ema200d", pct),
                              ("Hourly volatility (ATR 14)", "atr_pct_1h", lambda v: pct(v, 2, False))]:
            L.append(f"| {lab} | {fmt(mc.get(key))} |")
    L += ["", f"{f['coin']} was {trend_word(mc, f['side'])}"
          + (f"; BTC was {trend_word(mb, f['side'])}." if mb else "."), ""]

    L += ["## How the trade went", "", "| Time (UTC) | Order | Price | Amount | Value (USDC) |", "|---|---|---|---|---|"]
    for o in f["orders"]:
        kind = ("Entry" if o["tag"] in [str(t) for t in f["tags"]] or o is f["orders"][0] else "Buy more" if f["side"] == "long" else "Sell more") if o["entry"] else "Exit"
        if o["tag"] and not o["tag"][0].isdigit():
            kind += f" ({o['tag'].split()[0].replace('_', ' ')})"
        L.append(f"| {when(o['date'])} | {kind} | {num(o['price'])} | {num(o['amount'])} | {num(o['value'])} |")
    L += [""]
    if f.get("best"):
        L += ["| | Price move | When |", "|---|---|---|",
              f"| Best moment | {pct(f['best']['move'])} | {when(f['best']['date'])} |",
              f"| Worst moment | {pct(f['worst']['move'])} | {when(f['worst']['date'])} |"]
        if f.get("doom_price"):
            L.append(f"| Doom stop would have been at | {num(f['doom_price'])} | – |")
        L += ["", "*Price moves are measured against the average entry price, on closed 5-minute candles, without leverage.*", ""]

    L += ["## How the trade ended", "", f"**{title}** — {meaning}", ""]
    if f["exit_reason"]:
        L += [f"Exit reason in the bot: `{f['exit_reason']}`", ""]
    if title.startswith("Profit trail") and f.get("best_seen") and price_move is not None and price_move > f["best"]["move"]:
        L += [f"The best price move the bot itself saw was {pct(f['best_seen'])}, within a candle. "
              f"The trade was sold at {pct(price_move)} (both against the average entry).", ""]
    elif title.startswith("Profit trail") and f.get("peak_profit_init") is not None:
        L += [f"The highest profit NFI8 recorded was about {pct(f['peak_profit_init'])} of the first entry"
              + (f"; its trail sells below about {pct(f['nfi_trail_level'])}" if f.get("nfi_trail_level") else "")
              + f". The trade was sold at {pct(price_move)} price move (against the average entry).", ""]

    obs, ideas = evaluation(f)
    L += ["## Evaluation", ""] + [f"- {o}" for o in obs] + ["", "**Possible improvements for NFI8**", ""] + [f"- {i}" for i in ideas] + [""]
    if notes:
        L += ["**Notes**", "", notes.strip(), ""]
    return "\n".join(L)


def index(facts):
    closed = [f for f in facts if not f["is_open"]]
    opn = [f for f in facts if f["is_open"]]
    tot = sum(f["profit_abs"] or 0 for f in closed)
    wins = [f for f in closed if (f["profit_abs"] or 0) > 0]
    doom = [f for f in closed if "doom" in (f["exit_reason"] or "")]
    n = max(len(closed), 1)
    avg_stake = sum(f["profit_pct"] or 0 for f in closed) / n
    avg_move = sum((f["profit_pct"] or 0) / f["leverage"] for f in closed) / n
    secs = [(pd.Timestamp(f["close"]) - pd.Timestamp(f["open"])).total_seconds() for f in closed]
    avg_dur = dur(pd.Timestamp(0, tz="UTC"), pd.Timestamp(0, tz="UTC") + pd.Timedelta(seconds=sum(secs) / n)) if secs else "–"
    L = ["---", "hide:", "  - toc", "---", "", f"# {SET['title']}", "", SET["intro"], "",
         "| Trades | Won | Total (USDC) | Average | Best | Worst | Doom stops | Open now |", "|---|---|---|---|---|---|---|---|",
         f"| {len(closed)} | {len(wins)} ({100 * len(wins) / n:.0f} %) | {tot:+.2f} | {tot / n:+.2f} |"
         f" {max((f['profit_abs'] for f in closed), default=0):+.2f} | {min((f['profit_abs'] for f in closed), default=0):+.2f} | {len(doom)} | {len(opn)} |", "",
         "| Avg result (price) | Avg on stake | Avg duration |", "|---|---|---|",
         f"| {pct(avg_move, 2)} | {pct(avg_stake, 2)} | {avg_dur} |", "",
         "*Avg result = average price move against the average entry; avg on stake = the same at the trade's leverage.*", "",
         '<div class="tl-index" markdown>', "",
         "| Coin | # | Side | Mode (tag) | Opened (UTC) | Duration | Result | USDC | Exit |", "|---|---|---|---|---|---|---|---|---|"]
    for f in sorted(facts, key=lambda x: x["open"], reverse=True):
        mode, _ = mode_of(f["tags"][0]) if f["tags"] else ("?", "")
        title = "open" if f["is_open"] else explain_exit(f["exit_reason"] or "")[0]
        res = "open" if f["is_open"] else pct((f["profit_pct"] or 0) / f["leverage"])
        usdc = "–" if f["is_open"] else f"{f['profit_abs']:+.2f}"
        cls = "pos" if (f["profit_abs"] or 0) > 0 else "neg"
        L.append(f'| <img class="tl-icon" src="{SET["icons"]}assets/coins/{f["coin"]}.svg" alt=""> [{f["coin"]}]({f["id"]:03d}-{f["coin"].lower()}.md) | {f["id"]} '
                 f'| {f["side"]} ({f["leverage"]:g}x) | {mode.replace(" (short)", "")} ({" ".join(map(str, f["tags"]))}) | {when(f["open"])} '
                 f'| {dur(f["open"], f["close"] or now_or_frozen())} | {res} | <span class="{cls}">{usdc}</span> | {title} |')
    L += ["", "</div>", "", "*Result = price move against the average entry; USDC = profit on the stake at the trade's leverage, after fees.*", ""]
    return "\n".join(L)


SETS = {
    # the live bot (real money) since 2027-01-01
    "live": {"sub": "live", "label": "live (real money)", "icons": "../../", "now": None,
             "title": "Trade log · live",
             "intro": "Every trade of the live bot (NFI8-live, real money on Hyperliquid futures, 500 USDC, since 1 January"
                      " 2027), with the same structure: why it was taken, the market, how it went, how it ended and what"
                      " could be better. The dry run before it has its own log: [dry run 2026-12](../index.md)."},
    # the dry-run bot, paused 2027-01-01 10:48 CET; its last three trades stay open
    "paper": {"sub": "", "label": "dry-run (paper money)", "icons": "../", "now": pd.Timestamp("2027-01-01 09:48", tz="UTC"),
              "title": "Trade log · dry run 2026-12",
              "intro": "Every trade of the dry-run bot (paper money on Hyperliquid futures, 10 000 USDC wallet), from"
                       " 3 December 2026 until I paused it on 1 January 2027 at 10:48 CET to go live. Trades still open"
                       " then never closed; their duration is counted up to the pause. The live trades are in"
                       " [the live log](live/index.md)."},
}


def main():
    db, ddir, inddir, root = sys.argv[1:5]
    force = "--force" in sys.argv
    name = sys.argv[sys.argv.index("--set") + 1] if "--set" in sys.argv else "paper"
    SET.update(SETS[name])
    root = Path(root)
    sub = SET["sub"]
    fdir = root / "data" / "tradelog" / sub
    pdir = root / "docs" / "tradelog" / sub
    ndir = root / "tools" / "tradelog" / "notes" / sub
    fdir.mkdir(parents=True, exist_ok=True)
    pdir.mkdir(parents=True, exist_ok=True)
    # db "-": no database, only re-render the pages from the stored facts (the paused dry run)
    for t in (trades_from_db(db) if db != "-" else []):
        fp = fdir / f"{t['id']:03d}.json"
        if fp.exists() and not t["is_open"] and not force and not json.loads(fp.read_text()).get("is_open"):
            continue
        if not t["orders"]:
            continue
        coin = t["pair"].split("/")[0]
        if not (Path(inddir) / f"{coin}-5m-ind.feather").exists():
            print("no indicators for", coin, "- skipped trade", t["id"])
            continue
        fp.write_text(json.dumps(facts_for(t, ddir, inddir), indent=1, default=str))
        print("facts", t["id"], coin)
    facts = [json.loads(p.read_text()) for p in sorted(fdir.glob("*.json"))]
    for old in pdir.glob("[0-9]*.md"):
        old.unlink()
    for f in facts:
        note = ndir / f"{f['id']:03d}.md"
        (pdir / f"{f['id']:03d}-{f['coin'].lower()}.md").write_text(page(f, note.read_text() if note.exists() else ""))
    (pdir / "index.md").write_text(index(facts))
    print("pages", len(facts))


if __name__ == "__main__":
    main()
