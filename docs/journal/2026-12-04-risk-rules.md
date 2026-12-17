# Risk rules: from "no stop at all" to S6-2x

*2026-12-04*

**What happened.** I wanted at most ~2 % of capital at risk per trade and 20 % in total. Reading
NFI8 showed two surprises:

1. The active system runs **without any stop** (`system_v4_stops_enable = False`).
2. NFI8 **vetoes** every stop-loss exit, so a `stoploss` in the config is shown but never executed.

A day of backtests (BT-01 to BT-05):

| | Return | Max DD | Worst trade |
|---|---|---|---|
| Default NFI8 | +177.8 % | -21.1 % | 12 % of capital |
| Strict 2 % rules | +26.5 % | -2.4 % | 1.5 % |
| **S6-2x** (stake 1 500, no DCA, 2x, doom stops 0.40) | +79.5 % | -6.7 % | 4.3 % |

A trend-following bot next to NFI8 was also tested and rejected: uncorrelated, but loss-making.

**What I decided, and why.** S6-2x: "less profit, but good risk management, and I sleep better."
Out-of-sample (Aug-Dec 2026, a calm market) it earned half of default NFI8: the price of the
insurance.

**Next.** Dry-run with S6-2x; ask the NFI community.
