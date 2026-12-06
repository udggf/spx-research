# PREREG 6 Dec 2026: learned model v2, adding 1-second order flow (2019-2020, out of fold by day)

Written before any number below is computed. Variant 2 of `PREREG_2026-12-06_bot-vs-owner-learned_v1.md` (v1: top fifth side skill +0.37 bp,
n.s.). Owner: "dont stop on improving model". Carbon's design (6 Dec) noted that 1-second data had only been used for labels, never as an input.
Variants tried on 2019-2020 so far for this model: 2 (this one included).

## Same rows, label, model, folds, controls and pass rule as v1. Added inputs (from 1-second bars of the seconds up to the decision; strays dropped as before)
- imb60, imb300: tick-rule signed volume (sign of the change of each second's close times its volume) over the last 60 / 300 seconds, divided by
  the volume in that window.
- hlo60, hlo300: (second of the window's highest close - second of its lowest close) / window length (+ = the low came first).
- act60: log of the number of priced seconds in the last 60 seconds over the average per minute in the last 30 minutes.
- rv300: standard deviation of 1-second close changes over the last 300 seconds, in units of U.
Missing 1-second data for a row sets these to 0 and a flag sec_ok = 0.
