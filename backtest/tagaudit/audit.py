"""Per-tag audit of NFI8 backtest trades: results, exits, DCA behaviour and suspicious actions.
usage: python3 audit.py RES_DIR [RES_DIR ...]   (folders with Freqtrade backtest zips)
"""
import collections
import glob
import json
import statistics as st
import sys
import zipfile
from datetime import datetime


def load(dirs):
    out = []
    for d in dirs:
        for zp in glob.glob(f"{d}/*/*.zip"):
            z = zipfile.ZipFile(zp)
            name = [n for n in z.namelist() if n.endswith(".json") and "config" not in n and "meta" not in n][0]
            s = list(json.load(z.open(name))["strategy"].values())[0]
            block = zp.split("/")[-2]
            for t in s["trades"]:
                t["block"] = block
                out.append(t)
    return out


def ts(x):
    return datetime.fromisoformat(str(x).replace("Z", "+00:00"))


def price_move(t, rate):
    # favourable price move vs open_rate (positive = good for the trade's side)
    return (t["open_rate"] - rate) / t["open_rate"] if t["is_short"] else (rate - t["open_rate"]) / t["open_rate"]


def exit_kind(r):
    r = r or ""
    if r.startswith("exit_xp_trail"):
        return "xp_trail"
    if r.startswith("exit_xp_lock"):
        return "xp_lock"
    if "doom" in r:
        return "doom"
    if "stoploss" in r or r in ("stop_loss", "stoploss_on_exchange", "trailing_stop_loss"):
        return "stop"
    if "stale" in r or "bad_trade_abandon" in r or "abandon_stake" in r:
        return "stale/abandon"
    if r == "force_exit":
        return "still_open"
    if "liquidation" in r:
        return "liquidation"
    if "derisk" in r:
        return "derisk"
    return "nfi_exit"


def analyse(trades):
    by_tag = collections.defaultdict(list)
    for t in trades:
        tag = (t.get("enter_tag") or "?").split()[0]
        by_tag[tag].append(t)
    rows, flags = [], collections.defaultdict(list)
    for tag, ts_ in by_tag.items():
        p = [t["profit_abs"] for t in ts_]
        ex = collections.Counter(exit_kind(t["exit_reason"]) for t in ts_)
        entries = [sum(1 for o in t["orders"] if o["ft_is_entry"]) for t in ts_]
        dur = [(ts(t["close_date"]) - ts(t["open_date"])).total_seconds() / 86400 for t in ts_]
        mae = [price_move(t, t["min_rate"] if not t["is_short"] else t["max_rate"]) for t in ts_]
        rows.append(dict(tag=tag, side="S" if ts_[0]["is_short"] else "L", n=len(ts_), win=sum(x > 0 for x in p) / len(p),
                         avg=st.mean(p), sum=sum(p), worst=min(p), dca=sum(e > 1 for e in entries) / len(ts_),
                         max_entries=max(entries), dur=st.median(dur), dur_max=max(dur), mae=min(mae), ex=ex))
        for t, e, d in zip(ts_, entries, dur):
            k = exit_kind(t["exit_reason"])
            best = price_move(t, t["max_rate"] if not t["is_short"] else t["min_rate"])
            ident = f'{t["block"]} {t["pair"].split("/")[0]} {"S" if t["is_short"] else "L"} tag {tag} {t["open_date"][:16]} {t["profit_abs"]:+.1f} {t["exit_reason"]}'
            # 1. was >= +1 % in profit, closed at a loss without an E1 exit.
            #    Rough: max_rate/min_rate against the FINAL average entry; after DCA this overstates the best
            #    profit. Check each hit with trace173.py (closed 5m candles vs the running average).
            if best >= 0.01 and t["profit_abs"] < 0 and k not in ("xp_trail", "xp_lock"):
                flags["gave back >=1% then loss, no E1 exit"].append(f"{ident} best {best * 100:+.1f}%")
            # 2. never closed within the block / very long
            if k == "still_open":
                flags["still open at block end"].append(f"{ident} after {d:.0f} d, {e} entries")
            elif d > 14:
                flags["open > 14 days"].append(f"{ident} {d:.0f} d, {e} entries")
            # 3. DCA entries in a trade that ended with a stop: did the extra buys add to the loss?
            ents = [o for o in t["orders"] if o["ft_is_entry"]]
            if k in ("doom", "stop", "stale/abandon", "liquidation") and len(ents) > 1:
                extra = sum(o["cost"] for o in ents[1:])
                flags["stopped after DCA (extra stake bought)"].append(f"{ident} {len(ents)} entries, extra stake {extra:.0f}")
            # 4. entries at a WORSE price than the previous average (averaging against the move is normal;
            #    buying above the average on a long / below on a short is averaging UP)
            amt = cost = 0.0
            for o in t["orders"]:
                px = o["safe_price"]
                if o["ft_is_entry"]:
                    if amt > 0:
                        avg = cost / amt
                        up = px > avg * 1.002 if not t["is_short"] else px < avg * 0.998
                        if up:
                            flags["entry above average (averaging up)"].append(f"{ident} at {px:.5g} vs avg {avg:.5g} ({o.get('ft_order_tag')})")
                    amt += o["amount"]
                    cost += o["amount"] * px
                else:
                    if amt > 0:
                        cost *= max(amt - o["amount"], 0) / amt
                    amt = max(amt - o["amount"], 0)
            # 5. churn: many partial exits and re-entries
            n_exit = sum(1 for o in t["orders"] if not o["ft_is_entry"])
            if e + n_exit >= 20:
                flags["churn (>= 20 orders in one trade)"].append(f"{ident} {e} entries / {n_exit} exits")
    return rows, flags


def main():
    trades = load(sys.argv[1:])
    rows, flags = analyse(trades)
    tot = sum(r["sum"] for r in rows)
    print(f"{len(trades)} trades, total {tot:+.0f} USDC\n")
    print(f'{"tag":>5} {"side":4} {"n":>4} {"win%":>5} {"avg":>7} {"sum":>8} {"worst":>7} {"DCA%":>5} {"maxE":>4} {"dur_d":>5} {"max_d":>5} {"MAE%":>6}  exits')
    for r in sorted(rows, key=lambda r: r["sum"]):
        ex = " ".join(f"{k}:{v}" for k, v in r["ex"].most_common())
        print(f'{r["tag"]:>5} {r["side"]:4} {r["n"]:4} {r["win"] * 100:5.0f} {r["avg"]:+7.1f} {r["sum"]:+8.0f} {r["worst"]:+7.0f} '
              f'{r["dca"] * 100:5.0f} {r["max_entries"]:4} {r["dur"]:5.1f} {r["dur_max"]:5.0f} {r["mae"] * 100:+6.1f}  {ex}')
    for k, v in flags.items():
        print(f"\n== {k}: {len(v)}")
        for line in v[:25]:
            print("  ", line)


if __name__ == "__main__":
    main()
