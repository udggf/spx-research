# PREREG 6 Dec 2026: module test 1, entry wait x hold length on the push signals, real same-day bid / ask (written before any result is computed)

Owner, 6 Dec: "break into three directions: entries / hold / sell ... blend what v2 already does" and "all approved start it up". First module test: WHEN to buy
after a signal and HOW LONG to hold, judged in option money. Table: `DESIGN_2026-12-06_quote-path-table_v1.md` (train2 `qpath/qpath_v1.parquet`), after its review.

## Trades
- Signals: the plain push (no fitting; v2's selection). Build period 2016 - Nov 2018 and Dec 2018 - Dec 2020 (2021 not read); check period 2022-2023.
  v2's own 2022-2023 signals reported beside (not used to choose).
- Contract: the same-day call (up) / put (down) at the strike nearest SPY at the signal (offset 0 in the table).
- Buy at the ask at minute w after the signal, w in {1, 2, 3, 5} (w = 1 is the minute after the decision, as v2); sell at the bid at minute w + h, h in {5, 10, 15,
  30, 60}, capped at 15:59 (the last book of the day). No ask at entry: no trade. Missing or zero exit bid: $0. $1.40 a contract a round trip. 20 cells.
- Reference: v2's own exit (the dataset's exit minute for the push's action), bought at w = 1.
## Measures
Per cell and period: trades, return on premium (sum of dollars / sum of premium), day-clustered bootstrap 95% (4,000 draws), dollars a contract, winners.
## Choice and read (fixed now)
- The cell with the highest return on premium on the BUILD period is chosen (one choice among 20, no other knob).
- PASS: the chosen cell on the CHECK period (2022-2023, read once) has return on premium above 0 with a 95% bound above 0, and above 0 in both 2022 and 2023.
  Then it becomes the entry / hold module for the blend and goes on to the exit module and the reserved-year read.
- FAIL otherwise. Expectation written now: likely FAIL (step 2: -1.4% with v2's exits; a same-day ATM option needs about 5-6 cents of SPY move to break even
  over 15-30 minutes); the grid shows where the loss is smallest, which the exit module uses.
## Checks
Independent code review before the run; table timing checked by its own review; unrounded figures decide.

## Amendment 1 (6 Dec 2026, after the independent code review; before any run)
1. The table is extended to the close (every minute to 15:59), so the h = 60 cells are true 60-minute holds and v2's own exit (reference) is never cut at 60 minutes;
   the script asserts the table reaches max(w) + max(h).
2. The 15:59 cap is the clock (959 - tm), not the last book in the data; an exit minute with no book pays $0 everywhere, as written, and the count of such exits is
   reported per cell so a data hole cannot decide the choice.
3. A signal whose bids are all missing no longer crashes the pivot.

## Amendment 2 (6 Dec 2026, after the table review; before any run)
The table is v2 (`qpath_v2.parquet`: book age and quality flags, every minute to the session's last book). Quote rules, replacing "missing or zero exit bid = $0":
- Entry needs a FRESH valid book at minute w (age 0, ask > 0, not crossed); otherwise no trade (counted).
- Exit uses the uncrossed book at minute w + h, up to 15 minutes old (as step 2; counted when older than 3 minutes); a book with no or zero bid = $0.
- No book within 15 minutes at the exit = a data gap: the trade is dropped and counted, never booked as $0.
- The cap is the session's last book (15:59, or 12:59 on a 13:00 close).

## Amendment 3 (6 Dec 2026, after the re-review; before any run)
- Reasons a signal is not traded are counted per cell (no time left, no fresh entry book, exit with no book within 15 minutes, crossed exit book; for the v2-exit
  reference also no exit minute and exit before entry). A crossed exit book is dropped and counted (110 crossed rows in 1.0 million).
- Because a missing exit book is more likely on a losing option (a quote that stops changing), each cell also reports its return on premium with the dropped exits
  booked at $0, as a bound (not the decision figure); the result flags whether the choice changes under that bound and any cell whose exit-gap share is over 1%.
- Asserts: one book per signal and minute; every session's last bar is 16:00 or 13:00.

## RESULT (6 Dec 2026, after Amendment 3; train2 `qpath/mod1_result.json`): FAIL by the rule (chosen cell positive on the check years, bound below 0)
- Build 2016-2020, 627 push signals with a quote file, no data gaps: every cell negative. w = 1: h5 -3.21%, h10 -4.03%, h15 -3.13%, h30 -3.59%, h60 -1.55%.
  w = 2: -4.20 / -3.57 / -3.14 / -2.76 / -0.80%. w = 3: -4.42 / -3.42 / -2.91 / -3.32 / -1.56%. w = 5: -5.51 / -5.06 / -4.19 / -5.30 / -3.03%. v2's exit: -1.68%.
- Chosen: w2_h60 (buy 2 minutes after the signal, sell 60 minutes later). Check 2022-2023 (read once): +5.09% of premium a trade (95% -5.6 to +16.8), 495 trades,
  2022 +7.22%, 2023 +2.38%. v2's exit on the same signals +2.34% (-2.1 to +6.8). v2's own signals 2022-2023: chosen cell +0.59%, v2's exit -1.18%.
- Gap flags: the choice is the same with dropped exits booked at $0; no cell has an exit-gap share over 1%.
- Reading: short holds lose most; waiting to buy loses more (the move comes early); the longest hold loses least. One spread is paid whatever the hold, so the
  move must have time to grow. Next: the exit module (let winners run past 60 minutes or to the close, cut clear losers), on the same table and periods.
