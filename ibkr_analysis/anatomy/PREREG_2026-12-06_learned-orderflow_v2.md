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

## Result (6 Dec 2026 evening; Qwen fixes; `fr_out/learn_v2_2019_2020.json`): FAIL on the per-year rule, the strongest sliver so far
Top fifth: result +0.21 bp (bound -0.29); side skill +0.47 bp (pooled bound +0.01; 2019 +0.07, bound -0.30; 2020 +0.80, bound -0.01). All rows
side skill +0.09 bp. Shuffled labels about 0; cheat +9.9 bp. Head-to-head on his 75 blind calls / puts: the model +1.6 bp a trade (34 winners) vs
his -2.7 bp (34 winners); they agree on 64%.
Reading: order flow lifts the model's sliver from +0.37 to +0.47 bp (top fifth), still not shown in 2019 on its own and about a hundredth of a
percent of SPY: far below what a same-day option needs. No more variants on 2019-2020 for this model (2 tried); next steps go to the owner.
