# Overnight summary, Sun 6 Dec 22:58 - Mon 7 Dec 2026 (AEST), updated 7 Dec 08:40

## Trading Model V1 (unchanged, on forward paper)
- F1 (dip-buy v2.0 day -> SPY call 16:01, sold 15:55 next day) + setup 1 (three lower closes, third day opens with a gap down -> call 16:01, sold 10:30 next morning).
  About 17 trade days a year. Recorders on train2: `fwd_f1_recorder_v1.py`, `fwd_s1_recorder_v1.py`.

## NEW tonight: one PASS, frozen; part 3 of Model V1 since 7 Dec morning (your word)
- Exhaustion Close Reversal (your playbook, setup 1): at 15:56 SPY closes in the bottom 15% of the day's range, below yesterday's low and >= 0.75% down
  (or the lowest close of 7 days), in an uptrend (or VIX > 28); no Fed / CPI / jobs next day. Buy the close, sell on a gap-up open or the first strong close.
- SPY 2016-25: 79 trades, 77% winners, +52.8 bp a trade (t 3.55), 7 of 8 years positive.
- SPX call expiring next day, bought 16:01: +23% a trade sold 09:36, +58% held to 15:55 (37 trades 2022-25).
- 49 of the 79 fall on days Model V1 does not trade: about 5.5 extra days a year (V1 17 -> about 22).
- Forward paper recorder `fwd_ecr_recorder_v1.py` runs on train2 from tonight.
- Goal check (information, days already seen; fractional contracts): $5,000 at 10% a trade, May 2022 - Nov 2025: Model V1 alone -> about $45k;
  V1 + exhaustion close -> about $107k, worst drop -33% both ways. Per year about x2 - x2.4 in 2024-25 (x4 in 2023). x10 a year showed only in 2023 at 20%+
  a trade, with drops near 60%. File: `INFO_2026-12-07_goal-case-v1-plus-ecr_v1.md`.

## Leads recorded beside V1 (not in it)
- 4-hour oversold (afternoon 4h bar below lower band with KDJ J < 0) -> `fwd_h4_recorder_v1.py`, from 8 Dec.
- Quarter-end rebalancing (SPY beat TLT by >= 5 points over the quarter -> next day +40 bp in 27 quarters 2010-25, t 2.65; weak since 2022; options lost 2022-25)
  -> `fwd_qe_recorder_v1.py`, from the 31 Dec 2026 quarter end.

## Tested tonight, all FAILED (rules written before each run, each reviewed)
- Capitulation scoreboard 5m / 15m (23,461 combinations): nothing passed discovery.
- VIX curve scoreboard: front-end spike + VVIX 71% in 2011-17, 53% vs 50% later.
- Cross-asset (HYG / TLT / GLD) and SPY option-flow scoreboards: nothing passed discovery.
- Research signal 1, late selloff -> close to next open: SPY -13 bp (other days +4); SPX call -7% a trade.
- Research signal 2, fade CPI / jobs morning with long gamma and VIX > 18: -9.6% a trade (15); all fades +0.4%.
- Fed afternoon, follow the first move after 14:00: -17.7% a trade (29). Fade it at the 14:30 press conference: +16% on 7 big days but -39% without the best 3.
- Gap down 0.30-0.85% in an uptrend, buy the open, sell 10:30: SPY -0.8 bp, 55% winners (claimed 64-88%); SPX call -15%.
- Earlier the same evening: QQQ setup-1 options failed (+12% but -6% without the best 3); DIA / IWM failed too (side session).
- Your playbook, setup 2 (gap-down fade at the open) = the gap-down test above: FAIL.
- Your playbook, setup 3 (10:30 outlier breakout): only 25 trades in 10 years, +6.4 bp (t 0.88), 44% winners; SPX same-day call -29% without the best 3. FAIL.
- Your playbook, ML meta-labeling stage 1 (LightGBM deciding which breakouts to take): out-of-sample AUC 0.536 against 0.60 needed, unstable by year. FAIL;
  no stage 2.

## What it says
- Every scheduled shock (CPI, jobs report, Fed) and every intraday chart / flow / fear combination we can measure is priced in at real option prices.
- What holds is slow, forced-flow or fear-dip behaviour at the daily scale (Model V1, the exhaustion close, the quarter-end lead), paid through the size of the
  next-day move.

## Next (named, not started)
- DECIDED 7 Dec morning: the exhaustion close is part 3 of Trading Model V1 (your word). Its option exit is not frozen; the 09:36 exit is reported until the review.
- QQQ / DIA / IWM setup-1 options (side session): all FAILED; nothing added.
- Month-end rebalancing (SPY beat TLT by >= 3 points in the month -> next day +26.5 bp, 59 cases, t 2.21): forward paper recorder `fwd_me_recorder_v1.py` now live (seen
  in these years, so forward only).
- DONE 7 Dec morning (your yes, US$0.0426 spent): the same days in the SPY contract with whole contracts (86 days; median call $204). $5,000 at 10% a trade ->
  $99,577 with all three parts (worst drop -28%; x3.68 in 2023, x2.15 in 2024, x1.94 in part 2025); parts 1 + 2 alone -> $40,124. Matches the SPX percentages.
