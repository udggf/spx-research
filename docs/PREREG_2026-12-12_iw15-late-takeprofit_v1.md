# PREREG 2026-12-12 (~04:35 UTC) - late take-profit at ~98-99c in the last minute (owner's idea) - market-level calibration check, v1

Owner: "1m before sometimes it already reached 100c ... why wait till window end, last minute could be a monster, especially if volatility is high and thin edge".
Prior test (PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md): take-profit at 0.80-0.95 LOWERED total and Sharpe; own side >= 0.90 won 97.6%. Not tested: >= 0.97 BIDS
in the last minute, by volatility. Settlement = mean of the last 60 s (TWAP), so at t0+840 nothing is locked and at t0+870 half is.
## Data (written before computing)
Our recordings 11 Dec 14:00-22:45 UTC (`rec/quotes_20261211.parquet`, real bids, 140 markets x 2 tokens), outcomes `rec/outcomes_v1.parquet`. Not a judge day.
12 Dec recordings: same check added to tonight's job (reported).
## Check (program `iw15_late_tp_v1.py`)
For every market and token, at n = t0 + 840 and t0 + 870: if the token's best BID >= 0.97, record (bid, won). Group bid bands 0.97-0.98 / 0.98-0.99 / >= 0.99, and by
volatility = range (max - min) of that token's mid over [n - 120, n) (high = top half of all such cases).
Selling pays only if won% < bid - fee (fee 0.01 x b(1-b), BTC 0.05). Report won% vs mean bid, and the gain per share of selling = bid - fee - won.
## Reading
"Worth a live test" only if selling gains >= +0.5c a share in some band at n = t0+840 or 870 with >= 30 cases AND it is not explained by one market.
Otherwise: hold to settlement stands (as on 7 Dec). Nothing changes live from this run either way.

## RESULT 11 Dec (12 Dec ~04:37 UTC): hold to settlement stands
60 s before the end: 110 cases (bid >= 0.97, ~30 markets), won 100%; selling would give -2.67c (0.97-0.98, n 8), -1.03c (0.98-0.99, n 37), -0.24c (>= 0.99, n 65) a share.
30 s before: 123 cases, won 100%; selling -1.02c / -0.11c. High-volatility half: also 100% won (57 cases at 60 s). No late reversal from >= 0.97 on 11 Dec.
Not "worth a live test" by the rule (no band gains). 12 Dec added to tonight's job (reported). One afternoon only - stated.

## ADDENDUM 1 (12 Dec ~04:40 UTC, owner: "what about 2-3 minutes before", before computing): add n = t0 + 720 (180 s) and t0 + 780 (120 s)
Same check, same reading rule, also the 0.95-0.97 band at these earlier times. 11 Dec now; 12 Dec in tonight's job.

## ADDENDUM 2 (12 Dec ~04:43 UTC, owner: "2-5 minute", before computing): add n = t0 + 600 (300 s) and t0 + 660 (240 s). Same rule; 0.95 band kept.
(Note: the program's "losers" line lists every loser with bid >= 0.95, its label says 0.97 - label only.)

## RESULT 11 Dec with addenda (12 Dec ~04:44 UTC) - hold to settlement stands; one thin exception, not actionable
| before end | cases (bid >= 0.95) | won | selling vs holding |
|---|---|---|---|
| 300 s | 41 | 100% | -0.8 to -3.9c |
| 240 s | 51 | 100% | -0.6 to -4.0c |
| 180 s | 68 | 100% | -0.5 to -4.1c |
| 120 s | 82 | 0.97+: 100%; 0.95-0.97: 87.5% (2 losers of 16) | 0.97+: -0.4 to -2.2c; **0.95-0.97: +8.4c** |
| 60 s | 112 | 0.97+: 100%; 0.95-0.97: 83% (1 of 6) | 0.97+: -0.2 to -2.2c; **0.95-0.97: +13.1c** |
| 30 s | 123 | 100% | -0.1 to -1.0c |
The only reversals: SOL Down at 0.96 (120 s) and XRP Up at 0.95 (120 s and 60 s), both high-volatility. 16 and 6 cases from 2 markets: below the 30-case rule
and explained by one or two markets -> not "worth a live test". 12 Dec repeats this tonight (all six times).
