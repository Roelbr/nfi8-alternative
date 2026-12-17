import glob, json, os, re
import pandas as pd
S = "/s"
STABLE = {"USDC","BUSD","TUSD","FDUSD","USDP","DAI","USDE","PYUSD","RLUSD","USD1","EUR","BTCDOM","DEFI","BLUEBIRD","FOOTBALL","XAU","XAG","PAXG","XAUT"}
STABLE |= set(json.load(open(f"{S}/noncoin.json")))
bl = [re.compile(p) for p in json.load(open(f"{S}/bl_binance.json"))]
s = pd.Timestamp("2026-08-05", tz="UTC"); w0 = s - pd.Timedelta(days=30)
ranks = []
for f in glob.glob(f"{S}/data/futures/*-1d-futures.feather"):
    pair = os.path.basename(f).split("-1d-")[0].replace("_USDT_USDT", "/USDT:USDT")
    if pair.split("/")[0] in STABLE or any(b.match(pair) for b in bl): continue
    d = pd.read_feather(f)
    if not len(d) or d.date.min() > s - pd.Timedelta(days=60): continue
    w = d[(d.date >= w0) & (d.date < s)]
    if len(w) < 25: continue
    ranks.append((pair, float((w.volume * w.close).mean())))
top = [p for p, _ in sorted(ranks, key=lambda x: -x[1])]
pl = [{"method": "StaticPairList", "allow_inactive": True}]
for n in (40, 80):
    json.dump({"exchange": {"pair_whitelist": top[:n]}, "pairlists": pl}, open(f"/o/cfg/bn_wl_20260805-20261217_{n}.json", "w"))
json.dump(top[:80] + ["BTC/USDT:USDT"], open("/o/bn/pairs80.json", "w"))
print(len(ranks), "cand; top40:", " ".join(x.split("/")[0] for x in top[:40])); print("41-80:", " ".join(x.split("/")[0] for x in top[40:80]))
