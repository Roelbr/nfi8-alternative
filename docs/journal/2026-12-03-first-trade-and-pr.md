# First trade and a first contribution upstream

*2026-12-03*

**What happened.** The first trade on Freqtrade Ultimate. The cache and websocket fixes went to the
fork's author as **[PR #50](https://github.com/titouannwtt/freqtrade-ultimate/pull/50)** ("cache périmé et cycles lents après un redémarrage, surtout en
dry-run"), with a warning that one commit also affects live bots after a cache-daemon restart.
After a restart, the 1h/4h candle refresh took 2.9 s instead of 35-150 s.

A second fix switched off a position guard for dry-run bots: in dry-run the exchange never
reports positions, so every fill looked like an "ISO breach" and caused an expensive check.

**What I decided, and why.** Remaining slow cycles of ~20-36 s are acceptable for now: "as long
as trades are handled quickly".

**Next.** The strategy itself: how much risk does NFI8 take?
