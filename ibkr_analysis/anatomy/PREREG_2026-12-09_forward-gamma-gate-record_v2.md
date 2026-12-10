# PREREG: forward paper record of the dealer-gamma rules, v2 (replaces the rules and reading of v1)

Written 9 Dec 2026 ~23:00 AEST. No forward result has been looked at (the first session, 9 Dec New York, is still being recorded).
Why v2: the audit `AUDIT_2026-12-09_methodology_v1.md` (2.1, 2.6, section 5 points 1, 10, 11) and the 2024-25 read
`PREREG_2026-12-09_gamma-read-2024-25_v1.md` (direction PASS, up side only, mean move about 0). Owner, 9 Dec: "Yep".
Data and recorder: as v1 (`opt_snap_recorder_v1.py` on train2, snapshots at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30, 15:55; GEX from
the owner's hand-downloaded DIX.csv, each copy kept with its date; VIX from the Cboe public file). Paper only.

## Shared definitions (as `rb2`, with one fix)
LOW gamma = GEX(d-1) / ADV20$ at or below its 126-day median; sigma_hyb, k and the move m as `rb2`. Fix: on SPY ex-dividend days the
previous close is reduced by the dividend before m is computed (read from the moomoo adjusted vs unadjusted daily bars).
Decisions at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 (all six hours; v1's morning-only cut is dropped). Entry = the snapshot's ASK, exit =
the next snapshot's BID (one hour later; 15:30 exits at 15:55). Option = ITM1 (calls: highest strike at or below SPY - 1; puts: lowest at
or above SPY + 1), same-day expiry. **P&L per trade = (exit bid - entry ask - 0.013) / entry ask** (US$0.013 a share round-trip
commission, the project's figure). ATM shown beside, not judged.

## Rules
- **A, FOLLOW (both sides):** LOW gamma and |m| >= k: buy the ITM1 option on the side of m.
- **U, FOLLOW UP ONLY:** LOW gamma and m >= k: buy the ITM1 call. (From the 2024-25 read: up 60.3%, down 48.0%. Seen there; judged
  only here.)
- **B, BOUNCE:** HIGH gamma and m <= -k: buy the ITM1 call.
- Baseline for each: the ITM1 call bought and sold at the same snapshots on the same days.

## Reading (by trade count, not day count)
Each rule is read once when it reaches **400 trades** (the audit's count for about 80% power at a true +5% a trade), and again at 800.
**Primary:** mean P&L per trade after commission. **PASS:** above 0 with a one-sided day-clustered p <= 0.05 / 3 (three rules), and above
its baseline. **FAIL:** the whole 95% range below +2% a trade (the smallest edge worth having, named now). **NOT RESOLVED** otherwise.
Shown: direction hit rate and mean signed move in basis points against a day-shuffle of the recorded days (2,000 shuffles), by hour,
by month. Before a rule's reading only counts are looked at (days recorded, trades per rule).
Note on pace: rule A fired about 280 times a year on 2024-25 at six hours, so 400 trades is roughly 15-18 months away for A, longer
for U and B. An interim count is reported monthly.

## Rehearsal before the reading
The scorer `fgr_score_v2.py` is written, committed and rehearsed on made-up data with a planted edge (must PASS) and a coin (must not)
before its first reading.

## Expectation, written first
A and U: FAIL or NOT RESOLVED (mean move about 0 in 2024-25). B: open.

## Superseded in part (10 Dec 2026 ~00:10 AEST)
The judged option form is replaced by `PREREG_2026-12-09_forward-gamma-gate-record_v3.md` (1-day expiry, 0.70 delta) before any forward result was looked at; signals and reading unchanged.
