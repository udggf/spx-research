# PREREG: third batch of playbook candidates (written 24 Nov 2026, 12:42 AEST, before any was tested)

Owner, 24 Nov 2026: "Keep trying until we can find one".

## 0. What "found" means (fixed now, so that trying many rules cannot manufacture a find)

A rule counts as FOUND only with all three:
1. it passes the test-period rule of Playbook F (30 trades or traded days, mean and one-sided 95% bound above zero, above zero without
   the 2 best, two-thirds of the years positive);
2. its test-period bound is still above zero at the stricter level that allows for every rule tried so far (one-sided 5% / N, N = 8
   after this batch);
3. on the check period its mean is above zero with the one-sided 95% bound above zero.

By this definition G3 (overnight in an uptrend) already is one: test +0.038% a night with a standard error of about 0.013% (stricter
bound about +0.006%), check +0.061% (bound +0.026%). The search continues for a second one, in particular for intraday trading and
for markets below the 200-day average.

## 1. Candidates

| | Situation | Rule | Reason |
|---|---|---|---|
| **H1 noise-band intraday momentum** | A day that leaves its normal range (a trend day), in any market | For each minute, the "noise band" is the day's open, taken at the higher of the open and yesterday's close for the upper edge and the lower of the two for the lower edge, widened by the average absolute move from the open to that minute over the previous 14 full sessions. At each clock half-hour from 10:00 to 15:30: go long at the next minute's open if the price is above both the upper edge and the day's VWAP; go short if it is below both the lower edge and VWAP. A long is closed at the next half-hour check where the price is below the higher of the upper edge and VWAP (a short: above the lower of the lower edge and VWAP). Anything open is closed at the day's last bar. | Published rule for SPY: Zarattini, Aziz and Barbon (2024), "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)"; rule details taken from secondary summaries (CXO Advisory), so this is my implementation of it. It is the owner's own practice in rule form: stay with a day that has clearly left its range, leave when it falls back. The paper's data end in early 2024, so most of the check period is after its sample. |
| **H2 overnight below the average** | Markets below the 200-day average | G3's rule on the other nights: whenever SPY's adjusted close is below SMA(200), buy at the close and sell at the next 09:30 open. | Tests whether the overnight playbook needs its uptrend filter, and whether the uncovered situation has an overnight edge. |

**H1 details.** Full sessions only; position size is the full allocation (1 x SPY); costs $0.009 a share commission plus $0.01 a share
slippage on each of the two legs ($0.029 a share), three times the paper's assumption. The unit for the pass rule is the traded day
(the sum of that day's trades); the bootstrap resamples days. Reported beside it, not part of the rule: the paper's own cost
assumption ($0.009 a share round trip), long and short sides, and the paper's sizing (2% daily volatility target from the last 14
daily returns, at most 4 x) with its largest drawdown, as arithmetic.

**H2 details.** As G3: official close, 1-minute 09:30 open, $0.009 a share, dividends.

## 2. A robustness check of G3 (not a new rule)

G3 on three other index funds, QQQ, IWM and DIA, each with its own 200-day average, from their 1-minute files (09:30 open, last
regular bar as the close; no dividend adjustment, which counts against the rule on ex-dividend mornings). Test and check periods as
far as the files go (2025-10-31). If the overnight effect is real it should show there too.

## 3. Periods, engine, ledger

Test 2016-01-04 .. 2023-12-29, check 2024-01-02 .. 2026-07-09, read once. Engine check against Playbook B's trades first.
Ledger: +2 rules (8 today).

## RESULT (24 Nov 2026, 12:44 AEST; `playbook_H_intraday_momentum_v1.py`, output `playbook_H_out_v1\`)

Engine check first: Playbook B's trades reproduced in all three periods.

| Candidate | Period | Units | Winners | Mean | One-sided 95% bound | At 5% / 8 | Total | Verdict |
|---|---|---|---|---|---|---|---|---|
| H1 noise-band intraday momentum | Test 2016-23 | 1,198 traded days (1,764 trades) | 42% | +0.033% a traded day | +0.007% | -0.008% | +39.8% (+5.1% a year at 1 x SPY) | **FAIL**: 5 of 8 years positive (6 needed); not above zero at the stricter level |
| | Check 2024-26 | 381 traded days | 44% | +0.010% | -0.030% | | +3.8% (+1.5% a year) | does not hold |
| H2 overnight below the average | Test 2016-23 | 395 nights | 52% | -0.005% | -0.118% | | -2.0% | **FAIL** |
| | Check 2024-26 | 54 nights | 46% | +0.007% | -0.293% | | +0.4% | nothing |

- **H1** (my implementation of the published rule; conservative costs of $0.029 a share): by year 2016 -5.7, 2017 -4.2, 2018 +18.7, 2019 +0.3, 2020 -2.5, 2021 +7.7, 2022 +14.7, 2023 +10.8; 2024 +4.4, 2025 +1.3, 2026 -1.9. Largest drawdown 14.6% (test). With the paper's own cost assumption: +6.5% a year (test), +2.3% (check). With the paper's sizing (2% daily volatility target, at most 4 x; mean leverage 2.6): +13.0% a year compounded with a 32.7% drawdown (test), +6.8% a year with 18.6% (check). Long side +25.0%, short side +14.9% (test). Below the 200-day average it averaged +0.035% a traded day in the test period, the same as above it. The edge is weak in the test period and close to zero after the paper's sample ends.
- **H2:** nights below the 200-day average earn nothing (and include a -10.5% night). The overnight playbook needs its uptrend filter.

**Robustness of G3 (overnight above the fund's own 200-day average) on other index funds, no dividend adjustment:**

| Fund | Test 2016-23 | Check 2024-01 .. 2025-10 |
|---|---|---|
| QQQ | 1,450 nights, +0.055% a night (bound +0.025%), +80% | 410 nights, +0.122% (bound +0.065%), +50% |
| IWM | 1,124 nights, +0.057% (bound +0.027%), +64% | 368 nights, +0.105% (bound +0.029%), +39% |
| DIA | 1,425 nights, +0.041% (bound +0.019%), +58% | 406 nights, +0.021% (bound -0.016%), +9% |

The overnight effect in an uptrend shows in all four funds in the test period and in three of four afterwards (DIA positive but not clear of zero).

**Status under section 0:** G3 is FOUND (test pass, above zero at the stricter level, check holds, and it replicates on QQQ and IWM). H1 and H2 are not. Eight rules tried today.
