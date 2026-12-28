# Stale exit on or off?

*2026-12-28 · NFI X8 v18.1.104 · BT-15*

## Question

NFI8 has a "stale" exit: it closes a trade that has been open for a long time, is clearly under
water and sits in a quiet market. Variant D set its age to 14 days (instead of 100) on the NFI
developer's advice, but since mid-December NFI ships the exit switched off
(`bad_trade_controller_stale_exit_enable = False`), so my 14 days did nothing. Turn it back on?

## Method

- D + E1, top 40, on the current NFI8 code (v18.1.104), two arms: stale exit off (as live) and on.
- Hyperliquid 2025-04 → 2026-08 in four blocks (point-in-time top 40 per block, as in BT-12),
  plus Binance 2026-08-05 → 12-17 as out-of-sample check.
- The exit fires only when all three hold: trade open ≥ 14 days, first entry ≥ 10 % against the
  position, and the coin's 14-day average daily range below 7 %.

## Results

| Block | Off | On |
|---|---|---|
| HL 2025-04 → 08 | +10.1 % | +10.1 % |
| HL 2025-08 → 12 | +60.3 % | +60.3 % |
| HL 2025-12 → 2026-04 | +20.4 % | +20.4 % |
| HL 2026-04 → 08 | +13.8 % | +13.6 % |
| Binance 2026-08 → 12 | +42.0 % | +42.0 % |

The exit fired **3 times in 20 months**, all on tag-669 shorts from late June 2026:

| Trade | With stale exit | Without |
|---|---|---|
| ETH short | -500 after 14 days | -612, doom stop on 13 July |
| LTC short | -299 after 14 days | -364 and still open at the end of the block |
| XRP short | -297 after 23 days | -101 and still open at the end of the block |

On the backtest numbers alone the exit cost 16 USDC. But LTC and XRP were still open: after the
block LTC rose from 40.6 (the short's entry) to 75 by late September, and XRP from 1.035 to 1.70 by
late August (Binance prices). At 2x both would have hit the 0.40 doom stop, roughly -490 and -610.
With that ending the stale exit was about **600 USDC better**. This is an estimate: rebuys and E1
in those weeks are not simulated.

## Decision

**Stale exit on** (`"bad_trade_controller_stale_exit_enable": true`, 14 days), live in the dry run
since 2026-12-28. It costs nothing in the blocks where it does not fire and cuts trades that stay
stuck against the market for weeks. My own argument: it does not reduce profitability, it stops
losing trades in the odd case — so why switch it off.

## Limits

Three cases are too few to measure an effect; the decision rests on the reasoning, not on the
numbers. Harness: [`backtest/stale/`](https://github.com/roelbr/nfi8-alternative/tree/main/backtest/stale).
