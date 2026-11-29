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
