# Volume patterns: what each one does, and when (exploration map, plan fixed before results)

Filed 2026-11-26 14:58 AEST (clock-read: 04:57 UTC), BEFORE any result. Owner, 26 Nov 2026: "i would like to explore volume
patterns those patterns more". Research, not advice.

## What this is, and what it is not
A descriptive map for the owner to read pattern by pattern. It is **not** a pass / fail test. Every period here has already been looked at
(2016-23 in Layers 3-4 and the all-TA sweep; 2024-25 opened for the WVp check and the lean-model holdout), so nothing found here
counts as confirmed. Anything that looks steady goes to a forward paper record, never straight to money.
Earlier results on the same patterns: Layer 4B (book direction, 6 candles, 15m / 1h / 4h): nothing selected; Layer 3b volume
comparisons: no book claim held; the WVp 1m trend-day cell: 59.7% / 61.8% then 50.1% on 2024-25 (selection artefact).

## Data
Lockbox build (frozen code, 2016-01-04 .. 2025-10-31; reproduces 2016-23), blocks base, L1, L3c. Decision grid as always: every
5th minute 10:00-15:00 (offset by day), full days only, filled minutes left out. Periods: 2016-19, 2020-23, 2024-25.

## Part A: the 12 book volume sequences (Coulling / Weis rules of `sequences_v2.py`) on 1m, 15m, 1h, 4h
Each scored in its BOOK direction (SV, ST, DTx, WV+, SOT+h, SOT+l bullish; TV, STx, DT, WV-, SOT-h, SOT-l bearish).
States at the decision minute (fixed):
- **fresh**: the event is at most 1 completed bar old (1m: at most 3 minutes);
- **just confirmed**: confirmed (close beyond the far end within 3 bars) at most 1 bar ago (1m: 3 minutes);
- **waiting**: event seen, confirmation still pending;
- **climax failed**: climax failure at most 1 bar ago (1m: 3 minutes).
Contexts: all moments; day up since 09:31; day down since 09:31; trending day (path efficiency in the top third, 2016-19 cut).
Outcome: share of moments SPY moved the book's way over the next 15 min, 60 min and to 15:55, MINUS the same share for every
moment of that period and context (the baseline), in points. Also the same with one vote per day.

## Part B: plain volume measures (no book rule), each scored like the lean inputs (AUC per period, higher value -> up)
- relative volume, last 15 min vs the same clock minutes over the previous 20 days; and session so far;
- up-volume share, last 15 and 60 min (volume on minutes that closed up / all volume);
- signed volume pressure = up-volume share x relative volume (last 15 min);
- volume trend while price moves: (volume last 30 min / volume the 30 min before) x sign of the 60-min price move;
- distance from the session VWAP, bp;
- minutes since the last volume spike (a 1m bar >= 4x its 20-day same-minute median), signed by that bar's direction.

## Reading rule (fixed now)
A cell is **steady** if it has at least 30 days in each period and its edge has the same sign, at least 2 points, in all three.
Because about 2,300 cells are read, chance alone makes some steady: the count is compared with a **placebo** (each pattern state
moved to a random other day of the same period, 20 times). Only if the real steady count clearly beats the placebo is the steadiness
itself worth anything; single steady cells are leads for forward paper at best.
Output: an HTML page for the owner's phone (one card per pattern, plain words, what it does in each period and context).

## Amendment 1 (26 Nov 2026 15:03 AEST, clock-read 05:03 UTC; after the first run and after seeing its list of 36 steady cells)
- **Placebo bug:** the first run moved states by position in the day list, which broke the minute match on most draws (16 of 20
  draws gave 0 readable cells; the 4 that worked gave 5-24 steady cells vs 36 real). Fixed: states are moved by decision slot
  (k-th decision of the day) to a random other day of the same period; 50 draws.
- **Matched baseline added (reading change, made after seeing that list, which is dominated by book-bullish patterns on trending days going DOWN):** many book reversal patterns sit where price has just
  been going one way (a lower low, a test after a fall), so an "edge" against all moments can be plain trend continuation. Each cell
  is now also scored against moments with the same period, context, direction of the day so far and 15m trend state (L1). Steady
  counts and placebo are reported for both; the matched one is the reading that says whether VOLUME adds anything.

## Amendment 2 (26 Nov 2026 15:16 AEST, clock-read 05:16 UTC): look-back bug found in MY explorer code, fixed before any reading
"Volume trend with the 60-min move" used `C[day, minute - 60]` and the 30-min volume window before it. For decisions before 10:30
the index went negative and numpy wrapped it to LATER minutes of the same day (look-ahead). It made the measure look steady at
0.58-0.59 (and "price down 60 min on rising volume" up to the close 64-67% in all three periods). With the look-back kept inside the
session (decisions from 10:30 for that measure), every part is 0.48-0.51 (`volume_trend_decompose_v1.py`, fixed). The
book-pattern part (L3c columns from the frozen build) never used this code. Earlier scripts read prices by dictionary
(`CL[d].get(m)`), which cannot wrap.

---

## RESULT (26 Nov 2026 15:22 AEST, clock-read 05:22 UTC; train2 `~/mm/route4`, `optB_out_v1\volume_pattern_explorer_v1.json`): NO MORE STEADINESS THAN LUCK
147,726 decisions, 2,454 days; 2,304 cells, 641 readable (>= 30 days in each period).
| Comparison | Steady cells (real) | Placebo, 50 draws: mean / 95th / max | Reading |
|---|---|---|---|
| against all moments | 36 | 26.0 / 40 / 43 | inside luck (about the 80th draw) |
| against same-trend moments | 29 | 25.7 / 39 / 45 | inside luck |
Plain volume measures, AUC per period (all moments): relative volume 0.48-0.52, up-volume share 0.49-0.52, signed volume pressure
0.49-0.51, volume trend with the move 0.50 (after the Amendment 2 fix), VWAP distance 0.49-0.53, last spike 0.49-0.51. None at
0.52+ in all three periods.
**Descriptive leads (luck-level as a set, listed only for the owner's reading):**
- WV+ on 15m bars (a lower low on lighter wave volume; book: bottoming) on a trending day: SPY kept FALLING more than same-trend
  moments, in all three periods (60 min -7.0 / -8.7 / -17.3 points; 81 / 91 / 35 days). The book's reversal reading is wrong here.
- Shortening down-thrust on heavy volume, 1m, trending day: a short bounce (15 min +6.4 / +5.3 / +5.5) and then down to the close
  (-5.7 / -4.8 / -9.0). Bounce, then trend.
**Reading.** Volume sequences and plain volume measures do not tell SPY's next direction better than chance at the scale of the
whole set; where the book's reversal patterns look steady, they mostly say the trend continues. Page: volume-pattern-atlas.html.
