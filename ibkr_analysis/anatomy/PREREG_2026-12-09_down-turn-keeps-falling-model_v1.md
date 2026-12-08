# PREREG: a model for "does a down-turn keep falling to the end of the hour", trained on half of 2016-2023 (v1)

Written 9 Dec 2026 ~12:30 AEST, before any fit. Owner, 9 Dec: "Go" (plan `PLAN_2026-12-09_down-move-labels-and-model_v1.md`, labels by
rule v2 in `lbl_labels_v1.csv`). Seen before writing: label shares only (down-turns 52.8% failed; ends lower 48.0% if the hour before fell,
46.7% if not; 49-59% failed in every year). 2021 never loaded; nothing from 2024 on is read in this run.

## Rows and target
- Main: the 3,883 down-turns (5-minute grid 10:00-15:00, `lbl_events_v1.csv`), target kept = close t+60 below close t.
- Beside (same frozen model, no refit): the 3,627 falling hours at 10:35 ... 14:35.
- Kind: C-type = the hour before was falling (`fb`), R-type = not. Known at t.

## Inputs (known at the decision; no choice made on outcomes)
Every numeric column of `~/mm/in/lockbox_build` layers L1, L2, L3b, L3c, L4 at build minute t-1 (build minutes are bar-start labels,
so t-1 is the last bar complete at card minute t), except: date / minute / t / asof, and price-level columns (median of |value / SPY close - 1|
over the training rows under 0.10: raw prices, which would tell years apart). Plus five of my own from the card bars: the 15-minute drop and the
hour-before move (both as % of price), the drop over the median |15-minute move| of the 20 previous sessions at that time, minute of day,
and `fb`.

## Model (fixed now, no tuning)
LightGBM binary: 300 trees, learning rate 0.03, 15 leaves, at least 50 rows a leaf, feature fraction 0.5, bagging 0.8 every tree, seed 9.
ONE fit on the down-turns of 2016, 2018, 2020, 2023 (the train half). Scored once on 2017, 2019, 2022 (the judged half).

## Reading (6 cells = 3 judged years x 2 kinds)
In each cell: AUC, base rate (share that ended lower), and the hit rate of the TOP FIFTH by the model's score (share that ended lower).
**PASS**: top fifth ends lower 58%+ in all 6 cells. **LEAN**: top fifth beats the cell's base rate by 5+ points in at least 5 of 6 cells
AND pooled judged AUC 0.55+. **FAIL** otherwise. Top-fifth groups are about 25-80 turns a cell, so one cell's hit rate is +/- 6-10 points:
said now.
Also shown: the falling hours (same cells), top 15 inputs by gain, pooled AUC, and the train-half AUC (a big gap = overfit).

## Expectation, written first
FAIL. Earlier direction models on these layers scored AUC 0.51-0.53 (26 Nov lean list on ~1,000 of the same inputs). The narrower target
may help a little; 58% in all six cells is a high bar. Honest prior: pooled AUC 0.52-0.55.

## What follows
PASS or LEAN: frozen model on 2024 - 31 Oct 2025 (the build's end; those years were seen in other tests, never by this model), then on the
put hours as a gate, each with rules first. FAIL: the turn type and these chart layers do not predict the end of the hour; next candidates
are the inputs the layers do not hold (option quotes at t: put / call bid-ask and volume on the chain recorder, forward only), rules first.

## Files
`dkm_train2_v1.py` (one run; refuses if `dkm_result_v1.json` exists; result read-only).
