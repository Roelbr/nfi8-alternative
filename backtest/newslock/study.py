"""Event study: BTCGate locks (rebuilt from its own archive and parser) vs backtest trades. Read-only."""
import glob, json, re, sys, zipfile
import pandas as pd
from btcgate.announcements import btcgate_ann_load, btcgate_ann_parse, btcgate_ann_flag, LOCK_KINDS

import sqlite3
_con = sqlite3.connect("file:/w/ann.sqlite?mode=ro&immutable=1", uri=True)
ev = btcgate_ann_parse(pd.read_sql("select src, id, t, title from announcements order by t", _con))
ev = ev[ev["kind"].isin([k for k in LOCK_KINDS.values() if k])]
print("lock events:", ev.groupby("kind").size().to_dict(), "from", ev["t"].min().date())

def coin(pair):
    return re.sub(r"^(1000+|K)(?=[A-Z])", "", pair.split("/")[0].upper())

def lock_at(c, ts):
    s = pd.Series(pd.to_datetime(ts, utc=True))
    f = btcgate_ann_flag(s, c, ev, tf_minutes=5)
    return [LOCK_KINDS[int(k)] for k in f["btcgate_lock_kind"]]

rows = []
for setname, pattern in [(a, b) for a, b in (x.split("=") for x in sys.argv[1:])]:
    for d in sorted(glob.glob(pattern)):
        zs = glob.glob(d + "/*.zip")
        if not zs: continue
        z = zipfile.ZipFile(zs[0]); n = [x for x in z.namelist() if x.endswith(".json") and "config" not in x][0]
        for t in json.loads(z.read(n))["strategy"]["NFI8ExitPlus"]["trades"]:
            c = coin(t["pair"])
            entries = [o for o in t.get("orders", []) if o.get("ft_is_entry")]
            times = [t["open_date"]] + [pd.to_datetime(o["order_filled_timestamp"], unit="ms", utc=True) for o in entries[1:]]
            locks = lock_at(c, times)
            rows.append(dict(set=setname, block=d.rsplit("_", 1)[-1], pair=c, short=t["is_short"], open=t["open_date"][:16],
                             exit=t["exit_reason"][:34], profit=t["profit_abs"], pct=t["profit_ratio"] * 100,
                             entry_lock=locks[0], rebuys=len(times) - 1,
                             rebuy_locked=sum(1 for k in locks[1:] if k), during=lock_at(c, [t["close_date"]])[0]))
df = pd.DataFrame(rows)
df.to_csv("/w/out/trades_locks.csv", index=False)
for s, g in df.groupby("set"):
    hit = g[g.entry_lock != ""]
    rb = g[(g.entry_lock == "") & (g.rebuy_locked > 0)]
    print(f"\n== {s}: {len(g)} trades, total {g.profit.sum():.0f}, avg {g.profit.mean():.1f}, losers {(g.profit<0).mean()*100:.0f} %")
    print(f"   entries in a locked coin: {len(hit)}  sum {hit.profit.sum():.0f}  avg {hit.profit.mean() if len(hit) else 0:.1f}")
    print(f"   rebuys in a locked coin (entry not locked): {len(rb)} trades")
    for r in pd.concat([hit, rb]).itertuples():
        print(f"   {r.block} {r.pair:8} {'S' if r.short else 'L'} {r.open} lock={r.entry_lock or '-'} rebuys {r.rebuys} (locked {r.rebuy_locked}) {r.exit:34} {r.profit:8.1f} {r.pct:6.1f} %")
