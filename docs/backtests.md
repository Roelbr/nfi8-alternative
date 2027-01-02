---
hide:
  - toc
---

# Backtest register

Every backtest and data study on the NFI8 variant, newest last. Numbers are copied from the
reports made at the time; the linked study has the details. Studies marked *reconstructed* were
written up afterwards from the session logs and the raw results (kept locally, not published:
~270 MB of backtest zips and logs).

## Common method (unless stated otherwise)

| Item | Setting |
|---|---|
| Engine | BT-01 to BT-12: [freqtrade-ultimate](https://github.com/roelbr/freqtrade-ultimate) 2026.6 in Docker, `--memory 5g` (NFI8 can OOM the host). BT-13 compares it with official Freqtrade 2026.11 |
| Timeframe | 5m, no 1m detail (no 1m data available) |
| Fee | 0.045 % per side (Hyperliquid taker) |
| Wallet | 10 000, `stake_amount: unlimited`, 6 slots, unless stated |
| In-sample data | Hyperliquid futures, 2025-04-01 → 2026-08-05 (the HL API keeps only ~5000 candles, so later data comes from the local bundle) |
| Out-of-sample data | Binance USDT futures, 2026-08-05 → later; same 40 coins |
| Chunks | 4-month blocks that each restart at 10 000; open trades are closed at the end of a block |
| Drawdown | marked to market (open losses included) from 2026-12-04 on; earlier closed-trade figures were corrected |

**Calibration warning (BT-09):** on the same coins and period, Binance data made variant D look
far better than Hyperliquid data (+421 % vs +117 %, 1 vs 14 doom stops). Prices are the same, but
NFI8's volume indicators pick different entries. Use Binance only to compare variants or periods
with each other, never for absolute returns.

**Version warning:** NFI8 changes almost daily. Variant D on the same Hyperliquid data gave
DD -9.5 % on v18.0.388, -16 % on v18.1.37, -10.7 % on v18.1.46 (dynamic pairlist) and -22.3 % on
v18.1.77 (static list, 1h MTM grid). Only compare variants inside one run.

## Register

<div class="wide-table" markdown>

| ID | Date | Question | NFI8 | Data / period | Variants | Key result | Outcome | Study |
|---|---|---|---|---|---|---|---|---|
| BT-01 | 2026-12-04 | Does a 4h trend-following bot next to NFI8 add value? | 2026-12-04 | HL 2025-04 → 2026-08, 40 pairs | NFI8 alone, trend bot, 85/15, 70/30, 50/50 | NFI8 +178 % / DD -25.7 %; trend bot -89 %, PF 0.82, correlation ~0 | Rejected: every allocation lowers return | [trend bot](studies/2026-12-04-trend-bot.md) |
| BT-02 | 2026-12-04 | Can NFI8 respect 2 % risk per trade / 20 % total? | 2026-12-04 | HL 2025-04 → 2026-08 | default, code guard, config-only (no DCA, 1x, 1000 stake, stop 20 %) | default +177.8 % / -25.7 %, worst trade 12 % of capital; guard +20.9 % / -3.2 %; config-only +26.5 % / -2.4 %, worst 1.48 % | Config-only meets the rules best, but costs most of the return | [risk rules](studies/2026-12-04-risk-rules.md) |
| BT-03 | 2026-12-04 | Middle ground between 2 % and no limit? | 2026-12-04 | HL 2025-04 → 2026-08 | V5, V8 (guard with DCA), S6 3x, S6 2x | S6 3x +78.6 % / -6.4 %; **S6 2x +79.5 % / -6.4 %, liquidation at ~-48 %**; V8 +57.8 % / -11.2 % | **S6-2x chosen** and deployed | [risk rules](studies/2026-12-04-risk-rules.md) |
| BT-04 | 2026-12-04 | Out-of-sample check, and how deep do open trades go? | 2026-12-04 | Binance 2026-08-05 → 12-04 | default, S6-2x | default +50.8 % / -3.9 %, S6-2x +23.5 % / -3.7 %. MTM correction in-sample: default DD -21.1 %, S6-2x -6.7 % | Rules cost half the return in a calm window: insurance premium | [risk rules](studies/2026-12-04-risk-rules.md) |
| BT-05 | 2026-12-04 | Does capital get stuck with default NFI8? | 2026-12-04 | trades of BT-02 | default | 6/6 slots full 0.3 % of the time; capital in use 6 % on average, peak 65 %; stuck trades cost ~-83 funding in total | Capital never runs out; the risk is the size of single losers | [risk rules](studies/2026-12-04-risk-rules.md) |
| BT-06 | 2026-12-05 | Does an exchange stop-loss (-50 % stake, limit 0.97) help? | 2026-12-05 | HL 2025-04 → 2026-08 | S6-2x with / without | Net effect ~0; the doom stop was accurate in 13 of 14 cases | Not now; add at go-live as protection while the bot is down | [decisions](decisions.md) |
| BT-07 | 2026-12-06 | NFI developer's feedback: keep DCA, stale 14 d | v18.0.388 | HL 2025-04 → 2026-08 + Binance OOS to 12-04 | A default, B S6-2x, C stale 14, D DCA + 2x + doom 0.40 + stale 14 | A +176.6 % / -21.2 %; B +77.5 % / -6.7 %; C +168.3 % / -19.6 %; **D +98.6 % / -9.5 %, worst -758**; OOS D +31.2 % vs B +23.2 % | **Variant D chosen** and deployed | [risk rules](studies/2026-12-04-risk-rules.md) |
| BT-08 | 2026-12-06 | Which tag-173 trades went wrong? (question from the NFI developer) | v18.0.388 | trades of BT-07 A | — | 42 trades, 39 winners (+1 846); FARTCOIN -1 793, VIRTUAL -1 207, ADA -863 (12, 7 and 38 entries) | Shared on Discord | [Discord post](studies/2026-12-06-discord-post.md) |
| BT-09 | 2026-12-11 | Is going live with 500-1000 USD sensible? Calibration and stress test | v18.1.37 | HL 2025-04 → 2026-08; Binance same period; Binance 2022-01 → 2026-12 (point-in-time top 40 incl. delisted coins) | D at 500 / 1 000 / 10 000, default NFI | HL: D +117 % / -16 %, worst trade 7.9 % of start wallet, 0 liquidations; default +272 % / -24 %, 2 liquidations. Same behaviour at 500 and 10 000. Stress: D worst DD -13.9 % (April 2024), doom overshoot up to 1.5x | Start with 500 USD, plan for -25 to -35 %, evaluate at -20 %, pause at -30 % | [go-live sizing](studies/2026-12-11-go-live-sizing-stress.md) *(reconstructed)* |
| BT-10 | 2026-12-14 | Top 20 instead of top 40 coins? | v18.1.46 | HL 2025-04 → 2026-08 and Binance 2022 → 2026, point-in-time volume ranking per block | D with top 20 / top 40 | HL: top 20 +38 % / -7.8 %, top 40 +174 % / -10.7 %; Binance: top 40 better in 14 of 15 blocks | Keep top 40; reduce stake or slots for less risk | [top 20 vs 40](studies/2026-12-14-top20-vs-top40.md) *(reconstructed)* |
| BT-11 | 2026-12-17 | Profit lock + ATR trailing exit on top of D | v18.1.77 | HL 2025-04 → 2026-08 + Binance OOS 2026-08-05 → 12-17 | D, E1, E2, E3, L | D +80.6 % / -22.3 % / 15 dooms; **E1 +103.6 % / -17.2 % / 8 dooms, avg loss -95 vs -432**; OOS D +55.3 %, E1 +43.8 % | **E1 chosen** and deployed | [exit plus](studies/2026-12-17-exit-plus.md) |
| BT-12 | 2026-12-17 | Top 60 / 80 instead of top 40, now with E1? | v18.1.77 | HL 2025-04 → 2026-08 point-in-time + Binance OOS 2026-08-05 → 12-17 | D and E1 × top 40 / 60 / 80 | HL: E1 top 40 +105.7 % / -11.3 % / 6 dooms, E1 top 60 +145.9 % / -24.2 % / 10 dooms, E1 top 80 +137.3 % / -25.8 % / 19 dooms (gain from one block; last two blocks coins 41-80 lost); OOS E1 +42 % → +72 % | **Keep top 40**; top 60 candidate for phase 2 | [top 40 vs 80](studies/2026-12-17-top40-vs-top80.md) |
| BT-13 | 2026-12-19 | Does official Freqtrade trade the same as the fork? | v18.1.81 | HL 2025-12-01 → 2026-04-01 | D + E1 on freqtrade-ultimate 2026.6 and official Freqtrade 2026.11 | 66 identical entries; +16.88 % / +16.95 %, DD -5.33 % on both; two trades closed differently | **Moved to official Freqtrade** | [The engine](engine.md) |
| BT-14 | 2026-12-26 | Does an NFI8 spot bot add something next to the futures bot? | v18.1.77 | Binance 2025-04 → 2026-12, 35 coins, spot and futures | E1 + D settings: futures 2x long/short vs spot long only | Spot entries within 1 h of a futures long in the same coin: 70 %; daily correlation 0.95; spot +85 % vs futures +376 % (Binance, too rosy in absolute terms) | Advice: **no NFI8 spot bot for diversification**; only different coins or another strategy could add something | [spot vs futures](studies/2026-12-26-spot-vs-futures.md) |
| BT-15 | 2026-12-28 | Stale exit (14 days) on or off? | v18.1.104 | HL 2025-04 → 2026-08 point-in-time top 40 + Binance OOS 2026-08-05 → 12-17 | D + E1, stale off / on | Identical in 4 of 5 blocks; 3 stale exits (ETH, LTC, XRP shorts), -16 USDC on paper, but LTC and XRP were still open and later rose 85 % / 64 %: ~600 USDC better with the exit | **Stale exit on** | [stale exit](studies/2026-12-28-stale-exit.md) |
| BT-16 | 2026-12-30 | Would BTCGate news locks (hack, delisting, monitoring tag) have helped? | — | trades of BT-15, BT-14 (Binance) and BT-12 (top 80) vs BTCGate's lock archive | event study, no new run | 4 / 14 / 7 entries in a locked coin, **all winners** (+97 / +1 049 / +201); 0 rebuys in a locked coin; mostly MOVE's monitoring tag and shorts | A full blacklist would only cost profit; **no news blocking at go-live** | [news locks](studies/2026-12-30-news-locks.md) |
| BT-17 | 2027-01-01 | A simple whole-trade stop for plain NFI8 (Discord question)? | v18.1.118 | HL 2025-04 → 2026-08 point-in-time top 40 | plain NFI8 defaults (3x), stake_abandon off / 0.10 / 0.20 / 0.40 | off +301 % / DD 19.2 %; 0.10 +196 % / 6.8 % (44 stops); **0.20 +320 % / 7.8 %**, worst trade -447 vs -1 213; 0.40 +310 % / 16.7 %; open losers at the end: off -6 198, 0.20 -377 | Live bot unchanged (variant D). Follow-up (Discord user, Bybit 2021-2026, open-trade DD, 1m replay): 0.20 gives ~21 % less profit but halves the drawdown in a slump: **insurance, not extra profit** | [stake abandon](studies/2027-01-01-stake-abandon.md) |
| BT-18 | 2027-01-02 | Does any tag lose consistently or act oddly (no exit, never closing, buying when it should not)? | v18.1.118 | HL 2025-04 → 2026-08 point-in-time top 40 + Binance 2026-08-05 → 12-17, 426 trades; cross-check BT-15 and plain NFI8 | live setup, wallet 500 | 32 of 33 tags positive, total +754; tag 173 -56 (-1 783 on plain NFI8) but all from one crash block; 503/504 missing from the normal-mode list (fallback, no trades); 1 buy 5 min before a doom stop | **Nothing switched off**; watch tag 173 | [tag audit](studies/2027-01-02-tag-audit.md) |

</div>

Reproducible harness for BT-11: [`backtest/`](https://github.com/roelbr/nfi8-alternative/tree/main/backtest).
Earlier tests used the same set-up with ad-hoc scripts that were not kept.
