# The engine: official Freqtrade

Since 2026-12-23 the bot runs on the official [Freqtrade](https://www.freqtrade.io) release
**2026.11**, plus a small set of additions for Hyperliquid. Before that it ran on
[Freqtrade Ultimate](freqtrade-ultimate.md), a fork.

## Why I moved

- **Maintenance.** Freqtrade Ultimate has one maintainer, had no commits after 15 November when I
  decided (2026-12-19), and was based on Freqtrade 2026.6. I had to port the official fixes myself.
- **I use little of it.** Its main feature, a candle cache shared between bots, pays off with
  several bots on one exchange. I run one.
- **NFI8 is made for official Freqtrade**, and so is most of the help I can get from others.

What the fork did better on Hyperliquid is the reason for the additions below.

## What I added

Everything lives in one folder, `freqtrade/extras`. The original code has only two changed import
lines, so upgrading Freqtrade means moving one folder and two lines. The code is in a local branch
and not published yet.

| Addition | Why | Seen in dry-run |
|---|---|---|
| Candles survive a restart (`persist_candles`) | The bot restarts for almost every NFI8 update. Without this it downloads the history of 40 pairs again each time | yes |
| Only request missing candles | A small request uses a fifth of the API weight of a full one | yes |
| Pairlist filters use candles in memory | Saves two requests per pair at startup | yes |
| API weight budget | Hyperliquid allows a weight of 1200 per minute per IP address; Freqtrade counts requests, not weight. Candles get 800 | yes |
| Wait after "429 Too Many Requests" | Freqtrade retries this error immediately | no, tests only |
| Add to a losing position | Hyperliquid can refuse to set the leverage again, which would block the order | no, live only |
| Book positions closed by the exchange | After a liquidation, auto-deleveraging or manual close the trade could stay open in the bot. Only booked when the exchange's fills explain exactly what is missing; otherwise a warning | no, live only |

## What I tested before the move

| Test | Result |
|---|---|
| Backtest of D + E1, both engines, 2025-12-01 → 2026-04-01 (BT-13) | 66 identical entries; +16.88 % (fork) and +16.95 % (official); drawdown 5.33 % on both |
| Entry signals on recent candles, 43 coins, 209 000 candles | 72 signals, no differences |
| Freqtrade's own test suite (without backtesting, FreqAI and online tests) | The same few tests fail with and without my additions, because of the test environment |
| First start without saved candles and without the budget | **Failed:** 315 refused requests in 100 seconds. This led to the weight budget |
| Test bot next to the main bot, 6.5 hours | No refused requests, no gaps in the candles, recovered from two lost connections. No trades in that window |
| Warm restart | About 30 seconds |
| The move itself, 2026-12-23, with two open trades | Bot gone for about two minutes; both trades picked up; no refused requests or errors |
| Second bot on plain official 2026.11, without my additions, 2026-12-20 | Opened the same two trades as the main bot (NEAR and AAVE, within 80 seconds). It did get hundreds of refused requests |

The test bot also had a weak spot: after a lost connection it fetches candles again and does not
look at open trades in the meantime. That took up to 4 minutes at half the normal budget. I expect
1.5 to 2 minutes at the normal budget, but have not measured it.

Two trades in the backtest closed differently: one because official Freqtrade applies leverage to
the minimum order size, one because an indicator (StochRSI) had missing values on the fork.

## Still to prove

- A start without any saved candles, with the budget.
- The two live-only additions. Their code gets an extra review before real money goes in.
- A few weeks of dry-run on this engine.

## Roll back

The fork's image, the database, the candles and both configuration files from just before the move
are kept. The database works on both engines (tested on a copy, in both directions).
