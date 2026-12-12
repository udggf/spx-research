# PREREG AMENDMENT 1 (12 Dec 2026 ~01:35 UTC) to improvements 2, 3, 5 and the 19 Dec judge - adopted from Fable's review, BEFORE any of their numbers exist

Source: Fable review (thread iw15-design, reply `iw15-design_03.md`, $0.43; saved as `reviews/fable_imp_review_answer_v1.md`). At this time improvement 2 had only fitted
models (no validation or trading number computed), improvements 3 and 5 had not started. Improvement 1 is done (MARKET). These rules REPLACE the matching parts of the
original PREREGs; everything not named stays.

## Improvement 2 (features + ensemble)
- Gate 1 comparator = a **v1 10-seed ensemble** (same seeds 0-9, cut 1 Sep; `model1e_cut20260901`), not single-seed v1 (otherwise averaging alone passes).
  Gate 1 also needs the paired mean gain (v1 ens - v2 ens logloss, tau 300-871) **>= 0.0005**.
- Gate 2 (spent PMData, WF-M): v2 arm A d2 c/share **>= v1 WF-M** (paired on the same 6 days, not "-0.5c"), AND v2 info b **>= v1 info b**.
- Stated: a Gate 1 pass shows better probabilities, not information beyond the Polymarket price (b is the relevant number).

## Improvement 3 (entry grid) - coarse grid, stricter selection
- Cells cut from 120 to **12**: bands 0.45-0.60, 0.55-0.80, 0.60-0.80, 0.70-0.90 x windows s 60-300, 60-600, 300-840.
- Eligible: >= 150 DEV fills, d5 > 0, AND positive in Sep and in Oct separately. Choose by per-trade Sharpe as before.
- CHECK (Nov) pass needs >= 150 fills AND Nov mean >= cell A's Nov mean + 2c on the same days. Otherwise no grid rule goes to the judge.

## Improvement 5 (DOGE/BNB)
- Extra gate part: label agreement. Binance-rebuilt Up/Down label vs the official Gamma outcome on 1-14 Nov 2026 for DOGE, BNB and the 4 old coins
  (Gamma, low rate). PASS needs DOGE and BNB flip rate <= the 4-coin flip rate + 1.0 pp. (BNB's Chainlink-Binance basis is unknown.)
- Recording DOGE/BNB books does not wait for the gate (owner step: recorder change on the VPS).

## NEW improvement 6 - edge origin (Fable's Q3), diagnostic on the spent PMData days, then a named secondary on the judge
At the entry second n of each cell-A fill (WF-M model, d2), for our side X, W = 30 s:
- dq = logit(q_n) - logit(q_{n-30}) (the model chance the rule used, same delay), dm = logit(mid_n) - logit(mid_{n-30}), mid of our side = (ask_X + 1 - ask_other)/2.
- **model-led**: dq >= +0.10 and dm >= -0.02; **market-led**: dm <= -0.05 and dq < +0.05; other = the rest. The book state at n-30 exists for every s >= 60 (compact states start at t0+30).
- Report: month x origin table of fills, c/share, won, b. Prediction (Fable): market-led carries the Nov loss; model-led stays positive.
- Program `iw15_imp6_origin_v1.py`. Consequence: "cell A, model-led only" is judged on 12-18 Dec as a named secondary IN PLACE OF the grid cell
  if model-led Nov c/share > 0 on the spent days; if model-led is also negative in Nov, that is read as makers having closed the lag (stated plainly).

## The 19 Dec judge - multiplicity (replaces "highest Sharpe wins" among secondaries)
- Only the primary (frozen model_cut20261201, cell A, 12-17 Dec at 150 ms; 18 Dec reported separately at 100 ms) is confirmatory.
- Bar for every rule adds: day-block bootstrap lower 95% of c/share > 0 (besides >= 50 fills, >= +2c, info b lower > 0, d5 > 0).
- A secondary REPLACES a passing primary only if the paired day-clustered difference (secondary - primary, c/share) has lower 95% > 0.
- If the primary fails and a secondary passes: Bonferroni (b lower bound at 1 - 0.05/k, k = number of secondaries) and it is a HYPOTHESIS only: it needs
  a fresh week of recordings (19-25 Dec) judged once before any live use. Live w15 P&L on the same days is not independent confirmation.
- Sharpe is computed on the 12-17 Dec days (the 150 ms judge days); 18 Dec is the separate 100 ms read.
