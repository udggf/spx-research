# Pre-registration: SPY predictability map, 5 horizons (19 Nov 2026, before any number)

Owner, 19 Nov 2026: start from the beginning: "what predicts the [SPY] price of the next minute, 15 minutes, one hour,
next day, next five days ... only until we figure out this will optimising options be suitable". Layer 1 only: SPY's
own price, no options. One fixed list of predictors, one scoring rule, every horizon; failures reported.

**Data.** SPY 1-minute bars `ml/spy_stock_to2023.parquet` (bar-start stamps; "price at HH:MM" = close of the bar
starting HH:MM - 1), VIX 1-minute `market_data/hf_gemini/vix_1m_pre20251103.parquet`, CBOE VIX / VIX9D daily, SqueezeMetrics
DIX / GEX daily (`batch4/squeezemetrics_dix_gex.csv`), CBOE put/call (`batch3/cboe_putcall_daily.csv`), FOMC decisions
(`us_events_2018_2024.csv`, scheduled 14:00), dividends (`batch3/spy_dividends.csv`; returns spanning an ex-date add the
dividend back). Full sessions only (>= 380 bars). **Discovery 2018-2021, validation 2022-2023.** 2024-2025 not read.

**Intraday horizons h = 1, 15, 60 minutes.** Decision times 10:00, 10:15 ... 15:00 (21 a day); target r = SPY return
from t to t + h, in bp. Predictors known at t:
I1 past return over the same h (needs t - h >= 09:31); I2 return since the 09:30 open; I3 overnight gap (open / previous
close, dividend-adjusted); I4 distance from session VWAP; I5 VIX change since the previous VIX close; I6 signed volume
surge = sign(I1) x ln(volume of the last h minutes / mean of the same window over the previous 20 sessions);
I7 ln(VIX9D / VIX), previous close; I8 SqueezeMetrics GEX, previous day; I9 DIX, previous day.

**Daily horizons D1 (close -> next close) and D5 (close -> close 5 sessions later).** Decision at the close (15:59 bar).
J1 past return over the same horizon; J2 IBS = (close - low) / (high - low) of the day; J3 the day's overnight gap;
J4 the day's VIX change; J5 ln(VIX9D / VIX) at the close; J6 GEX, J7 DIX, J8 total put/call, each of the PREVIOUS day
(published after the close); J9 FOMC cycle (Cieslak, Morse & Vissing-Jorgensen 2019): +1 if the next session falls in an
even cycle week (week 0 = sessions -1..+3 around a scheduled decision, then 5-session blocks), -1 if odd; J10 variance
risk premium VIX^2 - RV20^2 (RV20 = 20 daily close-to-close changes, annualised; Bollerslev-Tauchen-Zhou 2009).

**Scoring (each of 47 predictor x horizon cells).** z = predictor standardised with the DISCOVERY mean / SD. Regression
r = a + b z; b in bp per 1 SD; t clustered by day (intraday) or by calendar month (daily; D5 overlaps). Also the
"traded" edge: mean of sign(z) x r, in bp.
**A cell WORKS if all of:** discovery |t| >= 3.2 (47 cells, two-sided 5% Bonferroni); validation b with the same sign and
t >= 1.5; and the validation traded edge |e| >= 2 bp (about one MES round trip: 0.25-point slippage a side + fees at ES
~4,000). Option hurdle (~3-4 bp a hold, measured) reported beside.
**Size block (map, not pass/fail).** For each horizon, rank correlation of |r| with: time of day (intraday), |I1|, VIX
level, GEX, and for daily the HAR set (RV over 1, 5, 22 days). Expected strong; reported so the map shows that SIZE is
predictable where direction is not.

**Power, stated now.** Intraday: ~1,000 discovery sessions x 21 times; for h = 1, 15 the samples are nearly
independent, so t 3.2 needs a correlation of about 0.022 (h = 60 overlaps 4 ways: about 0.045). Daily: ~1,000 sessions,
so D1 needs a correlation of about 0.10 and D5 about 0.2 to reach t 3.2. Daily cells can only find large effects;
a daily FAIL means "not proven", not "absent". No variants after the run; untested ideas go to a new pre-registration.

## Results (run 19 Nov 2026, `ml/predictability_map.py`, `ml/predictability_map.log`)
I5 (VIX change, intraday) not testable: `vix_1m_pre20251103.parquet` is EMPTY (0 rows); 44 of 47 cells scored.
**DIRECTION: 0 of 44 cells work.** Discovery hits (|t| >= 3.2) that did NOT hold in 2022-2023:
- 1m overnight gap +0.25 bp/SD (t +3.33) -> validation t +0.32;
- D1 DIX (previous day) +13.0 bp/SD (t +3.34) -> validation t +0.34;
- D5 past 5-day return (reversal) -26.4 bp/SD (t -3.25) -> validation t -1.00 (right sign, weak). Also D5 DIX t +3.02.
Intraday traded edges are all below 1 bp (the MES round trip is ~2 bp); daily edges are larger in bp but noisy.
Validation-only signs (not passes): 1m reversal t -2.70; 15m momentum t +2.16 (opposite in discovery).
**SIZE: clearly predictable** (rank corr with |forward return|, 2018-2023): next day: VIX level +0.43, RV5 +0.37,
RV22 +0.35, GEX -0.33; next 5 days: VIX +0.35; intraday 1/15/60 min: |last move| +0.27..+0.30, GEX -0.30..-0.32,
time of day +0.10..+0.12 (intraday VIX level not available).
