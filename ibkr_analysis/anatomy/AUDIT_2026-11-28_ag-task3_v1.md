# AUDIT 2026-11-28 ~22:10 AEST: Claude's independent check of Antigravity Task 3 (Addendum v2) - `audit_ag_task3_v1.py` -> `.out`
Own code; only the 96 answered moments + teach-back 30; s045-s079 answers never read, no tuning.

1. **NaN-bid bug: confirmed.** Python `max(nan, 0.0)` = nan; pandas means skip it. s013 (2026-05-15, t 895, 7440C, ask0 $5.50; bid NaN with
   ask 0.05 from 15:51) dropped out of own / fixed 60 in `bot_rerun_clarif5_7_v1.py`. Same line in 10 Claude scripts incl.
   `price_owner_calls_v1.py`; all fixed to NaN bid = $0 (memory rule `option-pricing-nan-bid-zero`). Re-runs: see the NaN-fix section below.
2. **Hybrid-MustHave (18+TB) kappa: reproduced exactly** with Claude's own feature code and pipeline: +0.325 (96) / +0.344 (unedited 90) /
   +0.357 (unedited SPX 39), calls [50, 11, 35]. **No leak:** the same nested pipeline on shuffled labels gives kappa -0.038 mean, max +0.034
   (8 runs). Teach-back moments share no date with the 96 or with s045-s079. Candles are cut strictly before t. Caveat: it is the best of
   about 7 models tried on these 96 (model choice was outside the nesting), so +0.325 is somewhat optimistic; s045-s079 decides.
3. **E2_5m2_1h exit: reproduced exactly** on his 64 priced calls (NaN bid = $0): fixed 60 +2.59%, E2 +5.01% (trim +1.31), 120m cap +6.30%,
   median held 60 min. But E2 - fixed 60 = +2.42 points, 90% interval -1.5..+6.3 (better in 85% of resamples): not a proven gain. His own
   holds were higher still (+8.29% all / +6.15% unedited). E2 was designed after the 1m exit failed on these same trades.
4. **kNN-ShapeColor (8 in) money: partly real-looking, not clean.** Across k = 5..21 it beats 95-99% of random-direction runs and its trim stays
   positive (+1.4..+5.3%), but without its 2 best trades the mean is -1.5..+2.5%: two big winners carry it, and it was one of many money
   comparisons. Kappa only +0.11..+0.23. Keep as a secondary money benchmark, as AG froze it.
5. **AG scorer `ag_bot_score_s045_v2.py`:** NaN-safe, refuses to score before all 35 are answered, trains on the 90 unedited + 30 TB only. OK.

## NaN-fix re-runs (Claude's results of 28 Nov)
Desk pricing unchanged (no NaN at any chosen exit). Changed: bot re-run pooled own +10.0 -> +8.3%, fixed 60 +4.2 -> +2.6% (now = AG's +2.59);
chart-reader money +1.3 -> -1.1%; must-haves -3.2 -> -5.4%; bot v2 +2.7 -> +0.1%; holds to 15:55 a little worse. No verdict changed.
