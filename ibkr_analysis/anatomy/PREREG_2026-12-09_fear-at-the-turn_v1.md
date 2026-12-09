# PREREG: one reading from the option market at a down-turn: is fear rising? (v1)

Written 9 Dec 2026 ~13:00 AEST, before any number of this reading. Owner, 9 Dec: "Build, I am trying to keep it easy without
introducing too many things but open to what you think". After `dkm` FAILED (779 chart inputs, judged AUC 0.527): the charts do not hold
whether a falling hour gets bought. One new input from outside the chart, nothing fitted.

## Rows
The labelled down-turns and falling hours of `lbl_labels_v1.csv` (rule v2: kept = close t+60 below close t), on days that have same-day
SPY option quotes on train2 (`~/mm/in/opra_0dte`) inside the spans of the reviewed option runs (`svs5.SPAN`: 2017-18 expiry days only,
2019-20, 10 Jan 2022 - 29 Dec 2023). 2021 never loaded. Half days out.

## The reading (one number per turn, from quotes stamped at or before t)
At stamps t-15 and t (`ts_recv` minute, as `sfi.load`): the level from put-call parity (`sfo.level`), the whole-dollar strike nearest it,
straddle = call mid + put mid there (`sfo.valid` quotes). Implied size v = straddle / (level x sqrt(minutes left to 16:00)).
FEAR = v(t) / v(t-15) - 1: above zero = options got dearer than the move and the clock explain (fear rising).
Split at zero (no threshold chosen): RISING (> 0) vs NOT (<= 0).

## Reading of the result (labels: share that ended the hour lower)
Spans: 2017-18, 2019-20, 2022-23. Day-clustered z for RISING minus NOT.
**PASS**: RISING ends lower 58%+ pooled, beats NOT by 5+ points in every span, z >= 2.5. **LEAN**: RISING beats NOT by 5+ points pooled,
z >= 1.5, ahead in 2 of 3 spans. **WORSE**: RISING below NOT by z <= -1.5 (fear rising = the fall gets bought: a lead the other way).
**SAME** otherwise. Down-turns are the main rows; falling hours beside, same words. Also shown: C-type / R-type, per year, counts.

## Expectation, written first
SAME. Fear rising on a fall is common and often marks the low (option buyers late), so the sign could even be WORSE. Honest prior: no PASS.

## What follows
PASS or LEAN: the same reading on the put hours (a gate for the put candidate), rules first, then forward on the chain recorder.
WORSE: the opposite side as a lead (fear rising = do not buy the put), its own rules. SAME: the option market's size of fear does not
call the end of the hour; next would be who is trading (put vs call volume at the turn), which the quote files do not hold.

## Files
`fat_train2_v1.py` (one run; refuses if `fat_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026 ~13:15 AEST, one run, `fat_result_v1.json`): SAME
4,620 labelled rows on quote days (5 without a reading). Down-turns: fear RISING at 75% of them; RISING ended the hour lower 47.2%
(1,802) vs NOT 45.8% (594), gap +1.4 points, z 0.56. Spans: 2017-18 +7.8, 2019-20 -11.2 (z -2.34), 2022-23 +4.2. Years swing from
2018 +15.3 to 2020 -20.6. Falling hours: 47.6% vs 46.5%, z 0.5; 2017-18 the other way (-10.9). C-type and R-type alike (+2.1 / +1.1).
**Mechanism.** Options get dearer on almost every fall (the usual link between a falling market and option prices), so "fear rising"
mostly repeats "it fell" and splits off only the quiet quarter; and which side wins flips with the year. The size of fear at the turn
does not call the end of the hour.
Next (one reading, same rows): EXCESS fear, i.e. the option price rise beyond what that size of fall normally brings (fear against its
usual amount per 0.1% of fall, from earlier days only), rules first. If that is SAME too, the option quotes we hold say nothing about the
end of the hour, and the next input is who trades (put vs call volume), which our quote files do not hold.
