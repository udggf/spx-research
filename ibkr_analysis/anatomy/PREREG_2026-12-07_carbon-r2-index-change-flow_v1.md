# PREREG 7 Dec 2026: Carbon round 2, idea 1: S&P 500 additions, forced closing flow in the other stocks, share stage

Source and record check: `research/CARBON_2026-12-07_round2-ideas.md` (not on file; Carbon's evidence is asserted for this claim). Free data only. Written and
committed before any SPY number on these days is read. The change list was parsed before this file (414 rows, about 20 a year); no price was looked at.

## Thesis (Carbon's)
- When a large company joins the index in place of a small one, index funds must sell a slice of every other member at the close of the last session before the
  change takes effect (T-1), to pay for it. SPY should be pushed DOWN into that close, more so the larger the gap in value.

## Data (all free, all on train2)
- Changes: the public page "Historical components of the S&P 500" (effective date, added and removed ticker), parsed by `spchg_parse_v1.py`.
- Value of a company at the close of T-2 (known before the trade): Yahoo daily close, put back on the unsplit basis of that day, times the share count last
  reported at or before T-2 (Yahoo fundamentals; where the history starts later, the earliest count, flagged). A ticker Yahoo no longer carries has no value.
- Gap of a T-1 date = sum of added values less sum of removed values, in $ billion. A date where any value is missing is "incomplete": it stays out of the
  verdict and is reported apart (with the gap from the values that are known).
- SPY 1-minute bars, 4 Jan 2016 - 19 Nov 2025, reserved rows dropped; T-1 must be a full session held.

## What is NOT tested here
- Carbon's other side (a large member bought for cash, funds must BUY the rest): it needs the cash share of each deal, collected by hand, and the acquired
  companies have no free price history. Stated, not run. A pass on the selling side would justify that work.

## Measure and reading (fixed now; no "without the best N" bar)
- Trade (shares): sell SPY at the 15:45 price of T-1, cover at the 15:59 price. Signed return = minus SPY's move. Unit: bp (1 bp = 6.8 cents at $680).
- **Verdict cell: complete dates with a gap of +$30B or more.**
  **FOUND:** at least 12 dates in the window, mean signed return >= +6 bp (Carbon's low figure; an option trade of 14 minutes needs about 2 bp plus margin),
  t >= 2, AND the mean is larger than both neighbours in the day profile (the same 14 minutes on T-2 and on the effective day T) AND the size buckets rise
  ($0-10B < $10-30B < $30B+).
- NOT FOUND otherwise: closed; no option stage; the buying side is not built.
- Full profile (information), as Carbon asked: every 15-minute window from 14:00 to 16:00 on T-1 (the last one also as 15:45-16:00); days T-5 to T+2 for the
  15:45-15:59 window; buckets $0-10B, $10-30B, $30B+; the incomplete dates; third-Friday dates apart from the rest (index option expiry and the quarterly share
  rebalance fall on the same close).
- Coverage is reported first: dates in the window, complete dates, and every date of +$30B with its tickers, so a wrong value can be seen.

## Expected, written first
- 15 to 30 complete dates of +$30B or more in 9 years (about 2 to 3 a year, fewer than Carbon's 5 to 6), mean inside +/-3 bp. NOT FOUND about six in seven.

## Amendment 1 (independent review of `spchg_caps_v1.py` and `spchg_test_v1.py`, before any SPY number)
- Values: Yahoo's closes and share counts are both on today's split basis (checked on one name), so value = close x count with no conversion.
- A share count is used only if its period ended 90 days or more before T-2 (a period-end count is published later); otherwise the earliest count, flagged.
- A failed download is no longer stored as "not carried": the data step stops and is run again. The "last close in the week before T-2" lookup had a date
  arithmetic bug across month ends (it could only lose a value, not give a wrong one): fixed.
- Two share classes of one company on the same date count once (same Yahoo company name). Yahoo's name is written beside the list's name so a reused ticker
  can be seen; the large additions are printed for a check by eye before the test step.
- The neighbour and bucket comparisons in FOUND use unrounded means; a cell with fewer than 3 dates cannot be beaten (so FOUND fails). Coverage counts are of
  dates SPY holds. Incomplete dates of +$30B are listed in the result file.
- T-1 / T-2, the short's sign, the clock columns and the thresholds were found correct.
- Added during the data step (no SPY number read): Yahoo answers HTTP 400 "Data doesn't exist" for 15 tickers it no longer carries (delisted since); that answer
  is now stored as "not carried" like a 404, so those companies have no value and their dates are incomplete, as the plan says.

## Amendment 2 (after the data step, before any SPY number)
- Coverage: 222 change rows on 159 T-1 dates in the window; only 43 dates are complete, because Yahoo no longer carries most removed companies (124 of 206).
  Dates with a known gap of +$30B or more: 38; complete and outside the reserved rows: 13 (the verdict cell, just over the 12 needed).
- Three of those 13 are spin-offs (DOW 2019, OTIS + CARR 2020, GE Vernova 2024): the new company is handed to holders and nothing has to be bought, so they do
  not fit the thesis. The verdict cell stays as written (13 dates); the cell without spin-offs (10 dates) and the wider cell on known values (incomplete dates
  included, spin-offs out) are shown as information.
- On incomplete dates the missing removed company may have been bought for cash (funds then receive cash, which offsets the purchase) or for shares of another
  member (no offset). That is not sorted here, so those dates are information only. The names of the large additions were checked by eye against Yahoo's names.

## RESULT (7 Dec 2026, after Amendments 1 and 2; train2 `cid/spchg_result_v1.json`): NOT FOUND
- Coverage: 159 change dates in the window, 145 held by SPY, 40 complete; known gap of +$30B or more on 34 held dates, 13 of them complete (the verdict cell).
- **Verdict cell (13 dates, short SPY 15:45 to 15:59 on T-1): mean -9.6 bp (bar +6: FAILS; the sign is the other way, SPY ROSE), t -1.38, SPY fell on 31% of dates.**
  Dates: LVS 2019 +15.8, KDP+ON 2022 +22.3, PLTR+DELL 2024 +19.2, SMCI 2024 +5.6 against TSLA 2020 -52.6, OTIS+CARR 2020 -54.1, DASH 2025 -40.0, APP+HOOD 2025 -11.3.
- Day profile, same 14 minutes: T-2 -9.0, T-1 -9.6, T (effective day) -6.0, T+1 -7.3: nothing special about T-1. Size buckets: $0-10B +1.5 (10), $10-30B +2.2 (10),
  $30B+ -9.6 (13): not rising. To 16:00 instead of 15:59: -4.5. All sessions, same window: +0.4 bp (2,206).
- Information: without the dates marked spin-off (9; the mark also caught TSLA, whose removed company had a spin-off, so this cell wrongly leaves TSLA out):
  -0.6 bp. Wider cell on known values, incomplete dates included, spin-offs out (30 dates): +0.2 bp (t 0.04). All 145 change dates: -2.3 bp (t -1.28).
  Third Fridays 9 of the 13: -8.2; other days -12.9.
- Against the expectation written first (15-30 dates, mean inside +/-3 bp, NOT FOUND six in seven): fewer dates (13) and a mean outside the band on the wrong side.
- Reading: on the days a large company joined, SPY did not sag into the close; if anything it rose, and the neighbouring days look the same. Carbon's count
  (5-6 a year) was about 3 a year on values that can be checked. Closed; no option stage; the buying side (cash deals) is not built.
