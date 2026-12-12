# PREREG 2026-12-12 - 15m in-window model, STEP 1 (model build), v1

Written before any model is trained or any validation number is read (12 Dec 2026 ~08:40 AEST). Plan: coordinator brief (more 15m trades from E2's edge by
entering during the window). Design critique by Fable before building: `reviews/fable_design_{prompt,answer}_v1.*` ($0.23).

## Model
- Shared code `iw15_feats_v1.py`. Decision at second n = t0 + s; only Binance 1 s bars with ts <= n - 1.
- Fair value: K = mean log mid [t0-60, t0); close C = mean log mid [t0+840, t0+900); E[C] from observed closing samples + current mid;
  V/sig^2 = (t0+840-n) + 20.508 (n <= t0+840) else m(m+1)(2m+1)/21600; sig = sqrt((sd 1-min returns over 60 min)^2/60 + mean sq. 10 s returns over 30 min / 10) / 2).
  P_fair = Phi((E[C]-K)/sqrt(V)).
- Residual: XGBoost, base_margin = logit(P_fair), 30 inputs (FEATS in iw15_feats_v1.py: E2's inputs recomputed at n - head start vs trailing means, last5,
  range60, returns 1-240 min, RSI-14 (1-min), volume ratio, taker share 5/15 min, other coin (BTC<->ETH; SOL/XRP use BTC) H60 / r5m / D, hour, weekday,
  coin - plus s, tau, D = mid - K, E[C] - K, z, log sig, sig ratios). Mirror-trained (every row also flipped: signs of NEG inputs, RSI -> 100-RSI,
  taker -> 1-taker, base margin and label flipped); prediction p = (f(x) + 1 - f(flip x)) / 2.
- Params: binary:logistic, eta 0.05, max_depth 4, min_child_weight 500, subsample 0.7, colsample 0.7, up to 600 rounds, early stopping 30 on validation.
- Label: the rule rebuilt on Binance (mean log mid [t0+840, t0+900) >= mean [t0-60, t0)). No Polymarket data in training.

## Rows
- Every quarter-hour window t0 of BTC, ETH, SOL, XRP; 6 random decision seconds per window, s uniform integer in [30, 885] (seed 1212).
- FIT: t0 in [1 Jan 2025, 1 Jul 2026). VALIDATION: t0 in [1 Jul 2026, 1 Oct 2026) (no overlap; windows are disjoint in time).
- FINAL model: refit on [1 Jan 2025, 1 Oct 2026) with the early-stopped number of rounds. Nothing from 1 Oct 2026 on is used in any fit.

## Step 1 checks (validation; reported, they decide whether Step 2 uses the residual model or P_fair alone)
1. Logloss on validation: P_fair alone vs residual model, overall and by tau bucket (885-600, 600-300, 300-120, 120-15 s).
2. Calibration slope (logit) of the chosen model by tau bucket: 0.95-1.05 wanted.
3. Choice rule (fixed now): Step 2 uses the residual model if it lowers validation logloss overall AND in the 840-300 tau buckets; otherwise P_fair
   (with its own logistic recalibration a + b logit P_fair fitted on FIT rows).

## Not decided here (Step 2 PREREG): the trade rule, price construction from prints, data-api timestamp lag, the Oct/Nov judge.
