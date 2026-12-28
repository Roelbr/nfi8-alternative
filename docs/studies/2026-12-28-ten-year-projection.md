# Ten years ahead: a projection

*2026-12-28 · start 1 000 USD · profits reinvested · not a backtest*

## What this is

A **projection**, not a backtest: what 1 000 USD becomes in ten years if the bot earns a fixed
return per year and every profit stays in the bot, with and without a monthly deposit of 50 or
100 USD. Because stake is `unlimited`, NFI8 sizes every trade from the current wallet, so trades
grow with the wallet. Ten years of data do not exist for this bot (Hyperliquid since 2023,
Binance futures since late 2019), so the yearly returns are assumptions.

## How the scenarios were chosen

- My backtests of the current settings (D + E1, top 40) on Hyperliquid gave about **+72 % a year**
  (BT-12: +105.7 % in 16 months). Backtests flatter NFI8: most of its ~390 recent protections were
  written by looking at past losing trades, so a backtest over the same years looks good by
  construction. A live NFI8 bot (default settings) stood at -54 % in December 2026.
- So the scenarios sit well below the backtest pace: **10 %, 25 % and 50 % a year**, plus the middle
  scenario with a **-30 % first year**, the kind of start that live bot had.
- **Capacity:** above 50 000 USD the yearly return is cut to 75 %, above 100 000 to 50 %
  (bigger trades get worse fills on the smaller coins).
- Deposits are made at the start of each month; profit compounds monthly. No taxes, no withdrawals,
  no exchange or bot failure.


## Cautious (10 %/yr)

| Year | No deposits | + 50 USD / month | + 100 USD / month | Deposited (50 / 100) |
|---|---|---|---|---|
| 1 | 1 100 | 1 732 | 2 364 | 1 600 / 2 200 |
| 2 | 1 210 | 2 537 | 3 865 | 2 200 / 3 400 |
| 3 | 1 331 | 3 423 | 5 515 | 2 800 / 4 600 |
| 4 | 1 464 | 4 397 | 7 331 | 3 400 / 5 800 |
| 5 | 1 611 | 5 469 | 9 328 | 4 000 / 7 000 |
| 6 | 1 772 | 6 648 | 11 525 | 4 600 / 8 200 |
| 7 | 1 949 | 7 945 | 13 941 | 5 200 / 9 400 |
| 8 | 2 144 | 9 371 | 16 599 | 5 800 / 10 600 |
| 9 | 2 358 | 10 941 | 19 523 | 6 400 / 11 800 |
| 10 | 2 594 | 12 667 | 22 740 | 7 000 / 13 000 |

## Middle (25 %/yr)

| Year | No deposits | + 50 USD / month | + 100 USD / month | Deposited (50 / 100) |
|---|---|---|---|---|
| 1 | 1 250 | 1 928 | 2 607 | 1 600 / 2 200 |
| 2 | 1 563 | 3 089 | 4 616 | 2 200 / 3 400 |
| 3 | 1 953 | 4 540 | 7 127 | 2 800 / 4 600 |
| 4 | 2 441 | 6 353 | 10 265 | 3 400 / 5 800 |
| 5 | 3 052 | 8 620 | 14 188 | 4 000 / 7 000 |
| 6 | 3 815 | 11 454 | 19 092 | 4 600 / 8 200 |
| 7 | 4 768 | 14 995 | 25 223 | 5 200 / 9 400 |
| 8 | 5 960 | 19 423 | 32 885 | 5 800 / 10 600 |
| 9 | 7 451 | 24 957 | 42 463 | 6 400 / 11 800 |
| 10 | 9 313 | 31 875 | 53 516 | 7 000 / 13 000 |

## Good (50 %/yr)

| Year | No deposits | + 50 USD / month | + 100 USD / month | Deposited (50 / 100) |
|---|---|---|---|---|
| 1 | 1 500 | 2 252 | 3 005 | 1 600 / 2 200 |
| 2 | 2 250 | 4 131 | 6 012 | 2 200 / 3 400 |
| 3 | 3 375 | 6 949 | 10 523 | 2 800 / 4 600 |
| 4 | 5 063 | 11 176 | 17 290 | 3 400 / 5 800 |
| 5 | 7 594 | 17 517 | 27 440 | 4 000 / 7 000 |
| 6 | 11 391 | 27 028 | 42 665 | 4 600 / 8 200 |
| 7 | 17 086 | 41 294 | 62 277 | 5 200 / 9 400 |
| 8 | 25 629 | 60 030 | 87 062 | 5 800 / 10 600 |
| 9 | 38 443 | 83 257 | 114 608 | 6 400 / 11 800 |
| 10 | 56 017 | 110 714 | 144 617 | 7 000 / 13 000 |

## Middle, bad first year (-30 %, then 25 %/yr)

| Year | No deposits | + 50 USD / month | + 100 USD / month | Deposited (50 / 100) |
|---|---|---|---|---|
| 1 | 700 | 1 197 | 1 694 | 1 600 / 2 200 |
| 2 | 875 | 2 175 | 3 475 | 2 200 / 3 400 |
| 3 | 1 094 | 3 397 | 5 701 | 2 800 / 4 600 |
| 4 | 1 367 | 4 925 | 8 483 | 3 400 / 5 800 |
| 5 | 1 709 | 6 835 | 11 960 | 4 000 / 7 000 |
| 6 | 2 136 | 9 222 | 16 308 | 4 600 / 8 200 |
| 7 | 2 670 | 12 206 | 21 741 | 5 200 / 9 400 |
| 8 | 3 338 | 15 936 | 28 534 | 5 800 / 10 600 |
| 9 | 4 172 | 20 598 | 37 024 | 6 400 / 11 800 |
| 10 | 5 215 | 26 426 | 47 637 | 7 000 / 13 000 |

## What it shows

- **Deposits matter more than the return in most scenarios.** In the middle scenario, 100 USD a month
  (13 000 deposited) ends at ~53 500; without deposits 1 000 ends at ~9 300.
- **A bad start costs years, not everything.** With -30 % in year 1 the middle scenario ends ~5 200
  instead of ~9 300 without deposits; with deposits the gap is smaller (47 600 vs 53 500), because
  the deposits buy in after the loss.
- **The backtest pace is not a plan.** At +72 % a year (with the capacity cut) 1 000 USD would become
  ~145 000; no live result supports that yet.
- Real years are uneven: expect drawdowns of -25 to -35 % on the way (BT-09) and judge the bot on
  live results, not on this table.

Script: [`tools/projection/project.py`](https://github.com/roelbr/nfi8-alternative/blob/main/tools/projection/project.py).
