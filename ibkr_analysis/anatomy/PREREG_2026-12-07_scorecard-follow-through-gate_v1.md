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

## RESULT (7 Dec 2026): HOLDS by the written rule. What held is the trade form (first signal, held to 15:55) and the quiet-day sign; the other gates did not.
Script at the amendment 1 commit (`58ca0c1`), run once (`sft_result_v1.json`, md5 72667c9d..., read-only on train2). Figures: SPY cents at $680, after 9 cents.

**Build, Feb 2022 - 19 Nov 2025 (933 days traded, 19 skipped for contraction history):**
- Ungated, first signal held to 15:55: **-1.2** a trade (t -0.07); 2022 +43, 2023 +12, 2024 -39, 2025 -19. Sold after 60 minutes: +4.0.
- Gates (pass / fail, Welch t, years positive): A with the day's move +34 / -39 (1.94; 3 of 4) KEPT. C VWAP side, few crosses +119 / -9 (2.44; 4 of 4; only
  119 days) KEPT. D quiet day yesterday +57 / -18 (2.20; 3 of 4) KEPT. E QQQ and IWM agree +52 / -24 (2.28; 3 of 4) KEPT. B one-way so far (0.78) and F
  before noon (0.65) dropped.
- **Frozen: take the trade when at least 2 of A, C, D, E pass.** In the build years: 484 trades (121 a year), **+45.6** (t 2.07), 52% winners;
  2022 +121, 2023 +78, **2024 -57** (t -1.6), 2025 +40. Calls +77 (t 2.14, 61% winners); puts +20 (t 0.73). Sold after 60 minutes: +16.4.

**Check, 2019 - 22 Dec 2020 (495 days, none skipped):**
- **Gated: 265 trades (132 a year), +63.5 a trade (t 2.09), 51% winners.** 2019 +37.5 (t 1.50), 2020 +93.0 (t 1.59). Calls +78.7 (t 2.09, 60% winners);
  puts +52.0 (t 1.15). Sold after 60 minutes: +43.4 (t 2.25).
- **Ungated: 495 trades, +54.8 (t 2.30).** 2019 +30.6, 2020 +79.6. Calls +104 (t 2.48); puts +22.
- By the written rule (gated above 0 after cost with t >= 1.5, above the ungated trade, 60 trades or more): **HOLDS.**

**How to read it (quoted beside the verdict, as the amendment requires):**
- **The gate as a whole did not separate days on the check:** gated against rejected, Welch t 0.38 (+63 against +55 ungated). Gate by gate there: A no
  difference (+64 / +64); C reversed (+33 / +70); E reversed (+49 / +76); **D, the quiet day before, held (+92 / +47)**, as in the build (+57 / -18).
- **What changed the size is the exit.** Held to the close, the first signal's average move is tens of cents; sold after 60 minutes it was 4 to 16 in the
  build years. The median move from entry to the close is about 200 cents either way, so winners near 51-54% carry a mean of 45-65.
- **Weak spots:** 2024 loses in both the ungated (-39) and the gated form (-57). Puts are weak in both periods; calls carry it in both (+77 and +79, t 2.1
  each, about 60% winners). The t-values are near 2 on trades that swing about 480 cents each: this is a lean, not a proof.
- 2019-2020 is not clean for the votes themselves (they were seen there in S1 / S2), and the ungated trade is positive there. The clean judges are
  calendar 2021 and new days.
- **Against what was written first:** the ungated trade to the close in the build years was lower than expected (-1 against +5 to +15); the check was far
  higher (+63 against +5 to +15, t 2.1 against under 1.5). I gave HOLDS 1 chance in 4. Four gates kept, not two or three.

**What follows (the plan's branch for HOLDS):**
1. The same trades on real same-day option quotes (SPX quotes held from April 2023; allowed days only). A move of 45-65 cents on average is the size where
   an at-the-money same-day option may or may not cover its spread: this is the test that decides whether the lead is money.
2. The one read of calendar 2021 as the judge needs the owner's go. The frozen rule is read as written; the ungated trade and the quiet-day-only form are
   shown beside it. Recommended after step 1, so the year is spent on a form already known in option terms.
3. A forward tally on new days (free).
