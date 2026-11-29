# Pre-registration: dip-buy v1.1 on every liquid coin, dead ones included (26 Nov 2026, written before the download)

**Owner:** "target ... 65% win rate with ... as high as possible ... profit. Maximize it ... 50k a year ... supposing I invest 5,000 USD."

**Why this lever.**
- Dip-buy wins 64-68% of its trades, but makes only about 100 trades a year on 18 coins.
- More coins means more trades at the same edge: the only way to raise its profit without raising the risk per trade.
- The test must include coins that later died (LUNA, FTT, ...). A survivors-only list would inflate the result.

## Data (fixed)

**D:** every Binance USDT-M perpetual in `data.binance.vision` (`futures/um/monthly/klines/<SYM>/1d`), delisted ones included, 2021-01 .. 2026-10.
- Excluded by name only: stablecoin pairs (USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP) and index products (BTCDOM, DEFI, BLUEBIRD, FOOTBALL).
- Funding: 0.03% a day charged to longs, for every coin. The 18-coin comparison is re-run with the same assumption.

**C:** every Binance SPOT USDT pair in `data.binance.vision` (`spot/monthly/klines/<SYM>/1d`), delisted ones included, 2017-08 .. 2020-12, with the same exclusions and the same funding charge.

**Eligibility on a day (known before the decision):**
- at least 250 days of history; AND
- the median daily quote volume over the previous 30 days >= **$20M on D** / **$5M on C**.

A delisted coin's open position is closed at its last close.

## Rule and book

- **Rule:** DIP v1.1 unchanged (as in `PREREG_2026-11-26_crypto-dipbuy_v1.md`), fee 5 bps a side.
- **Book:** f in {10, 15, 20}% a position, K in {5, 10, 20} open at most, deepest RSI-sum first.

## Verdict

1. **Trades** (all eligible coins, non-overlapping per coin): win rate, mean, excess over the same-hold baseline, day-clustered P. Reported for the 18-coin list and the broad universe, on D and C.
2. **Book:** for each (f, K), CAGR, max drawdown, median 1-year and P(drawdown > 50% in a year).
   - The (f, K) is chosen on D: the highest CAGR with P(drawdown > 50%) <= 5%.
3. **PASS (broad universe adopted for the dip book)** needs ALL of these:
   - broad trades: excess > 0 with P < 0.05 on BOTH D and C;
   - win rate >= 60% on both;
   - the broad book at the chosen (f, K) has a higher CAGR than the 18-coin book at its own best D (f, K) on BOTH D and C.

**Pass:** the dip paper books switch to the broad universe on the next morning run (the 18-coin books are kept as the record). No real money.

**Reported:** the money a $5,000 account would have made a year at the chosen setting, alone and beside the CTA (50/50). The owner's $50k a year target is compared plainly.

## RESULT (26 Nov 2026 ~03:40 AEST; train2 `~/cdip/universe.py`, log `universe.log`): FAIL, and a warning about the 18-coin result

**D:** 650 perps with >= 260 days, delisted included; 911 of 916 symbols downloaded, 5 timed out.
- Broad trades: 3,141, won 60.9%, mean +0.59%, excess +1.60%, P 0.075.
- **Broad book loses at every size:** f 10% K 5 = -3.5% a year, max drawdown -54%. Larger sizes go to -12% .. -100%; f 15-20% with K 20 was wiped out in 2021.
- **18-coin list (survivors):** 600 trades, won 63.8%, mean +1.19%, P 0.027. Its book makes +6% .. +27% a year (best f 20% K 20: +27.0%, max drawdown -27%, won 65%).

**C:** 100 spot coins with >= 260 days, delisted included.
- Broad: 304 trades, won 62.8%, excess +0.55%, P 0.28. Book +0.8% .. +3.8% a year with drawdowns of -22% .. -64%.
- 14-coin list: book +5.7% .. +12.9% a year.

**Verdict: FAIL.** Dip-buying all liquid coins does not pay: small coins' dips keep falling, and dead coins (e.g. LUNA) wipe out many small wins.

**Warning:** the 18-coin D list is today's survivors, so part of its edge is survivor bias. The C 14-coin list contains faded coins (EOS, ETC, XLM, TRX) and still made +7-13% a year, which suggests "big coins only" is the real condition.

## Amendment A (before running): a point-in-time "big coins" universe

- **Eligible on a day:** among coins with >= 250 days of history, the 20 with the highest median daily quote volume over the previous 30 days (known before the decision). Everything else is unchanged.
- **PASS** needs ALL of these:
  - excess > 0 with P < 0.05 on D and C;
  - win rate >= 60% on both;
  - the book at the D-chosen (f, K), with P(drawdown > 50%) <= 5%, has CAGR > 0 on both.
- **Pass:** the dip paper books switch to this universe (the rule can be computed each morning from public data). Look 5 on C.

## RESULT Amendment A (top 20 by trailing volume; ~03:50 AEST; `top20.log`): FAIL

| | Coins ever in the top 20 | Trades | Won | Mean | Excess | P | Book (selected rows) |
|---|---|---|---|---|---|---|---|
| D | 157 | 933 | 61.6% | +0.40% | +1.37% | 0.0015 | f 10% K 20 +4.1% a year, max drawdown -50%; small sizes -1% to -10% a year; 2022 -33% .. -66% |
| C | 44 | 296 | 63.9% | +0.50% | +0.45% | 0.47 | +2.4% .. +5.5% a year, drawdowns -21% .. -50% |

- **FAIL:** C P 0.47.
- On D the excess is "significant", but only against a baseline in which these coins fell. In money the book is about flat with a 50% drawdown.

**Reading.**
- With an honest, point-in-time universe, crypto dip-buying keeps its 62-65% win rate. It makes almost no money and suffers large bear-market drawdowns.
- The 18 / 14 named-coin results (+7-27% a year) depend on knowing today which coins survive.
- The two dip paper books (18 named coins) stay running as a clean FORWARD test, because those coins are chosen today. Expect the point-in-time level, not the backtest's.
- The money engine is the CTA (win rate about 25-28%), not dip-buying.
