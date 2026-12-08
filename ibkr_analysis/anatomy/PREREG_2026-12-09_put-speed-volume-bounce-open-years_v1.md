# PREREG: the put candidate split by the speed, volume and bounce of the fall into the signal, open years only (v1)

Written 9 Dec 2026 ~09:00 AEST, before any of these readings is computed. Follows `PREREG_2026-12-09_put-in-hour-gates-open-years_v1.md`
(SAME 4/4: the RSI-down vote already picks weak hours, so a gate must tell apart two kinds of weak hour). Owner's terms of 9 Dec: a reading
of the hour itself; found on open years only; the 18 kept-back puts are not loaded or used; 2021 untouched.

## Rows, bars, timing: exactly as in `pig_train2_v1.py`
335 filed open-year puts (`rdp_trades_v1.csv`, `ITM_at0`); bars `hen.bars_of`, closes and volume only, bars stamped m <= t; the "usual size"
uses the 20 previous sessions in the same bar file that have the needed bars (no day after the signal day).

## Readings (3 tries; each split at its median WITHIN each period, so both sides hold about half and no threshold is chosen)
1. SPEED: fall into t = -(close t / close t-60 - 1), over the median of |close t / close t-60 - 1| at the same clock time on the 20 previous
   sessions. Kept: above the period median (a sharp fall). Note written first: the busy-hour gate already needs a large 60-minute move, so
   this split may be weak.
2. VOLUME: volume of bars t-59..t over the median of the same window on the 20 previous sessions. Kept: above the period median (heavy).
3. BOUNCE: (close t - lowest close of t-14..t) / (highest - lowest close of t-59..t). Kept: below the period median (no bounce from the
   low yet). The idea: a fall already being bought shows a lift off its low before the signal.

## Words (as `pig`, the bar raised for 3 tries instead of 4)
Kept vs dropped, z on day-clustered errors (`svs8.score`). **IMPROVES**: z >= 2.4, kept side 100+ puts, kept mean above zero in every
period with 10+ puts, kept above dropped in at least 3 of 4 periods. **LEAN**: z >= 1.5 and kept above dropped in 3+ periods.
**WORSE**: z <= -1.5 (the other side is then named as the better one, as a lead only). **SAME** otherwise. **TOO FEW**: a side under 40.
Also shown: per period, per year (2023 named), SPY-down share each side, at-the-money put.

## Expectation, written first
BOUNCE has the best chance, SPEED the least (squeezed by the busy gate). Honest prior: SAME on all three, at most one LEAN.

## What follows
IMPROVES or LEAN: step 2 on open data (other split points: thirds; 30-minute windows; slot split), rules first; nothing reserved without
the owner's word. Nothing: the put's in-hour readings are closed for these families, and the next try is the market around the hour
(QQQ / IWM / bonds moving with SPY at t, i.e. a broad sell-off vs a SPY-only dip), rules first.

## Files
`psv_train2_v1.py` (one run; refuses if `psv_result_v1.json` exists; result read-only).
