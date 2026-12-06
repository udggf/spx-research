# PREREG 6 Dec 2026: the owner's entry scorecard (massive engulfing trigger + his context lines), weights from 2019-2020, one judged run on 2022-2025

Written before any number below is computed (the 2019-2020 numbers of the massive-engulfing screen are known; nothing about 2022-2025 for
this rule is). Owner: "well thats why we have scorecards" / "combining all those together".

## Candidates (trigger)
Every massive engulfing of `PREREG_2026-12-06_massive-engulfing-entry_v1.md` (1m bar j: opposite colour to bar j-1, body covers it, body
>= 2 x bar j-1's body), not stretched (1m, 5m, 15m z <= 1 on the trade's side), decisions 09:36-15:44, entry at the next open; 10 minutes
per day and side between candidates.

## Scorecard lines (binary, from candles completed at the decision; side +1 call, -1 put)
L1 volume spike: bar j volume >= 2 x the median of the 20 bars before.
L2 15m mid side: last completed 15m close on the trade's side of the 15m Bollinger mid (as the owner's V3 check).
L3 15m trend: the engine's 15m trend label equals the side.
L4 5m trend not against: the engine's 5m trend label is not the opposite of the side (owner: a rejection against the trend is a pause).
L5 band holds in trend (owner r04, as V1 of `PREREG_2026-12-06_owner-context-vetoes_v1.md`): 1 when that check does NOT fire.
L6 call: side = +1 (owner: calls are his main side).

## Weights (fitted on 2019-2020 only, then frozen)
For each line k: w_k = logit(first-touch share among 2019-2020 candidates with L_k = 1) - logit(share with L_k = 0), first touch at +-1 U as
`PREREG_2026-12-06_first-touch-direction_v1.md` (unresolved excluded). Lines are added, no interactions: score = sum of w_k x L_k. A line
with fewer than 100 candidates on either side gets weight 0. The cut for "top third" is the 2019-2020 score tercile. Weights, cut and the
script hash are written to `fr_out/scorecard_frozen.json` before 2022-2025 is read; the judged mode refuses to run without that file.

## Judged run (2022-01-10 to 2025-11-19, once)
Primary, all four must hold: (1) top-third candidates' first-touch share above 50% with a day-clustered 2.5% bound above 50%; (2) above 50%
in at least 3 of 2022, 2023, 2024, 2025; (3) above the bottom third on the paired per-day difference (bound above 0); (4) above random
minutes (20 per candidate, same day and side) on the paired per-day difference (bound above 0).
Shown: calls / puts in the top third; each line's 2022-2025 lift beside its 2019-2020 weight; the share by score decile; fixed 5 / 15-minute
moves; the top third's count per day.
- Known contamination, stated: the owner's L4 / L5 rules came partly from Replay Fifteen cases dated 2022-2025 (6 of about 970 sessions).
- A pass leads to forward paper days and the 2021 check; a fail is reported with the decile table and the next design.

## Amendment 1 (before the fit was run; owner: "momentum trade info, wick, reversal all added together 60%+")
Three lines added (same rules: binary, known at the decision, weight = logit lift on 2019-2020):
- L7 wick: bar j or bar j-1 has a wick on the trade's side (lower wick for a call, upper for a put) at least as long as its body.
- L8 momentum: the engine's 1m EMA 9 above its 1m EMA 20 at bar j for a call (below for a put).
- L9 reversal: over bars j-5 to j-1 price moved against the side by at least 0.5 U (for a call, close of j-1 at least 0.5 U below the close
  of j-6), so the engulfing marks a turn.
Shown in addition: the first-touch share of the top tenth by score (the owner expects 60%+ when everything is added together; this is reported,
not used as the pass rule).

## Amendment 2 (before any run; Qwen audit FIX FIRST, all six adopted)
The first-touch code is hashed into the freeze; the judged run is write-once (and the fit refuses once it exists); the random control is
built from the same resolved top-third candidates; the bottom-third and top-tenth cuts are frozen from 2019-2020 like the top-third cut; the
fit stops if score ties make the thirds overlap, and the realised shares are reported.

## Superseded before any result (6 Dec 2026)
Owner: "well no the trigger aint massive engulfing could be everything we discussed past two days". The fit of this version was started,
then stopped and its output deleted unread. Replaced by `PREREG_2026-12-06_entry-scorecard_v2.md`.
