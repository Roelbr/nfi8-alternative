import glob, json, sys, zipfile
import pandas as pd
R = "/r"; W = "/w"
rows = []
for v in ("D", "E1"):
    for d in sorted(glob.glob(f"{R}/{v}_T60_*")):
        if d.endswith(".log"): continue
        tr = d.split("_")[-1]
        wl = json.load(open(f"{W}/hl_wl_{tr}_60.json"))["exchange"]["pair_whitelist"]
        z = zipfile.ZipFile(sorted(glob.glob(f"{d}/*.zip"))[-1])
        n = [x for x in z.namelist() if x.endswith(".json") and "config" not in x and "meta" not in x][0]
        data = json.loads(z.read(n)); trades = list(data["strategy"].values())[0]["trades"]
        for t in trades:
            rk = wl.index(t["pair"]) + 1
            rows.append({"v": v, "chunk": tr[:6], "bucket": "1-40" if rk <= 40 else "41-60", "pair": t["pair"].split("/")[0],
                         "p": t["profit_abs"], "doom": "doom" in t["exit_reason"]})
df = pd.DataFrame(rows)
g = df.groupby(["v", "bucket"]).agg(trades=("p", "size"), sum=("p", "sum"), doom=("doom", "sum"), avg=("p", "mean")).round(0)
print(g.to_string())
print(df.groupby(["v", "chunk", "bucket"]).p.sum().round(0).unstack().to_string())
for v in ("D", "E1"):
    x = df[(df.v == v) & (df.bucket == "41-60")].groupby("pair").agg(n=("p", "size"), sum=("p", "sum"), doom=("doom", "sum")).sort_values("sum")
    print(v, "worst 41-80 pairs:\n", x.head(6).round(0).to_string(), "\n best:\n", x.tail(4).round(0).to_string())
