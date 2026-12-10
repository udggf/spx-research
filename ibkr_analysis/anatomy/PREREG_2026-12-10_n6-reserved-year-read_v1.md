# PREREG: one read of the reserved year with the frozen N6 model (v1)

Written 10 Dec 2026 (Brisbane), before any reserved-period bar is opened for N6. **Owner, 10 Dec 2026:** asked "Read the reserved year
(2 Dec 2025 - 25 Nov 2026) with frozen N6, yes or no?", answered **"Yes"** (after: "I think it's a pity that we gave up on the N6
interaction result ... there's some potential that I can see still being useful"). On 3 Dec the owner had chosen "dont read 2 yet" and
Antigravity had advised against reading it (`AG_REAUDIT_2026-12-03_n6-part2-freeze_v1.md`); this decision replaces that one.

## What is read, and what is not
- **The model:** N6 exactly as frozen, `n6_out/frozen_v1/` (sha256 `357a0660ee412bc8ba96049295c71e1e7b894bbc2a1b0a32e30ef0e8d47bdac2`),
  the chart model alone (`PLAN_2026-12-03_n6-chart-led-interaction-design_DRAFT_v1.md` sections 15-20). Nothing is refitted, changed or
  tried in another form. The input path is the audited forward path (`n6_fwd_prep_train2_v1.py`, `n6_fwd_score_train2_v1.py`, parity
  PASS exact), with only its reserved-period guard opened for this read, by an explicit flag, once.
- **The sessions:** every SPY session from 20 Nov 2025 to 2 Dec 2026 (the whole reserved gap between the frozen fit's data and the
  forward record) that has 180 or more one-minute bars (the forward rule D-S3), from the stored SPY one-minute bars. Half days as the
  forward code treats them.
- **The rule, exactly the forward rule:** one SPY position at a time; call target or put target, whichever scores higher; entry when that
  score is above zero and at or above the 98th percentile of the scores of the previous 60 scored sessions of this stretch; the first 20
  sessions of the stretch are scored and not traded; 9 cents charged a trade; result in cents of SPY, as the gate.
- **Honest note on prior use:** a different model (scorecard S3, 2 Dec 2026) was read once on 2 Dec 2025 - 25 Nov 2026 and failed. N6 was
  designed, gated and frozen without any of this period; for N6 it is unseen. Calendar 2021 stays closed.

## Words (fixed now)
- **CONFIRMED** (the rule drafted on 3 Dec, plan section 18): the reserved stretch's mean after cost is above 0 AND the weekly bootstrap
  one-sided p on the after-cost result of all of N6's unseen trades pooled (the 907 gate trades of 2022 - 19 Nov 2025 plus this stretch's
  trades) is at most 0.025.
- **NOT CONFIRMED:** otherwise. **CONTRADICTED** (said as a stronger word): the stretch's whole 95% range of mean after cost is below 0.
- Shown, not gated: the stretch alone (mean after cost, se, weekly bootstrap p, t by day); by quarter; calm / normal / volatile days (the
  ledger's `u`); the S1 (u >= 1.3) and S2 (11:00-12:59) slices; the ten best and worst days and the total without the two best days;
  long-call vs put-target split; the same-minute random-day permutation (10,000 draws, after cost, as corrected by Antigravity).
- Shown, not gated: **the stretch's trades as real SPY options**, by the rules of `PREREG_2026-12-03_n6-gate-trades-as-real-options_v1.md`
  (contract, timing check, trade prices; bid / ask where the held quote files cover the day), if option data for the period is on train2;
  if not, said so.

## Power and expectation (written first)
- The gate gave +9.0 cents after cost, se 6.0 on 907 trades. A stretch of about 230 traded sessions has a se of roughly 12 cents, so the
  stretch alone cannot show +9 cents (power about 20%); the pooled rule can only pass if the stretch is at or above the gate's level.
  The builder computes the power of the CONFIRMED rule by resampling the gate's own trades (true mean +9.0 and true mean 0) before the read.
- My expectation: NOT CONFIRMED is the most likely word (about 70%); CONFIRMED about 20-25%; CONTRADICTED about 10%.

## Before the read
- The build path is checked on the parity sessions (10-19 Nov 2025) again with the flag in place: identical to the forward parity.
- Rehearsal on the gate's own trades: the scorer of this read, fed the gate trades as if they were the stretch, reproduces the gate's
  pooled numbers; with outcomes replaced by a coin it does not say CONFIRMED in 20 seeds more than once.
- Independent review (Claude reviewer, not the builder): GO needed. Then one read under nohup, a start marker, result read-only with the
  hashes of the frozen model and of every script.

## After the read, whatever it shows
- The forward record continues unchanged. A CONFIRMED word leads to a written plan for real-option paper trading of N6, not to money.
- Bug clause: a defect found after the read is written here with its effect; the read is redone only if the defect changes which
  sessions, scores or trades are used, and both results are shown.
