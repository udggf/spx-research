# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 7: "cell A, price-dip entry" (market-led only) - a POST-HOC hypothesis for the 19 Dec judge, v1

Origin: improvement 6 (RESULT_2026-12-12_iw15-imp6-edge-origin_v1.md) found, by looking at the SPENT PMData days, that cell-A fills where our side's Polymarket mid had just
FALLEN (dm <= -0.05 logit over 30 s) while the model held (dq < +0.05) earned +4.69c a share (368 fills; Sep +4.9, Oct +7.8, Nov +1.7). Found by looking -> hypothesis only.
Written before the rule below is simulated on any data and before any of the 12-18 Dec recordings is scored.

## Rule (program `iw15_imp6_origin_v1.py` with IW15_ORIGIN=market; nothing else changes from cell A)
Cell A (s 60-600, ask 0.55-0.80, side ahead, model >= ask + fee + 0.03, d2, held 5 s as in the frozen simulator, fill if the ask at n + 0.25 s <= ask at n, one entry
per market) AND at n: dm = logit(mid_n) - logit(mid_{n-30}) <= -0.05 and dq = logit(q_n) - logit(q_{n-30}) < +0.05, mid of our side = (ask_X + 1 - ask_other) / 2.

## Tests
1. Descriptive only (spent): the rule simulated on the PMData days with the WF-M grid - reported, decides nothing.
2. **Judge (named secondary, once):** 12-17 Dec recordings, 150 ms (LAT 0.25), frozen model_cut20261201 grid - the same grid as the primary; 18 Dec separately at 100 ms.
   Bar = addendum 4 + amendment 1: >= 50 fills, >= +2c a share, day-block bootstrap lower 95% of c/share > 0, info b lower > 0 (Bonferroni over the k secondaries judged that day), d5 > 0
   (d5 = the same rule with delay 5).
3. Consequence: amendment 1 multiplicity rules. Because the rule was found post hoc, even a pass is a hypothesis: live use needs a fresh week (19-25 Dec recordings), judged once.
Command (19 Dec, after the primary): `IW15_ORIGIN=market nice -n 5 ~/mm/venv/bin/python iw15/iw15_imp6_origin_v1.py iw15/grid_2026-12-12_2026-12-19_model_cut20261201_v1.parquet 20261212,20261213,20261214,20261215,20261216,20261217 iw15/step3_trades_v1.parquet iw15/imp7_judge1217`
(the third argument = the primary judge's trades file, used only for the descriptive table (1) of that run).

## Descriptive run 1 (spent PMData, WF-M grid) - done 12 Dec ~01:35 UTC; decides nothing
Log `train2_results/imp7_pmd6_v1.log` (its rule header prints "model-led" - a label bug, fixed after; the run used IW15_ORIGIN=market).
As an entry rule: **621 fills, +2.60c a share, won 69.4% at 0.663, b 0.60**; by month Sep +9.43 (175), **Oct -0.45 (231), Nov +0.32 (215)**.
Weaker than the fill classification (+4.69c): almost all of it is September. Stated before the judge: the prior for a +2c pass on 12-18 Dec is low.
