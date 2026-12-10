# PREREG 6 Dec 2026 (~01:45 AEST): which layer of the read carries anything, and does entering earlier help? (diagnostic screen, 2019-2020 only)

Written after the full-read judged run failed (`PREREG_2026-12-05_owner-full-read_v1.md`, result section) and before any number below is computed.
Owner's overnight instruction: if it fails, find what went wrong and fix it if possible; a fix is a new version that is never judged on 2022-2025.
Design source: Fable `incorp_design_02.md` (groups G0-G3, 2019-2020 only, count first) and Carbon `carbon_incorp2.md` (rungs, de-clustering).

## Data and rows
- Days: 2019-01-01 to 2020-12-31 only (the training years of the full read; 2021 and 20 Nov 2025 onward stay closed; 2022-2025 is not touched).
- Rows: the full-read engine's own candidates (`fr_out/cands.parquet`, engine 059c7ca342e2c470), no change to any rule.
- De-clustering: per day and side, the first candidate of a group, then nothing on that side for 10 minutes.
- Entry: open of the next minute. Outcome: SPY move in the candidate's direction from that open to the open 5 and 15 minutes later (bp), no stop, no exit rule. Also shown: the move in the 5 minutes before entry.

## Groups (each candidate in one group; side taken from the read)
- G0 story away from a level: recovery / rejection with level score s0 < 0.5.
- G2 level + story, no 1m clarity: s0 >= 0.5, recovery / rejection, all of Bollinger (s4), key line (s5), big candle (s6) = 0.
- G3 level + story + clarity: s0 >= 0.5, recovery / rejection, any of s4, s5, s6 > 0.
- G4 = G3 with the 5m trend not against the side (t5 != -side).
- Each split by timing: EARLY = the story is on the newest candle with no confirming candle (follow-through score s2 = 0); LATE = a confirming candle closed (s2 > 0).
- Shown, not judged: 1m vs 5m, calls vs puts, each year.

## Reading (decided now)
- Count first: if G4-EARLY has fewer than 300 de-clustered rows, say the screen cannot detect 2 bp and stop there.
- A new early-entry version (v1.1) is worth building only if G4-EARLY's 5-minute move is above 0 with a day-clustered 2.5% bound above 0, positive in 2019 and in 2020, larger than G0-EARLY on the paired day difference (bound above 0), and larger than G4-LATE.
- Otherwise: the coded read carries no 5-minute direction at any layer on these years; that is reported as it is, and the next angle is chosen with the owner.
- This screen is not a judged result. Its numbers come from the years used to set the full read's cut-offs, so they can only reject an idea, never confirm one.

## Result (6 Dec 2026 ~02:10 AEST; `fr_funnel_v1.py`, output `fr_out/funnel_2019_2020.json`): not worth building v1.1
5-minute move from the next open, de-clustered rows, 499 days (bp; day-clustered 2.5% bound in brackets):
- G0 story away from a level: EARLY +0.36 (+0.08), LATE +0.29 (-0.02); the 5 minutes before entry -1.5 (price had moved against the side).
- G2 level + story, no clarity: EARLY +0.13 (+0.00), LATE +0.01; before entry -3.6 / -0.4.
- G3 level + story + clarity: EARLY +0.01, LATE -0.07; before entry +2.3 / +3.9.
- G4 = G3 with the trend not against: EARLY +0.04 (-0.16; 2019 -0.05, 2020 +0.12; 15,879 rows), LATE +0.00.
- G4-EARLY minus G0-EARLY, paired by day: -0.15 (-0.54). G4-EARLY minus G4-LATE: +0.07 (-0.18).
Reading: every layer of the coded read is within half a basis point of zero. Adding the level, the 1m clarity signs and the trend does not raise the move; the clarity signs fire after the price has already moved the trade's way, and the only (tiny) positive groups are the ones where price had moved against the side first. Entering earlier changes nothing material. Fails the rule in "Reading" (G4-EARLY bound below 0, below G0). No v1.1 is built from this.
