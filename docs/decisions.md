# Decision log

What was decided, when and why. The newest entry is at the bottom. A decision is only changed by a
later row that says so.

| Date | Decision | Why | Evidence |
|---|---|---|---|
| 2026-11-30 | Run NFI8 in **dry-run** on Hyperliquid with [freqtrade-ultimate](https://github.com/roelbr/freqtrade-ultimate); NFI8 updates itself daily at **10:15** (update mode "commits"). | Freqtrade Ultimate handles Hyperliquid's strict rate limits; NFI8 gets several commits a day, and its releases are months old. | [Freqtrade Ultimate](freqtrade-ultimate.md) |
| 2026-12-04 | No second (trend-following) bot next to NFI8. | The trend bot is uncorrelated with NFI8 but loses money (PF 0.82); every allocation lowers the return. | BT-01 |
| 2026-12-04 | Risk rules: max ~2 % of capital per trade and 20 % in total, later loosened. Chose **S6-2x**: stake 1 500, no DCA, 2x, doom stops 0.40. | Default NFI8 has no stop at all (`system_v4_stops_enable = False`) and vetoes config stop-losses; its worst trade cost 12 % of capital. S6-2x: +79.5 % / DD -6.7 % against +177.8 % / -21.1 %. "Less profit, but good risk management, and I sleep better." | BT-02, BT-03, BT-04 |
| 2026-12-05 | Exchange stop-loss (`stoploss -0.50`, `stoploss_on_exchange`, limit ratio 0.97): **not now, at go-live**. | Backtest effect ~0, the doom stop works. Its value is protection while the bot is down (updates, reboots). | BT-06 |
| 2026-12-05 | Pairlist override **without FullTradesFilter**. | With 6/6 slots full it empties the whitelist; when a slot freed, ~38 pairs x 5 timeframes were reloaded over REST, giving 200-260 s cycles that delayed doom stops. | log analysis |
| 2026-12-06 | **Variant D** replaces S6-2x: DCA on, stake unlimited, 2x, doom stops 0.40 (all four), stale exit after 14 days. | Feedback from the NFI developer (iterativ): rebuys, grinding and de-risk belong to NFI's design. The doom stop counts the whole trade against the first entry, so rebuys tighten the price stop but never raise the USDC loss. D: +98.6 % / -9.5 % against S6-2x +77.5 % / -6.7 %, and better out-of-sample. | BT-07 |
| 2026-12-07 | Keep NFI8 on daily commits, not releases; **check the parameters after every update** (daily automated read-only check). | The user wants the continuous fixes; the check catches parameters that an update renamed or removed. | — |
| 2026-12-08 | Pairlist **at most the top 40 by volume**. | Liquidity and stop fills; fewer small-cap pump-and-dump coins (APE/FARTCOIN type); all backtests used 40 pairs. | — |
| 2026-12-11 | Budget at most **1 000 USD, phased:** 500 first, 1 000 after 4-6 weeks / ~30 trades if the criteria are met. Emergency brake: evaluate at -20 %, pause entries at -30 % of the deposit. | 500 is the smallest amount at which NFI8's rebuys still work on Hyperliquid. Stress test: plan for -25 to -35 % in a bad period. | BT-09 |
| 2026-12-12 | Tag 120 (grind mode): **drop it at go-live** unless NFI fixes it. | Grind mode is not covered by the doom stops and leaves a stub that can block a slot for a long time. | APE trade, code reading |
| 2026-12-13 | No change after NFI v18.1.46 turned the stale exit off by default. | The stale exit rarely fires (it needs a quiet market) and did not catch the big losers. Re-test it before going live. | BT-07 (C) |
| 2026-12-14 | **Keep the top 40** (tested against the top 20). | Top 20 lowers drawdown only by leaving capital idle; top 40 was better in 14 of 15 blocks. For less risk, use stake or slots. | BT-10 |
| 2026-12-15 | Do **not** freeze the NFI8 version, also not at go-live. | Freezing would miss the continuous setup fixes. Cover the restart window with the exchange stop, DB backups and a down alert. | — |
| 2026-12-17 | **NFI8ExitPlus variant E1** on top of D: profit lock and ATR trailing exit. | NFI8's own profit trail gives back a lot (a ZEC trade at +4.4 % would only be sold around +1.9 %). Preference: fast in and out. E1: doom stops 15 → 8, average loss -432 → -95, DD -22 → -17 %; costs ~11 points in calm markets. | BT-11 |
| 2026-12-17 | **Keep the top 40** with E1 (tested against top 60 and top 80). Revisit top 60 later. | E1 makes coins 41-60 profitable (+3 137, 3 of 4 blocks), but drawdown doubles (-11 % → -24 %) in the latest block, beyond the -20 % evaluation threshold for phase 1. Top 80 adds mainly risk (19 doom stops). | BT-12 |
| 2026-12-18 | **Correction:** NFI8 does have a profit trail (`exit_profit_target`, exits `exit_profit_*_t_*_m`), loose (2-7.5 % give-back). The earlier claim "no profit protection" was wrong. | Found while building the trade log. E1 stays: all backtests ran the real NFI8 code, so D already included NFI8's trail and E1's measured gain is real. | Code: `exit_profit_target`, live exits |
| 2026-12-23 | **Move from Freqtrade Ultimate to official Freqtrade 2026.11** with a small, separate set of additions. Decided 2026-12-19. | The fork has one maintainer and lags the official releases; its shared cache has little use with one bot. Same 66 entries in the backtest. | BT-13, [The engine](engine.md) |
| 2026-12-23 | **E1 shadow on the live price, log only.** After STRK (trade 26) gave back 2.7 % before NFI8 sold, the question was whether E1 should watch the live price instead of closed 5m candles. | Not switched: the backtests (BT-11, BT-12) tested closed candles, and the live price makes a trail sell on short dips that recover. The shadow records what the live-price version would have done, so a later choice rests on own trades. |
| 2026-12-23 | **News shadow, log only.** NFI8 only reads prices and volumes; NFIForge showed locks on SUI (hack) and XMR (delisting) while the bot could still enter them, and rebuy mode can keep buying a coin that falls after a hack. | Plan for go-live: NFIForge/BTCGate locks as the source, Freqtrade's own `RemotePairList` in blacklist mode for new trades, and a check in the strategy against rebuys. First a few weeks log only, to see whether it would have protected or only skipped good trades. Not chosen: an AI reading the news, or trading on news sentiment. |
| 2026-12-28 | **Stale exit back on** (`bad_trade_controller_stale_exit_enable: true`, 14 days). | It does not reduce profit but stops a losing trade in the odd case (BT-15: 3 exits in 20 months; two of them were shorts that later went 64-85 % against the position). The NFI default (off) had silently made my 14 days useless. | BT-15 |
| 2026-12-29 | **Keep NFI's leverage cap**: coins with at most 3x on Hyperliquid (on 2026-12-29: VVV, BANANA, CC, GRASS, CHIP, FOGO, MOVE) trade at 1x; the rest at 2x. | NFI v18.1.100 caps leverage at half the coin's maximum. These are thin or new coins that Hyperliquid itself limits; at 1x the doom stop needs a 40 % move instead of 20 %. Few trades affected (6 of 341 in BT-15). Revisit with live results. | NFI v18.1.100, BT-15 |

## Open before going live

- News locks: BT-16 found no value in a full blacklist; decide between nothing and a narrow block (delistings and hacks, new longs and long rebuys only).
- Exchange stop-loss as safety net; DB backup; down alert.
- Tag 120: re-test as-is / disabled / with `grind_mode_stop_enable`.
- Prove official Freqtrade with my additions in dry-run first, and review the code that only acts
  live (positions closed by the exchange) — see [The engine](engine.md).
- Top 60 with E1: reconsider for phase 2, once live E1 exits match the backtest (BT-12).
- More capital on E1 only after months of dry-run in which live exits match the backtest.
