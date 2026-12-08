# PREREG: the put candidate gated by "trend only when it is working" (trending down day, the signal's own recent record), open years (v1)

Written 9 Dec 2026 ~09:15 AEST, before any of these readings is computed. Owner, 9 Dec, on the best earlier trend read (G4 of
`PREREG_2026-11-26_trend-when-it-works_v1.md`: recent record AND trending day, 53-54% right 2016-23, not confirmed 2024-25): "Yeah, go for
that one". Never applied to the put before. Same terms as the two runs before it: readings known at the decision minute, open years only,
the 18 kept-back puts not loaded or used, 2021 untouched. Earlier today: 7 in-hour SPY readings, 0 separating (`pig`, `psv`).

## Rows
The 335 filed open-year puts (`rdp_trades_v1.csv`, `ITM_at0`).

## Readings
1. TRENDING DOWN DAY: efficiency of SPY's path since the open at t = |close t - close 571| / sum of |minute-to-minute close changes| over
   571..t (closes only; `hen.bars_of`). On = close t below close 571 AND efficiency in the top third. The top-third cut is taken, per period,
   from ALL decision hours of that period (every day, every slot 10:35-14:35 of the filed card frame `svs8.load`), not from the puts and not
   from outcomes.
2. RECORD: every hour of the filed card frame where the vote "N2 RSI 1-hour turns low" is down (busy or not; busy ones alone are ~37 a year,
   too slow). An hour is "right" if SPY fell over its next 60 minutes (`rem` < 0). For each put, the last 20 such hours whose 60 minutes had
   ENDED by the put's decision minute (earlier days; same day only if that hour's t + 61 <= the put's t: `rem` runs from bar t+1
   to bar t+61). On = 11 or more of the 20 right.
   Puts with fewer than 20 earlier settled hours in the same period frame are left out of this reading and counted.
3. BOTH: 1 and 2 on (G4's form).
3 tries.

## Words (as `psv`; the kept-side size bar is 60, because reading 3 keeps about a sixth by design)
Kept (on) vs dropped (off), z on day-clustered errors (`svs8.score`). **IMPROVES**: z >= 2.4, kept 60+ puts, kept mean above zero in
every period with 10+ puts, kept above dropped in 3 of 4 periods. **LEAN**: z >= 1.5 and kept above dropped in 3+ periods. **WORSE**:
z <= -1.5. **SAME** otherwise. **TOO FEW**: a side under 40.
Also shown: per period, per year (2023 named), SPY-down share each side, at-the-money put, the cut points, the share of puts on.

## Expectation, written first
RECORD has the best chance: it is the one reading that can see a regime where dips get bought. TRENDING DOWN DAY overlaps with the
"below the open" gate that failed (SAME), so likely SAME. BOTH: too few, or a LEAN at most. Honest prior: at most one LEAN.

## What follows
IMPROVES or LEAN: step 2 on open data (record length 10 / 30, cut 12 of 20; busy-only record; slot split), rules first; the 2021 read
stays on hold until the owner says otherwise. Nothing: the market around the hour (QQQ / IWM / bonds with SPY at t), as named before.
The owner will look at hand-judged trend tonight (aim 55-60% right); anything he finds is tested on open years by the same terms.

## Files
`ptr_train2_v1.py` (one run; refuses if `ptr_result_v1.json` exists; result read-only).
