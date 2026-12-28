# Glossary

| Term | Meaning |
|---|---|
| **NFI8** | NostalgiaForInfinityX8, an open-source Freqtrade strategy by iterativ. It buys dips with many entry signals ("tags") and manages trades with rebuys, grinding and de-risking. |
| **Tag** | The number of the entry signal that opened a trade (e.g. 141 = "top coins" mode). The tag decides which exit rules apply. |
| **Variant D** | Our risk settings for NFI8: DCA on, 2x leverage, doom stops 0.40, stale exit after 14 days (on again since 2026-12-28). |
| **E1** | Our exit addition: profit lock and ATR trailing exit (`NFI8ExitPlus`). |
| **Doom stop** | NFI8's hard stop. With threshold 0.40 the trade closes when the whole trade has lost 40 % of the *first* entry's margin, about -20 % price at 2x without rebuys. Rebuys make the price stop tighter, never the USDC loss larger. |
| **DCA / rebuy** | Buying more when the price falls, to lower the average entry price. |
| **Grinding** | NFI8's small extra entries and partial exits around a position. |
| **De-risk** | Partial sells of a losing position at set loss levels. |
| **Stale exit** | Closes a losing trade that is older than N days, at least 10 % against the first entry, in a quiet market. Off by default since NFI v18.1.46. |
| **Slot** | One of the 6 trades that may be open at the same time (`max_open_trades`). |
| **Stake "unlimited"** | Freqtrade divides the wallet over the free slots; NFI8 then uses a fixed part of a slot per trade type. |
| **Dry-run** | The bot trades with virtual money on live prices. |
| **Backtest** | A simulation on historical candles. Useful to compare variants, not to predict the future. |
| **In-sample / out-of-sample** | The data a variant was chosen on, versus data kept apart to check the choice. |
| **Drawdown (DD)** | The largest fall of the wallet from a previous high. *Mark-to-market* includes open losses. |
| **PF (profit factor)** | Total profit of winning trades divided by total loss of losing trades. |
| **Calmar** | Annual return divided by maximum drawdown. |
| **ATR** | Average True Range: the average size of a candle's move. ATR(14, 1h) is the average of the last 14 hourly candles. |
| **Chunk / block** | A 4-month piece of a backtest that starts again at 10 000. |
| **Hyperliquid (HL)** | The exchange the bot trades on: on-chain perpetual futures in USDC. |
| **Freqtrade** | The open-source trading bot that runs the strategy. Since 2026-12-23 the bot uses the official release with a few additions: see [The engine](engine.md). |
| **Freqtrade Ultimate** | A fork of Freqtrade with Hyperliquid-specific handling (rate limits, shared candle cache, websockets). The bot ran on [my fork](https://github.com/roelbr/freqtrade-ultimate) of it until 2026-12-23. |
| **API weight** | Hyperliquid's measure of how heavy a request is. One IP address may use 1200 per minute. |
| **ftcache** | Freqtrade Ultimate's shared candle cache daemon. It kept Hyperliquid's API budget under control; no longer used. |
