# Stage 3 L3f robustness - is the order-flow gain real, and how long does it last? (Claude, 23 Nov 2026; owner "Improvement
where possible go"). Fixed BEFORE any outcome is touched.

## Why
- The L3f fast gate found order flow adds direction information at C2's four fixed times held to the close (+0.015 / +0.020 AUC).
- A real effect should not depend on the exact four times chosen. These tests probe that.
- They do NOT change the pre-registered C2f full test. They only tell us how far to trust it, and where a later candidate might be.

## Tests (each: paired, same rows, same model / splits / HMM / weights as the L3f fast gate; flow from `l3f_orderflow_v1.FlowState`)
| Test | Rows | Label | Baseline inputs | With-flow inputs |
|---|---|---|---|---|
| R1 offset times | 629 / 719 / 809 / 899 on full sessions; 629 / 719 on early closes (10:30, 12:00, 13:30, 15:00) | as C2: next-bar open -> flat-bar open (958 / 778), $0.029 / share, long and short heads | C2's 41 fixed | + the 12 raw L3f inputs |
| R2 60-minute hold | C2's rows 599 / 689 / 779 / 869 (599 / 689 on early closes) | next-bar open -> the open 60 minutes later (capped at the flat bar), $0.029 / share, long and short heads | C2's 41 fixed | + the 12 raw L3f inputs |

**Rules:**
- Rows with a forward-filled (halted) minute at m or m + 1 are skipped, as for C2.
- Each head is judged at 97.5%.
- **Main question (Q2), per head:** paired Delta AUC (with flow - without), from 2,000 day-block resamples. The interval must exclude
  0, and the difference must be positive in at least 5 of 8 years.
- **Also reported:** Q1 (the usual AUC bar) for both versions, deciles, the flow's contribution share, and the in-sample gap.

## How the answers are read (written now)
- **R1 passes both heads:** the flow effect holds at other times of day, so the C2f result is less likely to be a fluke of the time
  choice. A later "more decisions a day" candidate becomes reasonable (own pre-registration).
- **R1 fails:** the C2f result may be specific to its four times. This is stated next to the C2f full-test result, and the C2f
  design is not changed.
- **R2 passes with a larger gain than C2f:** the flow's information is short-lived, and a "C2f-60" exit variant is a possible later
  candidate (own pre-registration).
- **R2 fails:** the flow edge shows only on the hold to the close.

## Ledger
- 8 fits: R1 and R2, each with a baseline and a with-flow version, for the long and short heads. The baselines are new rows / labels.
- Strict N 428,595 -> 428,603.

## RESULT (23 Nov 2026, 13:04-13:17 AEST; train2, 768 s; `stage3_L3F_robust_out_v1/`)
| Test / head | Without flow AUC [97.5%] | With flow AUC [97.5%] | Delta [97.5%] | Years Delta > 0 | Q2 |
|---|---|---|---|---|---|
| R1 offset times, long | 0.5276 [0.506, 0.548] | 0.5471 [0.527, 0.568] | **+0.0195** [+0.0059, +0.0331] | 7 / 8 | **PASS** |
| R1 offset times, short | 0.5253 [0.503, 0.546] | 0.5482 [0.526, 0.569] | **+0.0229** [+0.0083, +0.0366] | 7 / 8 | **PASS** |
| R2 60-minute hold, long | 0.5199 [0.505, 0.534] | 0.5230 [0.509, 0.537] | +0.0032 [-0.0059, +0.0124] | 5 / 8 | FAIL |
| R2 60-minute hold, short | 0.5161 [0.502, 0.531] | 0.5261 [0.512, 0.541] | +0.0100 [-0.0004, +0.0207] | 4 / 8 | FAIL |

**Reading (as pre-stated):**
- **R1 passes both heads, more strongly than C2f itself (7 / 8 years).** The order-flow gain does not depend on the four times chosen;
  the C2f result is unlikely to be a fluke of the time choice.
- Without flow, C2 at the offset times scores lower (0.528 / 0.525 vs 0.534), so part of C2's own 0.534 may be time-choice luck.
  The flow's ADDED information is the robust part.
- **R2 fails:** over the next 60 minutes the flow adds little.
  - Its information is about direction into the CLOSE (the rest of the session), not the next hour.
  - A "C2f-60" exit variant is therefore NOT a candidate.
  - "More decision times a day" (R1-style rows) is a reasonable later candidate (its own pre-registration).
- **Ledger:** strict N 428,603.
