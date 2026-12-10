# PREREG 6 Dec 2026: does the read pay inside the minute? Second-level trigger at a level (screen, 2019-2020 only)

Written before any number below is computed.
Why: the coded full read failed on 2022-2025 because every entry came after the move (5-minute move before entry +10 bp, after 0); the layer
funnel on 2019-2020 found every layer near zero. The owner's own entries (27 Nov study) show the same profile on completed minutes: the move
happens inside the entry minute, before the fill, and is gone after a minute. This screen asks whether a trigger caught at the second it
happens, rather than at the 1m close, leaves a move after entry. Source of the idea: Carbon `carbon_incorp2.md` C.3 and the 27 Nov finding.

## Data
- SPY 1-second bars (Alpaca SIP, `~/mm/spy1s/out`, checked 6 Dec) for 2019-01-01 to 2020-12-31 only. 2021 and 2022-2025 are not read.
- 1-minute bars, zones, swings and indicators from the full-read engine (`fr_engine_train2_v1.py`, 059c7ca342e2c470), unchanged, causal.
- Stray seconds: a 1-second close more than 2 cents outside its own 1-minute bar's low-high range is dropped.

## Setup (all known at the close of minute m-1; side +1 = call, mirror for a put)
- At a level: the lowest 1m low of minutes m-5..m-1 scores >= 0.5 on the engine's `level_score(m-1, side, low, ext_before=m-5)` (zones known
  before the window; the day extreme comes from bars before the window).
- A line is lost: the 1m close of m-1 is below at least one of the 1m Bollinger mid (20), EMA 9 and VWAP, each taken at m-1. Target = the
  nearest lost line (the lowest one above the close for a call).
- Decisions from 09:36 to 15:44 New York.

## Entries compared on the same armed setups
- SECOND: the first second in minute m whose close is beyond the target; entry at the close of the next priced second (within 5 s, else no
  trade).
- MINUTE: only if minute m closes beyond the target; entry at the open of minute m+1 (the engine's rule).
- De-clustering: after a SECOND trigger, nothing on that day and side for 10 minutes.
- Outcome: SPY move in the trade's direction from the entry price to the last 1-second close at or before entry + 60 s, + 120 s and + 300 s
  (bp). No stop, no exit rule, no option pricing. Primary: + 300 s; secondary: + 60 s.
- Control: 30 random seconds per event on the same day and side between 09:36 and 15:44, same horizons.

## Reading (decided now)
- Count first: fewer than 300 SECOND events means the screen cannot see 1-2 bp; say so and stop.
- SECOND is worth taking further only if its + 300 s move is above 0 with a day-clustered 2.5% bound above 0, positive in 2019 and in
  2020, and above the random-second control on the paired per-day difference (bound above 0). Shown, not judged: + 60 s, + 120 s, MINUTE,
  SECOND split by whether the minute then confirmed, calls vs puts, the 5 minutes before the trigger, and the share of means above 4 bp.
- This is a screen on years already used to set the read's cut-offs: it can reject the idea, not confirm it. A pass leads to a written
  plan for a judged test on 2021 (owner's go) or forward days, never on 2022-2025.
- Expected, written first: SECOND above MINUTE by a little, both near zero; fail about 4 in 5.

## Amendment 1 (6 Dec 2026, before the run; owner's new rule this morning)
Owner: no call when the 5m, 15m or hourly chart is overstretched, even if the 1m shows an uptrend; if entered, only for a short time.
Added as a SHOWN split only (the pass rule above is unchanged): stretch z on 5m, 15m and 60m = (1m close of minute m-1 - that timeframe's
Bollinger mid) / (2 x its standard deviation), both over the last 20 completed candles of that timeframe (crossing days, completed candles
only). An event is "stretched" when the trade's side times z is >= 1 on any of the three. SECOND at + 60 s and + 300 s is shown for stretched
and not-stretched events. The definition of "overstretched" is Claude's reading and still to be confirmed by the owner.
Audit fixes before the run (Qwen): 10-minute gap counted from the trigger second; MINUTE kept on setups without a SECOND fill; prices at a
horizon at most 30 s old and after the entry; years asserted 2019-2020; time zone asserted; short-sample guards; share of days above 4 bp added.

## Result (6 Dec 2026 ~10:30 AEST; `fr_sec_v1.py`, output `fr_out/sec_trigger_2019_2020.json`): FAIL, not taken further
499 days; 21,135 armed setups that triggered inside the minute (20,991 SECOND fills, mean lag 1.3 s). The "stray" count (1.16 M) is almost
all seconds with volume but no price (NaN close); alignment checked: second-to-minute shift 0 fits, the last second's close matches the 1m close.
- SECOND (enter at the trigger second): + 60 s -0.03 bp (bound -0.10), + 120 s -0.08, + 300 s -0.06 (bound -0.22; 2019 +0.01, 2020 -0.14).
  Random seconds: -0.01 / -0.02 / -0.04. Paired SECOND minus random at + 300 s: -0.03 (bound -0.18). Fails mean, bound and control.
- MINUTE (wait for the 1m close beyond the line, 55% of triggers): + 60 s +0.13 (bound +0.04), + 300 s +0.11 (bound -0.07). Small.
- Split by whether the minute then confirmed (uses the minute's close, so NOT tradable at the trigger second; shown only): confirmed +1.99 bp
  at + 300 s from the trigger second, failed -2.58. The move after a trigger is real in size, but half the triggers reverse inside the
  minute and cancel it.
- Stretch split (amendment 1, shown only; 9.5% of events stretched): stretched -0.31 bp at + 300 s (bound -0.80), not stretched -0.04.
  Same direction as the owner's rule, not significant.
- Calls +0.02, puts -0.15 at + 300 s. The 5 minutes before the trigger: -0.17 bp (no chase here, unlike the full read).
Reading: catching the trigger at the second does not help; waiting for the minute close keeps about +0.1 bp. Nothing near what an option needs.
