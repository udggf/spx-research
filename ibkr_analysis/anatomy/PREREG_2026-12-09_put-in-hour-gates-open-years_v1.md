# PREREG: the put candidate split by readings of the hour itself, open years only (v1)

Written 9 Dec 2026 ~08:40 AEST, before any split is computed. Owner, 9 Dec: "Improve first" (2021 read on hold), then: improvement should be
"something measured in the hour itself rather than a slow daily label, since the daily trend didn't separate the trades", and "found on the open
years only ... anything designed from those 18 trades would be cheating".

## Rows (no new pricing, no new data)
The 335 filed puts of `rdp_trades_v1.csv` (busy hour + "N2 RSI 1-hour turns low", 10:35-14:35, put 2 strikes in the money, 60 minutes, real
quotes; 2017-18 / 2019-20 / 2022-23 SPY, 2024-25 SPX), result column `ITM_at0` (% of price paid, missing exit at $0). Rows without a price are
left out and counted. Open years only: the 18 kept-back puts (20 Nov 2025 - 19 Feb 2026) are NOT loaded, shown or used; 2021 is not touched
(`holdout_2021.refuse` on every date). Seen before writing: every figure in the rdp / rdpc / rdpf / pb2 results (slots, years, regime).

## Readings at the decision minute t (bars stamped m <= t only; closes only, because the 2017-18 file has bad wicks)
Bars: `hen.bars_of(svs.PERIODS[p])` (the loader of the filed runs). Day open = open of the first bar (m 571).
1. DAY: SPY close at t below the day's open (put kept) vs at or above.
2. HOUR: close at t below the close at t-60 (put kept) vs at or above. Note written first: the RSI vote already needs a falling stretch, so
   this split may be lopsided; if the smaller side has under 40 puts it reads TOO FEW.
3. RANGE: close at t in the lower half of the day's close range so far (min / max of closes m 571..t) (put kept) vs upper half.
4. VWAP: close at t below the volume-weighted mean close of m 571..t (put kept) vs above.
4 tries. No other reading, threshold or combination is tried in this run.

## Words (fixed now; day = unit, as `svs8.score`)
For each reading: kept side vs dropped side, z = difference of means over the day-clustered standard errors combined.
**IMPROVES** (a candidate gate): z >= 2.5 (four tries), kept side keeps 100+ puts, kept side mean above zero in every period with 10+ puts,
and kept side above the dropped side in at least 3 of the 4 periods. **LEAN**: z >= 1.5 and kept above dropped in at least 3 periods.
**SAME**: otherwise, kept side not below dropped. **WORSE**: kept side below dropped by z <= -1.5. **TOO FEW**: either side under 40 puts.
Also shown: per period and per year (2023, the losing year, named), SPY-down share of the hour on each side, the at-the-money put.

## Expectation, written first
SAME for most. DAY and VWAP have the best chance (a put on a weak day rather than a dip in a rising day, the failure seen on the slice), but the
filed regime split showed the falling-market edge is thin. Honest prior: at most one LEAN.

## What follows
IMPROVES: the gated put is written as a new form, then step 2 on open data (neighbour settings, slot split), then a forward paper check; any
reserved read only on the owner's word. LEAN: step 2 before anything else. Nothing improves: next try measures of the hour's speed and volume
(the size of the move into t against its usual size), rules first. Model V1 and the frozen put book are unchanged.

## Files
`pig_train2_v1.py` (one run; refuses if `pig_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~08:57 AEST, one run, `pig_result_v1.json`): SAME on all four; no reading improves the put
335 open-year puts, all priced, all with bars; all puts +5.87%, score 2.13 (as filed).
- DAY (below the open at t): kept 286 at +6.36% vs 49 at +3.03%, z 0.33. SAME.
- HOUR (below the close 60 minutes earlier): kept 219 at +5.04% vs 116 at +7.46%, z -0.39. SAME (the wrong way, under the bar).
- RANGE (lower half of the day's range): kept 283 at +6.30% vs 52 at +3.55%, z 0.29. SAME.
- VWAP (below the day's VWAP): kept 277 at +5.92% vs 58 at +5.63%, z 0.03. SAME.
2023, the losing year: DAY kept 40 at +0.4% vs 8 at -43.5%; the other three kept sides are negative in 2023 (-1.3 to -2.6%).

**Mechanism.** The RSI-down vote already picks weak hours: 85% of its puts are below the open, 84% in the lower half of the day's range, 83%
below VWAP. The gates mostly keep what the signal already holds and drop a small, noisy remainder, so they cannot separate the puts. (Correction, same minute: an earlier draft said the kept-back
failure happened inside weak hours too; that was not measured and will not be, the slice is not used.) A separating reading has to tell apart two kinds of weak hour (one that keeps falling and one that gets bought), not weak from strong.
Next, as written: the speed and volume of the fall into t against their usual size (a sharp, heavy fall vs a slow drift), rules first.
