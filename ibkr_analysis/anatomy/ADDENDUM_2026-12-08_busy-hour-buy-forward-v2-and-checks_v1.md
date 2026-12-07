# Addendum to PREREG_2026-12-08_busy-hour-buy-forward-paper_v1.md (written 8 Dec 2026 ~09:50 AEST, before any forward session is stored)

Owner: "Go". The frozen recorder and `hb_frozen_v1.json` are not changed. First forward session: New York 8 Dec 2026.

## 1. What is read from the forward record
- v1 (as frozen): the card at 2 points in a busy hour, every slot; 1 point beside.
- v2 (rectified 8 Dec, fitted to past option days): the same 2-point rows at 11:35, 12:35 and 13:35 only (slots 695, 755, 815).
  First look at 15 v2 trades; verdict at 45, same bar as v1 (day-unit score >= 1.5 after cost).
- Standing after the audit: v1 and v2 are CANDIDATES. Past figures with out-of-period weights: shares +40.1c a trade after cost at
  2 points (153 trades); calls +4.09% (91); v2 calls +8.47% (57, fitted).
- Dear against cheap options (past: cheaper half +6.27%, dearer half +1.76%): no cutoff is set. At the first look the forward calls are
  split at their own median entry price; a filter is written only if the split repeats, and then tested on later days.
- If v1 or v2 fails its verdict it is closed and said so; the cycle continues from what the forward rows show.

## 2. Recorder check (Fable audit, finding 4), `hb_fwd_parity2_train2_v1.py`, run 8 Dec ~09:49 AEST
Two-sided, all of 10 Jan 2022 - 29 Dec 2023, the recorder's own functions against the filed test rows: 172 of 172 filed rows matched,
0 filed rows missed, 0 extra rows on any day the filed test covered (the recorder's 56 other rows are on days with no option quotes,
which the filed file never held); net, move and volatility identical to rounding. PARITY_TWO_SIDED true. 2-point rows 80 = the 80 of
the side-by-side run.

## 3. Still open from the audit
- Live bar feed: the record runs on Yahoo 1-minute bars, the tests on moomoo bars, and the busy cutoffs are absolute levels. The two
  feeds overlap only on reserved days (20 Nov 2026 on), so they are not compared now; from the first December moomoo file the new days
  (3 Dec 2026 on, not reserved) give a volatility-by-slot comparison. Until then a forward busy flag carries that uncertainty.
- Verdict snapshot at the 45th trade and the holdout guard using `~keep`: new code, to be reviewed by someone other than me before use.
- The forward call prices for 1-2 point trades still have no quote budget (the owner's amount is needed; nothing is bought).
