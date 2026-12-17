# How much real money, and what can go wrong?

*2026-12-11 – 2026-12-15*

**What happened.** The bot was stable; the question became the risk of losing real money. Budget:
at most 1 000 USD, in phases. Hyperliquid's minimum order (10 USDC) decides the smallest workable
amount: below 500 USD most of NFI8's rebuys are skipped. 38 backtests (BT-09):

| | Variant D | Default NFI8 |
|---|---|---|
| Return, Hyperliquid data, 16 months | +117 % | +272 % |
| Max drawdown | -16 % | -24 % |
| Liquidations | 0 | 2 |
| Stress test 2022-2026 (Binance), worst DD | -13.9 % | -25 % |

A surprise: on Binance data the same bot looked far better (+421 %). Prices are equal, but the
volume is not, and NFI8 uses volume indicators. Binance data is only good for comparisons.

Other events: an APE trade in grind mode (tag 120) showed that grind mode is not covered by the
doom stops; a server reboot left the bot ~11 minutes without exit checks; the server was upgraded
to 4 CPUs and 23 GB.

**What I decided, and why.**
- Phase 1 = 500 USD, phase 2 = 1 000 USD after 4-6 weeks / ~30 trades.
- Emergency brake: evaluate at -20 %, pause new entries at -30 %.
- Do not freeze the NFI8 version, not even at go-live: I want the continuous fixes. An exchange
  stop-loss covers the minutes when the bot restarts.
- Tag 120: drop it at go-live unless NFI fixes it.

**Next.** Fine-tune the pairlist.
