# PREREG 7 Dec 2026: late-move signal plus the early model's agreement, on the windows the model never saw (owner: "Run")

Written and committed before the run. Research only: public Binance prices, the VPS's own logged model readings, Polymarket outcomes; nothing on the VPS changed.

## Sample
- BTC and ETH 15-minute windows from 16 Nov 2026 00:00 UTC (the first logged early-model reading; the model was trained to 13 Nov) to the last settled
  window. Windows without an early reading or without enough 1-second bars are dropped and counted.
- Outcome: the rebuilt NEW rule (end 60 s mean of Binance log mid >= the 60 s mean before t0; matched 431 of 432 real settlements) for every window, so old
  and new periods are judged the same way. For windows from 4 Dec 16:45 UTC the real settlement is shown beside it.

## Signal (as `PREREG_2026-12-07_crypto-newrule-wide-scan_v1.md`)
- H60 >= 3 bp in size; side = sign H60; late = (mid[t0-6] - mid[t0-16]) / H60 between 0.5 and 1.
- Model agrees: (early p - 0.5) has the same sign as H60 (the pilot's "with" lean gate).

## Lines
- PRIMARY: |H| >= 3 & late 0.5-1 & model agrees.
- Shown: late only (any model reading); late & model against; |H| >= 3 & model agrees (no late); |H| >= 3 alone.

## Reading (fixed now)
- Break-even 58.3% (the measured new-rule price 0.565 plus the fee).
- PASS if the PRIMARY win rate > 58.3% with a one-sided binomial p < 0.10; FAIL if <= 58.3%; otherwise UNCLEAR. About 100 trades are expected, so even a PASS
  is a small sample and only justifies paper.

## Expected, written first
- Model agreement adds a few points on top of late; PRIMARY around 60-63% on about 100 trades: UNCLEAR most likely.

## RESULT (7 Dec 2026): FAIL - at break-even, and the late-move edge did not show on these fresh weeks
Script `crypto_late_plus_model_v1.py` (VPS; outputs `~/late_plus_model_v1/`). 4,036 windows (16 Nov - 7 Dec), 172 without an early reading, 3,864 used.
Rebuilt outcome = real settlement on 431 of 432 new-period windows.
- PRIMARY (|H| >= 3, late 0.5-1, model agrees): 110 of 189 = 58.2% against 58.3% break-even (p 0.54). FAIL (equal to break-even, not above it).
  BTC 51/95, ETH 59/94; old period 94/153 (61%), new period 16/36 (44%).
- Late only: 57.0% of 395 - no better than |H| >= 3 alone (56.9% of 1,251). The wide scan's late-move family (59.4% in its Jul - Nov check) did not hold on
  these three weeks, which come after its history ended (14 Nov).
- Late & model against: 55.8% of 206.
- Model agrees (no late filter): 60.5% of 598 (p 0.14 against break-even), new period 61/105 (58%). The best line here, about 2 points over break-even,
  not significant.
- Against what was written first ("60-63%, UNCLEAR"): FAIL; the late filter, not the model, is what fell short.
- Next test: the model-agrees line on windows from 7 Dec on, scored from what the VPS already logs (the pilot's H, the early readings, public prints and
  outcomes), so no new process is needed; prereg before scoring, at least 300 trades (about two weeks).
