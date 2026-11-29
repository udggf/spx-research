# Pre-registration: layer 1 batch 2, SIZE against the option market's own price (19 Nov 2026, before any number)

Owner, 19 Nov 2026: "keep trying", single-option buying wanted, layer 2 approved. Lessons so far: SPY's intraday
DIRECTION is not predictable by 8 public signals (batch 1, 0 / 8), and dealer gamma predicts SIZE against VIX, but the
morning 0DTE straddle already charges for it. So this batch measures SIZE against the straddle's own price: does SPY
move more than the at-the-money 0DTE straddle costs, on days a signal picks? This includes the agreed VRP test (Z1).

**Measure (no costs; the yardstick is the market price).** At entry T: K = SPY price rounded to the dollar, straddle =
last trade of the K call + K put in the 5 minutes before T. R = |SPY close - K| / straddle - 1 (a straddle buyer's return
on premium at the last-trade price, held to the close). Regression R = a + b * x, week-clustered t; x as below.

| # | Signal x (known at T) | Entry T | Expected | Idea |
|---|---|---|---|---|
| Z1 | cheapness = -ln(straddle / S  /  mean of the previous 5 sessions' |close - price at T| / price at T) | 10:00 | b > 0 | VRP: options cheap against recent realised moves |
| Z2 | FOMC statement day (1 / 0) | 13:55 | b > 0 | the 14:00 statement moves SPY more than priced |
| Z3 | ln(SPY high - low 09:30-09:59  /  straddle at 10:00) | 10:00 | b > 0 | a busy morning carries on |
| Z8 | ln(|price 15:00 - open|  /  straddle at 10:00) | 15:00 | b > 0 | trend days run into the close |

**Data.** 0DTE days 2018-2023 (`hf_0dte_*.parquet`; before Nov 2022 mostly Mon/Wed/Fri), SPY 1-minute bars; FOMC flags
from the gamma file. 2024 locked.

**PASS (all four; t bar 2.5 for 4 tests):** b > 0 with t >= 2.5; b > 0 in both halves (2018-2020, 2021-2023); b > 0 in at
least 4 of 6 years; b > 0 in 2022-2023. FAIL otherwise, no variants.

**Layer 2 for a pass (already approved; run in the same script, reported only for passes):** buy the straddle on the days
the signal picks (Z1, Z3, Z8: top third of x, cut taken from 2018-2020 only; Z2: FOMC days) at last trade + $0.01, $0.65 a
leg, exit at intrinsic - $0.01 (+$0.65) at the close; the agreed five pass checks (t >= 2, deflated Sharpe >= 0.95 with
N = 4, 4 of 5 windows, both halves, 2022-2023 > 0).

## Results (run 19 Nov 2026, `ml/l1_size_batch.py`, `ml/l1_size_batch.log`)

**VERDICT: 0 of 4 pass; no layer 2 run.** Average straddle return held to the close at last-trade prices, before costs,
all 0DTE days: -5.3% of premium bought at 10:00, -11.4% at 13:55, -16.7% at 15:00 (buyers lose, sellers gain, on average).
- Z1 VRP cheapness: b +0.015 (t +0.3); worked 2018-2020, reversed 2021-2023 (2022-2023 t -2.1).
- Z2 FOMC 13:55 straddle: b +0.096 (t +1.0); 2022-2023 +0.29 (t +1.9), positive in 5 of 6 years, below the bar.
- Z3 busy first half-hour: b +0.012 (t +0.2). Z8 trend into the close: b -0.004 (t -0.2).
No variants. FOMC is the only one leaning the right way recently; it can only be judged on new days (forward record).
