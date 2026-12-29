# Changes from default NFI8

Everything in which the bot differs from a standard NFI8 installation for Hyperliquid futures
(NFI's `configs/exampleconfig.json`, `pairlist-volume-hyperliquid-usdc-new.json` and the
strategy's own defaults). The full files are in the repository:
[`configs/variant-e1.json`](https://github.com/roelbr/nfi8-alternative/blob/main/configs/variant-e1.json)
(the bot's `user_data/config.json`) and
[`configs/docker-compose.yml`](https://github.com/roelbr/nfi8-alternative/blob/main/configs/docker-compose.yml).
Neither contains secrets: API keys and passwords live in `.env` and `exampleconfig_secret.json`,
which are not published.

## Risk and leverage

| Setting | NFI8 default | Mine | Why | Since |
|---|---|---|---|---|
| `futures_mode_leverage` (also rebuy and grind mode) | 3x | **2x** | Smaller losses per trade, more room before liquidation. Since NFI v18.1.100 NFI caps every trade at half the coin's maximum, rounded down: coins with at most 3x on Hyperliquid trade at 1x (kept, 2026-12-29). | 2026-12-04 |
| `system_v4_stops_enable` | off | **on** | NFI8 runs without any stop by default. The doom stop caps the loss of one trade. | 2026-12-04 |
| `system_v4_stop_threshold_doom_futures` | 0.35 (unused while stops are off) | **0.40** | Max loss per trade ≈ 40 % of the first entry's margin, about 5 % of the wallet. | 2026-12-06 |
| `system_v4_stop_threshold_futures_rebuy` | 1.75 | **0.40** | Same cap for rebuy mode, which otherwise allows a much larger loss. | 2026-12-06 |
| `system_v4_stop_threshold_rapid_futures` | 0.35 | **0.40** | Same cap for rapid mode. | 2026-12-06 |
| `system_v4_stop_threshold_scalp_futures` | 0.35 | **0.40** | Same cap for scalp mode. | 2026-12-06 |
| `bad_trade_controller_stale_min_age_days` | 100 days | **14 days** | Suggested by the NFI developer: close trades that go nowhere for two weeks. | 2026-12-06 |
| `bad_trade_controller_stale_exit_enable` | off (since NFI v18.1.46) | **on** | Without it the 14 days above do nothing. BT-15: fired 3 times in 20 months, cut two shorts that later went 64-85 % against the position. | 2026-12-28 |
| `nfi_advanced_mode` | off | **on** | Required for NFI8 to accept the overrides above. | 2026-12-04 |

DCA, grinding and de-risk stay as NFI8 designed them (`position_adjustment_enable: true`,
`stake_amount: unlimited`, 6 slots): see variant D in the [decision log](decisions.md).

## Exits

| Setting | NFI8 default | Mine | Why | Since |
|---|---|---|---|---|
| Strategy | `NostalgiaForInfinityX8` | **`NFI8ExitPlus`** (a subclass; NFI8 itself unchanged) | Adds a tighter profit trail on top of all NFI8 exits. | 2026-12-17 |
| `exit_plus` | – | **E1:** activation +1 %, trail 1.5 × ATR(14, 1h) within 0.5–2 %, × 0.6 above +2 %, lock at +0.3 % | NFI8's own profit trail gives back 2–7.5 %; I prefer fast in and out. | 2026-12-17 |

The strategy is set in `docker-compose.yml` (`--strategy NFI8ExitPlus` and a read-only volume for
`NFI8ExitPlus.py`), not in `.env`: the daily updater restarts with
`docker compose -f docker-compose.yml`, which ignores override files.

## Pairs

| Setting | NFI8 default | Mine | Why | Since |
|---|---|---|---|---|
| `FullTradesFilter` in the pairlist | on | **removed** | With all slots full it empties the whitelist; when a slot frees up the bot reloads ~38 pairs over REST, causing 200+ second cycles on Hyperliquid. | 2026-12-05 |
| Number of pairs | top 40 by volume | **top 40** (unchanged, tested against 20, 60 and 80) | Liquidity, fewer pump-and-dump coins; more pairs doubled the drawdown. | 2026-12-08, 12-14, 12-17 |
| Age, price and range filters | AgeFilter 60 d, PriceFilter, RangeStabilityFilter | unchanged | – | – |

## Other

| Setting | NFI8 default | Mine | Why |
|---|---|---|---|
| `force_entry_enable` | on | **off** | No manual entries through Telegram or FreqUI. Set at the start; the reason was not recorded. |
| NFI8 version | – | **auto-updated daily at 10:15** (commits, not releases) | I want NFI's continuous fixes; every update is followed by a parameter check ([decision log](decisions.md)). |
| Engine | Freqtrade | **Official Freqtrade 2026.11** with a few additions (Freqtrade Ultimate until 2026-12-23) | Handles Hyperliquid's rate limits and restarts; see [The engine](engine.md). |
| `exchange.persist_candles` | – | **on** | Own addition: keeps the candles over a restart, so the daily NFI8 update takes seconds instead of minutes. |
