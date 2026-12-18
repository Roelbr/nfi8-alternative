"""Fetch Hyperliquid perp candles into a freqtrade-style datadir (feather).

Usage: fetch.py <datadir> <COIN> [<COIN> ...]
Hyperliquid's public info API keeps the last 5000 candles per interval
(5m ~ 17 days), so run this soon after a trade; the trade log keeps its own
snapshot afterwards.
"""

import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://api.hyperliquid.xyz/info"
TFS = {"5m": 300, "15m": 900, "1h": 3600, "4h": 14400, "1d": 86400}
# candles per request: enough for NFI8 warm-up, small enough to stay light on the shared rate limit
COUNT = {"5m": 5000, "15m": 2000, "1h": 1500, "4h": 1200, "1d": 400}
PAUSE = 12  # seconds between requests; the live bot shares the IP rate limit (1200 weight/min)


def candles(coin, tf):
    end = int(time.time() * 1000)
    start = end - COUNT[tf] * TFS[tf] * 1000
    body = json.dumps({"type": "candleSnapshot", "req": {"coin": coin, "interval": tf, "startTime": start, "endTime": end}})
    req = urllib.request.Request(URL, body.encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        rows = json.load(r)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df = pd.DataFrame({
        "date": pd.to_datetime(df["t"], unit="ms", utc=True),
        "open": df["o"].astype(float), "high": df["h"].astype(float),
        "low": df["l"].astype(float), "close": df["c"].astype(float), "volume": df["v"].astype(float),
    })
    # drop the still-open candle
    return df[df["date"] + pd.Timedelta(seconds=TFS[tf]) <= pd.Timestamp.now(tz="UTC")].reset_index(drop=True)


def main():
    out = Path(sys.argv[1]) / "hyperliquid" / "futures"
    out.mkdir(parents=True, exist_ok=True)
    for coin in [a for a in sys.argv[2:] if not a.startswith("--")]:
        for tf in TFS:
            if (out / f"{coin}_USDC_USDC-{tf}-futures.feather").exists() and "--force" not in sys.argv:
                continue
            df = candles(coin, tf)
            if not df.empty:
                df.to_feather(out / f"{coin}_USDC_USDC-{tf}-futures.feather")
            time.sleep(PAUSE)
        print(coin, "ok", flush=True)


if __name__ == "__main__":
    main()
