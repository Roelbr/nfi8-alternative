# <img class="tl-icon-lg" src="../../assets/coins/NEAR.svg" alt=""> NEAR short · open

*Trade 24 · tag 669 · Scalp mode (short) · 2x · dry-run (paper money)*

| Result | Price move | On stake | Duration | Exit |
|---|---|---|---|---|
| open | – | – | 2 min | Still open |

<div class="tl-figure">
<svg class="tl-chart" viewBox="0 0 680 210" role="img" aria-label="Price of NEAR around the trade"><rect x="618.6" y="12" width="1.0" height="172" fill="#f7eff0"/><line x1="8" x2="616" y1="171.5" y2="171.5" stroke="#e6e4df" stroke-width="1"/><text x="622" y="174.5" font-size="10" fill="#8a8a8f">2.355</text><line x1="8" x2="616" y1="96.6" y2="96.6" stroke="#e6e4df" stroke-width="1"/><text x="622" y="99.6" font-size="10" fill="#8a8a8f">2.379</text><line x1="8" x2="616" y1="24.8" y2="24.8" stroke="#e6e4df" stroke-width="1"/><text x="622" y="27.8" font-size="10" fill="#8a8a8f">2.402</text><polyline points="8.0,117.2 16.7,116.6 25.4,100.0 34.1,109.1 42.7,124.4 51.4,130.6 60.1,123.4 68.8,128.1 77.5,111.6 86.2,102.8 94.9,107.2 103.5,103.2 112.2,86.6 120.9,63.5 129.6,45.1 138.3,40.1 147.0,53.5 155.7,60.1 164.3,58.5 173.0,45.1 181.7,52.9 190.4,58.5 199.1,52.3 207.8,56.0 216.5,68.2 225.1,75.1 233.8,71.6 242.5,60.4 251.2,60.1 259.9,67.9 268.6,78.8 277.3,71.0 285.9,78.5 294.6,76.0 303.3,62.9 312.0,69.1 320.7,73.5 329.4,85.4 338.1,85.0 346.7,43.8 355.4,61.9 364.1,58.2 372.8,23.9 381.5,43.8 390.2,47.0 398.9,64.4 407.5,64.8 416.2,81.6 424.9,71.6 433.6,70.7 442.3,88.5 451.0,105.6 459.7,88.2 468.3,82.2 477.0,91.0 485.7,84.4 494.4,72.9 503.1,88.2 511.8,94.4 520.5,96.3 529.1,107.5 537.8,110.6 546.5,112.2 555.2,105.6 563.9,118.8 572.6,110.0 581.3,113.1 589.9,91.0 598.6,109.1 607.3,90.7 616.0,172.1" fill="none" stroke="#1c1c1e" stroke-width="1.3" stroke-linejoin="round"/><text x="112.2" y="202" font-size="10" fill="#8a8a8f" text-anchor="middle">06:00</text></svg>
<p class="tl-legend"><span class="dot"></span> entry &nbsp; <span class="sq"></span> exit &nbsp; <span class="band"></span> trade open</p></div>

## Why the trade was taken

**Scalp mode (short)** — very short shorts on sharp drops. NFI8 opens a short when all rules of one entry condition are true on a closed 5-minute candle (here the candle of 20 Dec 10:45 UTC). The tables show the core rules with the values recomputed from the candles with NFI8's own indicator code. Each condition also has a long list of protections (do-not-enter filters) that are not listed here.

**Condition #669 — Dump hunter (short)**

| Rule | Needed | At entry | | Meaning |
|---|---|---|---|---|
| Change over 24 h (ROC 288, %) | > -10 | -2.193 | ✓ | not already crashed |
| Change over 9 days (ROC 9, daily, %) | < -5 | -7.255 | ✓ | but the daily trend is down |
| Relative volume | > 3 | 7.425 | ✓ | explosive volume |
| Close vs open × 0.997 | < 2.373 | 2.355 | ✓ | a red candle with a real body |
| Close vs previous 48-candle low | < 2.372 | 2.355 | ✓ | breaking below the 4-hour low… |
| Previous close vs that low | ≥ 2.372 | 2.381 | ✓ | …on this very candle |

## Market conditions

At the moment of entry (20 Dec 10:51 UTC):

| | NEAR | BTC |
|---|---|---|
| Change last 24 h | -1.6 % | -1.5 % |
| Change last 7 days | -5.2 % | -2.5 % |
| Versus long-term average (daily EMA) | -19.2 % | -32.9 % |
| Hourly volatility (ATR 14) | 1.06 % | 0.64 % |
| Hourly RSI (14) | 46 | 43 |

NEAR was below its long-term average (downtrend); BTC was below its long-term average (downtrend).

## How the trade went

| Time (UTC) | Order | Price | Amount | Value (USDC) |
|---|---|---|---|---|
| 20 Dec 10:51 | Entry | 2.358 | 1084.40 | 2557.34 |

## How the trade ended

**Still open** — The trade is still open.

## Evaluation

- With the long-term trend of NEAR (-19.2 % vs its 200-day average).
- E1 (NFI8ExitPlus) was live for this trade.

**Possible improvements for NFI8**

- Nothing stands out: the rules did what they are designed to do.
