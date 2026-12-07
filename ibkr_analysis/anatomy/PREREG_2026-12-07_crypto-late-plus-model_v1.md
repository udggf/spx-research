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
