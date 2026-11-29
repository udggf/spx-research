# Dip-buy: what I did while you slept (24 Nov 2026, 23:30 - 25 Nov 00:00 AEST)

## SPY options dip-buy (after "Focus spt options dip buying"; Parts AH-AI)
- **Calls on the dip lost money in 2014-2019 and made a lot in 2020-2025.**
  - Across 40 combinations (v1.1 / v1.2 x 5 strikes x 4 expiries), almost every one ended below $10,000 in 2014-19 at 10% of the account a trade.
  - Every one gained in 2020-25. Best: v1.2, about 1% OTM, 7+ days: $10k -> $58.5k with a 19% drop; at the money 7+ days: $44.8k.
- **More leverage = a bet that 2020-25 continues.** The safest contract in 2014-19 (3% ITM, 45+ days) was the worst in 2020-25. No contract wins in both.
- **Size:** for the 1% ITM 21-day call over 2014-2025:
  - 10% of the account a trade -> $14.7k (drop 19%);
  - 25% -> $20.5k (drop 44%);
  - 50% -> $16.3k (drop 77%).

  Half the account per trade ended lower than a quarter.
- **VIX at entry:** dips bought with VIX above its 1-year median did better on calls in 7 of 8 comparisons. Low-VIX dips were the losing calls of 2014-19. Not clean enough to be a rule yet.

## Update after "Yes all accept" and "auto accept tonight" (newest first)
- **Paper trading is running on train2** (`~/fwdD`, weekday mornings 07:25-09:35 AEST), with four books from the 24 Nov session:
  - SPY v1.1;
  - SPY v1.2;
  - SPY/QQQ/DIA v1.1;
  - SPY/QQQ/DIA v1.2 (removed on "Not approved", then reinstated on your "Undo removal").

  Each SPY entry also logs the planned call (about 1% ITM, 21+ days, 10% of a $10k account). Its premium is an estimate: there is no free option quote source.

  Review at 15 trades a book or 25 Feb 2027.
- **v1.2 confirmed on data never seen** (S&P 500 1963-1993 plus Japan, UK, Germany, Hong Kong and Australia indices):
  - better in 4 of 6 samples; average trade +33%;
  - in Japan and Hong Kong it turns a losing dip-buy into a winning one; Hong Kong's drop goes from 41% to 19%.
  - v1.1's skip is also confirmed (5 of 6), but its effect is small.
- **Important caveat:** the plain dip-buy has no edge in 5 of those 6 samples, including the S&P itself in 1963-1993. It works where daily returns tend to reverse: SPY since the 1990s, but not the older S&P or most foreign markets. A "trade only when the market is reverting" switch explains those failures, but it would cut SPY's profit, so it is not added. Use it to choose markets, not as a filter.

Every test was written into `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` (Parts AA-AE) before it ran. Nothing was downloaded;
all data was already on train2 or the laptop. Nothing was traded.

## Short version
- **v1.1 stays the rule. v1.2 (skip a dip after an EMA20/60 rejection) is the strongest candidate.** It gets real outside
  support for the first time:
  - On 172 single stocks it raised the edge on 99 of 168 (p 0.025) and lifted the average trade +0.25% -> +0.31%.
  - As SPY calls since 2020 it nearly doubled the profit: +16.7% of premium a trade against +9.0% for v1.1.
  - It still fails the strict "better everywhere" test: 2016-19 is slightly worse, and it is mixed on QQQ / DIA / IWM.
- **New way to more profit without a new filter:** run the same v1.1 rule on SPY, QQQ and DIA from one account, one position at a time.
  - 2016-2026: +5.56% a year against +4.61% for SPY alone, invested 18% of days instead of 10%, drop 8.9% vs 8.3%.
  - I chose those three after seeing IWM fail, so it is a paper-trading candidate, not proven.
- **Did not work:**
  - re-buying after a skip (fires about once in 33 years);
  - pausing 3 days after a two-EMA break;
  - bond-market signals (bonds falling at the dip leans bad since 2013, not before);
  - your candle-reading exit on v1.2 (lower drop, but worse worst trades);
  - deeper / longer calls (a risk dial, not more profit).

## The numbers

| Test | Result |
|---|---|
| AA: v1.1 and v1.2 on markets they were not built on | v1.1: right direction, not significant (QQQ/IWM up, DIA down; stocks 70 of 126, p 0.25). v1.2: significant on stocks (99 of 168, p 0.025) but only 1 of 3 ETFs higher, so "fails" by the fixed rule |
| AB: same rule, several ETFs, one account | SPY/QQQ/DIA one at a time: +3.14% / +7.67% a year (2016-20 / 2021-26) vs +2.58% / +6.38% SPY only. Adding IWM hurts (drop 13.5%). Splitting into 2-3 smaller positions lowers profit |
| AC: bonds (IEF) at the dip, 2002-2023 | No consistent separation |
| AD: versions as ~1% ITM 21-day SPY calls, 2016-2025 | Mean on premium 2016-19 / 2020-25: v1.0 +0.7% / +8.1%, v1.1 +0.7% / +9.0%, v1.2 +0.0% / +16.7%. $10k at 25% of equity a trade: $20.0k / $22.9k / $42.9k, but with 44-51% drops; at 10%: $14.5k / $15.2k / $19.3k with 18-23% drops |
| AE: which call (strike / expiry) | 1% ITM, 21+ days stays best for profit; 3-5% ITM or 45+ days halves the drop and lowers the profit |

## Earlier in the evening (before you slept)
- **Gemini's 10-version plan** (`PREREG_2026-11-25_gemini-dip-filter_v1.md`): nothing beat v1.1. Since 2020 the losers were recent-rejection dips: median 6 days since a rejection vs 20 for winners. That is the v1.2 idea again.
- **Your trend / regime module (Part Z):** blocked the Jan 2022 loser but also 78% of all dips; profit fell from +4.5% to +0.8% a year.

## Decisions for you
1. **Paper-trade v1.2 beside v1.1?** It is the best-supported improvement so far, and every test is on used data, so only new days can confirm it.
2. **Paper-trade SPY + QQQ + DIA (one account, one position at a time)?** About one more point a year in the backtest.
3. **Position size for calls:** 10% of the account per trade kept drops near 15-23%; 25% roughly doubled the drop.

These are research results, not advice. The dip-buy is in the market only 10-20% of the time, so on its own it earns far less than
holding SPY (+14.3% a year 2016-2026). It pays as an extra on top of a holding or through options.
