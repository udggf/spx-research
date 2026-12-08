# PREREG: down-side screen in busy hours, all 58 measures (pool 9, v1)

Written 8 Dec 2026 22:36 AEST, before any number. Owner: "We keep trying putones maybe screen more".
Record check first: the 58 measures were screened over ALL hours on 8 Dec (197 tries, 0 PASS, 0 LEAN, `svs8_result_v1.json`); the other-market
measures were screened in busy hours (18 tries, NO VOTE). The 58 measures have NOT been screened in busy hours for the down side. That is this run.
Label: IDEA / SCREEN on seen years (2017-2020, 2022 - 19 Nov 2025). A pass here is a candidate for a forward reading, never a rule.

## Data, trade
SPY shares, busy hours only (part 4's frozen cut) at 10:35 .. 14:35, the three periods. Sold at the close of t+1, bought back at t+61, cents per
US$680 share (68c = 0.1%), 9c cost; excess = against the average hour of that clock time in the period.

## Candidates (fixed)
Each of the 58 measures (46 context + 12 one-minute, the list of `svs_train2_v1.py`), two sides (HIGH = above the upper third, LOW = below the
lower third; cut-offs from the 2022-25 rows of the 5-minute grid, no returns; a measure with 6 or fewer values is cut at zero), two forms:
- "is": the state is on at the decision;
- "turned": the state is on and its current run began with a switch-on inside the day (the definition that made the RSI vote, on the 5-minute grid).
A candidate needs 80 or more busy hours in all and 15 or more in each period, else it is not tried. About 230 tries; the count is reported.
Positive control: the filed vote "RSI 1-hour turns low" must come out near its known score (about 3.6). If it does not, the run is void.

## Bars
Step 1: SOLD excess above zero in each of the three periods AND pooled day-unit score at or above **3.7** (the 5% line for about 230 tries).
LEAN = same sign in each period with score 3.0 to 3.7: listed, nothing follows.
Step 2, for each PASS, on busy hours where the RSI vote is NOT down (new hours only): 60 or more trades, sold after cost above zero, score 2.0
or more, positive in all counted years but one (a year counts with 8 or more trades). Then: NEW DOWN SIGNAL (seen-data candidate).
Expectation written first: no new signal more likely than not; the known RSI measure should top the list.

## Files
`ds9_train2_v1.py` (one run; refuses if `ds9_result_v1.json` exists; result read-only).

---

## RESULT (run once, 8 Dec 2026 22:37 AEST; `ds9_result_v1.json`, read-only on train2): NO NEW DOWN SIGNAL

194 candidates tried on 2,451 busy hours. Control passed: the filed RSI vote scores 4.18 (sold excess +70.7c on 441 hours), so the run is valid.
- **One PASS, and it is the vote we already have:** RSI 1-hour turned LOW, score 4.10 (+27.5 / +107.3 / +60.1c by period). 440 of its 441 hours are the filed vote's.
- **One LEAN:** RSI 15-min turned LOW, score 3.18 (+78.0 / +56.4 / +18.9c; 814 hours). On its 491 hours where the 1-hour vote is NOT down it makes
  +11.9c sold after cost, score 0.79 (2022 -18c, 2025 -66c). Nothing of its own.
- Next on the list, all under the bar: NEW0 1-hour turned LOW 2.69 (+65 / +76 / +56c, 186 hours), 1-hour Bollinger turned LOW 2.30, daily
  Bollinger turned LOW 2.29, bigger charts stretched low 2.26, price under VWAP 2.16, hourly average slope turned LOW 2.12.
- No "is" state comes near (best 2.13): as on the buy side, the turn matters, not the level.

**Why (mechanism).** Every name at the top of the list is the same event read on a different gauge: momentum rolling over inside a busy hour.
The 1-hour RSI is its sharpest marker; the 15-minute RSI, NEW0, the Bollinger positions and VWAP mark it earlier or later and less cleanly,
and outside the 1-hour vote's hours they carry about nothing. The down side has one signal, not several.

**Status.** Down-side screen of the 58 measures in busy hours: closed, nothing to add. More put trades cannot come from another gauge on the
same hours.
