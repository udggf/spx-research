# PREREG 2026-11-28: the copy bot on the owner's 8 must-haves only (v1)

Filed 2026-11-28 21:26 AEST (Python zoneinfo clock), before any result. Owner chose "fewer, sharper measurements" and picked 8 must-haves;
then clarification 8 ("would not enter when overbought ... would hold unless a reversal on another timeframe"). Laptop only.

## The 16 inputs (signed: + = bullish), all known at the decision, from the chart reader of PREREG_2026-11-28_chart-reader-bot_v1
1. 4h / D sets the side: `htf_band` = 4h + D band position; `htf_slope` = 4h + D middle-line slope.
2. 1m / 5m middle line: `m1_band`, `m5_band`; `mid_state` = (1m failed-retest up - down, as v2 rules) + (5m reclaimed - lost the middle line).
3. Confirming candle: `body1`, `body5` = last 1m / 5m candle body / range (signed).
4. Earlier high / low: `brk` = (5m + 15m) broke an earlier pivot high minus low; `lvl` = 15m within 0.5 ATR of support minus within 0.5 ATR of resistance.
5. Not stretched: `n_up_str`, `n_dn_str` (timeframes beyond +-0.8 of the band).
6. 1h flip: `flip` = 1h turned up from a low minus turned down from a high (v2 rules).
7. Gap / open: `gap` = today's open vs yesterday's close (%); `since_open` = (last close - today's open) / 15m ATR.
8. Clear trend: `trend` = swing structure 1m + 15m + 1h (-6..+6); `trend_abs` = |trend|.

## Models
- **Learned:** the v1 logistic (L2 1.0), one-vs-rest 3-class.
- **Learned + his entry gate (clarification 8):** a Buy becomes Hold if 1m or 5m band position >= +1.0 (chasing up); a Sell becomes Hold if
  1m or 5m <= -1.0.

## Tests
- **A. Direction, 470 examples, same 10 day-grouped folds:** v1 63.8% vs must-haves. **Pass >= 68.8%.**
- **B. 96 full-screen moments, 3-class leave-one-out (labels as clicked):** v1 + rules kappa +0.249 (chart-reader run) vs must-haves, with and
  without the gate. **Pass: kappa >= +0.338.** Bootstrap 90% interval.
- **C. Money (report only):** the B bot's Buy / Sell calls, real option quotes, fixed 60, vs random direction (10,000); with and without the gate.
- Report the learned weights in plain words (which must-haves matter for his buys vs sells).

## Limits
96 / 470 labels; 16 inputs is within what they can support. A pass is a lead for the 35 unanswered SPX desk moments, frozen before he answers them.

## RESULT (2026-11-28 ~21:35 AEST; `must_haves_bot_v1.py` -> `.out`, `must_haves_bot_v1_96.csv`)
- A (470): v1 63.8% | must-haves 62.3% (desk subset 58.2 -> 66.3%). **FAIL** (bar 68.8%).
- B (96): must-haves kappa +0.206 (90% +0.10..+0.31); + no-chase gate +0.162. **FAIL** (bar +0.338; v1 + rules +0.249). The bot buys too often (74 of 96).
  Only 9 of his 72 Buy / Sell clicks chased a stretch, so the gate mostly blocked calls he did make.
- C: fixed 60 -3.2% a trade (85 calls; beats 80% of random). With gate -3.2% (72).
- His buys sit LOWER in the 4h / D bands than his sells (htf_band -0.25 sd): 4h / D "sets the side" by mean reversion as often as by trend.
Owner, during the run (clarification 9): "4h / daily sets the side isn't always true, it depends also on the candle shape ... small body and long
tail ... whether it opened lower pushing up or the other way." Descriptive check afterwards (not a test), forming candle -> his calls:
470 set, D "opened lower, now green" 40 buy / 25 sell, "opened higher, now red" 40 / 57, long lower tail 42 / 28; 96 full-screen, D long lower
tail 9 buy / 1 hold / 2 sell, long upper tail 1 / 2 / 4. The shape shows in his calls, but only ~1 moment in 4 has a clear shape.

## CORRECTION - NaN-bid fix (28 Nov ~22:15 AEST, bug found by Antigravity: a missing bid now counts as $0; old outputs kept as *.pre_nanfix.out):
Test C: -3.2% -> -5.4% (87 calls, beats 43% of random); with gate -4.6%. Verdict unchanged.
