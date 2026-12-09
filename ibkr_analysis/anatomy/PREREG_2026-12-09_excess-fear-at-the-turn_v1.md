# PREREG: EXCESS fear at a down-turn (option prices rising beyond the usual for that size of fall) (v1)

Written 9 Dec 2026 ~13:20 AEST, before any number of this reading. Owner, 9 Dec: "Go", after `fat` (fear rising: SAME; options get
dearer on 75% of falls, so the plain reading repeats "it fell"). Same rows, quotes, stamps and labels as
`PREREG_2026-12-09_fear-at-the-turn_v1.md`; one reading; nothing fitted on outcomes.

## The reading
For each row (down-turn or falling hour) with a reading: FEAR = v(t)/v(t-15) - 1 exactly as `fat`; FALL = level(t)/level(t-15) - 1
(the parity level of the same stamps). Usual fear for a fall: an ordinary least-squares line FEAR = a + b x FALL fitted on the 200 most
recent EARLIER rows (strictly earlier days, any kind, from the same quote files; fewer than 200 = no reading). EXCESS = FEAR - (a + b x
FALL). Split at zero: EXCESS > 0 (more fear than that fall usually brings) vs <= 0. The line uses fear and fall only, never labels.

## Words (as `fat`)
**PASS**: EXCESS > 0 ends lower 58%+ pooled, beats the other side by 5+ points in every span, z >= 2.5. **LEAN**: +5 points pooled,
z >= 1.5, ahead in 2 of 3 spans. **WORSE**: z <= -1.5 (excess fear = the fall gets bought). **SAME** otherwise. Down-turns main;
falling hours beside. Also shown: spans, years, C-type / R-type, the median slope b by span (a check that the line is sensible: b < 0).

## Expectation, written first
SAME. A lead in either direction would be a surprise; WORSE is as likely as LEAN (panic often marks the low).

## What follows
PASS / LEAN: the reading as a gate on the put hours, rules first. WORSE: the reverse as its own lead, rules first. SAME: the option
quotes we hold do not call the end of the hour; options closed as an input for this question until volume data (who trades) exists.

## Files
`xfa_train2_v1.py` (one run; refuses if `xfa_result_v1.json` exists; result read-only).
