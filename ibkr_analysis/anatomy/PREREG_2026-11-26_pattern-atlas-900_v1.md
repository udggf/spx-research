# Pattern atlas, about 900 pattern states: does any chart pattern call SPY's next move, beyond luck? (plan fixed before results)

Filed 2026-11-26 15:41 AEST (clock-read: 05:40 UTC), BEFORE any result. Owner, 26 Nov 2026: "keep trying 900 patterns". Research, not advice.
Extends the volume explorer (`PREREG_2026-11-26_volume-pattern-explorer_v1.md`, luck-level) to every pattern family in the build.

## Patterns (frozen lockbox build, 2016-01-04 .. 2025-10-31)
- **Candles (L3b):** 41 Nison codes x 1m / 15m / 1h / 4h / daily = 205; states "fresh" (at most 1 completed bar old; 1m: 3 minutes)
  and "recent" (2-5 bars old; 1m: 4-15 minutes).
- **Volume sequences (L3c):** 12 codes x 5 timeframes = 60; states fresh / just confirmed / waiting / climax failed (as before).
- **Crabel range states (L3c):** NR4, NR7, ID, IDNR4, 2NR, 3NR, 4NR, 8NR, WS4, WS7 x 15m / 1h / 4h / daily = 40; states fresh / recent.
- **Crabel early entry and trend-day states:** EE1 / EE2 direction up and down, early-entry failure, trend day up, trend day down = 7.
About 900 pattern states in all (each with >= 1 readable cell).

## Cells and outcome
Each pattern state x 4 day types (any, day up so far, day down so far, trending day) x 3 horizons (15 min, 60 min, to 15:55).
Decision grid as always (every 5th minute 10:00-15:00, full days). Edge = share of moments SPY went up when the state is on, minus
the share for moments with the SAME period, day type, direction of the day so far and 15m trend state (matched baseline, as in the
volume explorer Amendment 1). One vote per day also reported.

## Reading rule (fixed now): select on 2016-19, check on 2020-23 and 2024-25
- A cell is **selected** if it has >= 30 days in 2016-19 and |edge| >= 3 points there; its direction is fixed by that sign
  (no book direction is used, so non-directional Crabel states are scored the same way).
- A selected cell **holds** if it has >= 30 days in each later period and the edge keeps the same sign, >= 2 points, in BOTH
  2020-23 and 2024-25.
- **Placebo:** all pattern states moved by decision slot to a random other day of the same period (50 draws); the share of selected
  cells that hold is compared with the placebo spread. The family is worth anything only if the real holding share is above the
  placebo's 95th draw. Single holding cells are leads for forward paper at best (2020-25 have been looked at before).

---

## RESULT (26 Nov 2026 15:48 AEST, clock-read 05:47 UTC; train2 `~/mm/route4`, `pattern_atlas_v1.py` -> `optB_out_v1\pattern_atlas_v1.json`): LUCK-LEVEL
664 pattern states had at least one moment (not the ~900 estimated: many candle codes never occur on 4h / daily bars inside the
decision window), 7,968 cells. Selected on 2016-19 (|edge| >= 3, >= 30 days): 1,215; checkable in both later periods: 729;
**held in both 2020-23 and 2024-25: 77 = 10.6%. Placebo (50 draws): mean 9.4%, 95th draw 12.1%.** Not above luck.
By family (checkable / held): candles 458 / 42 (9.2%), volume sequences 188 / 28 (14.9%), Crabel 83 / 7 (8.4%).
Strongest holding cells (leads only, expected among ~70 lucky holds): 4h bearish harami "recent" on a down day -> to the close
-12.8 / -13.8 / -9.0 points; volume shortening down-thrust 1m (bounce 15 min, then down to the close); WV+ 15m on a trending day
-> keeps falling; 4h 3-narrow-range "fresh" -> -4.6 / -4.3 / -5.1 to the close.
**Reading.** Across every candle, volume and Crabel pattern in the build, the share that keeps its 2016-19 direction in both later
periods is what chance gives. No pattern family calls SPY's next 15 min / 60 min / close direction.

## Amendment 1 (26 Nov 2026 15:50 AEST, after the result): placebo per family
The volume family held 14.9%, above the all-family placebo's 95th draw (12.1%), but the placebo was only computed for all families
together. Re-run with the same seed and draws, recording each family's placebo share. Added after seeing the result; reported as such.
**Amendment 1 result (15:53 AEST):** placebo share mean / 95th draw by family: candles 9.4% / 12.0% (real 9.2%), volume sequences
10.2% / 16.6% (real 14.9%), Crabel 7.9% / 16.2% (real 8.4%). Every family is inside its own luck range; volume is the highest but
below its 95th draw.
