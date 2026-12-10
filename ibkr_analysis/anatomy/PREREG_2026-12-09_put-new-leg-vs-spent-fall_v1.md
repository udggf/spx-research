# PREREG: the put candidate split by "a new leg down" against "a fall already done", open years (v1)

Written 9 Dec 2026 ~10:30 AEST, before any of these readings is computed. Owner, 9 Dec: "Try that", after the G4 result
(`PREREG_2026-12-09_put-g4-faithful_v1.md`): the put did worse when the down trend was long-running and trusted; the question named
was whether the signal hour starts a new leg down or comes after the fall has run. Same terms: known at the decision minute, open years
only, the 18 kept-back puts not loaded or used, 2021 untouched. Seen today: 13 gates on these puts, all SAME (pig, psv, ptr, pg4), among
them below-the-open, below-60-minutes-ago (HOUR: puts where the hour before was NOT falling made +7.5% vs +5.0%, SAME), speed, bounce.

## Rows, bars, timing: as `psv_train2_v1.py`
335 filed open-year puts (`rdp_trades_v1.csv`, `ITM_at0`); bars `hen.bars_of`, closes only, card bars stamped m <= t; "usual size" from
the 20 previous sessions in the same bar file.

## Readings (3 tries; each split at its median WITHIN each period, no threshold chosen)
1. FRESH: minutes from the day's highest close (bars 571..t) to t. Kept: below the period median (the high was recent: the fall is new).
2. ROOM: (day's highest close so far - close t) over the median full-day close range (max - min of closes 571..960) of the 20 previous
   sessions. Kept: below the period median (little of a usual day's fall is used up).
3. TURN: the hour before the signal hour, close t-60 against close t-120. Kept: at or above (the hour before was not falling: the
   signal hour is the turn). Puts at 10:35 have no bar t-120 in the session: left out of this reading and counted.

## Words (as `psv` / `ptr`)
Kept vs dropped, z on day-clustered errors (`svs8.score`). **IMPROVES**: z >= 2.4, kept 60+ puts (TURN keeps about half of ~300),
kept mean above zero in every period with 10+ puts, kept above dropped in 3 of 4 periods. **LEAN**: z >= 1.5 and kept above dropped
in 3+ periods. **WORSE**: z <= -1.5. **SAME** otherwise. **TOO FEW**: a side under 40.
Also shown: per period, per year (2023 named), SPY-down share each side.

## Expectation, written first
FRESH and TURN have the best chance (they read the turn the G4 result pointed at); ROOM overlaps RANGE (SAME). Honest prior: SAME on
all three, one LEAN at most; 13 gates have failed today and an idea suggested by a result is still one more try.

## What follows
IMPROVES or LEAN: step 2 on open data (thirds instead of halves; FRESH and TURN together; slot split), rules first. Nothing: gates on
these 335 puts are closed for now, and the open lead is the owner's hand-judged read tonight.

## Files
`pnl_train2_v1.py` (one run; refuses if `pnl_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~10:40 AEST, one run, `pnl_result_v1.json`): SAME on all three by the letter; TURN is the steadiest reading of the day
335 puts, all with bars and history; TURN has no t-120 bar for the 37 puts at 10:35.
- FRESH (day's high recent; median ~3 hours): kept +5.56% vs +6.18%, z -0.11. SAME; periods flip (2019-20 for, 2022-23 against).
- ROOM (little of a usual day's fall used): kept +6.32% vs +5.43%, z 0.16. SAME; periods flip the same way.
- TURN (the hour before was not falling; 22% of puts): kept 65 at **+13.04%** vs 233 at +4.81%, z 1.01. SAME (bar 1.5 for LEAN).
  Per period kept vs dropped: 2017-18 +13.5 vs -1.0 (8 puts), 2019-20 +15.9 vs +0.1 (14), 2022-23 +11.9 vs +1.5 (22),
  2024-25 +12.1 vs +17.5 (21). Kept positive in every period at +12 to +16%; ahead in 3 of 4. Years: 2023 -3.4 vs -5.1, 2024 -19.1 (7).
**Mechanism (reading, not proof).** When the hour before the signal was flat or rising and the RSI then turns down in a busy hour, the
signal marks a fresh turn, and those puts paid about +12-16% in every period; when the hour before was already falling (78% of puts),
the put made +4.8%, carried by 2024-25. That fits the G4 result (a trend already running is the weaker put). But the gap is z 1.01 on 65
puts, and it is the 16th gate tried on these puts today: one reading this size among 16 is what chance gives. It is not a candidate.
Next: (a) the owner's hand-judged read tonight, with this shape (flat or rising hour, then a busy down-turn) as the thing to look for;
(b) TURN needs more puts than these 335 to be judged: it can only be built up forward (the put book stores t-120 / t-60 closes already in
its bars), not proven on these rows. No more gates on these 335 puts today.
