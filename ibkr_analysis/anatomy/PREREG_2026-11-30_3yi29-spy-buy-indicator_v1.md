# Pre-registration: two public GitHub indicators by 3YI29 (30 Nov 2026, written before any result)

Sources: github.com/3YI29/spy-buy-indicator (RSI/KDJ/BOLL "stars" + 60-day MA "diamond") and github.com/3YI29/forward-5-period-ma.
Owner: "read both, extract methodology and test".

## Their method (as coded)
- **Data and entry:** SPY daily bars; buy at the signal day's close; 1 / 5-day forward returns; no costs, stops or baseline.
- **Stars:** each condition below adds one star.
  - RSI(14, Wilder) < 20
  - KDJ J < 0, using KDJ(9, 3, 3) with the Chinese recursive SMA, starting at 50
  - Low <= lower Bollinger band (20, 2, population standard deviation)
- **Trend:** up when MA20 > MA60.
- **Their rule:** 1 star is enough in an uptrend; a downtrend needs 2+ stars.
- **Diamond:** the first pullback into MA60 ± 0.4%, coming from above, after a close at least 3% above MA60.
  - Their "intraday bounce rate" counts next-day high > close.
- **Forward 5-period MA:** (2*close + C-1 + C-2 + C-3) / 5. This equals the MA5 minus 0.2*(C-4 − close).
  - Claimed use: distance from it measures stretch and rebound room.

## Our test (SPY RTH daily bars built from the clean 1-minute file, 2016-2026, unadjusted)
1. Reproduce their SPY counts and win rates. Close agreement checks the build.
2. Compare each signal with the base rate of the same trend group over all days: next day, 5 days and 10 days ahead.
3. Count episodes: a signal counts only after 5 clear days without one. This stops one sell-off from being counted many times.
4. Score the 3-star signal: its count, plus all 3-star days at RSI < 25.
5. Score the diamond against the base rate of "next-day high > close" over all days, and on its next-day close and 5-day return.
6. Score the forward MA5 deviation, (close − fwdMA5) / close, as a stand-alone direction input:
   - next-day and 5-day return by decile;
   - Spearman correlation.
7. Check stability: 2016-2020 vs 2021-2026.

## Pass rules (per signal)
- Episode mean 5-day return beats the same-trend base by more than 0.3 percentage points.
- Welch t >= 2 on episodes.
- Same sign in both halves.

The forward-MA5 deviation passes on a decile spread whose sign matches in both halves and |Spearman| with the 5-day return >= 0.05.
A pass means only "worth an option-priced check". This is no trade advice.

## Results (claude_test_3yi29_v1.py, SPY 2016-04..2026-11, 2,676 days)
- **Reproduction:** the three 3-star dates match theirs exactly. 1-star uptrend win rates are 60% / 65% (theirs 60.9% / 67.6%).
- **1 star, uptrend:** episode average +0.39% over 5 days, against a +0.21% uptrend base; t 0.55; edge by half −0.81 / +0.64. FAIL.
- **2+ stars, downtrend:** episode average −0.24% over 5 days, against a +0.42% base. FAIL. Their +1.43% comes from counting the same sell-off on many days.
- **3 stars:** 3 events in 10 years, so an anecdote. Relaxing to RSI < 25 gives 5 episodes, +3.18% over 5 days, t 2.97, positive in both halves. That is too few to trade, and it overlaps our existing dip-buy rule.
- **Diamond:** next-day high above the close 89% of the time, against an 82% base on all days, so their "94.6% bounce" is mostly the base rate. Episodes average +0.79% over 5 days, t 1.31, halves −0.63 / +1.15. FAIL.
- **Forward MA5:** this is a display tool. Its deviation equals 0.6 × (close − mean of the last 3 closes), a 3-day stretch.
  - Spearman correlation with the 5-day return: −0.044 overall (−0.025 / −0.055 by half).
  - The bottom decile beats the top by 0.65 points over 5 days, but the deciles form a U shape. FAIL (|rho| < 0.05).

## Part 2: intraday version (owner "try it", 30 Nov 2026; filed before running)
- **Bars:** the same star rules on SPY 5m and 15m bars, regular hours, indicators continuous across days. The trend filter is MA20 > MA60 on the same bars.
- **Buy signal:** 1+ star in an uptrend, or 2+ stars in a downtrend (their rule). 3 stars is reported apart.
- **Entry:** at the signal bar's close, buying calls only (it is a buy indicator). The last entry is 15:00 New York.
- **Exits:** +15, +30 and +60 minutes, capped at 15:59.
- **Base:** every bar close in the same trend group.
- **Episodes:** a signal counts only after 6 clear bars.
- **Options:** ATM SPY 0DTE call bought at the ask at the signal close and sold at the bid at +30 min (NaN bid = $0), from 3 Nov 2025 using local Databento quotes. The same pricing runs on the base bars.
- **Pass:**
  - +30 min episode edge over the base > 0, with Welch t >= 2 and the same sign in 2016-20 and 2021-26;
  - option average on episodes beats the option average on base bars, and stays > 0 without the best 3 trades.

## Part 2 results (claude_test_3yi29_intraday_v1.py): FAIL on every line
- **5m bars, buy signal (4,996 episodes):** +30 min average −0.001%, against a +0.002% base; t −1.00.
  - 0DTE calls, ask to bid: −6.5% average (median −15.4%), against −2.3% for random bars.
- **15m bars, buy signal (1,669 episodes):** +30 min average +0.003%, against a +0.002% base; t +0.17.
  - Calls: −5.8% average, against +0.0% for random bars.
- **3 stars:** 5m, 234 episodes, t −0.45; 15m, 80 episodes, t +0.70.
- **2+ stars in a downtrend on 15m:** t +0.74. Every t is below 1.
- Buying on the signal makes calls do worse than buying at random bars: the signal bars carry higher option premium after a drop.
