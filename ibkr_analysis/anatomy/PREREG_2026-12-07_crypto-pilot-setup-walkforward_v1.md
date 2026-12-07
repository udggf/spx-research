# PREREG 7 Dec 2026: the old pilot's setup (head start + model agrees) under the NEW rule, on the model's walk-forward months (owner: "just apply what the new rule asks and compute")

Written and committed before the join is run. Research only; nothing on the VPS changed.

## Data
- Model readings: the walk-forward predictions of the v3 model's four members (`ctouch/out/opt_v3/preds_15m_{h,slow,d3,mx}_t4p.parquet` from
  `D:\archive_train\ctouch.tar.gz`): each month predicted by members trained only on earlier months. p = the mean of the four (as the model's own meta).
  Months 1 Jun - 13 Nov 2026. Caveat: these predictions were also used to choose the members, so they are near, not fully, out of sample.
- Head start H60 and the NEW-rule outcome: the rebuilt windows of `PREREG_2026-12-07_crypto-newrule-wide-scan_v1.md` (Binance 1-second mids; the rebuild
  matched 431 of 432 real settlements).

## Rule (the pilot's setup)
- BTC and ETH; |H60| >= 3 bp; side = sign H60; trade only when (p - 0.5) has the same sign (model agrees).
- Shown: model against; H alone; and model agrees split Jun - Aug / Sep - Nov and by coin.

## Reading (fixed now)
- Break-even 58.3% (the measured new-rule price 0.565 plus the fee).
- PASS if the win rate > 58.3% with a one-sided binomial p < 0.01 AND above 58.3% for BTC, for ETH, and in both halves. FAIL if <= 58.3%. Otherwise UNCLEAR.
- A PASS means the old pilot, with only its rule-wording check updated, is worth switching back on, small, on the owner's word.

## Expected, written first
- About 60% (as the 16 Nov - 7 Dec line, 60.5% of 598): UNCLEAR or a narrow PASS.
