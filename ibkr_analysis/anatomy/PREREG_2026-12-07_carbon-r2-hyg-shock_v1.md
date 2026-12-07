# PREREG 7 Dec 2026: Carbon round 2, intraday idea: a large HYG 5-minute bar against SPY in fast markets, share stage

Source and record check: `research/CARBON_2026-12-07_round2-ideas.md` (nearest test: cycle 21, HYG's last 30 minutes, nothing). Free: SPY and HYG 1-minute bars
held from Nov 2018. Written and committed before any number.

## Rule (Carbon's, fixed now)
- 5-minute bars on the clock (09:31-09:35 is the first). At the close of a bar ending 10:05 to 14:45 ET:
  1. Fast market: SPY's 30-minute range (highest high less lowest low of the last 6 bars, over the last close) is above the 90th percentile of the same bar on
     the previous 60 sessions (no window crosses the reserved gap).
  2. Shock: HYG's 5-minute return is <= -0.20% while SPY's 5-minute return is >= 0 (sell SPY), or HYG >= +0.20% while SPY <= 0 (buy SPY).
- Entry: the open of the next 1-minute bar. Exit: the close 60 minutes later (12 bars). One trade at a time.
- Data: 20 Nov 2018 - 19 Nov 2025, reserved rows dropped, sessions both funds have; missing minutes carry the last price.

## Reading (fixed now; no "without the best N" bar)
- Unit: cents on SPY at $680 (1 bp = 6.8 cents). The record's cost wall is about 12 cents for an intraday option trade.
- **FOUND (share stage):** at least 15 trades a year, mean signed move >= +20 cents, t >= 2.5, right >= 53.5%, positive in >= 60% of the years with >= 5 trades.
  Only then an option-quote stage (paid: the owner's yes first).
- NOT FOUND: closed, and with cycle 21 the HYG-leads-SPY line is closed at 5 minutes.
- Carbon's own falsifier, reported: if SPY had already moved in HYG's direction over the 30 minutes before the shock, HYG is catching up (stale), not leading.
- Full profile (information): holds 5 / 10 / 15 / 30 / 60 / 90 minutes; thresholds 0.10 / 0.15 / 0.20 / 0.25%; the same rule in slow markets (range at or below
  the median) and with no speed gate; the shock without the "SPY flat or against" condition.

## Expected, written first
- Far fewer than 20 trades a year outside March 2020 (a 0.20% HYG bar is rare). NOT FOUND about five in six.

## Amendment 1 (independent review of `hygs_train2_v1.py`, before any number)
- Unit error fixed: 1 bp of SPY at $680 is 6.8 cents (the script had 0.068, which would have made FOUND unreachable and every cent figure 100 times too small).
- The "30 minutes before the shock" figure at the 10:05 bar wrapped to the day's last bar; it now starts at the 09:30 open. It is information only.
- t in the FOUND bar is per trade; the t on day means is printed beside it. "Without March 2020" leaves out 24 Feb - 30 Apr 2020.
- Bar arithmetic, the trigger, the speed gate (previous 60 sessions, no bridge) and one-trade-at-a-time were found correct.

## RESULT (7 Dec 2026, after Amendment 1; train2 `cid/hygs_result_v1.json`): NOT FOUND
- Window 25 Feb 2019 - 19 Nov 2025 less the reserved gap, 5.45 years. HYG 5-minute bars of 0.20% or more between 10:05 and 14:45: 569 in all.
- **The rule: 15 trades, 2.8 a year (bar 15: FAILS; Carbon claimed 20-25), mean -154 cents (bar +20: FAILS), t -0.59, right 47% (bar 53.5%: FAILS).**
  11 of the 15 are in 2020 (-561 cents, 27% right); 2022: 2; 2025: 2. Buys -631 cents (7), sells +263 (8). Outside 24 Feb - 30 Apr 2020: 5 trades, all right
  (+821 cents), too few to read.
- Carbon's falsifier: SPY had already moved +174 cents in HYG's direction over the 30 minutes before the shock (73% of cases): HYG was catching up, not leading.
- Profile (information): no threshold or hold stands out. 0.10%: 39 trades at 60 minutes, +54 cents (t 0.4), 49% right; 0.15%: 22, -35; 0.25%: 8, -270. The shock
  with any SPY bar: 134 trades, -50 cents, 52%. No speed gate, 0.10%: 130 trades, +31 cents (t 0.6), 50% right. Slow markets, 0.10%: 36, +57 (t 1.2).
- Against the expectation written first (far fewer than 20 a year; NOT FOUND five in six): as expected.
- Closed. With cycle 21, HYG leading SPY at 5 minutes is closed in both the plain and the rare-event form.
