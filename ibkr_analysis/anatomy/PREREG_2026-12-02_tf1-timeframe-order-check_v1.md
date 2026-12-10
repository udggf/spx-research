# PREREG TF1: are the owner's cross-timeframe reads valid? Waiting for the short timeframes, and short timeframes turning first

**Status:** plan, written and committed before the run. Claude, 2 Dec 2026, about 18:10 AEST. An identification check ("is the read right, and how early"), not a trading rule and not a model. The forward books are not touched.
**Owner (2 Dec 2026):** "Those pattern reads are something I would like to check if they're valid or not. Especially ... if a longer time frame was going up but the one minute and five minute shows no sign, I would do things like hold, pause ... But when it's the opposite, because longer time frames take longer for the candlesticks to rebound or to show on the pattern, it might be the opposite case." And: "even if we're not doing predictions every minute ... they're still really important inputs."

## 1. Nearest earlier tests, and why this differs
- **Cycle 31** (2 Dec): six of his reads as entry events, judged by whether a lead found in past months carried into the next month. None did. It asked "does a rule built on the read pay next month", not "is the read itself right".
- **Layers 5, 7, 8** (22 Nov, inventory row 25): waiting for confirmation on ONE timeframe finds real turns more often (71-76% against 55%) but enters about 1.7 ATR late.
- **This check** is the two-timeframe question he describes, in both directions, on states the models already compute at every 5-minute decision.

## 2. Data and definitions (fixed now; all from columns already in `ag_a12_dataset.npz`, which the no-hindsight check covered)
- SPY, every 5-minute decision 09:45-15:40, Dec 2018 to 30 Apr 2026 (about 133,000 rows). May-Oct 2026 not loaded.
- **Long timeframe (the hour):** UP if the hourly midline is rising (`h1_slp` at or above +0.25) and price is above it (`h1_vs_ma` above 0); DOWN is the mirror; otherwise FLAT.
- **Short timeframes (1 and 5 minutes):** UP if both midlines are rising (`slp1` and `slp5` above +0.5) and price is above the 1-minute midline; DOWN is the mirror; otherwise SILENT.
- **A fresh short sign:** the short state is UP or DOWN now and was not that state at the decision 5 minutes earlier.
- **Outcome:** SPY move from the close of the next minute to 15, 30 and 60 minutes later, in cents at a $680 price.

## 3. The two questions
**Q1. Long timeframe has a direction; is waiting for the short timeframes right?** Among moments where the hour is UP or DOWN, the move in the hour's direction when the short timeframes (a) agree, (b) are silent, (c) point the other way. If waiting is right, (a) should beat (b). Also: from a silent moment, how many minutes until the short timeframes agree (same day), and how much of the move has gone by then.
**Q2. Short timeframes turn first; is that an early read of the long one?** Among fresh short signs that the hour does not yet share (hour FLAT or opposite): how often the hour takes the short side within 30 and 60 minutes, against how often it does so from the same hour state with no fresh sign; and the move in the sign's direction.

## 4. How it is read
- Every figure with a day-clustered t, and split 2019-2021 / 2022-Apr 2026.
- **VALID READ:** the difference named in the question (Q1: agree minus silent; Q2: with the sign minus without) has pooled day-clustered t of at least 2 in absolute value and the same sign in both periods. Otherwise **NOT SHOWN**.
- A valid read is not a profitable rule. The cost reference stays 5.7 cents (same-day) and 9 cents (next-day); a read can be right and still be worth less than it costs to trade. That is reported beside it.
- No variants: the thresholds above are not revisited after the result.

## 5. Cost
- None. Seconds of train2 CPU.

## RESULT (2 Dec 2026): Q1 NOT SHOWN; Q2 a weak early hint when the hour is flat, a failed turn more often than not when the hour is opposite. The difference statistic of section 4 was biased (it selected days containing both kinds of moment) and was replaced after the first read by a difference over all rows with a day-clustered standard error; the first figures are discarded. Full text in `CYCLE_LOG_0dte_v1.md`, "TF1 RESULT"; numbers in `tf1_results_v1.json` under `corrected_differences_all_rows_day_clustered`.
