# PREREG 6 Dec 2026: the owner's read rebuilt the way the reviewers said (fair read v1), graded with his exits (screen 2019-2020)

Written before any number below is computed. Owner: "do it". Sources: his read (`research/OWNER_READ_2026-12-05_trend-levels-candle-story_v2.md`
with the 6 Dec addenda and answers), Fable's and Carbon's reviews of 6 Dec (`fable_out/FABLE_2026-12-06_adversarial-review.md`,
`research/CARBON_2026-12-06_adversarial-review.md`). It fixes the defects they found: flooded candidates, too many zones, the trend rule and its
daily reset, confirmation lag, de-clustering, the band check bug, contaminated controls, and grading by a clock instead of his exits.

## Building blocks (all causal; candles carry across days; nothing tuned on outcomes)
- 5m and 15m candles across sessions (completed only); U_tf = mean high-low range of the previous 20 completed candles of that timeframe.
- Swings (his section 10.1): zigzag on 5m and on 15m with minimum reversal U_tf, confirmed when price comes back by U_tf; carried across days.
- Trend (his section 2, strictly): up = last two confirmed swing lows not falling by more than 0.5 U_tf AND last swing high above the one before by
  more than 0.5 U_tf; down = mirror; else sideways.
- Floors (his section 3.1): a 5m candle whose low is the lowest of the 4 candles ending with it is a visit; it becomes a test when one of the next two
  candles closes above its close and above its low + tol (tol = 0.5 U5). A test joins a floor when within tol of the floor's first test and at least 3
  candles after its last test; a floor needs 2 tests; it is broken by a 5m close below its low - tol. Ceilings mirror. Built from today and the two
  previous sessions. Prior-day high, low and close are added as levels.
- Relevant zones (his "up to 5"): the 5 unbroken floors / ceilings / prior-day levels nearest to price.
- Bollinger 20, 2 on 1m, 5m, 15m and 1h closes (across days).

## Setups (decided at the close of 1-minute bar m; side +1 call, -1 put mirrored)
- S1 floor bounce: a 1m low in bars m-2..m inside a relevant floor (within tol), bar m green, closing above the previous close and not below the floor low - tol.
- S2 pullback-hold: 5m trend up; a red candle among the last 3 completed 5m candles; their lows all above the last confirmed 5m swing low; bar m green closing above the previous 1m high.
- S3 break: at a 5m close, that candle closes below a relevant floor's low - tol and the 5m trend is not up -> put (ceiling break -> call).
- S4 massive engulfing: bar m (1m) or the 5m candle closing at m is an engulfing in the side's colour with body >= 2 x the previous body, its low within tol of a relevant floor.
## Vetoes (his rules)
- Reversal setups (S1, S4) need neither the 5m nor the 15m trend against the side (a rejection is a reversal only when the bigger trend agrees).
- Not stretched: no call when the last completed 5m, 15m or 1h close is at or beyond its upper band (mirror for puts).
- Band holds in trend: no put when the 5m trend is up, a 1m low in m-2..m reached the lower 1m band and a bar from that one to m closed at or above the 1m mid (mirror).
- Gap down: on a day that opened below the prior-day low, a call needs the last completed 15m close above its mid band (mirror for gap up).
- Unclear trend at a 15m extreme: no trade when the 15m trend is sideways and the 15m close is beyond 0.8 of the way to an outer band.
## Trades and grading
- Entry at the open of m+1; one position at a time; re-entry allowed after the exit. Decisions 09:36-15:30.
- Exit and grade: his exits v1 (`fr_hisexit_v1.py`, frozen sha256 381946db4866cea5). Outcome: SPY bp in the trade's direction.
- Side skill at each entry moment: his side's result minus the average of the call and the put results at the same moment with the same exits
  (removes the exits' shape and the moment; Fable's "shuffled sides" benchmark). Always-call at the same moments also shown.
## Reading (2019-01-01 to 2020-12-31; decided now)
- Count first: fewer than 150 trades means it cannot see 3 bp; say so.
- Pass: mean bp > 0 with a day-clustered 2.5% bound > 0, side skill > 0 with its bound > 0, and both positive in 2019 and in 2020.
- Shown: each setup alone, calls / puts, trades per day, win share, median hold, what each veto removed.
- A pass leads to one judged run on 2021 with the owner's go; 2022-2025 is not used for this version. A fail is reported with the shown splits.
- Expected, written first: trades fall to a few a day; mean about 0 to +1 bp; side skill about 0; fail about 3 in 4.

## Amendment 1 (before the run; after a one-day smoke test on 12 Jun 2019 that showed 33 trades in the day; one trade's result was printed, no other outcome seen)
His read trades a level once per visit ("the third visit usually bounces"), so the setups were firing far too often. Added:
- A level is armed when price has been at least U5 away from it (above a floor's high + U5, below a ceiling's low - U5) since the last trade off it;
  S1 and S4 fire only on armed levels, and firing disarms every level it touched. Levels start disarmed when first seen.
- S2 fires once per pullback (once per confirmed 5m swing low / high).
- S3 fires once per broken level.
Everything else is unchanged.

## Amendment 2 (before the run; Qwen audit)
- Adopted: the prior-day level's key includes its side, so a level armed as a ceiling is not used as a floor; the decision window is 09:36-15:30
  exactly (bar 576 to bar 930); small-group guard in the statistics.
- Clarified, not changed: the trend veto applies to reversal setups only (S1, S4); a signal that is also a pullback-hold (S2) or a break (S3)
  is a trend setup and is not vetoed by it, as the prereg's setup list implies. "Once per pullback" is applied within a session (days are run
  separately); a pullback to the same swing on a later session counts as a new episode.

## Amendment 3 (before the run; Kimi audit FIX FIRST, all three adopted)
Levels arm and disarm on every bar from the open, also while a trade is open, and S1 / S4 need the level armed before the touch window;
when a call and a put both clear their vetoes at the same minute, no trade is taken (his "if they contradict, wait"); a pullback is identified
by its confirmed swing, not its price.

## Result (6 Dec 2026 evening; `fr_fair_v1.py`, `fr_out/fair_v1_2019_2020.json`; audits Qwen RUN after fixes, Kimi fixes adopted, Qwen re-check RUN): FAIL
499 days; 33,335 signals, 27,806 vetoed (trend 16,677, gap 8,734, stretch 6,052, unclear 15m 3,947, band holds 52, conflict 26); 5,529 trades
(11.1 a day; median hold 4 minutes). With his exits: mean -0.15 bp (bound -0.51; 2019 0.00, 2020 -0.31), win 53%. Side skill -0.06 bp (bound
-0.35). Always-call at the same moments +0.01 bp. Calls -0.04, puts -0.29. By setup: floor bounce (S1) +0.03 bp (2,945), pullback-hold (S2)
+0.10 (1,480), break (S3) -1.28 (435), massive engulfing alone (S4) +1.68 (44), S1+S4 -1.13 (321).
Reading: built the way the reviewers said, with his exits, the read still has no direction on these years; the setups that fire most are flat.
