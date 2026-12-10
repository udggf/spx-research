Your findings B1-B5 and most minor items were acted on; the changes are below. Nothing has been run on real outcomes. Please check only whether the fixes are right and whether they introduced a new defect that could change a verdict or let a run start when it should not. Section 17 of the pre-registration lists the corrections. Not changed: S-tree stays report-only, direct calls to the training script are guarded only by `REAL_RUN_ALLOWED`, and section 10's forward verdict text still names G.

New calibration output (scrambled outcomes, 2,000 day reshuffles, scores fixed):
B2 vs B0: bootstrap SD 0.000031, reshuffle SD 0.000032, reshuffle mean 0.000000, 1.1% of draws above 2.33 SD.
B2 vs B1: 0.000019 / 0.000018, mean 0.000000, 1.0%. Observed C was 2.8 SD below zero on this one permutation.
B1 vs B0: 0.000027 / 0.000028, mean -0.000001, 1.2%.
Gamma by fold for B2 vs B1 on noise: 0.35 1.86 1.43 0.97 0.64 1.20.

Begin with one line: `CLEAN` or `FIX BEFORE RUN: <list>`. Then findings with exact fixes, blocking first.
