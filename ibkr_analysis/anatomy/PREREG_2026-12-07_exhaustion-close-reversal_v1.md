# PREREG 7 Dec 2026: "Exhaustion Close Reversal" (owner's uploaded playbook, Part 2 Setup 1), SPY 2016-2025, plus SPX next-day call information

Source: `research/OWNER_UPLOAD_2026-12-07_SPY_Directionality_ML_Meta-Labeling_Playbook.md` (claims 70-78% winners, 15-25 setups a year). Overnight grant
(owner asleep; "keep working, all approved; if they hold freeze them"). Written and committed before any number.

## Rule (as written; simplifications stated)
- At 15:56 ET on day D (regular-session 1-minute bars; Last = the 15:56 bar close; today's High / Low = 09:30-15:56):
  1. Regime: Last > SMA200 of daily closes (days before D); or, if below, VIX > 28 (VIX = PREVIOUS day's close: no intraday VIX before 2018 is held; stated).
  2. IBS = (Last - Low) / (High - Low) <= 0.15.
  3. Stretch A: Last < previous day's low AND Last / previous close - 1 <= -0.75%; or B: Last is the lowest close of the last 7 sessions (Last below the 6 previous
     closes).
  Veto: an FOMC decision on D+1 (official list, all years); a CPI or jobs report on D+1 (calendar known 2021 on only; stated).
- Entry: the 15:57 bar close. Exit: if the next session's 09:31 bar opens >= +0.35% above the entry, sell at that open; otherwise check at 15:56 each following
  session and sell at the 15:57 close on the first session whose 15:56 price is above the previous session's high or whose IBS > 0.75; at most 5 sessions.
  Dividends going ex during the hold are added back.
- Data: SPY 4 Jan 2016 - 19 Nov 2025 (`hss_train2_v1.load_min`: early closes dropped, reserved rows dropped, wick clamp); SMA200 restarts after the reserved gap.

## Measures and reading (fixed now)
- Per trade (bp), win share, trades a year, by year; benchmark: the mean SPY return over the same number of sessions on all days.
- PASS (freeze + forward paper): win >= 65%, mean >= +20 bp, t >= 2, positive in >= 60% of years with >= 3 trades.
- Information: overlap with Model V1 days (same or adjacent session); the SPX next-session call bought 16:01 on D and sold at 09:36 / 10:30 / 15:55 next day
  (cycle 38 pricing, 2022-05 - 2025-11).
- Expected, written first: win about 60%, mean +10 to +30 bp; much overlap with F1 / setup 1. PASS about one in three.

## Amendment 1 (review, before any number)
- One trade at a time (a signal while a trade is open is skipped and counted); trades that cannot complete (a reserved gap or an early close inside the hold) are
  counted; the window 4 Jan 2016 - 19 Nov 2025 is applied to signal days; core results are written before the information blocks.

## RESULT (7 Dec 2026, after Amendment 1; `ecr_result_v1.json`): PASS
- SPY 2016 - Nov 2025, the rule exactly as the playbook states it: 79 trades (8.9 a year; 8 signals skipped while a trade was open; none dropped), +52.8 bp a trade
  (t 3.55, 77.2% winners, median +58.9, without the best 3 +35.1), mean hold 1.77 sessions, against +8.6 bp for an ordinary hold of that length. Years: 2016 +5.9 (4),
  2017 +59.1 (6), 2018 -15.2 (9), 2019 +7.2 (9), 2020 +127.4 (14), 2023 +29.7 (19), 2024 +35.4 (10), 2025 +145.1 (8). Exits: gap-up open 32 (+87.2), first strong close
  day 1-3 40, time stop 2 (-158). Stretch A only +33.1 (21), B only +44.3 (19), both +67.5 (39); below SMA200 with VIX > 28: 4 trades +337.
- Options (information): SPX call expiring the next session, 16:01 ask on D, 37 trades 2022-25: sold 09:36 +23.1% (t 2.34, 59% winners), 10:30 +26.6%, 12:00 +35.9%,
  15:55 +58.3% (t 2.33, 57% winners, without the best 3 +31.6%).
- Overlap: 30 of 79 within a session of a Trading Model V1 day (F1 25, setup 1 15); the 49 NEW days (5.5 a year): +50.3 bp, 80% winners.
- PASS -> frozen as written (owner tonight: "if they hold, freeze them"): forward paper record `PREREG_2026-12-07_exhaustion-close-forward-paper_v1.md`.
  Joining Trading Model V1 is the owner's decision.
