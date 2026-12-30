import glob, json, re, zipfile, sqlite3, sys
import pandas as pd
from btcgate.announcements import btcgate_ann_parse, btcgate_ann_flag, LOCK_KINDS
con = sqlite3.connect("file:/w/ann.sqlite?mode=ro&immutable=1", uri=True)
ev = btcgate_ann_parse(pd.read_sql("select src, id, t, title from announcements order by t", con))
coin = lambda p: re.sub(r"^(1000+|K)(?=[A-Z])", "", p.split("/")[0].upper())
for setname, pattern in (x.split("=") for x in sys.argv[1:]):
    n = 0
    for d in sorted(glob.glob(pattern)):
        zs = glob.glob(d + "/*.zip")
        if not zs: continue
        z = zipfile.ZipFile(zs[0]); f = [x for x in z.namelist() if x.endswith(".json") and "config" not in x][0]
        for t in json.loads(z.read(f))["strategy"]["NFI8ExitPlus"]["trades"]:
            o, c = pd.Timestamp(t["open_date"]), pd.Timestamp(t["close_date"])
            grid = pd.Series(pd.date_range(o, c, freq="1h"))
            if len(grid) < 2: continue
            k = btcgate_ann_flag(grid, coin(t["pair"]), ev)["btcgate_lock_kind"].to_numpy()
            if k[0] == 0 and k.max() > 0:
                n += 1
                first = grid[(k > 0).argmax()]
                entries = [x for x in t.get("orders", []) if x.get("ft_is_entry")]
                later = sum(1 for x in entries[1:] if pd.Timestamp(x["order_filled_timestamp"], unit="ms", tz="UTC") >= first)
                print(f"  {setname[:14]:14} {coin(t['pair']):8} {'S' if t['is_short'] else 'L'} open {t['open_date'][:10]} lock {LOCK_KINDS[int(k.max())]} from {first:%Y-%m-%d} rebuys after lock {later}  {t['exit_reason'][:30]:30} {t['profit_abs']:8.1f}")
    print(f"{setname}: {n} trades already open when a lock started")
