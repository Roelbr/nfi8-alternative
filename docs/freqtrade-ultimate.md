# Freqtrade Ultimate (until 2026-12-23)

> The bot no longer runs on this fork. It moved to official Freqtrade on 2026-12-23:
> see [The engine](engine.md). This page is kept as history.

The variant ran on [freqtrade-ultimate](https://github.com/titouannwtt/freqtrade-ultimate), a
Freqtrade fork with Hyperliquid-specific handling, through my own fork
[roelbr/freqtrade-ultimate](https://github.com/roelbr/freqtrade-ultimate). Engine changes are code
and are documented there: **[fork change log](https://github.com/roelbr/freqtrade-ultimate/blob/main/docs/ROELBR_FORK.md)**.

This repository only documents the strategy side. Short overview of what changed in the engine,
because it affects how the bot behaves:

| Date | Change | Effect on the bot |
|---|---|---|
| 2026-11-30 | Candle cache on a Docker volume; dry-run bots may refresh the shared cache; websocket pairs no longer dropped after a wake-up delay ([branch](https://github.com/roelbr/freqtrade-ultimate/tree/fix/ws-slow-cycles-after-restart)) | Fewer stale candles and REST reloads after restarts |
| 2026-12-03 | Websocket series that are not due yet stay subscribed ([PR #50](https://github.com/titouannwtt/freqtrade-ultimate/pull/50) to the upstream fork) | 1h/4h candle refresh after a restart 2.9 s instead of 35-150 s |
| 2026-12-03 | Position guard disabled for dry-run bots | No more false "ISO breach" alarms on every fill in dry-run |
| 2026-12-07 | FreqUI volume history from in-memory candles ([commit](https://github.com/roelbr/freqtrade-ultimate/commit/86abd5d40)) | No more 38 "No history" warnings per FreqUI visit |
| 2026-12-07 / 08 / 15 | Upstream Freqtrade 2026.9-2026.11 fixes (Hyperliquid partial fills, funding fees, emergency exit, secret redaction), quieter websocket reset log, stale cache PID after a container restart ([branch](https://github.com/roelbr/freqtrade-ultimate/tree/prep/upstream-fixes-2026.11)) | Same order handling as I would use live. In the running image since 2026-12-19 |
| 2026-12-19 | Candles missing in the middle of a cached series are refetched ([branch](https://github.com/roelbr/freqtrade-ultimate/tree/fix/ftcache-interior-gaps)) | After a trade the 1h candles could keep a hole, live as well as dry-run. A fresh hole can hide or fake an entry signal. No entry was affected as far as I could check |
