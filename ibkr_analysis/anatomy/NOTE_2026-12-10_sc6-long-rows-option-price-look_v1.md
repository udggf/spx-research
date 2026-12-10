# NOTE: sc6 60-minute long rows priced as real same-day calls, a LOOK on already-seen years (v1)

Written 10 Dec 2026 before any option price of these rows is read. Owner: "Go" (to "Shall I run the option-price check?").
**This is a look, not a test.** The judged years 2017, 2019, 2022 were already read by sc6 (`PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md`).
It answers one practical question: do the scorecard's 60-minute long calls come near paying for real options? Its only use is the decision
below. US$0; no new data; 2021 and everything from 20 Nov 2025 on stay closed.

## Rows
- sc6 form A and form B, H = 60, all days: the **long** rows on the judged years, from sc6's own fit (train years only, as in the run).
  Check: the counts must equal the run's (A 7,796; B 7,423) before any price is read; if not, stop.
- Only days with a same-day expiry in `~/mm/in/opra_0dte` (as gmt).
- **Trades, one at a time per cell:** the first long row of the day is entered; exit 60 minutes later; the next long row at or after the
  exit may enter. Also shown: every long row (overlapping), mean only.

## Pricing (as `gmt_train2_v1.py`)
- Same-day-expiry SPY calls: **ATM** (strike nearest the close at T) and **ITM1** (highest strike at least $1 below). Ask at entry, bid at
  exit, each the last quote in the 3 minutes up to the time. Commission $0.013 per share-equivalent round trip (v3).
- Return per trade = (bid_out - 0.013) / ask_in - 1.
- **Baseline, "always call":** on the same days, the same one-at-a-time rule applied to every decision row (enter at 09:35, then each
  exit), same forms and pricing.

## Readout and words (fixed now)
- Mean return per trade, day-clustered t, by year, win rate, median; long-call mean minus baseline mean with its day-clustered se.
- **CLEAR LOSS:** the 95% range of the mean return per trade is wholly below 0. **BREAK-EVEN OR BETTER:** point mean >= 0.
  **UNCLEAR:** otherwise. Given for each form (A, B) x strike (ATM, ITM1).
- **Decision fixed now:** if form A is CLEAR LOSS at both ATM and ITM1, the live build is not started; the next step is a stronger
  scorecard. Otherwise the live build goes to the owner with these numbers.
