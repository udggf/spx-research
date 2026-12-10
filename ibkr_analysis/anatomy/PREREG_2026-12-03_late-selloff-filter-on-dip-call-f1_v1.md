# PREREG: late-day selloff (C7) as a filter on the dip-call F1 (3 Dec 2026, before any run)

Owner: "go approved" (3 Dec 2026, evening). Claude (A-line). One test, no fitting, no new data bought.

**Trades.** The dip-buy v2.0 signal days on SPY (triggers A / B / C from `~/dipq/plan.json`, unchanged) as the F1 overnight next-day call: bought on the signal day D at 15:55, expiring on the next session X, sold on X at 15:55, ask in / bid out, missing bid = $0, $2.60 a contract. Returns as already computed and stored, not recomputed: SPY options `c30/cycle30_sessions_v1.csv` column `r1555` (to Apr 2022), SPX `cycle29_sessions_v1.csv` column `f1` (May 2022 on).

**Allowed days only.** D and X must pass `holdout_2021.keep` (no 2021 and its margins) and X <= 19 Nov 2025 (the reserved year is not read). SPY minute bars start 20 Nov 2018, so with a 250-session history the sample starts about Nov 2019.

**Filter (C7, known at 15:55).** LH = SPY log return from 15:30 to 15:55 on D. Strong selloff = LH < 0 and |LH| at or above the 80th percentile of |LH| over the previous 250 sessions (all sessions, not only signal days).

**Measure.** Mean F1 return on strong-selloff signal days minus the mean on the other signal days. One-sided permutation of the label among signal days (10,000, seed 20261203). Underlying check: SPY 15:55 D to 15:55 X, same split.

**Pass:** option difference > 0 with p <= 0.05 AND the underlying difference > 0. Otherwise NO PASS. Strong late rallies on signal days are reported for information only.

**Expectation, written first.** Likely NO PASS: about 60-80 signal days, perhaps 10-20 with a strong selloff, so power is low. Even a pass only filters F1 (fewer, better trades); it does not by itself reach the $5k -> $50k goal and would go to forward paper beside F1.

## RESULT (run once on train2, 3 Dec 2026 evening AEST; `n6_out/late_selloff_f1_v1.json`, trades csv beside it): NO PASS, the wrong way
- 70 F1 signal trades (Dec 2019 - Aug 2025, allowed days). 20 had a strong 15:30-15:55 selloff: mean +0.4% a trade (median -28%) against +53.4% on the other 50 (D -52.9 points, p 0.92). Underlying: +0.38% vs +0.54%.
- A late selloff on a dip day does not help the next-day call; if anything the call pays on the other days. Strong late rallies (12): +32% vs +40%, information only.

## CORRECTION after Antigravity's audit (`AG_AUDIT_2026-12-03_evening-tests_v1.md`; recheck `n6_out/f1_signal_day_fix_v1.json`): verdict unchanged, NO PASS
- Bug: in `cycle29_sessions_v1.csv` (May 2022 on) `date` is the EXIT session, not the signal day; the script read the filter on the exit day for 50 of 70 trades. Corrected: 24 strong-selloff trades +2.1% a trade (median -80%) vs +57.1% on the other 46 (D -55 points, p 0.93); underlying +0.45% vs +0.84%. Late rallies (11, information): +64.4% vs +33.4%.
