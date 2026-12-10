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
