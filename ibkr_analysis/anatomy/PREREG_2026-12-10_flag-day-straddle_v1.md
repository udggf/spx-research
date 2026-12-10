# PREREG: does a same-day SPY straddle bought at 10:30 pay on days the big-day flag ranks high? (v1)

Written 10 Dec 2026 (Brisbane), before any straddle price of this test is read. Owner: standing "All approved" (10 Dec).
**Why.** The big-day flag (`PREREG_2026-12-10_big-day-ahead-flag_v1.md`, PASS) ranks the rest-of-day range: R = same-day ATM IV at 10:30 /
VIX(d-1). Its own reading: the option price already ranks the range (0.87), so the money question is whether the realised move beats
what the straddle costs on high-R days. Defined risk (long call + long put), no direction needed, flat by the close.
**Expectation, written first:** NEGATIVE or UNCLEAR. High-R days are mostly scheduled events (Fed), where implied volatility is usually
priced to the event and falls after it. A positive result would be a surprise.

## Rows (US$0, held data only)
- Days and R exactly as the flag test (`bigday_result_v1.json` rows; same eligible days, same ATM strike, same 10:27-10:30 quote window).
  Years 2016-2020, 2022, 2023; `holdout_2021` guard; never 2021, 2024, 2025 or from 20 Nov 2025 on.
- **Train** 2016, 2018, 2020, 2023 (shown); **judged** 2017, 2019, 2022 (one run). Note: the judged years were read by the flag test for
  the range (not for any option P&L), and by earlier tests.

