# Current setup

State on 2026-12-23. Keep this page in step with the bot.

## What runs

| Layer | Setting | File |
|---|---|---|
| Exchange | Hyperliquid perpetual futures, USDC, isolated margin | — |
| Engine | official Freqtrade 2026.11 + my additions (own image `freqtrade-nfi8:2026.11-4`) | [The engine](engine.md) |
| Strategy | `NFI8ExitPlus` = NostalgiaForInfinityX8 + profit lock + ATR trailing exit, variant **E1** | [`strategy/NFI8ExitPlus.py`](https://github.com/roelbr/nfi8-alternative/blob/main/strategy/NFI8ExitPlus.py) |
| Risk (variant D) | DCA, grinding and de-risk on; stake `unlimited`; 6 slots; leverage 2x (1x on coins where Hyperliquid allows at most 3x: NFI caps at half the maximum since v18.1.100); doom stops 0.40 (all four); stale exit on after 14 days (NFI default off; re-enabled 2026-12-28, BT-15) | [`configs/variant-e1.json`](https://github.com/roelbr/nfi8-alternative/blob/main/configs/variant-e1.json) |
| Second dry-run bot (since 2026-12-30) | same strategy and config with a **500 USDC** wallet, the planned go-live size, next to the 10 000 USDC bot; no Telegram. Shows which small rebuy and de-risk steps fall below Hyperliquid's 10 USD minimum and how far the two bots drift apart | `docker-compose.yml` service `freqtrade_500`, `user_data_500/` |
| Exits (E1) | armed at +1 % price; trail 1.5 x ATR(14, 1h), clamped to 0.5-2 %, x0.6 above +2 %; profit floor +0.3 % | same file, key `exit_plus` |
| E1 shadow (log only, since 2026-12-23) | the same E1 rules on the live price instead of closed 5m candles; when that version would have exited, it is written once per trade to `user_data/e1-shadow.jsonl`. Changes no decision | same file, `_xp_shadow` |
| Pairlist | top 40 by volume, AgeFilter 60 days, PriceFilter, RangeStabilityFilter (3 days, 3-95 %); no FullTradesFilter | same file |
| NFI8 version | updated daily at 10:15 by `tools/checkupdates.sh` ("commits" mode) | NFI repo |
| Mode | **dry-run**, 10 000 virtual USDC | `.env` |

`configs/variant-e1.json` is an exact copy of the bot's `user_data/config.json`. It holds no
secrets; those live in `configs/exampleconfig_secret.json` in the NFI checkout, which is never
published.

## What the numbers mean

All exit percentages are **price moves**. At 2x leverage the effect on the stake is double:
+1 % price = +2 % on the stake. A doom stop of 0.40 means 40 % of the first entry's margin,
about -20 % price without rebuys.

## Deployment (NFI checkout `~/NostalgiaForInfinity`)

1. Copy `strategy/NFI8ExitPlus.py` next to `NostalgiaForInfinityX8.py`.
2. In `docker-compose.yml` add the volume `./NFI8ExitPlus.py:/freqtrade/NFI8ExitPlus.py:ro` and
   the argument `--strategy NFI8ExitPlus` to the `trade` command.
   - This has to be in `docker-compose.yml` itself: the daily updater restarts with
     `docker compose -f docker-compose.yml`, which ignores `docker-compose.override.yml`.
   - `.env` keeps `FREQTRADE__STRATEGY=NostalgiaForInfinityX8`. The container name, the NFI file
     mount and the updater depend on it; the command-line argument wins.
3. Copy `configs/variant-e1.json` to `user_data/config.json`. Validate it before restarting:
   `docker compose run --rm --no-deps -T freqtrade show-config`.
4. Restart, then check the log for `Using resolved strategy NFI8ExitPlus` and
   `NFI8ExitPlus parameters: {...}`.

**Roll back:** set `"exit_plus": {"enabled": false}` (behaves exactly like NFI8), or remove the
argument and the volume. Previous files are kept as `*.bak-YYYYMMDD-HHMM`.

## Live E1 exits

- 2026-12-23, trade 27 ZEC long (tags 141 142): `exit_xp_lock` at -1.4 % price (-37.83 USDC). Armed at a +1.1 % close; the next candle but one fell 1.5 % in five minutes and closed below the floor, so the lock sold below entry. The live-price shadow would have sold six minutes earlier at +0.3 %.
- 2027-01-01, **first real-money trade** (NFI8-live, trade 1, WLD short, tag 562, 2x, stake 20.83 USDC): `exit_xp_lock` at +0.08 % price, +0.01 USDC after fees. It was 1.2 % in profit, then came back to the floor. The exchange stop was placed 10 s after entry and cancelled by Hyperliquid when the position closed.

## Daily routine

- Morning check (read-only): stops, doom budget, liquidations, slow cycles, errors.
- After the 10:15 NFI update: check that the parameters in `nfi_parameters` still exist and that
  the subclass still loads.
