"""Point-in-time top-40 / top-20 Hyperliquid USDC perps per 4-month chunk (run in the freqtrade image).

Mimics the live pairlist: rank by mean daily quote volume over the 30 days before the chunk,
NFI Hyperliquid blacklist, listed >= 60 days (AgeFilter). Writes /s/cfg/hl_wl_<chunk>_<N>.json.
"""

import glob
import json
import os
import re

import pandas as pd


CHUNKS = ["20250401-20250801", "20250801-20251201", "20251201-20260401", "20260401-20260805"]
bl = [re.compile(p) for p in json.load(open("/s/bl_hl.json"))]
rows = {}
for f in glob.glob("/hl/*_USDC_USDC-1d-futures.feather"):
    name = os.path.basename(f).split("-1d-")[0]
    if "-" in name:  # HIP-3 builder markets
        continue
    if name.startswith("k") or name.startswith("PAXG"):  # lowercase-k duplicates of K*; gold (fails RangeStability)
        continue
    pair = name.replace("_USDC_USDC", "/USDC:USDC")
    if any(b.match(pair) for b in bl):
        continue
    if not os.path.exists(f"/hl/{name}-5m-futures.feather"):
        continue
    d = pd.read_feather(f)
    d["qv"] = d.volume * d.close
    rows[pair] = d
pl = [{"method": "StaticPairList", "allow_inactive": True}]
for c in CHUNKS:
    s = pd.Timestamp(c[:8], tz="UTC")
    w0 = s - pd.Timedelta(days=30)
    ranks = []
    for p, d in rows.items():
        # HL bundle starts 2025-03-13: for the first chunk use listing age from the 1d data
        # only when the pair is visibly younger than the bundle (first candle after bundle start).
        first = d.date.min()
        if first > s - pd.Timedelta(days=60) and first > pd.Timestamp("2025-03-14", tz="UTC"):
            continue
        w = d[(d.date >= w0) & (d.date < s)]
        if len(w) < 15:
            continue
        ranks.append((p, w.qv.mean()))
    ordered = [p for p, _ in sorted(ranks, key=lambda x: -x[1])]
    for n in (40, 80):
        json.dump({"exchange": {"pair_whitelist": ordered[:n]}, "pairlists": pl},
                  open(f"/s/cfg/hl_wl_{c}_{n}.json", "w"))
    print(c, len(ranks), "cand; top40:", " ".join(x.split("/")[0] for x in ordered[:40]))
    print("   41-80:", " ".join(x.split("/")[0] for x in ordered[40:80]))
