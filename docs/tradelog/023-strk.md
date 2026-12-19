# <img class="tl-icon-lg" src="../../assets/coins/STRK.svg" alt=""> STRK long · open

*Trade 23 · tag 173 · Scalp mode · 2x · dry-run (paper money)*

| Result | Price move | On stake | Duration | Exit |
|---|---|---|---|---|
| open | – | – | 25 min | Still open |

<div class="tl-figure">
<svg class="tl-chart" viewBox="0 0 680 210" role="img" aria-label="Price of STRK around the trade"><rect x="577.8" y="12" width="38.2" height="172" fill="#f7eff0"/><line x1="8" x2="616" y1="172.1" y2="172.1" stroke="#e6e4df" stroke-width="1"/><text x="622" y="175.1" font-size="10" fill="#8a8a8f">0.04493</text><line x1="8" x2="616" y1="98.0" y2="98.0" stroke="#e6e4df" stroke-width="1"/><text x="622" y="101.0" font-size="10" fill="#8a8a8f">0.04588</text><line x1="8" x2="616" y1="23.9" y2="23.9" stroke="#e6e4df" stroke-width="1"/><text x="622" y="26.9" font-size="10" fill="#8a8a8f">0.04683</text><polyline points="8.0,138.6 16.1,120.6 24.2,91.8 32.3,100.3 40.4,102.7 48.5,119.9 56.6,125.3 64.7,129.2 72.9,106.6 81.0,94.9 89.1,139.4 97.2,145.6 105.3,132.3 113.4,112.8 121.5,107.4 129.6,104.2 137.7,138.6 145.8,130.0 153.9,110.5 162.0,119.1 170.1,111.3 178.2,113.6 186.3,102.7 194.5,94.1 202.6,74.6 210.7,95.7 218.8,102.7 226.9,141.7 235.0,114.4 243.1,82.4 251.2,40.3 259.3,55.9 267.4,23.9 275.5,60.5 283.6,54.3 291.7,49.6 299.8,76.1 307.9,94.1 316.1,107.4 324.2,172.1 332.3,145.6 340.4,137.8 348.5,122.2 356.6,117.5 364.7,84.7 372.8,99.6 380.9,101.9 389.0,99.6 397.1,113.6 405.2,105.8 413.3,76.9 421.4,101.9 429.5,98.8 437.7,109.7 445.8,60.5 453.9,78.5 462.0,65.2 470.1,44.2 478.2,48.8 486.3,52.7 494.4,45.7 502.5,29.3 510.6,35.6 518.7,66.0 526.8,73.8 534.9,78.5 543.0,94.9 551.1,87.9 559.3,79.3 567.4,96.4 575.5,98.0 583.6,106.6 591.7,149.5 599.8,116.7 607.9,101.9 616.0,68.3" fill="none" stroke="#1c1c1e" stroke-width="1.3" stroke-linejoin="round"/><circle cx="578.0" cy="103.5" r="4" fill="#7b2335"><title>Entry 0.04581</title></circle><text x="145.8" y="202" font-size="10" fill="#8a8a8f" text-anchor="middle">06:00</text></svg>
<p class="tl-legend"><span class="dot"></span> entry &nbsp; <span class="sq"></span> exit &nbsp; <span class="band"></span> trade open</p></div>

## Why the trade was taken

**Scalp mode** — very short trades on sharp moves. NFI8 opens a long when all rules of one entry condition are true on a closed 5-minute candle (here the candle of 19 Dec 10:20 UTC). The tables show the core rules with the values recomputed from the candles with NFI8's own indicator code. Each condition also has a long list of protections (do-not-enter filters) that are not listed here.

**Condition #173 — Hammer candle in an uptrend (long)**

| Rule | Needed | At entry | | Meaning |
|---|---|---|---|---|
| Close vs lowest close of 48 candles × 1.03 | < 0.04628 | 0.04588 | ✓ | within 3 % of the 4-hour low: a dip |
| RSI (3) | < 40 | 25.32 | ✓ | short-term washed out |
| Hammer candle | > 0.5 | 1 | ✓ | long lower wick, tiny upper wick: the drop was bought back |
| EMA 12 vs EMA 200, 4h | > 0.04024 | 0.04308 | ✓ | 4-hour trend is up |
| Close vs daily EMA 200 | > 0.04316 | 0.04588 | ✓ | above the long-term average |

## Market conditions

At the moment of entry (19 Dec 10:26 UTC):

| | STRK | BTC |
|---|---|---|
| Change last 24 h | +11.4 % | +5.5 % |
| Change last 7 days | +21.0 % | -1.3 % |
| Versus long-term average (daily EMA) | +6.9 % | -32.2 % |
| Hourly volatility (ATR 14) | 2.55 % | 1.02 % |
| Hourly RSI (14) | 67 | 66 |

STRK was above its long-term average (uptrend); BTC was below its long-term average (downtrend).

## How the trade went

| Time (UTC) | Order | Price | Amount | Value (USDC) |
|---|---|---|---|---|
| 19 Dec 10:26 | Entry | 0.04581 | 55615.50 | 2547.75 |

| | Price move | When |
|---|---|---|
| Best moment | +1.0 % | 19 Dec 10:50 |
| Worst moment | -1.3 % | 19 Dec 10:35 |
| Doom stop would have been at | 0.03665 | – |

*Price moves are measured against the average entry price, on closed 5-minute candles, without leverage.*

## How the trade ended

**Still open** — The trade is still open.

## Evaluation

- With the long-term trend of STRK (+6.9 % vs its 200-day average).
- E1 (NFI8ExitPlus) was live for this trade.

**Possible improvements for NFI8**

- Nothing stands out: the rules did what they are designed to do.
