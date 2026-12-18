# NFI8 alternative

My own variant of [NostalgiaForInfinityX8](https://github.com/iterativv/NostalgiaForInfinity) (NFI8)
for Hyperliquid futures, and the log of how it came about. NFI8 itself is not modified: everything
goes through its documented `nfi_parameters`, the Freqtrade config and one subclass.

**Status:** dry-run since 2026-11-30. No real money yet; going live is planned in phases
(500, then 1 000 USD).

## In one table

| | Default NFI8 | Our variant |
|---|---|---|
| Leverage | 3x | 2x |
| Stop-loss | none (stops off, config stop-losses vetoed) | doom stops at 40 % of the first entry's margin |
| Profit protection | loose trail: sells after giving back 2-7.5 % (price) from the peak | tighter: ATR trail of 0.5-2 % from +1 %, lock near break-even (E1), on top of NFI8's |
| DCA / grinding / de-risk | on | on |
| Pairs | depends on the pairlist | top 40 by volume |
| Backtest HL 2025-04 → 2026-08 | higher return, deeper drawdown, 2 liquidations (BT-09) | lower return, max drawdown -17 % (BT-11), no liquidations |

## Where to look

| Page | What |
|---|---|
| [Current setup](current-setup.md) | What runs now and how to deploy it |
| [Decision log](decisions.md) | Every choice, with date and reason |
| [Backtest register](backtests.md) | All backtests in one table, with links |
| Studies | The full write-up per question |
| [Journal](journal/index.md) | What happened, in chronological order |
| [Freqtrade Ultimate](freqtrade-ultimate.md) | The engine and my changes to it; code in [my fork](https://github.com/roelbr/freqtrade-ultimate) |
| [Glossary](glossary.md) | Terms used here |

## Disclaimer

This is a personal research log, not financial advice. Backtests do not predict the future, and
trading with leverage can lose more than you expect.
