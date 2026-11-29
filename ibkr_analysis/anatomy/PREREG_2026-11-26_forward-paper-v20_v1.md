# Forward paper: Dip-buy calls v2.0, all three triggers in one book

Filed 2026-11-26 00:08 AEST (clock-read), before the tracker's first run. Owner 26 Nov 2026: "All approved" (to: make the paper record
cover all three triggers; decide the paper account size).

## Why
The fear trigger (A) has had its own paper record since 20 Nov 2026 (`~/fwdF`). The deep (B) and ordinary (C) triggers were only
tracked through the older `~/fwdD` books, which use a different call (0.99 x, 21 days) and do not apply v2.0's order of triggers.
This book runs the strategy as it is written in `STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`. The older records keep running unchanged.

## Rules (fixed now; identical to the backtest of Parts AS / BA / BE)
- **One position at a time.** At each close the triggers are checked in the order A, B, C; the first that fires is the trade.
  No new entry on a day a trade is sold.
- **A fear:** 2-day RSI sum < 35 and VIX close >= 30. Call at round(1.05 x close), first Friday >= 30 days out. Sold at the close 5
  trading days later. 15% of the account in premium.
- **B deep:** v1.2 dip and (adjusted close below the 20-day Bollinger lower band, 2 sd, or the day's return <= -1.5 x the prior 20-day
  sd of returns), VIX < 30. Call at round(1.02 x close), first weekday >= 7 days out. Sold at the first close above the 5-day average,
  at most 10 trading days. 10% of the account.
- **C ordinary:** other v1.2 dips, VIX < 30. Call at round(1.00 x close), same expiry and exit as B. 5% of the account.
- v1.2 = RSI sum < 35, adjusted close above the 200-day average, fewer than 2 of EMA 20 / 60 / 120 / 250 broken that day, no EMA20 /
  EMA60 rejection in the last 6 days.
- **Tracker:** train2 `~/fwdV/fwd_v20_tracker_v1.py` (cron after the US close). Before its first run its signals were checked against
  the backtest's own trigger masks on 2014-2025 (result written below). No orders, no key.
- **Prices.** The tracker's premiums are formula estimates. **Real closing quotes** of each trade's own contract are recorded by
  `~/fwdQ/fwd_realquotes_v1.py` under the rules of `PREREG_2026-11-25_forward-paper-realquotes_v1.md`: the reviews read the real
  result where both quotes exist. If the exact strike or expiry is not listed, the nearest listed one is used (that plan's order).
- **Forward start:** 20 Nov 2026 (so the book starts with the open fear trade of that day, the same trade as `~/fwdF`).
  B and C can first fire after that trade is sold (30 Nov close).

## Paper account size (the owner's second approval)
- Paper account **$10,000**, sizes 15% / 10% / 5% (Part BA). The percent return of each trade does not depend on the account size
  and is what the reviews read.
- Beside it the record shows **whole contracts at the real ask** for that stake. Where the stake cannot buy one contract, the trade is
  still recorded (its percent result counts) and is marked "0 contracts at this size", so it is visible how often the size is too small.
  For reference a $5,000 account is half of every stake: the first fear contract cost $1,070, against a $750 stake.

## Reviews (fixed now)
- **A fear:** as its own plan: at >= 8 forward trades, kept if winners >= 55% and the mean is > 0. (Backtest: 74% winners, +47% a trade.)
- **B deep:** at >= 8 forward trades, kept if winners >= 50% and the mean is > 0. (Backtest: 62% winners, +45% a trade, carried by a
  few large trades, so the bar is on the mean.)
- **C ordinary:** at >= 15 forward trades, kept if the mean is > 0 and winners >= 55%. (Backtest: 62% winners, +10% a trade; it lost
  in 2014-19. It is the optional trigger: a failed review drops it without touching A and B.)
- No rule, strike, expiry or size is changed before a trigger's review. Each trade is only reported.
- Expected pace from the backtest: about 1.6 fear, 2.2 deep and 4.6 ordinary trades a year, so the first reviews are years away for A
  and B and about three years for C. The record is a slow confirmation, not a quick test.

Research record only; not advice.

## Amendment (26 Nov 2026 08:45 AEST): a shadow contract beside every trade (paper only, no stake)
Owner, 26 Nov: everything is on paper, and the v2.0 book holds all three triggers (fear, deep, ordinary) as before. Added beside each
trade, never changing the account: a call about 7% in the money (strike = round(0.93 x close), delta roughly 0.85-0.9), first Friday at
least 28 days out, same entry and exit days, same estimate method. It approximates the option selector's steadier pick (86% winners,
+15.9% a trade on 2020-25; `PREREG_2026-11-26_vol-forecast-tests_v1.md`). Reported as an observation; no verdict before the review.
Tracker backup: `~/fwdV/fwd_v20_tracker_v1.py.bak_20261126`. First shadow (fear trade of 20 Nov): the 642 call to 18 Dec, estimate
$58.90, marked +27.6% on 25 Nov (main call +54.6%).
