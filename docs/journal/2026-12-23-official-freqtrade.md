# Moving to official Freqtrade

*2026-12-19 – 2026-12-23*

**What happened.** After fixing yet another candle problem in Freqtrade Ultimate I asked myself
whether it is wise to keep building on it. It has one maintainer, no commits since mid-November, and
every official fix has to be ported by hand. The feature it is built around, a candle cache shared by
several bots, is of little use with one bot.

So I looked at what official Freqtrade 2026.11 misses on Hyperliquid, and kept that list short. All
additions are in one separate folder; the original code has two changed lines.

The first start was a useful failure. Official Freqtrade asked for all candles at once and
Hyperliquid refused 315 requests within 100 seconds. Now the bot spreads its candle requests over
time, and after a restart it continues with the candles it had saved.

Next to the main bot, the test bot ran for 6.5 hours without refused requests. A safety script then
stopped it because the main bot had two slow cycles (47 and 45 seconds). The test bot probably caused
them, since both share one API limit, but the main bot has had such cycles on its own too.

**What I decided, and why.** Move the dry-run bot now, while no real money is involved. Testing two
bots side by side for longer mostly shows how they get in each other's way. The strategy does not
change: same NFI8, same variant D, same E1 exits.

**The move.** I first wanted to wait until no trade was open, but trades kept overlapping. The
database works on both engines, so on 2026-12-23 I moved with two open trades (AAVE and STRK). The bot
was gone for about two minutes, came back with its saved candles, picked up both trades and had no
refused requests or errors.

**Next.** A few weeks of dry-run on this engine, then an extra review of the code that only matters
with real money. See [The engine](../engine.md) for the details and test results.
