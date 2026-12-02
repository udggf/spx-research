# PREREG design N3: the honestly scored tree deciding at every one-minute close. One change to N1, same gate

**Status:** plan, committed before the dataset is built or anything fitted. Claude, 2 Dec 2026, about 23:30 AEST by the server clock. train2 CPU only.
**Owner (2 Dec, late):** "Try 1m tree if 5m interested, if diff shows" (try a one-minute tree beside the five-minute one and see whether it differs). Covered by the same night's instruction to carry on with the tree work.
**Nearest earlier test:** A11 (1 Dec) decided every minute, with a network and the old scoring; A12 moved to five-minute decisions to cut overlapping rows and did not lose anything measurable. A one-minute tree with the honest target and exits has not been run.

## What N3 is
- **N1 exactly** (real cents in volatility units, squared error, cap at the 99.8th percentile, four exit styles a side, the within-day band, 68 inputs with day-level bands, five seeds, the same folds, the same null run, the same gate G) **with one change: a decision at every one-minute close from 09:45 to 15:40** (about 356 a day, was 72).
- Dataset: `ag_n1m_dataset.npz`, built by a copy of Antigravity's N1 prep in which only the five-minute filter is switched off. Allowed rows only, asserted as in N1.
- **Integrity check before any fit:** every row of the one-minute file that falls on a five-minute close must equal the same row of the N1 file exactly (inputs, outcomes, exit minutes). The N1 file passed Antigravity's no-hindsight test; identical rows inherit it, and the other minutes go through the same code.
- **Two settings scale with the number of rows a day, stated now:** the rows-a-leaf minimum starts at 7,500 (five times N1's 1,500, so a leaf still covers about as many days), with the same audit of 30 distinct days; and incomplete days (a missing minute bar) are left out of the null run's shuffle, which needs equal days.
- The entry rule is unchanged: score in the top 2% of the previous 60 sessions and above 9 cents, one position at a time.

## What is judged
1. Null run: must find nothing. 2. Gate G, as N1: 30 trades in each test year, mean above the 9-cent cost, 3 of 4 years positive, t at least 1.5.
- **"A difference shows"** is answered by the gate itself and by two numbers beside N1's: trades in the four test years (N1: 13) and their mean (N1: -103 cents).
- If G passes: final models frozen, no reserved-year read without the owner. If G fails: logged, no further variant.

## What I expect, said first
- **G most likely fails (about one chance in ten of a pass).** The one-minute rows are five times as many but mostly repeat the five-minute ones (outcomes overlap almost entirely), so the tree has little more to learn from; with honest scoring it has found almost nothing to predict. More decisions a day do give more chances for a score to clear 9 cents, so the trade count should rise above 13; I do not expect those trades to be better.
- Cost: about an hour of prep and one to three hours of fitting on train2 CPU.

## Amendment 1 (2 Dec 2026, about 23:40 AEST by the server clock; BEFORE the dataset was finished and before any N3 fit)
**Owner:** "1m version should be same as cross market; the key I wanted to say is check possibility of re-entering any minute rather than every 5m."
1. **N3 now carries the 42 cross-market columns as well,** so it is N2 at one-minute decisions and the like-for-like comparison is N2 (five-minute, cross-market) against N3 (one-minute, cross-market). The columns are recomputed at every one-minute decision by `n3_xmkt_1m_train2_v1.py` with the same arithmetic as cycle A15; on every (date, minute) the A15 file also holds they must be identical, or nothing is fitted. 110 inputs.
2. **The question to answer is his:** does being able to enter, and to re-enter, at any minute help. On the one-minute grid the entry rule already allows it (a new trade may start at the first decision at or after the previous exit, which is now any minute). Reported for it, beside the gate: how many entries fall off the five-minute marks and their mean; how many are re-entries within 5 minutes of the previous exit and their mean; the same for later entries the same day; and N2's figures on the same lines.
3. Nothing else changes: the same null run, gate G, rows-a-leaf start of 7,500 and leaf audit. The queued chain was stopped before it had run anything and replaced.
- **Expectation, unchanged:** a pass is unlikely (about one chance in ten). The re-entry lines may show a difference in the count of trades; with trade counts this small a difference in their mean will not be readable.
