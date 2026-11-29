# Stage 3 C2f-8 - DRAFT (Claude, 23 Nov 2026; owner "Yes"). NOT approved to run. Conditional on C2f passing its full test.

## Idea
- The order-flow gain held at offset times (R1: +0.020 / +0.023, 7 / 8 years), so the flow carries direction-into-the-close
  information at any time of day.
- C2f-8 lets the model decide at 8 times a day: 10:00, 10:30, 11:30, 12:00, 13:00, 13:30, 14:30, 15:00 (rows 599, 629, 689, 719,
  779, 809, 869, 899; on early closes 599, 629, 689, 719).

## Correction to the earlier description
- It does **not** double the trades.
- C2 holds every position to the close and the engine allows one position a day. So C2f-8 can still take at most one trade a day;
  it only gets more chances to find one, and can enter later in the day when the flow turns.
- The expected gain is therefore modest: more trading days and possibly better-timed entries.

## Design (if run)
- **Inputs and model:** exactly C2f (41 fixed + the 12 L3f flow inputs + 4 HMM; the same model, splits, threshold rule, margin,
  costs and rails), on the 8 rows.
- **Flow table:** a new single source-of-truth table for the 4 extra rows, built with `l3f_orderflow_v1.FlowState`.
- **Fast gate first:** pooled AUC >= 0.53, the interval excludes 0.50, >= 6 / 8 years.
- **Then the full test:** the same three gates.
- **Holm:** across every model scored (m = 7 with C2f-8).

## When
- Only after the C1 / C2 / C2f full test, and only if C2f passes.
- If C2f fails, C2f-8 is not run: it is the same signal and would fail for the same reason.
- Ledger at that time: +2 (fast gate) + 4 (full-test thresholds).

## OWNER APPROVAL
Pending. Decide after the C2f full-test result.
