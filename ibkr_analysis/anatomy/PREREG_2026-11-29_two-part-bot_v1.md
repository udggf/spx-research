# PREREG 2026-11-29: two-part copy bot TP1 = side bot + timing bot (v1)

Filed 2026-11-29 16:05 AEST (Python zoneinfo clock), before any code was run. Owner: "i want copy bot to be good" ... "go" (two-part design,
EMA stack added, A100 chart reader later). This is step 1, the simple baseline the chart reader must beat. Laptop only; the real-trade file is
read only through the existing 470-set loader (date, entry minute, direction). Frozen bots, s045-s079 and Bot Check answers are not trained on.

## Why
Nearly all of the bot's misses are about WHEN (trade now or wait), not which side (80% same side when both trade). v3 learns both from 120
answers. The timing decision can also be learned from his real trading record: his real US-hours entries are "now" moments, and the minutes
in between, inside his active trading windows, are "wait" moments.

## Inputs (38): v3's 22 + 16 new
- EMA stack (8 / 20 / 60 / 120 / 250, close-based, no adjust): stack order on 1m, 5m, 15m, 1h, D (sum of signs of neighbouring pairs, -4..+4).
- On 1m, 5m, 15m: hold / reject of the EMA nearest the last close (+1 if a low of the last 3 finished candles came within 0.15 ATR of it or
  below it and the close is above; -1 mirror; else 0), and the distance of the close to it in ATRs (clipped to +-5).
- Daily: distance of the price to the daily EMA 60 in daily ATRs.
- Candle shape of the last finished 1m and 5m candle: signed body / range, (lower tail - upper tail) / range.

## Models (both class-balanced logistic regression, L2 = 1.0, 800 steps)
- **Side:** buy vs sell. Labels: his desk Buy / Sell answers (replay desk m000-m119, SPX desk s000-s044, teach-back t000-t029) + the direction
  of his real US-hours entries.
- **Timing:** trade vs wait, with one extra input `is_desk`. Labels: desk Buy / Sell = trade, Hold = wait; real entries = trade; wait =
  5-minute grid inside [first entry - 30, last entry + 30] of each real-trading day (10:00-15:50), minus minutes within 10 of any entry.
- **Call:** wait if P(trade) is below a threshold, else the side bot's side. The threshold is set on the training desk moments only, so that
  the bot's wait share equals his hold share there.

## Tests (fixed now)
1. **Primary: the 96** (m069-m119 + s000-s044), the set v3 scored kappa +0.286 on (+0.317 unedited 90). Leave-one-out: for each moment,
   both models are trained on everything except that moment and every label on its date. Report kappa (all 96 / unedited 90), the call mix,
   and same side where both trade.
2. **Bot Check 40** (never trained on): train on everything, call the 40, kappa against his answers (b007 as Hold). Compare with v3's kappa
   there; anchoring favours v3, because he saw v3's call first.
3. Diagnostics (not pass conditions): timing AUC on held-out real-trade days (5 folds by day); side accuracy on held-out real entries.
- **Pass:** kappa on the 96 >= +0.336 (v3 + 0.05, above Antigravity's +0.325) AND kappa on Bot Check 40 >= v3's there.
- Frozen as TP1 whatever it shows (`FROZEN_2026-11-29_bot-tp1.json`), unless a real bug (crash, or one call > 85% of the time).

## RESULT (2026-11-29 ~16:40 AEST; bot_tp1_two_part_v1.py -> .out; frozen FROZEN_2026-11-29_bot-tp1.json)
- Test 1, the 96: kappa +0.208 (unedited 90 +0.244), WORSE than v3 (+0.286 / +0.317). Calls [40, 30, 26] vs his [40, 24, 32]; same side 76%.
- Test 2, Bot Check 40: +0.373 vs v3 +0.736 (anchored to v3). TP1 called 22 sells against his 11.
- Diagnostics on held-out real-trade days: **timing AUC 0.529** (0.47-0.55 by fold): the minute he enters is barely visible in these chart
  inputs. Side accuracy 63.7% against a 53.0% buy share: the side of his real entries IS partly readable from the charts.
- **FAIL.** The real-trade "wait" minutes did not teach timing: either his timing depends on things not in the candles (option prices, news,
  when he was watching), or "no trade" minutes are mostly not real waits. The side part is the useful piece.
