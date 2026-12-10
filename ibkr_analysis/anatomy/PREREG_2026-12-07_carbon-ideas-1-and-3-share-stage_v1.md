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

## Amendment 1 (review of `cid_train2_v1.py`, before any number)
1. Part B window: TLT 1-minute bars are held from November 2018 only, so part B covers Nov 2018 - 19 Nov 2025 (less the reserved days), about 6 years, not from
   2016. The result records the first and last day used and the number of sessions.
2. Part A price series: moomoo's adjusted daily file starts in 2010, so part A uses the Yahoo unadjusted SPY closes with the dividend added back on each
   ex-date (dividend files 1993-2014 and 2015 on), as cycle 32 did.
3. Part A signals a year: vetoed sessions stay in the denominator.
4. Pass bars are tested on unrounded values. Part A also gets the "real but too rare" flag of the Reading section.
5. The auction file's full hash is stored in the part B result; the minute closes are checked against the daily file's scale before the minute-true secondary.
No look-ahead, no reserved-gap bridge and no off-by-one was found by the reviewer.
- Filing note: commit df63994 (before the run) carried the fixed script, but its copy of this amendment text was wrong: a stale scratch file from another session
  was appended by mistake. The text above is what the script's "amendment 1.x" comments implement; the file was restored and corrected after part A had run.

## RESULT, part B (7 Dec 2026; train2 `cid/cid_B_result_v1.json`): FAIL, closed
- 26 Dec 2018 - 19 Nov 2025, 1,401 sessions, 189 auction days, 122 through the correlation and SPY gates, 47 signals (8.5 a year; bar 18).
- Signal +5.0 bp (t 0.62), 45% winners, median -2.6, without the best 3 -4.5. Non-auction days with the same TLT jump: +2.2 bp (69). Difference +2.8 (t 0.27).
  2022-2025: +0.7 bp (24). By year: 2019 -0.9, 2020 +23.0, 2022 -34.8, 2023 +29.8, 2024 -25.5, 2025 +7.8.
- Every bar missed. An auction-time TLT jump says nothing about SPY for the rest of the day. As expected (written first: -5 to +10 bp).

## RESULT, part A (7 Dec 2026; train2 `cid/cid_A_result_v1.json`): FAIL by the written bars; a share-level lead, rare
- 1994 - 19 Nov 2025 (30.6 years): 154 signals, 5.0 a year (bar 18: missed by far). Mean +29.45 bp (bar 30: missed by half a point), t 3.15 (bar 2.6: met),
  59% winners, median +19.1, without the best 3 +23.4.
- Controls: placebo lags 16 / 23: -9.7 bp (313 days); other calm days +2.5 (3,786); all days +4.6. Signal minus placebo +39.2 bp (p 0.0012; bar 20 and 0.05: met).
- 2020-2025: 17 signals, +56.8 bp, t 1.34, and -0.4 without the best 3 (bar "above 0": met on the mean only).
- Decades: 1994-99 +11.4 (36), 2000-09 +40.2 (52), 2010-19 +21.8 (49), 2020-25 +56.8 (17). Above the 200-day +25.0 (96), below +43.7 (47).
- By previous VIX close: under 20 +8.4 (66, t 0.9); 20-28 +28.7 (67); over 28 +98.1 (21, 81% winners). The 10-day window alone +34.7 (102, t 2.82); the 20-day
  alone +17.7 (51, t 1.28).
- Minute-true, 2016 on (15:50 reading, buy 15:58, sell 15:55 next day): 32 trades, +50.2 bp (t 2.31), 59% winners, +24.5 without the best 3; years 2016 +20.2
  (6), 2018 -11.8 (2), 2019 +3.0 (7), 2020 +204.9 (3), 2022 +27.5 (8), 2024 +30.3 (2), 2025 +148.1 (4).
- Verdict by the written rule: FAIL (count 5 a year against 18; mean 29.45 against 30), and not "real but too rare" by the letter. Carbon's 24 a year and +38 to
  +48 bp are not there. What is there: about 5 days a year, about +30 bp, clearly above the placebo lags, weak when VIX is under 20.
- No option is priced (the rule: only for a part that passes).

## Information added after the part A result (rule written before it is run; not a rescue, no bar is changed)
- Question: is the effect tied to the 10- and 20-day windows (Carbon's mechanism), or is it any calm day some days after a shock?
- Lag profile: for each lag k = 1..30, calm days (|r| <= 0.65%, the t+1 veto, 31 lags inside the segment) with |r_{t-k}| >= 2%: count and mean next-day return.
  No step-down condition. Shown for all days and for previous VIX close <= 28.
- Reading: "window-tied" if lag 10 beats the mean of lags 8, 9, 11, 12 by at least 15 bp AND lag 20 beats the mean of lags 18, 19, 21, 22 by at least 15 bp.
  Otherwise "generic": a calm day after turmoil, and the mechanism claim is dropped. The diagnostic script reuses the reviewed loader; it is itself not
  separately reviewed (information only).

## RESULT of the lag profile (7 Dec 2026; train2 `cid/cid_lagprofile_v1.json`): NOT window-tied. Part A is closed
- Calm days by the lag of a 2% day, next-day mean in bp (count about 165-245 a lag): lag 8 +23.3, lag 9 -18.9, **lag 10 +30.7**, lag 11 +19.9, lag 12 +11.9,
  lag 14 +26.3, lag 16 -18.7, lag 18 +14.8, lag 19 +14.8, **lag 20 +17.9**, lag 21 +12.7, lag 22 +14.4, lag 23 +17.4, lag 30 +26.0, lag 6 -22.2.
- Lag 10 minus its neighbours +21.6 (bar 15: met); lag 20 minus its neighbours +3.7 (bar 15: missed). By the written reading: not window-tied.
- The scatter from one lag to the next is about as large as the effect (+31 at lag 10, +26 at lags 14 and 30, -19 at lags 9 and 16), and with previous VIX at
  28 or under lag 10 is +12.6 and lag 20 +8.7. Calm days with any 2% day in the last 30 sessions: +2.3 bp (2,061); with none: +3.0 (2,184): no general drift.
- Carbon's placebo lags were 16 and 23; lag 16 happens to be the second-worst lag of the thirty (-18.7), which is what made "signal minus placebo" look like
  p 0.001. Against the whole lag profile the signal is one high lag among several.
- Verdict: the vol-window mechanism is not supported; part A stays FAIL and is closed. No option stage, no forward record.
- Next, as written in the Reading section: Carbon's idea 5 (10:00 releases; JOLTS dates held, ISM dates by rule), share stage. Tonight: the booked
  exhaustion-close test on QQQ / DIA / IWM.