## The trade (fixed now)
- At 10:30: buy the same-day ATM call and put (the flag's strike) at the ASK of the last valid book with minute label 10:27-10:30.
- Exit at 15:55: sell both at the BID of the last valid book with label 15:52-15:55. A leg with no valid exit book: valued at its
  intrinsic value from the SPY close of the bar ending 15:55, minus nothing (a lower bound for the buyer is not assumed; it is shown
  how many legs this hits).
- Commission $0.013 per share-equivalent per leg round trip (as the forward record). P&L per share = exit bids - entry asks - 0.026;
  return = P&L / (call ask + put ask).
- **Top fifth:** R at or above the flag's train 80th percentile (1.648). **Bottom fifth:** at or below the 20th (1.128).

## Words
- **Primary:** judged top-fifth days: mean return per straddle, day = trade, standard error over days.
  **POSITIVE:** 95% range wholly above 0. **NEGATIVE:** wholly below 0. **UNCLEAR:** otherwise.
- Shown: the same for the bottom fifth, the middle, and all days; top minus bottom with se; by year; on Fed decision days vs other top-fifth
  days; realised move |SPY 15:55 - 10:30| against the straddle's mid at 10:30; the mid-to-mid return (no spread) beside the bid / ask one.
- **Decision fixed now:** POSITIVE leads to a written plan for a forward paper record of the flag-day straddle (rules frozen before any
  forward day). Otherwise the flag stays a forecast of range only, used as a slice.

## Before the run
- Reuse the flag script's day rows, strike and quote reader; a check that the 10:30 entry asks equal the flag test's quotes on 5 train days.
- One run; result read-only with a start marker.

## RESULT (18:13 AEST 10 Dec 2026, 08:12 UTC by the train2 clock)
Script `straddle_train2_v1.py` (imports `bigday_train2_v1.py` unchanged: its quote reader, valid-book rule and `iv0_of`; day rows, R, strike
and cut points from `bigday_result_v1.json`). Mode `check`, then mode `run` once (start marker `straddle_run_started_v1.marker`, 08:12 UTC).
Files: `straddle_check_v1.json` / `.log`, `straddle_result_v1.json` (read-only; every trade listed) / `straddle_run_v1.log`.

**Check (passed).** On 5 train days (2016-01-08, 2018-08-03, 2020-07-29, 2023-05-17, 2023-12-29) the 10:30 entry books equal the flag
test's: same strike, same mids and book ages for call and put, and `iv0_of` re-run gives the same IVs. Entry asks (call / put): 0.65 / 0.99,
0.39 / 0.33, 1.08 / 0.87, 0.63 / 0.91, 0.63 / 0.91. In the run the same match was required on every day: 1,036 of 1,036 matched, all traded.

**Primary (judged top fifth, R >= 1.648): mean return per straddle -10.33% +- 7.17 over 93 days, 95% range -24.40% to +3.73%. WORD: UNCLEAR.**
**Decision (fixed in advance): the flag stays a forecast of range only, used as a slice. No forward straddle record.**

| judged (2017, 2019, 2022) | days | bid / ask return, mean +- se [95%] | mid-to-mid | $ a straddle | move / mid at 10:30 (mean, median, share move > mid) | legs at intrinsic |
|---|---|---|---|---|---|---|
| **top fifth** | 93 | **-10.33% +- 7.17 [-24.40, +3.73]** | -6.33% | -30.1 | 0.90, 0.65, 35.5% | 23 |
| middle | 204 | -23.17% +- 3.53 [-30.10, -16.24] | -19.57% | -35.9 | 0.75, 0.68, 31.4% | 48 |
| bottom fifth | 125 | -22.06% +- 5.07 [-31.99, -12.14] | -16.74% | -16.3 | 0.76, 0.64, 30.4% | 35 |
| all days | 422 | -20.02% +- 2.77 [-25.45, -14.58] | -15.81% | -28.8 | 0.79, 0.65, 32.0% | 106 |
| top minus bottom | | +11.73 +- 8.78 [-5.48, +28.94] | +10.41 +- 9.08 | | | |
| top fifth, Fed decision days | 17 | -18.22% +- 12.97 [-43.65, +7.21] | -14.92% | -49.7 | 0.81, 0.74, 41.2% | 5 |
| top fifth, other days | 76 | -8.57% +- 8.31 [-24.85, +7.71] | -4.41% | -25.7 | 0.92, 0.64, 34.2% | 18 |
| train (shown): top / middle / bottom / all | 123 / 368 / 123 / 614 | -11.54 / -10.12 / +2.70 / -7.84% | -5.30 / -5.57 / +8.24 / -2.75% | -47.6 / -19.5 / +4.2 / -20.4 | 0.92 / 0.90 / 1.02 / 0.93 | 34 / 104 / 31 / 169 |
| train top minus bottom | | -14.24 +- 9.67 [-33.18, +4.70] | -13.54 +- 10.24 | | | |

By year, bid / ask return of the top fifth (days): 2016 -9.6% (8), **2017 -9.0% (5)**, 2018 +7.5% (43), **2019 -18.1% (28)**, 2020 -21.0% (32),
**2022 -6.8% (60)**, 2023 -24.8% (40). All days by year: 2016 -6.2%, 2017 -22.6%, 2018 +2.7%, 2019 -28.4%, 2020 -9.0%, 2022 -10.7%,
2023 -13.8%. Fed days vs other top-fifth days by year, middle and bottom by year, are in the json and log.

- **Realised move vs price:** on judged top-fifth days SPY's move from 10:30 to 15:55 averaged 0.90 of the 10:30 straddle mid (median 0.65);
  it beat the mid on 35% of days. On all judged days 0.79 (median 0.65, 32%). The straddle is priced above the move it gets on average,
  in every fifth.
- **Spread:** mid-to-mid is 4 to 6 points better than bid / ask in every group; it does not change the sign anywhere in the judged years.
- **Legs at intrinsic:** 106 of 844 judged legs (169 of 1,228 train) had no valid exit book in 15:52-15:55. Every one of them had a book
  with a zero bid (the out-of-the-money leg near the close) and an intrinsic value of 0, so the rule valued them at 0: no leg was given a
  positive value by the intrinsic fallback.
- **Expectation written first (NEGATIVE or UNCLEAR): met.** High-R days lose less than other days in the judged years (top minus bottom
  +11.7 points, not significant), but the sign flips in train (-14.2), and Fed days in the top fifth lose more than the other top days
  (-18.2% vs -8.6%), as written: the event is priced in.

**[fill] choices made in the script (not written in the rules):**
- Exit window: last valid book (same rule as the flag: bid > 0, ask > 0, ask >= bid) with minute label 15:52 to 15:55; intrinsic from the
  close of the bar starting 15:54 (`close_at(a, 955)`).
- Mid-to-mid return: entry mid and exit mid (intrinsic for a leg with no valid exit book), commission 0.026 kept, over the entry mid.
- Standard error: plain standard deviation over days / sqrt(days) (one trade a day); 95% range = mean +- 1.96 se; top minus bottom se =
  sqrt(se_top^2 + se_bottom^2). Middle = strictly between the two cut points.
- Fed decision days: the `fomc` list of `official_calendar_2016_2025.json` (as earlier tests); it includes 2019-10-11 (an unscheduled
  announcement), which is a top-fifth judged day here.
- Fail-closed rule in the run: a day whose entry books did not match the flag test's would not be traded (none).
