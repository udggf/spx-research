# PREREG 6 Dec 2026: the owner's entry scorecard v2 (any of his signs opens a candidate; all lines scored; learned weights 2019-2020; one judged run 2022-2025)

Written before any number below is computed. Supersedes v1 (never run). Owner: "the trigger aint massive engulfing could be everything we
discussed past two days"; "entry 1 scorecard combining all those inputs"; earlier "model learn weight" (approved 5 Dec).

## Candidates (decision at the close of 1m bar m, side +1 call / -1 put, 09:36-15:44 New York)
A minute and side is a candidate when ANY of these fires: an engine candidate of the full read (`fr_out/cands.parquet`, engine
059c7ca342e2c470: recovery, rejection, pullback-hold or continuation, on 1m or 5m), or a massive engulfing (1m bar j opposite in colour to
j-1, body covering it, body >= 2 x j-1's body). Hard gate (owner: no entries when overbought / oversold): side x z <= 1 on the 1m, 5m and 15m
Bollinger bands, all three known. De-clustering: the first candidate per day and side, then nothing on that side for 10 minutes. Entry at
the open of m+1.

## Lines
- Engine signs (max over that minute's engine candidates on that side; 0 if none): s0 level, s1 wick, s2 follow-through, s3 engulfing, s4
  Bollinger mid reclaim, s5 key EMA / VWAP reclaim, s6 big candle on volume; verdict flags (recovery or rejection, pullback-hold,
  continuation); test count of the level (capped at 5, scaled 0-1).
- Owner lines of 6 Dec: massive engulfing (>= 2 x); volume spike (bar j volume >= 2 x the median of the 20 bars before); 15m mid side; 15m
  trend label = side; 5m trend label not against; lower / upper band holds in trend check NOT firing; call; wick on j or j-1 >= body on the
  trade's side; momentum (1m EMA 9 vs EMA 20 on the side); reversal (close j-1 vs close j-6 against the side by >= 0.5 U).

## Weights (2019-2020 only, then frozen)
L2-regularised logistic regression of "first touch at +-1 U goes the trade's way" (resolved candidates only; the rule and 1-second ties of
`PREREG_2026-12-06_first-touch-direction_v1.md`) on the lines (standardised on 2019-2020). The penalty is chosen from {0.01, 0.1, 1} by
5-fold cross-validation with whole days kept together (log-loss). Cuts on the predicted probability: top third, bottom third and top tenth
from 2019-2020. Frozen with the hashes of this script, the engine and the first-touch code; the judged run is write-once.

## Judged run (2022-01-10 to 2025-11-19, once). Primary, all must hold:
(1) top-third first-touch share above 50% with a day-clustered 2.5% bound above 50%; (2) above 50% in at least 3 of 2022-2025; (3) above
the bottom third, paired per day (bound above 0); (4) above 20 random minutes per candidate (same day and side), paired per day over the
resolved top-third candidates (bound above 0).
Shown: top tenth (the owner expects 60%+ when everything is combined); deciles; calls / puts; the weights; top-third count per day; fixed
5 / 15-minute moves; the 2019-2020 cross-validated share of the top third.
- Contamination stated: some lines came from Replay Fifteen cases dated 2022-2025 (6 of about 970 sessions) and the engine's cut-offs were
  set on 2019-2020; the full read's own judged trades were on 2022-2025 (a different rule).
- A pass leads to forward paper days and the 2021 check; a fail is reported with the decile table and the weights.

## Amendment 1 (before any run; Qwen audit FIX FIRST, all five adopted)
Days without a 1-second file or failing the unit check are listed and left out of both fit and judged run, not dropped silently; the fit is
write-once and the freeze carries the hash of `cands.parquet` and the days used; candidates start at 09:36 as written (the volume median
uses the bars available, up to 20); the cross-validation scales inside each fold; the random-control minutes are seeded per candidate.

## Result (6 Dec 2026 ~21:30 AEST; fit then one judged run; audits Qwen RUN after fixes, Kimi RUN): FAIL
Fit (2019-2020): 33,299 candidates (66.7 a day); the cross-validation chose the strongest penalty (C 0.01; log-loss 0.69358 vs 0.69360 and
0.69361: the lines carry almost nothing). Largest weights (per unit): band check not firing +0.21, massive engulfing +0.14, 5m trend not against
-0.09, call +0.08, pullback-hold -0.08, reversal +0.08; the rest under 0.07. Top third in sample 52.4%, cross-validated 50.8%.
Judged (2022-01-10 to 2025-11-19, 970 days, 64,195 candidates, no day excluded):
- Top third 50.6% (bound 49.7%; 2022 50.7, 2023 51.1, 2024 50.3, 2025 50.1). Fails (1). Years above 50%: 4 of 4.
- Top minus bottom third, paired per day: +1.1 points (bound -0.5). Fails (3).
- Top minus random minutes: +2.9 points (bound +2.2). Passes (4): candidate minutes beat random minutes, but the score does not rank them.
- Top tenth 50.7% (owner expected 60%+). Deciles 48.7%-51.0%, flat. Top-third calls 50.9%, puts 49.5%. Fixed moves +5 min +0.03 bp, +15 min -0.01 bp.
Reading: combining every line from the two days, weighted by the data, does not separate trades that go his way from those that do not;
the moments his signs fire are slightly better than random minutes (about 3 points), and the size of that is a few cents of SPY.
