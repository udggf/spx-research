# PREREG 6 Dec 2026: late-day selloff, then hold from the close to the next open (the research's top-ranked signal), SPY and SPX options

Source: Gemini Deep Research pasted by the owner (`research/OWNER_PASTE_2026-12-06_gemini-intraday-fear-liquidity.md`), signal 1, cited to Baltussen et al. 2021,
Barbon et al. 2021, Lou, Polk & Skouras 2019. Overnight grant: "keep working on improving, all approved; if those hold freeze them". Written before any number.

## Signal (as the research states it; no search)
- Day D (regular session, 1-minute bars): SPY down at least 1.0% from the 09:30 open to the 15:30 close, AND down at least a further 0.25% from the 15:00 close to
  the 15:55 close. (Open = the 09:31 bar's open; all prices from the bars before the decision.) No news filter (we hold no news feed).

## Measures
- A (primary, SPY): return from the 15:55 close (minute 955) to the next session's open (the 09:31 bar's open), in bp; control = the same on every other day.
  Also 15:55 -> next 10:30 and -> next close (information). SPY 4 Jan 2016 - 19 Nov 2025 (`hss_train2_v1.load_min`: early closes dropped, one source a day, wicks
  clamped, reserved rows dropped; the next array day must be the next session).
- B (options): SPXW call expiring the next session, at the money by parity, bought at the 16:01 ask on D, sold at the 09:36 bid the next morning (cycle 38's reviewed
  pricing, `cycle38_exit_time_v1.one`), 2 May 2022 - 18 Nov 2025; also 10:30. Control = all other sessions.
- C (information): the same signal on QQQ, DIA, IWM (own minutes, Nov 2018 on); overlap of SPY signal days with Trading Model V1 days.

## Reading rule (fixed now)
- PASS (to freeze as a forward paper lead): A mean >= +8 bp (the research's low end), day t >= 2, above the control, positive in at least 60% of years with >= 3 signals;
  AND B mean > 0 with the mean without the best 3 > 0. A pass is frozen as written and recorded forward; a fail is reported with the numbers.

## Expected, written first
- About 40-60 signals in ten years; SPY overnight +5 to +20 bp (the documented drift is real but small); the option form probably negative after the overnight
  premium a buyer pays (Muravyev & Ni). PASS about one time in four.

## Review
- In-session reviewer agent reads this file and `lso_train2_v1.py` before the run.

## Amendment 1 (in-session review, before any number)
- No must-fix. SPY / QQQ / DIA overnight returns add the dividend back when the next session is an ex-date (bars are unadjusted); the count of such signal nights is
  reported. The SPX block skips a pair whose next quote file is not the next exchange session, reads each file once, and reports signal days without a trade.
  F1 days are filtered by the reserved-window guard. With fewer than 4 trades, "without the best 3" is undefined and counts as a fail.

## RESULT (6 Dec 2026, after Amendment 1; `lso_result_v1.json`): FAIL (the opposite of the research's claim on our data)
- A, SPY 2016 - Nov 2025: 66 signal days; 15:55 -> next open -13.2 bp (t -0.92, median +4.1, 55% up) against +3.9 bp on other days (t 2.42); to next 10:30 -13.6 bp;
  to next close +6.8 bp. Years: 2018 -6.6 (12), 2020 -15.3 (13), 2022 -18.8 (19), 2025 -30.5 (8); positive only 2016, 2019, 2024 (few cases).
- C: QQQ -20.4 bp (81), DIA -25.3 (38), IWM -1.9 (82) against +3 to +7 on other days. 21 of 66 SPY days are within a session of an F1 day.
- B, SPX next-day call 16:01 -> 09:36: -7.2% a trade (26 trades, 31% winners, without the best 3 -23.8%); 10:30 -5.4%; control about 0%.
- Reading: on 2016-2025 a late-day selloff of this size is followed by a LOWER open on average (the selloff continues overnight), not the documented reversal; the
  research's top signal does not hold here. Closed.
