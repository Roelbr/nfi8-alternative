# Going live with 500-1000 USD: sizing, calibration and stress test

> Study of 2026-12-11, NFI X8 v18.1.37 (frozen copy), variant D. *Reconstructed* on 2026-12-17
> from the session log and the raw results; scripts and results are kept locally.

## Question

The bot ran stably in dry-run. The remaining question was the risk of losing real money: is
variant D sensible with a budget of at most **1 000 USD**, used in phases?

## The constraint: minimum order size

- Hyperliquid rejects orders below **10 USDC** notional. Freqtrade keeps a 50 % margin on entries,
  so an entry needs ~15 USDC notional, which is **7.50 USDC margin at 2x**.
- NFI8 works in small pieces: a normal entry is 75 % of a slot, rebuys are 20 %, 10 % and 5 % of
  the first entry, and a grind trade starts at 20 % of a slot.

| Wallet | Per slot | Normal entry | Max loss per trade (doom) | Rebuy steps 20 / 10 / 5 % | Grind entry |
|---|---|---|---|---|---|
| 250 USD | ~41 | ~31 | ~12 | ✗ / ✗ / ✗ | 8.3 (tight) |
| **500 USD** | ~83 | ~62 | **~25 (5 %)** | ✓ / ✗ / ✗ | 16.5 |
| **1 000 USD** | ~165 | ~124 | **~50 (5 %)** | ✓ / ✓ / ✗ | 33 |

✗ = the step is below the exchange minimum and freqtrade skips it. Below 500 USD almost all
rebuys disappear, which would test a different strategy than the backtests.

## Test plan

1. Variant D with **500, 1 000 and 10 000** on Hyperliquid data (2025-04 → 2026-08), real
   Hyperliquid minimum order sizes.
2. **Calibration:** the same period on Binance data.
3. **Stress test** on Binance data from **2022-01** (LUNA, FTX, April 2024), point-in-time top 40
   by volume per 4-month block, including coins that were later delisted (old LUNA is missing:
   Binance removed its data).

38 backtests, all in 4-month blocks, results compounded over the blocks.

## Results

Hyperliquid data, 2025-04 → 2026-08 (16 months):

| | D, 500 | D, 1 000 | D, 10 000 | Default NFI, 10 000 |
|---|---|---|---|---|
| Return (compounded) | +132 % | +118 % | +117 % | +272 % |
| Max drawdown (incl. open losses) | -16 % | -16 % | -16 % | -24 % |
| Worst trade (% of start wallet) | -7.9 % | -7.9 % | -7.9 % | -18.2 % |
| Trades | 339 | 338 | 337 | 328 |
| Liquidations | 0 | 0 | 0 | **2** |

- **500 USD behaves like 10 000.** Slightly fewer rebuys (1.25 vs 1.32 entries per trade); the
  higher return at 500 comes from one block (+8.3 % vs -2.8 %) and is chance.
- **The doom stop mostly keeps to its budget:** median 1.02x. Outliers: a rebuy trade on ZRO
  (1.6x, small in USDC) and FARTCOIN (1.1x). The -7.9 % HYPE trade happened when the wallet had
  grown to ~17 000 inside the block: ~5 % of the wallet at that moment, as designed.
- Expect **~5 % of the current wallet per stopped trade, sometimes 6-8 %**.

**Calibration:** on the same coins and period Binance data gave D **+421 % / DD -6 %** against
+117 % / -16 % on Hyperliquid, with 1 doom stop instead of 14. Prices match across exchanges; the
volume does not, and NFI8's volume indicators (CMF, MFI, OBV) then pick different entries.
Binance data is too rosy for this bot.

**Stress test 2022 → 2026 (Binance):**
- Variant D had no losing 4-month block. Worst period: the April 2024 crash, three doom stops in
  three days, DD **-13.9 %** — more than twice the calm-period DD on the same data.
- In fast crashes the doom stop overshot its budget by up to **1.5x**.
- No liquidations in five years, 2022 included.
- Default NFI: DD -25 %, worst trade 27 % of the wallet.

## What it means at 500 USD

| | Expectation |
|---|---|
| Loss per stop | usually ~25 USD (5 %), in fast crashes 40-55 USD |
| Largest temporary drawdown | measured -16 % (~80 USD) on Hyperliquid; in a period like April 2024 an *estimated* -25 to -35 % (125-175 USD) |
| Return | a bad 4-month block can end around 0 or slightly negative; ignore the Binance returns |

## Decisions

- **Phase 1 = 500 USD**, the smallest workable amount. **Phase 2 = 1 000 USD** after 4-6 weeks and
  ~30 trades if: orders execute as in dry-run, no stop falls far outside its budget, and the result
  is inside the backtest range.
- **Emergency brake in two steps:** evaluate at -20 % (wallet < 400), pause new entries at -30 %
  (wallet < 350) with `/stopentry`; open trades keep running.
- The advice to freeze the NFI8 version at go-live was **not** taken (2026-12-11 and 2026-12-15):
  the user wants NFI's continuous fixes. The restart window is covered by an exchange stop at
  go-live instead.

## Limits

Every block restarts with an empty wallet, open trades are closed at block end, no slippage,
old LUNA missing, and the past guarantees nothing.
