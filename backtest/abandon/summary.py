"""Summarise BT-17: profit, closed-trade drawdown, trades and stake-abandon exits per arm.
usage: python3 summary.py RESULTS_DIR   (the res/ folder with ARM_TIMERANGE subfolders)"""
import collections, glob, json, sys, zipfile

RES = sys.argv[1]
ARMS = ("base", "0.10", "0.20", "0.40")
BLOCKS = ("20250401-20250801", "20250801-20251201", "20251201-20260401", "20260401-20260805")
for arm in ARMS:
    comp, rows = 1.0, []
    for tr in BLOCKS:
        z = zipfile.ZipFile(glob.glob(f"{RES}/{arm}_{tr}/*.zip")[0])
        name = [n for n in z.namelist() if n.endswith(".json") and "config" not in n and "meta" not in n][0]
        s = list(json.load(z.open(name))["strategy"].values())[0]
        t = s["trades"]
        ab = [x for x in t if "abandon" in (x["exit_reason"] or "")]
        fe = [x for x in t if x["exit_reason"] == "force_exit"]
        fel = [x for x in fe if x["profit_abs"] < 0]
        comp *= 1 + s["profit_total"]
        rows.append((s["profit_total"], s.get("max_drawdown_account", 0), len(t), len(ab),
                     sum(x["profit_abs"] for x in ab), min(x["profit_abs"] for x in t), len(fe),
                     sum(x["profit_abs"] for x in fe), sum(x["profit_abs"] > 0 for x in t),
                     len(fel), sum(x["profit_abs"] for x in fel)))
    n = sum(r[2] for r in rows)
    print(f"{arm:5} compounded {comp * 100 - 100:+.0f} %  blocks {[round(r[0] * 100) for r in rows]}  "
          f"max DD {max(r[1] for r in rows) * 100:.1f} %  trades {n}  win {sum(r[8] for r in rows) / n * 100:.0f} %  "
          f"abandon {sum(r[3] for r in rows)} ({sum(r[4] for r in rows):+.0f})  worst {min(r[5] for r in rows):.0f}  "
          f"force-closed at block end {sum(r[6] for r in rows)} ({sum(r[7] for r in rows):+.0f}), "
          f"of which losing {sum(r[9] for r in rows)} ({sum(r[10] for r in rows):+.0f})")
