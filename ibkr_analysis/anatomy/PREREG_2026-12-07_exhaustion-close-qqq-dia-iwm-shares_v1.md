# PREREG 7 Dec 2026: the exhaustion close rule on QQQ / DIA / IWM, share stage

Booked by the owner on 7 Dec 2026 ("book that for tonight"). Free: data held, no paid request. Written and committed before any number.

## Why, and what the record already says
- The exhaustion close rule passed on SPY (`PREREG_2026-12-07_exhaustion-close-reversal_v1.md`: 79 trades 2016-25, +52.8 bp, 77% winners) and is part 3 of
  Trading Model V1. The goal needs more trade nights of that quality, on nights Model V1 does not already trade.
- Already on record, so the expectation is low: cycle 34 and the breadth test (other names signal mostly on SPY's own days; breadth adds no days); setup 1 as
  QQQ / DIA / IWM calls FAILED on all three (6 Dec). This test is the same question for the exhaustion close rule, and its headline is NEW nights, not the fund itself.

## Rule (frozen; nothing is tuned)
- The SPY rule exactly as frozen, applied to each fund on its own 1-minute bars: regime (the fund's 15:56 price above its own 200-day average of closes, or
  yesterday's VIX close > 28), IBS <= 0.15, stretch A or B, the same FOMC / CPI / jobs veto on the next session, entry at the 15:57 close, the same exit
  (gap-up open >= +0.35%, else first strong close, at most 5 sessions), one trade at a time per fund, dividends added back.
- Data: QQQ, DIA, IWM minute bars held from Nov 2018 (`hss_train2_v1.load_min`: early closes and reserved rows dropped). The 200-day average is built from the
  minute file's own closes and restarts after the reserved gap, as in the SPY test, so signals exist from about Sep 2019 to 22 Dec 2020 and from about
  late Oct 2022 to 19 Nov 2025 (about 4.4 years). Dividends: `~/fwdD/data/QQQ_div_current.csv`, `DIA_div_current.csv`, `~/mm/betf_out/IWM_div.csv`.
- Self-check before any fund number: the new script run on SPY must reproduce the 79 trades of `ecr_result_v1.json` exactly.

## Measures (fixed now)
- Per fund: trades, trades a year, mean bp, t, winners, median, by year, above / below the 200-day average, and the mean of an ordinary hold of the same length.
- A fund's signal night D is NEW when none of these holds: SPY's own rule signals on D-1, D or D+1 (raw signal, whether or not a trade was open); an SPY
  exhaustion trade is open over the night of D; a Trading Model V1 day (F1 from `~/dipq/plan.json`, setup 1 from `setup1_call_result_v1.json`) falls on D-1, D or D+1.
- Pooled new nights: every date on which at least one of the three funds enters on a NEW night; that night's return is the mean of the funds' trades entered on it.
- Information: SPY shares from the 15:57 close of D to the 15:57 close of D+1 on the pooled new nights (would the cheap carrier, SPX, have moved?); SPY's own
  exhaustion trades inside the same window.

## Reading (fixed now; owner's rule of 7 Dec: no "without the best N" bar or headline)
- FUND HOLDS (information, the SPY bars): winners >= 65%, mean >= +20 bp, t >= 2, positive in >= 60% of the years with >= 3 trades.
- **NEW NIGHTS PASS (the verdict):** pooled new nights >= 5 a year, mean >= +20 bp, t >= 2, winners >= 60%, positive in >= 60% of the years with >= 3 nights.
  Only then does an option stage follow (it would need paid quotes: the owner's yes to an amount first).
- NEW NIGHTS FAIL: closed for these three funds; no option stage. A fund that holds only on SPY's own nights adds nothing, because those nights are already
  traded through SPX at lower cost.
- Three funds are read, so one fund passing alone is weak; the pooled number decides.

## Expected, written first
- The rule holds on the funds' shares about as on SPY (mean +30 to +60 bp, winners 65-75%). Most signal nights are SPY's nights. Pooled new nights 4 to 8 a year,
  mean +10 to +30 bp. NEW NIGHTS PASS about one in four.
