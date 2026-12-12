# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 2: in-window features + 10-seed mirror ensemble, v1

Written before any v2 row is built, any v2 model is fitted or anything is scored. Item 2 of "NEXT IMPROVEMENTS" in HANDOVER_15m_inwindow_v1.md.
Improvement 1 (walk-forward refits, diagnostic) is running at the same time; its result does not change anything below.

## What changes (code `iw15_feats_v2.py`, `iw15_build_v2.py`)
v1 features unchanged + 7 new inputs, all from Binance 1 s bars with the same no-look-ahead rule (bars ts <= n - 1):
- `lock_share` (share of the 60 closing samples already observed), `lock_dev` (their mean minus the strike) - "last-60 s locked share";
- `lsd_left` = log(sig x sqrt(remaining variance)) and `D_sd` = (mid - strike) / that sd - "seconds-left x volatility";
- `k5_gap` (strike of the 5m market open now minus the 15m strike), `d5` (mid minus that 5m strike), `same_close` (last 5m sub-window = same close) - "5m/15m same-close strike gap".
Model: same mirror XGB recipe (depth 4, eta 0.05, mcw 500, subsample/colsample 0.7, 560 rounds, base margin logit P_fair), **10 seeds (0-9) averaged**.
Trees of depth 4 = interaction model (no additive part).

Dropped from the handover list, with the reason: **Chainlink-vs-Binance gap** - train2 holds Chainlink 1 s only for ~18 Nov - 2 Dec 2026 (`cl_sec_rtds_v1.csv.gz`);
a 21-month model cannot learn an input that exists for 2 weeks, and the PMData days predate it. Revisit only once >= 3 months of Chainlink are recorded.

## Data (no Polymarket data is trained on)
Training rows: the SAME sampled seconds as v1 (same rng), 1 Jan 2025 - 1 Dec 2026, 4 coins, Binance only -> `iw15/train_rows_v2.parquet`.
Reserve: our recorded books from 12 Dec 2026 on are the judge (addendum 4) and are not touched here. PMData 6 days are spent (diagnostic only).

## Gate 1 - model quality (Binance, out of sample): models cut 1 Sep 2026, validation rows t0 in [1 Sep, 11 Nov 2026)
Compared on the same rows: v1 (`model_cut20260901` from improvement 1) vs v2 seed 0 vs v2 ensemble.
**PASS** if all hold for the v2 ensemble:
1. logloss < v1 overall AND in tau 600-871 AND in tau 300-600;
2. paired, day-clustered bootstrap (2,000) of logloss(v2 ens) - logloss(v1) on tau 300-871: upper 95% < 0;
3. calibration slope in [0.90, 1.10] in tau 600-871 and 300-600.
v2 seed 0 vs v1 (features alone) and ensemble vs seed 0 (averaging alone) are reported, not judged.

## Gate 2 - trading diagnostic (spent PMData days, cannot license anything by itself)
Walk-forward monthly like improvement 1 WF-M: v2 ensembles cut 1 Sep (8, 22 Sep), 1 Oct (6, 20 Oct), 1 Nov (3, 17 Nov); unchanged simulator `iw15_step3_v1.py sim`
(cell P, arms A/B, d2/d5, match +0.25 s, fees 0.05 BTC / 0.01 others). **PASS** if v2 WF-M arm A d2 c/share over the 6 days >= improvement-1 v1 WF-M arm A d2 - 0.5c.

## Consequence (fixed now)
- Gate 1 AND Gate 2 pass -> fit v2 cut 1 Dec 2026 (same rows rule as the frozen primary) and add it to the 19 Dec recording judge as a NAMED SECONDARY model
  (cell P arm A, same bar as addendum 4: >= 50 fills, >= +2c a share, info b lower 95% day-clustered > 0, d5 > 0). The primary (frozen model_cut20261201) is judged first and
  unchanged. If both pass, the one with the higher daily Sharpe (mean daily P&L / sd, 12-17 Dec) is the live candidate (owner's rule); picking from two on the same days is disclosed.
- Gate 1 fails -> v2 dropped; report which new inputs carry gain and why it failed; next fix written before it is run.
- Gate 1 passes, Gate 2 fails -> better probabilities that do not trade better; v2 not taken to the judge; stated.
Improvement 3 (entry band/time grid) uses the model that comes out of this (v2 if both gates pass, else v1).
