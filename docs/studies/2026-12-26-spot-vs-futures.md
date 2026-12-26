# A spot bot next to the futures bot?

*2026-12-26 · NFI X8 v18.1.77 (frozen, same as BT-11/12) · BT-14*

## Question

People on Discord report more profit with NFI on spot than on futures. I am thinking about a spot
bot (e.g. on Bybit EU) running next to the Hyperliquid futures bot. The question that matters is
not which one earns more, but whether a spot bot **adds something**: does it win and lose at other
moments than the futures bot?

## Why not Hyperliquid spot

On 2026-12-26 only 8 Hyperliquid spot pairs traded more than 1 million USDC a day (BTC, HYPE, ETH,
ZEC, two XMR versions, SOL, KNTQ); coin 40 traded under 0.1 million. Too few and too thin for NFI8.
Hyperliquid also returns only ~5 000 candles per pair, about 17 days of 5m data.

## Method

- Binance data for both markets, the 35 coins of the backtest list that exist on Binance spot
  (FARTCOIN, POPCAT, VINE, SPX and GRASS do not), 2025-04-01 → 2026-12-17 in five blocks of about
  four months, 10 000 per block.
- Both with E1 and the variant D settings. Futures: 2x, long and short, fee 0.045 %. Spot: no
  leverage, long only, NFI8's spot stops, fee 0.1 %.
- Binance data is too rosy for NFI8 in absolute terms (BT-09: +421 % on Binance against +117 % on
  Hyperliquid for the same coins and period), so only the **comparison** between the two counts.

## Results

| Block | Futures | Spot |
|---|---|---|
| 2025-04 | +31.0 % (70 trades) | +7.6 % (56) |
| 2025-08 | +76.4 % (101) | +33.9 % (51) |
| 2025-12 | +19.1 % (58) | +4.8 % (37) |
| 2026-04 | +27.4 % (74) | +8.5 % (47) |
| 2026-08 | +35.8 % (107) | +12.7 % (75) |
| Compounded | +376 % | +85 % |

How much they move together:

| Measure | Result |
|---|---|
| Spot entries within 1 hour of a futures long in the same coin | **70 %** (186 of 266) |
| Share of spot trade time with a futures long open in the same coin | 59 % |
| Correlation of daily results | **0.95** (weekly 0.94) |

Splitting the same money:

| Split futures / spot | Return (simple sum) | Largest drop (closed trades) |
|---|---|---|
| 100 / 0 | +190 % | -1.9 % |
| 70 / 30 | +153 % | -1.3 % |
| 50 / 50 | +129 % | -0.9 % |
| 0 / 100 | +68 % | -1.8 % |

The drops on Binance data are unrealistically small; the lower drop of a split comes mainly from
one futures week (2026-08-16) in which spot happened to be flat.

## Conclusions

1. **A spot bot with NFI8 is not complementary to the futures bot.** Both use the same long
   signals; 70 % of the spot entries come within an hour of a futures entry in the same coin, and
   the daily results move almost in lockstep (0.95). It is a smaller copy of the long side.
2. **Per euro, spot earned less** here: no leverage, no shorts, higher fees. The Discord reports
   probably come from other periods, other coins or other settings.
3. A spot bot would only add something with **different coins** (coins Hyperliquid does not list)
   or a **different strategy**. That is a separate question.

## Advice (not yet decided)

No NFI8 spot bot for diversification. If a spot bot comes back on the table, test a different
strategy or a coin list without overlap, on data from the exchange itself (e.g. Bybit).
