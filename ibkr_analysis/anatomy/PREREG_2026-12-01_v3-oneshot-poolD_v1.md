# Pre-registration: frozen v3 candidate, one-shot test on clean Pool D (1 Dec 2026, owner "Go"; written before running)

**Candidate, frozen exactly as in AUDIT_2026-11-29 and BRIEF_2026-11-29_to-antigravity_v3-audit_v1.md:**
- `A100_v3_Emb_Only (27)`: PCA-16 of the v3 embeddings plus the 11 v3 heads.
- Side model `ms` and timing model `mt`: Antigravity's `ag_m2_stage2_laptop_v1.py`, unchanged, same seeds and same training data (it reproduced exactly twice).
- Exit: `E2_60_BandWalk_EMA5`, the same function.

**Threshold, set on TRAIN only:**
- Score the 5-minute grid (10:00-15:30) on the owner's TRAIN days (before 2025-10-13) with `mt`.
- The threshold is the (1 − rate_tr) quantile, where rate_tr = his TRAIN entry rate per grid slot (the script's own `rate_tr`).
- No Pool D peek.

**Data: Pool D.**
- Every SPY day from 2025-10-13 on, minus the 37 v3 test days, the s045-s079 dates (dates only) and all 400 Playback dates.
- Built with the same function as `ag_v4_part1_market_poolD_v1.py`: 141 days, cut to days with v3 embeddings (to 2026-11-25).
- **Trading:** on each day, a 5-minute grid from 10:00 to 15:30. Enter when the score is at or above the threshold and no trade is open. The side comes from `ms` (0.5 cut). Flat until the exit.

**Controls (all reported):**
- day-clustered t;
- day-block circular-shift null (2,000 draws; each day's trade pattern shifted by one offset, sides kept);
- always-long at the same minutes (model side minus always-long);
- without the best 2 days;
- the two halves of Pool D;
- real SPY 0DTE ATM options from 3 Nov 2025: ask to bid, NaN bid = $0, on time and 1 minute late; mean, median, mean without the best 3, and flat $ at $2,305 a trade.
- E2_60 and BandTP95 exits reported as information only.

**PASS (all must hold, BandWalk exit):**
- mean SPY move > 0;
- day-clustered t >= 2.0;
- block-shift p <= 0.05;
- model side beats always-long at the same minutes;
- the 1-minute-late option mean without the best 3 > 0.

Anything else is a FAIL, and v3 is closed with no re-tuning on these days. This is look #1 on Pool D for v3. Pool D has had 27 v4 looks already, none with v3.

## RESULT (claude_v3_oneshot_poolD_v1.py, 1 Dec 2026): FAIL, v3 closed
- **Reproduction:** Antigravity's 37-day numbers reproduced exactly (E2_60 +0.0678%) before the test.
- **TRAIN threshold:** 0.6471 (rate_tr 0.0631). Pool D: 141 days, all with embeddings.
- **BandWalk:** 188 trades on 71 days.
  - Mean +0.0035%, t +0.34, 47% win.
  - Block-shift p 0.199.
  - Without the best 2 days −0.0026%. Halves +0.0098% / −0.0051%.
- **Side:** the model's side beat always-long by +0.018% (always-long −0.015%). That is the only condition met.
- **Options:** 1 minute late, n 172, mean −3.7%, median −15.5%, 37% win, without the best 3 −6.8%, flat −$14,773. On time −3.5% / −6.0%.
- **Information only:** E2_60 +0.0144% (t 1.08); BandTP95 +0.0078% (t 0.81).
