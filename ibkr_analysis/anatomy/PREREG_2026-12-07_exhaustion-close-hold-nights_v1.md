# PREREG 7 Dec 2026: the later nights of an open exhaustion close trade ("hold nights"), SPY shares first

Written before any number. Free, data already on train2. Nothing here changes Trading Model V1; a pass is a lead for the owner, not a rule.

## Why this test, and what it replaces
- The cycle log named "F1's dip signals outside its uptrend gate" as the next test. The record already holds it: Part BF, 25 Nov 2026
  (`PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`), calm dip below the 200-day average: FAIL on 1994-2015 (71 trades, shares +0.14% a trade, estimated call
  -18.7%), real quotes 2014-25 -2.0% a trade, with the line "Do not re-test calm below-average dip calls". Not run again.
- Today's results say more nights must come from SPY's own signal (other funds, a looser close and depth all failed). The frozen rule in shares holds 1.77
  sessions on average, but the option record buys only the FIRST night. The later nights of a trade that is still open have never been measured on their own.
  If they carry, they are extra call nights (about 5 a year by the arithmetic below) with no new signal to find.

## Data
- SPY 1-minute bars, 4 Jan 2016 - 19 Nov 2025 less the reserved year (the loader drops 23 Dec 2020 - 7 Jan 2022 and everything from 20 Nov 2025), early closes
  absent. The frozen rule's 79 trades from `ecrx_train2_v1.run("SPY")` (self-check: 79 trades).

## Definition (one cell, fixed now)
- A **hold night** is a session m with entry day < m < exit day of one of the 79 frozen trades: at the 15:56 check of m the frozen rule did not exit, so the
  trade is still open over the night of m. (A trade that leaves at the next open or at its first close has none.)
- Trade measured: buy SPY at the 15:57 close of m, sell at the 15:57 close of the next session (the life of a call expiring the next session); dividends added.
- Not counted, all known at the close of m:
  - m is itself a frozen-rule signal day before the veto (the option record already buys those nights: the recorder takes every signal);
  - m is a Model V1 day (F1 trigger or setup 1);
  - the next session is a Fed / CPI / jobs day (calendar as in the backtest: Fed all years, CPI / jobs from 2021).
- Arithmetic before the run: 79 trades x 1.77 sessions = about 140 sessions held, so about 61 hold nights before the exclusions; expected 35 to 50 after them.

## Verdict (unrounded values)
PASS only with all of: at least 20 nights; mean >= +20 bp; winners >= 60%; t >= 2; mean positive in both 2016-20 and 2022-25.
Fewer than 20 nights = "too few", not a pass. No "without the best N" bar (owner, 7 Dec).

## Information only (cannot rescue a fail)
- The same nights by position in the hold (night 2, 3, 4, 5), to the next 09:31 open and to 10:30, and the excluded nights by reason.
- Control: every eligible night in the window, 15:57 to 15:57.
- The first night of the trades that went on to hold (15:57 of D to 15:57 of D+1), to see what kind of day precedes a hold night.
- If the cell passes: SPX call expiring the next session, 16:01 ask to the 09:36 / 10:30 / 12:00 / 15:55 bids (cycle 38 pricing, quotes on train2, 2022-25).

## Expectation, written first
- Trades that do not leave at the open average about +29 bp over about 2.3 sessions, and the two time stops lost 158 bp each, so a hold night should be worth
  roughly +10 to +35 bp with 55-65% winners. With 35 to 50 nights that is more likely to miss the t bar than to clear it.
- A hold night follows a day that failed to bounce, so a second weak day is the risk; if the mean is under +10 bp the idea is closed.

## What happens next
- PASS: report to the owner with the option figures; propose tagging hold nights free in the forward record (as Amendment 2 of the forward prereg); any paid
  recording or change to part 3 is the owner's decision.
- FAIL: closed; the reading goes in the cycle log with the next test named.

## Amendment 1 (7 Dec 2026, after the independent review, before the first run)
No blocker; the verdict cell and the look-ahead check were found clean (a hold night uses only what is known at the 15:56 check of m). Changes, none to the verdict:
- The control is the frozen rule's own eligible nights (200-day average warmed up), not every night in the window (which would add falling 2022 and flatter the cell).
- The result file lists every hold night, excluded ones too, with the reason.
- Stated: setup 1 days exist from Nov 2022 only, so in 2016-2020 "Model V1 day" means an F1 day; the two periods are filtered slightly differently.
- Self-checks added: no dropped trade, exactly 61 hold nights (31 trades) before the exclusions. A "too few" label. One mean per trade as information, since the
  nights of one trade are not independent.
- Watch item: 8 Apr 2025 (the night before the tariff-pause rally) may sit in the cell; the result will say where it landed and give the mean without that one night
  as information (one named night, not a "best N" bar).
- Stated: the Fed list holds a few unscheduled dates (inherited from the frozen rule); none follows a hold night.

## RESULT (7 Dec 2026, after Amendment 1; `ecrh_result_v1.json`, one run): FAIL
- Self-checks: 79 frozen trades, none dropped, 61 hold nights from 31 trades. After the exclusions 35 nights (26 removed: 17 Model V1 days, 8 frozen signal
  days, 5 event eves, some both).
- **Verdict cell: 35 nights, +2.2 bp (bar 20), 57% winners (bar 60%), t 0.13 (bar 2).** 2016-20: 21 nights, +22.8 bp, 71%. 2023-25: 14 nights, -28.7 bp, 36%.
  The eligible-night control is +7.0 bp. To the next open +3.1 bp, to 10:30 +1.3 bp. One mean per trade: +15.7 bp on 23 trades (t 1.13).
- By position: night 2 -8.9 (18), night 3 -3.0 (9), night 4 -10.3 (4), night 5 +76.2 (4).
- Watch item: 8 Apr 2025 (+945 bp) was a Model V1 day and so was NOT in the cell; the cell holds no outsized night (best +214, worst -287).
- Where the hold's money is: the excluded nights. Model V1 days inside an open trade: 13 nights, +105 bp, 69% winners; frozen signal days: 8 nights, +51 bp.
  Those nights are already bought by the option record (the recorder takes every signal) or by parts 1 and 2. All 61 hold nights together: +28.9 bp (t 1.42).
- The first night of the 31 trades that went on to hold: -47.5 bp, 32% winners (selected on the outcome; descriptive only).
- Against the expectation written first: lower than the +10 to +35 bp guessed. Under +10 bp, so closed as written.
- Reading: a still-open exhaustion trade is not a signal by itself. The share rule's later gains come on days when the dip signal fires AGAIN, and those nights
  are already in the record. No extra call nights here; nothing changes in Trading Model V1.
