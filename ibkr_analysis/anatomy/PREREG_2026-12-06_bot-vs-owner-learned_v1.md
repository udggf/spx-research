# PREREG 6 Dec 2026: can a learned model call the moments better than the owner? (2019-2020, out-of-fold by day)

Written before any number below is computed. Owner, 6 Dec: "dont stop on improving model ... try what you can if the bot can learn those better
than i am". Reviews of 6 Dec: Carbon (continuous, threshold-free inputs) and Fable (head A: market from bars; expected 50-52%).

## Rows and label
- Every 5th minute from 09:40 to 15:30 on 2019-2020 sessions (bar m = 580, 585, ..., 930), both sides evaluated with his exits v1 (frozen
  `fr_hisexit_v1.py`, sha256 381946db4866cea5): y = result of a call minus result of a put at that minute (bp), i.e. which side his exits pay.
- Plus the 88 Blind 440 moments he has answered (their own minutes), labelled the same way, for the head-to-head.

## Inputs (continuous; volatility units; no thresholds; all from bars completed by the decision)
For windows of 5, 15, 30, 60 and 120 minutes: return in units of the day's 5m range U, path efficiency (net / sum of absolute 1m moves), position
in the window's high-low range, and the slope of 1m closes. Bollinger z and mid-band slope on 1m, 5m and 15m; distance to VWAP; distances to
prior-day high, low and close (in U); gap of the open vs prior close (in U); the last three 1m candles' body, upper and lower wick (in U); 1m
volume relative to the same clock minute over the previous 20 sessions; minutes since the open; the fair-read 5m and 15m trend labels (his rule,
strictly); U itself relative to its 20-day average.

## Model and validation
Gradient-boosted trees (sklearn HistGradientBoostingRegressor: depth 3, learning rate 0.05, 200 iterations, min 200 rows a leaf: set now, not
tuned) predicting y. 5-fold cross-validation with whole days kept together; every prediction used below is out of fold (a day's rows, including
his blind moments, are predicted by a model that never saw that day).
- Bot's side at a row = sign of its prediction. Bot result = his-exit result of that side.
- Primary: top fifth of rows by |prediction|: mean result above 0 with a day-clustered 2.5% bound above 0 and side skill ((own side - other
  side) / 2) above 0 with bound above 0, in 2019 and in 2020.
- Head-to-head (shown, 75 calls / puts so far): on his blind moments, the bot's side vs his side, both with his exits: mean, winners, and how
  often they agree.
- Controls: shuffled labels must give about 0; a cheat input (the next 3-minute move) must light up.
- A pass leads to a written plan for 2021 (owner's go). Expected, written first: top fifth +0 to +1 bp, side skill about 0 (Fable's 50-52%).

## Amendment 1 (before the run; Qwen audit)
Minutes too early for three prior candles are dropped (no wrap-around); "U relative to its 20-day average" compares the same clock minute; the
pass needs the day-clustered bound above 0 in each year separately (as written); a repeated blind chart counts once in the head-to-head.

## Result (6 Dec 2026 evening; `fr_learn_v1.py`, `fr_out/learn_2019_2020.json`; Qwen fixes, re-check RUN): FAIL (close, tiny)
35,429 rows on 499 days, out of fold by day. Top fifth by confidence: result +0.22 bp (bound -0.26; 2019 +0.04, 2020 +0.38); side skill +0.37 bp
(bound -0.06; 2019 +0.03, 2020 +0.68). All rows' side skill +0.13 bp (bound -0.01). Controls: shuffled labels about 0 (+0.07 side skill top
fifth); cheat input +9.2 bp side skill (the pipeline sees an edge when one exists).
Head-to-head on his 75 blind calls / puts (out of fold): his mean -2.7 bp (34 winners), the model +0.84 bp (38 winners), they agree on 67%;
always-call -1.3 bp, random side -0.6 bp. Small sample.
Reading: the model learns a sliver (about 0.4 bp a trade at best, a few cents of SPY in a hundred), not significant in either year and far
below what a same-day option needs; on his 75 moments it beat his calls, but 75 is too few to say it is better than him.
