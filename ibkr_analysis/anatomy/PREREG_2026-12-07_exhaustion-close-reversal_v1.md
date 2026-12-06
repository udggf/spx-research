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
