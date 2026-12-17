import sys, glob; sys.path.insert(0, "/cfg")
import numpy as np, pandas as pd
from analyze import load, prices, equity
for tag in ("T40", "T60", "T80"):
    for v in ("E1", "D"):
        out = []
        for c in sorted(glob.glob(f"/r/{v}_{tag}_*")):
            if c.endswith(".log"): continue
            tr = load(c); a, b = c.split("_")[-1].split("-")
            grid = pd.date_range(pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC"), freq="1h").as_unit("ns")
            eq = pd.Series(equity(tr, prices(sorted({t["pair"] for t in tr}), "/d", grid, None), grid), index=grid)
            out.append(round(100 * (eq / eq.cummax() - 1).min(), 1))
        print(v, tag, out)
