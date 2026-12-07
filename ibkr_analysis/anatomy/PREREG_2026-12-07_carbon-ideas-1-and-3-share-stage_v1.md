# PREREG 7 Dec 2026: Carbon's ideas 1 and 3, share stage only (SPY). Written and committed before any number.

Source: `research/CARBON_2026-12-07_second-edge-ideas.md` (owner asked Carbon for a second edge; these two are the ideas not already on our record).
Thresholds are Carbon's, frozen as written; nothing is tuned. Options are priced only for a part that passes here. Data: non-reserved days only (`holdout_2021`).

## Part A: "vol-target echo" (idea 1), SPY daily closes 1994 - 19 Nov 2025
- r_t = adjusted close t / close t-1 - 1 (moomoo daily, forward-adjusted). No return or window across the reserved gap.
- For N in (10, 20): vol_N(t) = sqrt(mean of r squared over the N returns ending t). ROLL_N(t) is true when the return that leaves the window as today's enters,
  r_{t-N}, has |r| >= 2.0%, AND vol_N(t) <= 0.85 x vol_N(t-1) (Carbon: "steps down by at least 15%"). (Carbon labels the leaving day t-9 / t-19; under this
  indexing the day that leaves is t-N. The step-down condition pins the mechanism either way.)
- CALM(t): |r_t| <= 0.65%.
- SIGNAL(t) = CALM and (ROLL_10 or ROLL_20) and no FOMC decision / CPI / jobs report on t+1 where the calendar is held (FOMC 2016 on, CPI and jobs 2022 on; stated).
- Outcome: close t -> close t+1, bp. (Carbon's entry is 15:58 with conditions at 15:50; the daily stage judges CALM and the step-down at the close, a 10-minute
  look-ahead in the condition, stated. Secondary, 2016 on, minute-true: conditions with the 15:50 price as today's close, buy the 15:58 close, sell the next
  session's 15:55 close, dividends added back.)
- Controls: (P) placebo lags, as Carbon names them: CALM days with |r_{t-16}| >= 2% or |r_{t-23}| >= 2%, no 2% day at t-10 or t-20, not a signal day.
  (C) all other CALM days.
- PASS (Carbon's bars, all): at least 18 signals a year on average; mean >= +30 bp with t >= 2.6; mean > 0 over 2020-2025; signal minus placebo (P) >= +20 bp
  with Welch p < 0.05. Information: by decade, above / below the 200-day average, previous VIX close under 20 / 20-28 / over 28, ROLL_10 against ROLL_20,
  overlap with Model V1 days is impossible by construction (not computed).
- Expected, written first: 10 to 20 signals a year; mean +3 to +12 bp (calm days after a shock, in recovering markets); under 10 bp above the placebo.
  PASS about 1 in 10.

## Part B: 13:00 Treasury auction shock (idea 3), SPY and TLT 1-minute bars, 4 Jan 2016 - 19 Nov 2025
- Auction days: US Treasury fiscaldata `auctions_query` (free, public): security type Note or Bond, original term 10-Year, 20-Year or 30-Year (reopenings
  included), not inflation-indexed, not floating-rate, competitive close 01:00 PM. The file is saved with its hash.
- Bars are end-labelled closes: 12:59, 13:02, 13:03, 15:55 (`hss_train2_v1.load_min`; only closes are used, so the wick cleaner's one-minute look-ahead cannot
  enter). dTLT = TLT 13:02 / TLT 12:59 - 1; dSPY the same for SPY. sd = standard deviation of dTLT over the previous 20 sessions (all sessions, same clock).
- rho60 = correlation of SPY and TLT daily returns (adjusted daily closes) over the 60 sessions ending t-1.
- SIGNAL: auction day, |rho60| > 0.15, |dTLT| >= 1.5 sd, |dSPY| <= 0.35%. Side = sign(dTLT) x sign(rho60).
- Outcome: side x (SPY 15:55 / SPY 13:03 - 1), bp. Entry one minute after the reading, the project's standard delay (Carbon enters at 13:02; shown as information).
  The "skip if V1 holds a position" clause is not applied at the share stage (stated).
- Controls: (A) the same rule at the same clock on all non-auction sessions (Carbon's own kill test: "non-auction TLT jumps perform identically").
  (B) auction days that fail the shock gate, side by the same formula.
- PASS (Carbon's bars, all): at least 18 signals a year; mean >= +22 bp with t >= 2.3; mean > 0 on 2022-2025; and signal minus control (A) with Welch t >= 2.
  Information: by side, by sign of rho60, by term (10 / 20 / 30), by year, without the best 3.
- Expected, written first: 6 to 14 signals a year (so the count bar probably fails on its own); mean between -5 and +10 bp. PASS about 1 in 10.

## Reading
- A part that passes: its option stage is written as an amendment before any option price is read (SPX quotes May 2022 on; real bid / ask).
- A part that fails only the count bar but shows mean and t above the bars is reported as "real but too rare", not a pass.
- A part that fails: closed; Carbon's idea 5 (10:00 releases) is the next test.
