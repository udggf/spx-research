# PREREG 7 Dec 2026: the scorecard lead, one step further. Trade it once a day, hold for the follow-through, and gate it on signs the day is one-way

Owner, 7 Dec 2026: "take this lead and keep developing it ... keep trying on this one thing you find out that's the problem." Written before any number.
Free. Own files; the S3 script and its frozen card are used unchanged.

## The lead (from the diagnosis, `s3_diag_result_v1.json`)
The frozen card (five votes, act when two or more agree) is a bet that the day's move continues: +42 cents an hour on days that end one-way, -13 on
back-and-forth days, +6 a trade overall. The problem to solve: **tell at the moment of the signal whether today is a follow-through day.**

## Step 1, the trade (fixed now)
- One trade a day: the FIRST five-minute decision with two or more votes agreeing; side = the card's; entry at the next minute's close.
- Exit, primary: the 15:55 close (a follow-through bet is held for the follow-through). Shown beside it: 60 minutes; and "until two or more votes
  agree the other way, else 15:55". Result in SPY cents at $680, cost 9 cents a trade (S3's figure).

## Step 2, six gates, each a fixed cut known at the decision minute (no fitting)
- **A** the trade is with the day's move so far (price against the 09:31 open).
- **B** the day has been one-way so far: |price - open| is at least half of the day's range so far.
- **C** price is on the trade's side of the session VWAP and has crossed it at most twice.
- **D** yesterday was a contraction day (the breakout vote's own definition).
- **E** QQQ and IWM are both on the trade's side of their own open.
- **F** the signal comes before 12:00.

## Step 3, build on 10 Jan 2022 - 19 Nov 2025 (rows already used: in-sample, said plainly)
- A gate is KEPT if its passing trades beat its failing trades (15:55 exit) with Welch t >= 1.5 AND the difference is positive in at least 3 of the 4 years.
- **Frozen rule:** take the day's trade only when at least half of the kept gates pass (rounded up). No kept gate = "NO GATE FOUND".

## Step 4, the check on 2 Jan 2019 - 22 Dec 2020 (same run, mechanical; no gate was ever tried there, the votes were seen there in S1 / S2)
- **HOLDS:** the gated trades make more than 0 after the 9 cents with t >= 1.5, and more than the ungated trade.
- **DOES NOT HOLD:** anything else.

## What follows
- HOLDS: I ask the owner for the one read of calendar 2021 as the judge (never opened for any intraday rule), and a forward tally starts on new days.
  Then the same trades on real option quotes.
- DOES NOT HOLD or NO GATE FOUND: the result says which gates separated the days and which did not, and the next step on this lead is named there.
- For scale, stated now: a same-day option held for hours needs roughly 40 cents or more of average move in its favour; 6 is not enough.

## Expected, written first
- Ungated, held to 15:55: +5 to +15 cents. Best single gate in the build years: +20 to +35. Two or three gates kept.
- The check on 2019-2020: +5 to +15 cents, t under 1.5. **HOLDS: about 1 chance in 4.**

Script: `sft_train2_v1.py`, reviewed by an independent agent before the run. train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sft_train2_v1.py`.

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer read the script without running it: no look-ahead in the gates or the entry, no reserved row can reach a statistic, the contraction-day code is
an exact copy, no blocker. Changes before any number:
1. **HOLDS now also needs at least 60 gated trades on 2019-2020** (a rare gate could otherwise pass on a handful). Harder, not easier.
2. A day without its 09:31 bar is skipped and counted (gate A needs the real open); QQQ / IWM likewise.
3. Minimum sizes used by the build rule, written down: Welch t needs 10 trades on each side; a year counts only with 5 trades on each side.
4. Shown as information: calls and puts apart; on the check, the Welch t of gated against rejected trades.
**How a HOLDS must be read (the reviewer's point, accepted):** t >= 1.5 is passed by chance about 1 time in 15; the votes were chosen in S2 on rows that
include 2019-2020, so the ungated card may be positive there for in-sample reasons, and "better than ungated" alone proves little. The gated-against-
rejected t and the 2019 / 2020 / call / put splits are to be quoted beside any HOLDS. The clean judge is calendar 2021 and new days, nothing here.
Notes: the build effectively starts in Feb 2022 (the contraction history needs 24 sessions); half days are dropped (no 15:55 bar).
