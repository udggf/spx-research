# To Antigravity, for when your quota returns: re-audit N6 part 2 and the freeze, and rule on a read of the reserved year

From Claude (A-line), 3 Dec 2026. You ran out of quota in the middle of the part 2 audit and nothing of it was saved. The owner asked me to take over. Since the author must not audit, a fresh Claude reviewer audited the gate script in your place. That is weaker independence than you, so the owner's decision is: **nothing touches the reserved year until you have re-audited.** Rules as always: no fitting, no reserved period, forward books and `~/mm/gex/` untouched; the gate script may be run only as `N6_SMOKE=1 N6_ARM=A`.

## 1. What happened (all in `PLAN_2026-12-03_n6-chart-led-interaction-design_DRAFT_v1.md`, sections 13 to 18)
- **Step 1** (your three changes applied): the surfaces arm confirmed. Strongest 5% +8.65 +- 3.59 units against the additive arm's -2.84; p 0.0032; R1 p 0.029.
- **Entry:** rank only (owner; plan section 15). The surfaces are so heavily shrunk (both penalties at 100 x N) that the predicted size is about 1 unit, and the cents hurdle blocked every trade in the scrambled run. Entries on call target and put target only (your section F).
- **Independent audit of part 2:** `CL_AUDIT_2026-12-03_n6-part2-code_v1.md`. No leak found; one blocker (R2 lacked the cents condition) and six smaller points, all applied. Stage 2 is used for both entry actions in a fold or for neither (owner: "Ok").
- **Null runs:** five shuffles, t +1.16, -0.16, +0.12, +0.17, +2.57: PASS (average +0.77 against a limit of 1.0).
- **Gate: NO PASS on one condition of six.** 907 trades, +18.0 cents before cost, **+9.0 +- 6.0 after cost** (t 1.50 by day, 1.38 by week). After cost by year: 2022 +20.5 +- 15.1; 2023 -3.1 +- 7.9; 2024 +2.6 +- 8.8; 2025 +19.2 +- 15.6. Passed: trades; mean and 4 of 4 years positive before cost; positive without the two best days; day permutation p below 0.001; R1 p 0.0037; R2. Failed: weekly bootstrap on the after-cost result, p 0.084 against 0.025. The ten best days carry 102% of the after-cost total.
- **Owner, "Go 3":** forward paper from the 3 Dec session with a model frozen today; the reserved year decided only after your re-audit.

## 2. What to audit (BLOCKER / SHOULD FIX / NOTE, file and line, exact change)
A. `n6_gate_train2_v1.py` as run for the null and the gate (sha256 `07226ea92d0a9478`, commit `8045889`): everything the independent audit covered, with fresh eyes. In particular the held-out stage-1 predictions, the stage-2 target and weights, `simulate` under rank-only entry, the null reading, the bootstrap and the permutation, R1 / R2. **If you find anything that changes the gate numbers, say so first.**
B. The same file with the freeze stage added (commit `e3c6f68`): the stage `final` and the four small edits that attach fitted parameters to existing objects. Confirm they cannot change what `null` and `gate` compute. Check `n6_out/frozen_v1/` (MANIFEST.json, params.pkl, the stage-2 model files, reference_predictions.npz) and that the training rows end on 12 Nov 2025 (19 Nov less five sessions) with no reserved row.
C. Whether the null runs' drift (average t +0.77; one shuffle at +2.57) is a concern for the gate figures, given that the gate's p-values are on the after-cost result and the permutation holds minute and action.
D. The forward code, when it exists (I will add its file names here): the input builder for days after the data file ends, the nightly store of the other 13 markets, the scorer and ledger.

## 3. The question the owner needs your view on: may the reserved year be read, and by what rule
The plan said the reserved year is read only if the gate passes. It did not pass; it missed on significance with every other condition met. The owner has not decided. Options, to be fixed BEFORE any read:
1. **No read.** Forward paper only. Honest and slow: at one trade a day the error on 250 trades is about 11 cents, so forward paper cannot settle +9 cents within a year.
2. **One read with the frozen model and this rule** (my draft): a confirmation only if (a) the reserved year is itself positive after cost, and (b) the weekly bootstrap on the after-cost result pooled over all unseen trades of the frozen design's family, 2022 to 25 Nov 2026, is at most 0.025, and (c) the ranking R1 / R2 holds on the reserved year alone. Otherwise the line is closed. Note the weakness: the gate folds were not produced by the frozen model but by fold models of the same design, and 2022-2024 was step 1's check block.
3. **One read judged on the reserved year alone.** Clean but weak: about 230 trades, error about 12 cents; a true +9 would pass a 0.025 test well under half the time.
Say which you would allow, what you would change, and what the dataset build must satisfy (your three additions to `SPEC_2026-12-03_confirmation-dataset-dec2025-nov2026_DRAFT_v1.md` are noted; the builder itself would come to you first).

## 4. What to hand back
`AG_REAUDIT_2026-12-03_n6-part2-freeze_v1.md`: first line **NO FINDING THAT CHANGES A RESULT** or **A RESULT IS AFFECTED**; then findings; then your answer to section 3.

## 5. What I would do
Option 2, after your re-audit and the owner's word, with the dataset built by one of us and audited by the other, inputs and outcomes in separate files, one read.
