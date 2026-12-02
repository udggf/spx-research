# The one read of the sealed months (May to October 2026) for the four frozen forward books

**Written 19:15 AEST, 2 Dec 2026, by Claude (0DTE session), on the owner's order, BEFORE any row, score or outcome of a sealed day is built.** Owner, about 19:25 AEST: "Well, yeah, do it now. Do it on the still six months." He was told first that it can be done once, that the roadmap kept these months for a design that had passed its four bars, and that none has. It is his rule and he changed it.

## 1. What is read
- **The books, exactly as frozen today** (train2 `~/mm/ag_work/a17_fwd/`, nothing retrained, nothing re-chosen): T (frozen tree, `model/T_*`), S (SPY-only network, `model_s/`), TS (SPY-only tree, files hash `ec4f78c40ac89a6e`), TQ (sequence tree, files hash `71006079d9513db1`), each with the quantile and drift stored in its meta file. All four were fitted on data to 31 Oct 2025 with early stopping and quantile choice on Nov 2025 to Apr 2026. None has seen a day after 30 Apr 2026.
- **The days:** every SPY session from 1 May 2026 to 31 Oct 2026 in the moomoo one-minute files (the training feed; no Yahoo bars). Inputs come from the unchanged A16 feature code (`ag_a16_prep_symbol_train2_v1.py`, the same text replacements as the forward prep, with other dates). Bars after 31 Oct 2026 are not loaded.
- **Warm-up:** rows from 2 Feb 2026 are scored only so that the rolling threshold (the quantile of the previous 60 scored days) exists on 1 May, as in the A16 walk-forward where each test window followed its validation window. No trade before 1 May is counted or shown.
- **Trade rule:** the forward scorers' own functions (`ag_a17e_forward_score_nocap_train2_v1.py`: `book_scores`, `sim`; `ag_a15_score_train2_v1.rolling_thr`). Three ledgers a book: capped at 2 a day with the 10-minute gap (the form A16 scored); no cap, gap kept; **no cap and no gap, which is the judged ledger** (owner, 19:01 AEST today).
- **Real option prices:** the SPY at-the-money quote caches already on train2 (`claude_cache_spy1dte`, `claude_cache_spy0dte`, 126 sessions of May to Oct 2026), through the A15 pricing function unchanged (`price_fold5_options`: buy at the ask at the entry minute, sell at the bid at the exit minute, $1.40 commission, an empty bid is $0). Next-day expiry is the primary; same-day is shown beside it.
- **Benchmark:** the A17d plain-reversal rule on the same bars and days (fade the last 15 minutes when that move is in its strongest tenth of the previous 60 days; 15-minute hold; one position at a time).

## 2. What is reported, for every book and ledger
Trades, trades a day, share of calls, share of winners, mean cents of SPY move a trade, the day-clustered t, the day-by-day t (one mean a day, as in A16), the mean without the 5 best days, May to July against August to October, the total, the mean after the 9-cent cost reference; on real quotes: trades priced, net % a trade, t, net % without the 3 best days, and the drop counts. Against the benchmark: the paired day-by-day difference after 9 cents a trade on both sides, over all counted days (no trade = 0).

## 3. Reading rule, per book, on the judged ledger (unrounded figures)
- **PASS** only if all hold: at least 120 trades; mean at least +12 cents a trade; day-by-day t at least 2.0 for book T and at least 2.5 for books S, TS and TQ (they were added after the freeze); mean above zero without the 5 best days; and on real next-day option prices a net result above zero.
- **FAIL** if the mean is at or below zero, or the net result on real next-day option prices is at or below zero.
- **UNCLEAR** otherwise (above zero on both, not a pass).
- "Better than the benchmark" is claimed only with a paired difference of t at least 2.
- Four books give four chances. A single PASS among four is stated with that caveat; the higher bar for S, TS and TQ is the allowance for it.

## 4. What the read can and cannot show, stated first
A trade swings about 173 cents. With 200 to 300 trades the standard error is 10 to 12 cents, so a true +13 cents will often land anywhere from -10 to +35. A PASS needs roughly +22 to +30 cents; a FAIL needs a result at or below zero. A true small edge will most likely read UNCLEAR. I expect: FAIL or UNCLEAR for every book (about 8 in 10), because the tree lost on real quotes in its last test and the network's result depended on the random start.

## 5. What follows
- PASS: the book earns the next stage (paper trading on live option quotes during the session); the owner decides.
- FAIL: the book is closed; its nightly ledger may keep running as a record, and no version of it is re-tuned on these months.
- UNCLEAR: the nightly record continues and is read with these months added as one earlier sample.
- **After this read May to October 2026 is no longer unseen** for these books or for any later design of either line. That is the price of the read, and it is paid whatever the result.

## 6. Checks before the result is read
An independent review of the three scripts against this plan. The inputs are built first (the row counts and dates are checked, no outcome is printed). The result is read once, in full, and logged whatever it is.

## 7. After the independent review, before the read (2 Dec 2026)
The reviewer found no fault in the scoring logic (same calls as the forward scorer, counting from 1 May only, threshold from earlier days only, benchmark as A17d, verdict as section 3). Changes made before the read:
- Everything that can fail (loading and scoring all four books, the thresholds, the benchmark) now runs before the first trade is simulated, so a crash cannot leave one book's trades on disk without the others.
- Guards: at least 60 warm-up days and exactly 127 counted sessions (1 May to 30 Oct 2026), or the script stops.
- The VIX file is the training file (`oos/VIX_History_ext.csv`, to 25 Nov 2026), not the forward copy: section 1's "same replacements as the forward prep" is wrong on that one point. The check prints any input day missing from it.
- The option pricing function rounds its net figure to 0.01%. If a book's next-day option net lies within 0.005% of zero the verdict says so and the trades file decides.
- 30 Oct 2026 has no option quotes in the cache: its trades count in cents and are listed as dropped in the option lines.
