# Trade log generator

Builds `docs/tradelog/` (one page per trade plus an overview) from the live bot's database.

```bash
tools/tradelog/run.sh      # then review, commit and push
```

How it works:

1. Copies the trade database read-only (Python `sqlite3`, never the bot's own file).
2. For open trades and closed trades without a facts file: fetches Hyperliquid candles
   (`fetch.py`, slow on purpose, because the bot shares the API rate limit), runs NFI8's own
   `populate_indicators` on them (`indicators.py`) and computes the facts (`build.py`):
   entry rules with their values, market conditions, orders, best/worst moment, NFI8's profit
   trail level and a simulation of E1.
3. Stores the facts in `data/tradelog/<id>.json`. Closed trades are frozen after that:
   Hyperliquid only serves about 17 days of 5-minute candles, so run this at least weekly.
4. Renders the pages. Hand-written notes go in `notes/<id>.md` and appear under "Notes".

Entry rules and exit names are explained in `rules.py`; a tag that is not described there gets a
placeholder until it is added.
