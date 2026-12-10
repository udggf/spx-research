# Fable audit of the busy-hour buy and the five pools: what it found and what I checked (8 Dec 2026 ~09:34 AEST)

Audit text: `fable_out/audit_busy_hour_1208_01.md` (owner: "Audit it ask fable api"; brief `audit_brief_2026-12-08_v1.txt`; US$5.00, total
US$77.10 of the US$199 cap). No look-ahead and no minute off-by-one found; every PASS / LEAN / FAIL word matches its written rule.

## Accepted
1. **The card's weights were fitted on all three periods** (`svs8_train2_v1.py` pools 2017-18, 2019-20 and 2022 - Nov 2025). So no past
   period is out of sample for the net score; the kept-back years were kept back for the busy cutoff and the bar only. My wording "PASS on
   kept-back years" overstated it.
2. **Busy-hour buy at 2 points is relabelled: CANDIDATE (LEAN), not PASS.** Its kept-back bar (2.0) was written after 31 of its 58 trades
   had been seen at 1.89; the fresh 27 are 11 trades in 2018 (~+110c) and 16 in 2024-25 (~+0.5c).
3. The call PASS is a cost conversion of share results already seen (93 of 111 calls come from the years where the rule was chosen).
4. Forward recorder: parity is one-sided and does not cover the live path; the verdict is not protected; robustness gaps. To fix in a
   separate check script (the frozen recorder is not edited).
5. Holdout guard gaps (`refuse` lets margins through; `| True` no-op in `hbr` / `hbp`; no ledger of kept-back reads). To fix in new code.
6. 2024-25 was opened for busy x R2b / R20 against the plan's own text (step-2 passes only). Both failed, no claim came of it.
7. The lift tests (drop 14:35, at-the-money) cannot be tested honestly on filed years: forward only. Withdrawn as past-data tests.
8. Missing baselines: buy every busy hour; busy with net < 2; busy with the sign of the last hour.

## Checked now
- Finding 3 (order of prereg and result): git commit times against result-file times on train2 (UTC). hbz prereg 21:28:18, result
  21:28:22; hbl prereg 21:41:57, result 21:42:08; hbh prereg 21:42:50, result 21:42:59. The rules were committed before each result; the
  "~07:35 / ~07:31" labels in the text were mine and wrong. Order holds.
- Finding 7 (commission): `COMM = 0.013` a share = US$1.30 a contract = both ways. The code is right; the prereg wording "each way" is loose.
- Outcome parity across pipelines: wide screen, short-frame test and pool 4 give identical outcomes on all 4,975 rows.

## Fable's proposed next test (the owner's decision, not planned by me)
One read of the frozen rule on 20 Nov 2025 - 7 Dec 2026 (the reserved year). The owner's standing rule is that reserved years are opened
only on his word for a final confirmation. Not planned, not run.

## Next (free, on days already read; can only hurt the claim)
A. Baselines: buy every busy hour; busy with net < 2; busy with the sign of the last hour's move; in cents and in units of the hour's own
   volatility. B. The busy-hour buy with weights refitted without the period being tested (leave-one-period-out).
