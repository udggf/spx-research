# Pre-registration: combining trend, dip-buy and reversal on crypto perps (26 Nov 2026, written before running)

**Owner:** "Can we not combining dip buying and trend etc", then "And reversal". Research and paper only, on train2.

## Data (as `PREREG_2026-11-26_perp-night_v1.md`)

- **D:** 18 Binance perps, daily closes at 00:00 UTC, 2021-26, real funding.
- **C:** 14 Binance spot coins, daily, Aug 2017 - Dec 2020. Funding assumed at 0.03% a day: longs pay, shorts receive. Results at zero funding are also shown.
- **This is look 3 on C**, after the dip-buy test and the CTA test. Every rule below is fixed now, with nothing tuned on C. D picks only between the listed versions.
- **CTA direction per coin and day:** the sign of the 3-Pillar CTA position (settings unchanged; D all 18 coins, C all 14) held at the daily close, i.e. the 4H bar ending at 00:00 UTC.
- **Fees:** 5 bps a side.

## Sleeves (daily rules, one position per coin, at most K = 5 open, f = 15% of the sleeve's equity each)

- **DIP (v1.1, as the paper book):**
  - entry: close > SMA200, RSI2 today + yesterday < 35, close not breaking >= 2 of EMA 20/60/120/250; buy at the close;
  - exit: sell at the first close > SMA5.
- **DIPT, dip in trend:** DIP, and the CTA is long that coin at the signal close.
- **REV, rally-sell (the mirror of DIP):**
  - entry: close < SMA200, RSI2 today + yesterday > 165, close not breaking ABOVE >= 2 of the EMAs; short at the close;
  - exit: cover at the first close < SMA5.
- **REVT, rally-sell in trend:** REV, and the CTA is short that coin.
- **CTA:** the 3-Pillar CTA itself (core 4 on D at 5 bps; core 3 on C at 10 bps), as tested last night.

## Questions and pass bars (each read once on C)

**Q1. Does the trend filter improve dip-buy?**
- DIPT beats DIP on D by sleeve Sharpe, then on C as well.
- If DIPT beats DIP on D but not on C, DIP stays.

**Q2. Is the reversal sleeve real?**
- Pooled REV trades: mean excess over the same-hold short baseline (any day below SMA200, short for the same hold), after fees and funding, > 0.
- Day-clustered bootstrap P < 0.05, on BOTH D and C.
- If REV fails and REVT passes on both, REVT is the reversal sleeve.

**Q3. Does a 3-sleeve book beat CTA + DIP 50/50?**
- The sleeves: CTA + the dip winner of Q1 + the reversal winner of Q2 (if any), equal weights, monthly rebalance.
- **PASS:** Sharpe higher than the 50/50 CTA + DIP on BOTH D and C, AND max drawdown no worse on both.
- Weights other than equal are NOT searched.

**Reported, no verdict:**
- each sleeve's Sharpe, a year, max drawdown, win rate and correlations;
- trend-entries-on-dips is NOT tested here (it needs a change inside the CTA engine), so it is a later item.

**Applied tonight only on a pass:**
- Q2 pass: a reversal paper book beside the dip-buy paper book on train2 (same settings, short side).
- Q1 pass: a second dip book with the trend filter, beside the current one.
- No real money; the base CTA is never changed.

## RESULT (26 Nov 2026; train2 `~/cdip/combine.py`, log `combine.log`; C look 3)

| Sleeve | D trades | D won | D excess a trade | D sleeve Sharpe | D max drawdown | C trades | C excess | C sleeve Sharpe | C max drawdown |
|---|---|---|---|---|---|---|---|---|---|
| DIP | 596 | 64% | +1.24% (P 0.018) | 0.49 | -17% | 170 | +0.83% (P 0.28) | 0.47 | -19% |
| DIPT | 351 | 66% | +1.70% (P 0.001) | **0.85** | -14% | 94 | +1.25% (P 0.14) | 0.46 | -13% |
| REV | 852 | 64% | -0.11% | 0.17 | -35% | 210 | +0.11% | -0.35 | -46% |
| REVT | 269 | 60% | -0.99% | -0.51 | -40% | 99 | +1.59% (P 0.12) | 0.30 | -20% |
| CTA | | | | 1.11 | -23% | | | 2.39 | -15% |

- **Q1: DIP stays.**
  - DIPT is much better on D: Sharpe 0.85 vs 0.49, and 2022 goes from -13% to 0%.
  - On C it is only equal (0.46 vs 0.47), though with a smaller drawdown (-13% vs -19%).
  - It misses the bar. It is a strong candidate for forward paper, not a confirmed upgrade.
- **Q2: FAIL.**
  - Selling rallies in downtrends has no edge: D -0.11% (REV), -0.99% (REVT).
  - REVT on C is +1.59% (P 0.12, the right sign there only); zero funding gives the same.
  - Rallies in crypto downtrends carry on as often as they fade. No reversal sleeve.
- **Q3:** no new sleeve, so CTA + DIP 50/50 stays.
  - D: Sharpe 1.30, +19.5% a year, max drawdown -12.2%.
  - C: Sharpe 2.33, +49.7%, -9.7%.
  - Adding REV anyway (reported only) lowers the Sharpe on both (1.25 / 1.99).
- **Correlations:** CTA vs DIP -0.19 / -0.15; CTA vs REV -0.19 / -0.26; DIP vs REV about 0.

**Applied (no pass, so only the pre-registered paper option):** nothing new. The DIP paper book continues. A DIPT paper book needed Q1 to pass, so it is NOT started. It is recommended to the owner as a forward comparison (cheap, paper).
