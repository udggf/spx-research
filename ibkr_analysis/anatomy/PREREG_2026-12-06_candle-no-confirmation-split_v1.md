# PREREG 6 Dec 2026: candle entries with and without a confirming candle (a split of the entry-scorecard v2 candidates)

Owner, 6 Dec 2026: "take bullish engulfing: previously we waited for a second candle after it for confirmation. What if we don't wait, we just use the scorecard?"
Written before the split is computed. It is a DESCRIPTION of candidates already read once (`PREREG_2026-12-06_entry-scorecard_v2.md`: 2019-2020 fit, 2022-01-10 to
2025-11-19 judged). It cannot make a trading rule; it says whether the "don't wait" form looks better or worse, and whether either clears an option's cost.

## Facts about the existing candidates (from `fr_engine_train2_v1.py`, `fr_score_v2.py`)
- Every candidate is entered at the open of the bar after the signal bar m. Turn candidates (recovery / rejection) fire either ON the pattern candle (it closes in the
  upper / lower half with a wick >= body or engulfs the candle before) or one candle LATER when the next candle closes beyond it (follow-through, line s2 > 0).
- So: NO CONFIRMATION = turn candidates with s2 = 0, plus massive-engulfing candidates that are not engine candidates (entered right after the engulfing candle).
  CONFIRMED = turn candidates with s2 > 0. Pullback-hold and continuation candidates are not candle reversals; shown only as "other".
- Scorecard = the frozen v2 weights (`fr_out/scorecard2_frozen.json`), top third by its cut.

## Measures (both periods separately; morning = decision 09:36-11:30, the rest, and all day)
- Right-way share: first touch of +-1 U in the trade's direction (unresolved left out), with a day-clustered bootstrap 95% range.
- SPY move in the trade's direction 5 and 15 minutes after entry, basis points.
- NO CONFIRMATION minus CONFIRMED: day-paired difference of daily right-way shares (days with both), bootstrap bound.

## Reading (fixed now)
- "Not waiting is better" only if the morning difference is above 0 with its lower bound above 0 in BOTH periods. "Waiting is better" in the mirror case. Otherwise no
  difference shown.
- Either way, a form is worth an options test only if its 15-minute move is at least 4 bp (the measured cost of a same-day ATM option) in both periods.

## RESULT (6 Dec 2026; `candle_noconf_split_train2_v1.py`, train2 `fr_out/candle_noconf_split_v1.json`): no difference shown; nothing near the cost
- Morning (09:36-11:30), right-way share, no confirmation vs confirmed: 2019-20 48.8% vs 50.9% (paired -1.8 points, 95% -4.1 to +0.4); 2022-25 50.0% vs 50.1%
  (paired +0.1, -1.4 to +1.6). Scorecard top third: 2019-20 50.1% vs 52.3% (-3.1, -6.9 to +0.9); 2022-25 49.8% vs 50.4% (+1.6, -1.2 to +4.3).
- 15-minute SPY move in the trade's direction, morning, every group: -0.4 to +0.4 bp (cost to beat about 4 bp). Whole day the same: under 1 bp.
- Reading by the rule: neither "not waiting is better" nor "waiting is better"; no form reaches 4 bp. Dropping the confirmation candle neither helps nor hurts;
  the candle signs, with or without the scorecard, are a coin flip at the 1-U first touch on these years.
