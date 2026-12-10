# PREREG 6 Dec 2026: buy SPY's opening gap down in an uptrend, hold to 10:30 (research method 5, "high-probability filtered variant")

Source: Gemini paste (`research/OWNER_PASTE_2026-12-06_gemini-six-more-flow-methods.md`), method 5. Overnight grant. Written before any number.

## Signal (as stated; no search)
- Day D: previous regular close above its 200-day simple average (closes of the days before D); gap = D's open (the 09:31 bar's open) against the previous 16:00
  close, with that close reduced by any dividend going ex on D; signal when -0.85% <= gap <= -0.30%. Early closes out (on D or the day before).
## Measures
- A (SPY, 4 Jan 2016 - 19 Nov 2025, `hss_train2_v1.load_min`, reserved rows dropped): return from the 09:31 open to the 10:30 close (bp), win share; control = every
  other day, same window; by year; also to 11:00 and 16:00 (information).
- B (options, SPXW, 2 May 2022 - 19 Nov 2025, `rdf_train2_v1` helpers): same-day ATM call (strike nearest the 09:31 parity level) bought at the first valid ask of
  09:32-09:34, sold at the bid of the first row 10:31-10:34; $2.60 a contract; missing bid = $0; control = all other sessions.
## Reading (fixed now)
- PASS (freeze + forward paper): A mean >= +8 bp, t >= 2, win >= 58%, positive in >= 60% of years with >= 5 signals, above the control; AND B mean > 0 and the mean
  without the best 3 > 0. Expected, written first: SPY a few bp positive, win about 55%; the 60-minute option costs more: PASS about one in five.

## Amendment 1 (review, before any number)
- The 200-day average restarts after the reserved gap (2021 is never read), so 2022 signals begin about October 2022. The dividend file is asserted to hold at least
  4 ex-dates a year 2016-2025 (minute bars are unadjusted: moomoo raw and the old SPY file). In B a missing exit row is booked at $0 (as the rule says).

## RESULT (6 Dec 2026, after Amendment 1; `gfo_result_v1.json` on train2): FAIL
- A, SPY 2016 - Nov 2025: 195 signal days; 09:30 -> 10:30 -0.8 bp (t -0.31), 55% up, median +5.3 bp; control +1.6 bp. To 11:00 -2.7 bp (58% up); to the close -1.8 bp
  (58% up). By year (10:30): 2016 +14.2 (5), 2017 -1.9, 2018 +4.7, 2019 +0.4, 2020 +2.2, 2023 -4.4, 2024 -6.1, 2025 -2.5. The claimed 64-88% win rate is not seen
  (55-58%); small gains with occasional large losses average to zero.
- B, SPXW same-day call 09:32 ask -> 10:31 bid: -15.0% a trade (87 trades, t -2.74, 40% winners) against -2.3% on other days.
- Closed.
