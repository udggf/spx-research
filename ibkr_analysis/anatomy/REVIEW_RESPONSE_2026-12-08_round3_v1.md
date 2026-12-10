# Answer to the third independent review (`fable_out/review_lookahead_1208c_01.md`), written 15:58 AEST. Review cost US$2.70 (US$88.48 of US$199).

## Item 1: look-ahead. Reviewer's verdict: NO LEAK FOUND IN THE ATTACHED CODE.
Every input of the nine votes, the turn logic, the hour's movement and the busy flag stops at bar t; entry is the close of t+1. It is a statement about timing only.
- Finding 5 (reading cannot tie the stored file to the script): answered by tests run today and earlier, listed in `NOTE_2026-12-08_leakage-evidence-so-far_v1.md`:
  the frozen-future rebuild of the builder (12 decisions, all 70 inputs identical), the A12 = A16 identity on the 46 context columns (114,984 rows, difference 0.0), and the truncation test of the vote layer (105 decisions, identical).
- Finding 2: decisions whose exit bar is missing drop out of a test: to be counted per period. Owed.
- Finding 3, accepted as wording: the tercile cuts, the busy cut, the hourly weights and the kept votes were chosen on the tested years. Selection, not timing.

## Item 2: which periods were used. No tested period is outside every choice (accepted).
- Finding 2, accepted: with 109 events tried, four turn votes at about t = 2 is what chance gives, and the RSI vote had the wrong sign in 2017-18 at the hourly hold.
- **Finding 4, the reserved year's state. Checked, and it matters:**
  - `s3_read_results_v1.json` EXISTS. On 2 Dec 2026, on the owner's go, the reserved year (2 Dec 2025 - 25 Nov 2026, 248 days) was read ONCE for the 5-minute scorecard built from the five votes F1, F3, F4, G2, G3: FAIL.
    Two or more votes agreeing -8.6c (t -1.23); by vote: hourly turn +4.0c, solid candle -13.9c, short stretch -13.4c, contraction breakout -14.4c (t -1.7), heavy volume -3.5c (cycle log, "S3 RESULT").
  - Those are five of the nine votes on today's hourly card, same definitions. That read was on every 5-minute moment, not on the five hourly slots and not inside busy hours, and it did not include the four turn votes (N1-N4) or the busy gate.
  - So the reserved year is NOT untouched for the buy side of the card: three of the four "working up votes" of card v3 (breakout, short stretch, solid candle) were each negative on it in their plain form.
    It is untouched for the RSI-down vote, the other turn votes and the busy gate.
  - Other uses of that span on record: the sealed months May - Oct 2026 were read for four frozen books (memory, 2 Dec); the forward recorders load Aug - 25 Nov 2026 bars as price history only.
  - The rebuilt reserved input file was deleted after that read; the A12 / A16 files still hold reserved-day rows, masked by `holdout_2021.py` (keep / refuse), which is attached next time.

## Item 3: forward recorders and readers
- Finding 1 (forward feature file's builder unseen): `ag_a17_forward_prep_train2_v1.py` runs the unchanged A16 builder with a few replacements; owed in the next bundle with the fetcher. After the first stored session: rebuild it with the A12 code on the same bars and diff the columns.
- Finding 4, fixed: the scrub now also removes the figures from `hc_fwd/hc_summary.json` (unique temp name). `hc_decisions.csv` still holds every row's move: an honour system, as the reviewer says.
- Finding 6, fixed: `fwd_reads_look_train2_v1.py` fixes its trade list at the first look that reaches a count (my own file of today, no rows existed).
- Finding 7, fixed: `fwd_reads_look2` no longer prints a hypothesis word (halves too small); stale-VIX check added. Its file-reading lines still have not run on real rows.
- Finding 8, fixed: `hb_u1_look` stops if a fixed trade is missing; header says the 1-point file governs.
- Finding 9, accepted, cannot be fixed: R3 sits inside R1 and 2 points inside 1 point, so a look at the larger shows most of the smaller.
- Findings 5, 10: missing-bar signals to be counted at each look; no hash log on hc / hb yet. Owed.
