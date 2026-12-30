# Would news locks have helped? (BTCGate locks vs backtest trades)

*2026-12-30 · BT-16 · read-only event study, no new backtest*

## Question

I suggested on Discord to feed BTCGate's coin locks (NFIForge) to NFI8 as a remote blacklist: no new
trades in a coin after a hack, a delisting notice or an exchange monitoring tag. The developer
doubted it adds value. Since 2026-12-23 my dry run only **logs** what such a block would do (news
shadow); nothing is blocked. Did the locks matter in the backtests?

## Method

- Rebuilt the lock periods with BTCGate's own parser and archive: **157 delistings** and **181
  monitoring tags** (Binance, 2022 →), **1 340 hacks** (DefiLlama; small-chain native tokens and the
  hacked protocol's own token). Rules as live: a hack locks from the next UTC day for 7 days, a delisting
  for 14 days, a monitoring tag until it is removed or the coin is delisted. A lock counts only from its
  publication time.
- Matched every entry and every rebuy of three kept backtests with those periods, and listed trades
  that were already open when a lock started.

## Results

| Backtest | Trades | Entries in a locked coin | Their result | Rebuys in a locked coin |
|---|---|---|---|---|
| BT-15, current settings (HL 2025-04 → 2026-08 + Binance → 12-17) | 441 | 4 | **all 4 won**, +97 | 0 |
| BT-14, Binance 35 coins, 2025-04 → 2026-12 | 410 | 14 | **all 14 won**, +1 049 | 0 |
| BT-12, HL top 80 | 641 | 7 | **all 7 won**, +201 | 0 |

One trade was already open when a lock started (TRX, hack lock, May 2026): no rebuy after the lock,
closed +26.

## Why

1. **The tag lock dominates.** Most cases are MOVE: Binance's monitoring tag stays until a delisting,
   so MOVE has been locked since May 2025. It is the weakest signal, and the bot made money on it.
2. **Many locked entries were shorts** (MOVE, HBAR, HYPE) that profited from the bad news. A blacklist
   blocks both directions.
3. **The case it is meant for did not occur:** a long that keeps buying a coin that falls after a hack or
   delisting. It is rare in the top 40, and the doom stop already caps it at ~5 % of the wallet.

## Conclusion

On these data a blacklist of all locks would only have cost profit (0.7 to 5.5 %); the developer's doubt
is supported. If I add anything at go-live it would be a narrow insurance: **delistings and hacks only,
blocking new longs and long rebuys** (in NFI8ExitPlus, not a RemotePairList), which cost nothing in these
backtests.

**Decision (2026-12-30): no news blocking at go-live**, not even the narrow version: every addition
makes the system more complex, and the doom stop already caps the rare bad case.

## Limits

- Few cases; the value of such a lock lies in rare tail events that a two-year backtest hardly contains.
- DefiLlama sometimes lists a hack days later, so a real-time lock can come later than in this study.
- Trades the block would have prevented are counted as they were; freed slots and other trades are
  not re-simulated.

Scripts: [`backtest/newslock/`](https://github.com/roelbr/nfi8-alternative/tree/main/backtest/newslock).
