# Leakage (look-ahead) evidence for the hourly card, as it stands on 8 Dec 2026 15:51 AEST

Owner, 8 Dec 2026, on the reserved year: "save ubtil an established egfect bo leagkage etc confirmed". This note lists what is and is not confirmed. It is the author's list; the independent verdict is the reviewer's (third round requested, thread `review_lookahead_1208c`).

**Mechanical tests (run, not read):**
1. Stored features (the builder's code): 12 decisions on 3 days rebuilt with the future frozen: all 70 inputs identical (cycle log, A17 no-hindsight check; repeated for the network inputs; DIA 3 of 3).
   That test ran the A16 builder. The test-period SPY features come from the A12 builder; whether the two are the same on the card's columns is with the reviewer.
2. Votes built from bars (`trunc_check_train2_v1.py`, today): 21 days of Oct-Dec 2023, 105 decisions. With every later bar of the day removed, each of the 9 votes, the net points and the hour's movement (rv60) are identical. PASS.
3. Option stamps: the option-implied level at stamp t matches the bar close at t to about 1c in all three SPY sources and 0.45 bp on SPX (335 priced puts).

**Not look-ahead, but selection (cannot be fixed by code):**
- The four turn votes and the busy gate were chosen on 2017-2025 data; no past period is outside every choice. The fixed busy cut is a 2019-23 number.
- The RSI-vote cut is the 2022-25 tercile applied back to 2017-20.
- The 2017-18 bars are a rebuild that did not pass its overlap check.

**Still open:** the reviewer's line-by-line verdict on the A12 builder and the forward card recorder; Yahoo against moomoo on the hour's movement, on new days.

**What "established effect" would need on top:** a forward reading reaching its written verdict count (part 4 at 1 point: 45 trades; R1 / R3: 45 each). None has a single trade yet.

**Added 15:52 AEST: the A12 and A16 feature files are the same on the card's columns.** On the 114,984 decision rows the two stored files share (2021 left out), the first 46 context columns, the 1-hour RSI column included, differ by exactly 0.0 on every row.
So the frozen-future test that ran on the A16 builder (item 1) covers the features the tests used. Disclosure: that comparison was an identity check of input columns only (largest difference per column); it read no outcome and no price,
but its row range runs to April 2026, so input rows of reserved days were inside the aggregate. No result of any reserved day was computed or seen. The 12 one-minute columns were not compared.

**Added 15:58 AEST: independent verdict and the reserved year's true state.**
- Third review: NO LEAK FOUND IN THE ATTACHED CODE (timing). Selection on the tested years remains.
- The reserved year was already read once (2 Dec 2026, owner's go) for five of the card's nine votes in their 5-minute form: FAIL, the breakout, short-stretch and solid-candle votes each negative.
  It is unread for the RSI-down vote, the turn votes and the busy gate. Any future read of it for the BUY side of the card would not be a first read of those votes.

**Corrections after the fourth review (same day):**
- Item 2 above ("each of the 9 votes ... identical") over-read. The truncation test is valid for the three bar-built votes (F3, G2, G3) and the hour's movement only; for N1-N4, F1 and F4 both runs read the same stored columns, so it could not fail.
- "The frozen-future test ... covers the features the tests used" over-read: the identity was 46 context columns, file to file; not the 1-minute columns behind F4, not the 2017-18 file, and no script of it is filed.
- The frozen-future test itself is narrow: 12 rows, none at a card slot, ten of twelve at a 15-minute boundary, moomoo bars only, later bars flattened not removed, never shown to catch a planted leak.
- "Established effect would need a reading reaching 45 trades" is wrong: see the power arithmetic in `REVIEW_RESPONSE_2026-12-08_round4_v1.md` and steps 31-37 of the protocol draft.
- The selection list should also name the hourly weights and the 3-point bar.
- `dropout_count_v1.json` is void (it could not fail).
Standing verdict: NO LEAK FOUND by reading, in all code sent; the mechanical proof to the protocol's steps 7-11 is not built yet.
