# Pre-registration: layer 1 (signal), dealer gamma -> SPY's day size (19 Nov 2026, before any outcome is read)

Owner, 18 Nov 2026: "all approved", two layers (signal on SPY alone, then option choice); agreed earlier that GEX is the
next test. Owner 19 Nov: "keep trying". This file covers layer 1 only.

**Claim tested (from the research digest, item 6: Adams, Dim, Eraker et al.):** when dealers are net SHORT gamma from
open interest that existed before the open, SPY moves MORE that day than the options market expected; when they are net
long gamma, less. This is a "size" signal, not direction. It matters for layer 2 because the option trade would buy
movement on short-gamma days and sell defined-risk movement (spreads, condors) on long-gamma days.

**Prior exposure, stated honestly.** The same gamma numbers (`ml/gx/extra_2018_2023.parquet`, built by `ml/build_gex.py`
on 18 Nov from the Kaggle per-strike open-interest file, timing checked in `ml/oi_timing.py`) were already fed, among ~90
inputs, into the 18 Nov ML models (option-return targets); they were never looked at alone against SPY's own move. The
only thing read before writing this file: 1,025 days have the number, 520 of them short-gamma (count only, no outcome).

**Data.** 2018-01-03 .. 2023-12-29, the days in the gamma file (1,025; before 2022 only days with a 0DTE expiry). 2024
stays locked. SPY 1-minute trade bars (`ml/spy_stock_to2023.parquet`), regular session 09:30-16:00 ET. VIX daily
(`ml/vix_daily_pre20251103.parquet`).

**Signal (known before 09:30).** `gx_net_open`: net dealer gamma at the open price, from pre-open open interest and the
previous day's implied volatility, dealers assumed long calls / short puts. SHORT = gx_net_open < 0.

**Outcome (SPY alone).** y = ln(RV / VIXprev): RV = sqrt(sum of squared 1-minute log returns 09:30-16:00) x sqrt(252),
VIXprev = previous day's VIX close / 100 (what the market expected, known before the open).

**Control.** Volatility clusters: short-gamma days follow falling markets, which already move more. So the test holds
recent movement fixed: c = ln(mean RV of the previous 5 sessions / VIXprev).

**Primary test.** Least squares y = a + b*SHORT + g*c, standard errors clustered by calendar week.
**PASS (go to layer 2) only if all three hold:**
1. b > 0 with t >= 2 (short-gamma days move more than expected, beyond recent movement);
2. b > 0 in both halves (2018-2020 and 2021-2023);
3. b > 0 in at least 4 of the 6 calendar years.

Otherwise FAIL: dealer gamma (as built here) does not add to what VIX and recent movement already say about SPY's day.
No variants afterwards (no other thresholds, windows or gamma definitions).

**Reported beside, not second chances:** the raw difference without the control; the open-to-close move
|close/open - 1| in place of RV; rank correlation of the continuous `gx_net_norm` with y; SqueezeMetrics' published GEX
(yesterday's value, sign < its median) in place of ours.

## Results (run 19 Nov 2026, `ml/gex_layer1.py`, `ml/gex_layer1.log`)

**VERDICT: PASS.** 1,025 days, 520 short-gamma. Holding recent movement fixed, short-gamma days moved 28% more than
VIX implied compared with long-gamma days (b +0.249, t +11.8, week-clustered). Both halves: 2018-2020 b +0.315 (t +9.5),
2021-2023 b +0.200 (t +6.8). Positive in 6 of 6 years: 2018 +0.29, 2019 +0.31, 2020 +0.33, 2021 +0.40, 2022 +0.10
(t +1.6), 2023 +0.07 (t +2.5). Beside: raw difference +0.347; open-to-close move +0.333 (t +4.5); rank correlation of
continuous net gamma with y -0.59; SqueezeMetrics' published GEX below its median +0.111 (t +5.2).

**Robustness check (not pre-registered; a confound check, `ml/gex_layer1_confound.py`, `.log`).** Short gamma at the open
is partly the overnight gap (94% of days after a >0.5% gap down are short-gamma). With the gap size and down-gap added and
VIX at the open as the yardstick, the effect stays: b +0.209 (x1.23), t +9.9. **But in 2022-2023, the years with daily
0DTE expiries, it is only b +0.077 (x1.08), t +2.6; 2023 alone +0.068, t +2.2.** The signal is real and has shrunk.

Next is layer 2, which needs its own pre-registration: whether the morning 0DTE option prices already carry this, i.e.
whether a straddle (short-gamma days) or a defined-risk short (long-gamma days) makes money after costs.
