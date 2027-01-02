# A simple whole-trade stop: stake_abandon

*2027-01-01 · NFI X8 v18.1.118 · BT-17*

## Question

Someone on Discord asked for a default, tight stop once a trade loses about 10 % of its stake,
also after grinding. What is the simplest way, and what does it cost?

The simplest way needs no code and no advanced mode. NFI8 already has the setting, and it is on
its list of safe parameters:

```json
"nfi_parameters": {
  "stake_abandon_enable": true,
  "stake_abandon_loss_ratio_futures": 0.20,
  "stake_abandon_loss_ratio_spot": 0.20
}
```

The trade closes with `exit_abandon_stake` once its **total** loss, including all grind and rebuy
entries and partial exits, reaches the ratio times the stake of the **first** entry. In futures it
is the margin, so leverage counts. It works for system v4 trades with `derisk_enable` on (the
default). Trades with only grind-mode tags (120 long, 620 short) are left out, and rebuy-mode
trades get more room: their loss is multiplied by 0.25 (the rebuy first entry is a quarter stake),
so at 0.20 a rebuy trade closes at 80 % of its first entry's margin.

!!! warning "It also acts on trades that are already open"
    There is no "new trades only" switch. After a restart or config reload the bot closes every
    open v4 trade that is already past the ratio. Check your open trades first, wait until the
    bad ones are closed, or try it on a dry run.

I left the other route, a plain Freqtrade `stoploss` with `stoploss_on_exchange`, out of the study.
NFI8 vetoes bot-side stop-loss exits, and the Freqtrade stop is measured from the first entry price,
which makes it harder to explain.

## Method

- Plain NostalgiaForInfinityX8 v18.1.118 with NFI's defaults (3x, v4 stops off), as most people on
  Discord run it. Not my variant D or E1.
- Hyperliquid futures 2025-04 → 2026-08 in four blocks, point-in-time top 40 per block (as in
  BT-12 and BT-15), fee 0.045 %, wallet 10 000, official Freqtrade 2026.11.
- Four arms: without stake_abandon, and with ratio 0.10, 0.20 and 0.40.

## Results

| stake_abandon | Profit (4 blocks compounded) | Max drawdown | Trades (won) | Stops | Worst trade |
|---|---|---|---|---|---|
| off (default) | **+301 %** | 19.2 % | 311 (97 %) | 0 | -1 213 |
| 0.10 | +196 % | **6.8 %** | 323 (86 %) | 44 | -224 |
| 0.20 | **+320 %** | 7.8 % | 322 (94 %) | 16 | -447 |
| 0.40 | +310 % | 16.7 % | 321 (96 %) | 9 | -919 |

Per block (profit %):

| stake_abandon | 2025-04 → 08 | 2025-08 → 12 | 2025-12 → 2026-04 | 2026-04 → 08 |
|---|---|---|---|---|
| off | +14 | +88 | +42 | +32 |
| 0.10 | +20 | +68 | +15 | +27 |
| 0.20 | +32 | +77 | +42 | +27 |
| 0.40 | +23 | +95 | +42 | +21 |

- **0.10 is too tight.** It fired 44 times and cut trades that NFI's grinds would have brought back:
  a third less profit, and the win rate dropped from 97 % to 86 %.
- **0.20 looked best here.** About the same profit as without a stop, but the drawdown dropped
  from 19 % to 8 % and the worst trade from -1 213 to -447. The follow-up below shows that this
  is too rosy.
- **0.40 fired rarely** (9 times) and still left a drawdown of 17 %.

## Caveats

- The drawdown counts **closed** trades only. A trade deep under water while still open does not
  show, so the real drawdown is larger, most of all without a stop.
- Trades still open at the end of a block are force-closed by the backtest. Without a stop that
  was 12 trades for -5 671 net; the **10 losing ones** among them stood at **-6 198**. With
  stake_abandon the open losers at the end were much smaller: 0.10: 2 trades, -152; 0.20: 3,
  -377; 0.40: 3, -370. Live those trades might have recovered or sunk further, so this favours
  the stop a little.
- 16 months on one exchange is not much. Treat it as a hint, not proof.
- 5-minute candles without `--timeframe-detail 1m`. For a DCA strategy that flatters a stop like
  this one (see the follow-up). Hyperliquid's API only serves a few days of 1-minute candles, so
  I could not rerun it on 1m.

## Follow-up from Discord (2027-01-02)

A Discord user tested the same setting more thoroughly, with open trades counted in the drawdown:

| Test | Without stop | stake_abandon 0.20 |
|---|---|---|
| Bybit, 3x, 12 periods 2021-2026 | profit 100 % (reference), avg DD 13.6 % | **21 % less profit**, avg DD 9.4 % |
| Bybit, slump 21 Sep - 27 Dec 2026 (NFI version from before the slump) | -17 %, max DD 50 % | **+9 %**, max DD 21 % |
| Replay of his live bot, 198 real trades since 8 Sep, 1m candles | — | worst drop 63 % smaller; result a bit better but still down (from one trade); 36 stops, **25 of which really closed in profit** |

On 5-minute candles the same replay stopped only 27 trades and looked better, so 5m backtests
flatter this stop.

The conclusion, which I share: **don't expect more profit from it. It is insurance**: you give
up some profit in good months (trades that would have recovered get cut) and it saves you in a
bad one.

## Decision

Nothing changes on my live bot: it runs variant D, whose doom stop (0.40 against the first entry)
does much the same job. If you want a whole-trade stop on plain NFI8, 0.20 is a reasonable
ratio, but as insurance against a bad stretch, not for extra profit. Check your open trades before
you switch it on.

Harness and results: [`backtest/abandon/`](https://github.com/roelbr/nfi8-alternative/tree/main/backtest/abandon).
