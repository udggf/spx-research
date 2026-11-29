# Stage 3 C2f FULL TEST - pre-registration (Claude, 23 Nov 2026; drafted on the owner's "Yes"; fixed before any C2f replay)
C2f passed the L3f paired fast gate (`PREREG_STAGE3_L3F_orderflow_v1.md`, RESULT section):
- long 0.5489, Delta +0.0152 [0.0027, 0.0283];
- short 0.5539, Delta +0.0199 [0.0065, 0.0342].

This document fixes its money test. **It runs only after (1) Antigravity's engine passes Claude's re-audit
(`AUDIT_2026-11-23_stage3-full-engine-draft_v1.md` items M1-M9) and (2) the owner gives the launch word.**

## Design (C2 unchanged, plus the 12 flow inputs)
**Rows and labels:** exactly C2.
- Rows: 599 / 689 / 779 / 869 on full sessions; 599 / 689 on early closes (7,996 rows).
- Entry at the next bar's open; exit at the flat bar's open (958 / 778); no stop or target; $0.029 / share.
- Long head, short head, or cash (threshold + direction margin 0.04).

**Inputs:**
- C2's 41 fixed columns + the 12 L3f inputs (raw, not aligned) + the 4 per-split HMM columns.
- The order is `STAGE3_INPUT_FAMILIES_v1.csv` rows `C2f_long` / `C2f_short`.
- The flow values come ONLY from `stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet` (sha256 starts e0f8db64851daffb; 7,996 rows,
  0 missing), built by `build_C2f_inputs_v1.py` with `l3f_orderflow_v1.py`. The engine reads that table; it does not re-derive the
  flow.

**Model and validation:**
- Exactly the C2 full test: the same ensemble, 28 purged calendar-year splits, 7 paths, per-split HMM, uniqueness weights.
- The threshold is chosen inside training by the Stage 2 rule (the mean net return of inner out-of-fold takes, >= 30 takes, over
  0.52 / 0.55 / 0.58 / 0.62).

**Model-path parity (before any replay):** the pooled out-of-sample AUC must reproduce the fast gate within 0.0005 (long 0.5489,
short 0.5539). On a mismatch the run stops.

**Replay, gates and statistics:** exactly as approved for C1 / C2 (the Stage 2 machinery):
- $100k account rails;
- gate 1: >= 5 of 7 paths positive AND a Holm-adjusted p < 0.05;
- gate 2: >= 90% vs the matched random benchmark (8,000 runs);
- gate 3: bootstrap P(total < 0) < 5%;
- also reported: PBO (CSCV over the fixed-threshold path-0 replays), DSR on the full ledger, HHI, the total without the 2 best days,
  Carver cost speed.

**Multiple testing:**
- The Holm family covers every model scored: Stage 1 B, Stage 1 E, Stage 2, C1, C2, C2f. **m = 6.**
- Strict N: base 428,593, plus the engine's threshold configs per full-test candidate.

**Explanation logging:** as in the v2 prompt, part B, with the new family `order_flow`. Every C2f decision then shows how much the
flow pushed it.

## Reading the result
- C2 and C2f share the same rows. C2f passing while C2 fails would be the clean evidence that the order flow is what makes the
  money.
- A pass here is still not a live decision. The 2024-25 lockbox (the flow covers it) is the one clean confirmation, opened only on
  the owner's explicit word, once.

## Honest prior
- The fast-gate gain is modest (+0.015 to +0.020 AUC), and both heads lost ground in 2016 and 2021.
- C2 trades at most 4 times a day and holds to the close, so costs are small relative to the move. Whether a 0.55 ranking turns
  into money after the account rules is open; it may fail.

## OWNER APPROVAL
- Drafted on the owner's "Yes" (23 Nov 2026).
- The launch word is still needed after the engine re-audit.

## STATUS (23 Nov 2026): NOT RUN
The owner's rule: no full test unless the out-of-sample AUC >= 0.60. C2f's fast-gate AUC is 0.549 / 0.554.
