# PREREG 2026-12-12 (~04:15 UTC) - IMPROVEMENT 10: does w15 lose when E2's cross-coin lean opposes it? (Fable's design) - DIAGNOSTIC, v1

Source: owner's case (13:45 window: E2 3 x DOWN won, w15 ETH UP lost) + Fable `reviews/fable_cross_answer_v1.md` ($0.49; prior ~20%). Written before computing.
Earlier related tests all failed (market-wide move, S1/M2 agreement, 5m/15m mismatch) - stated.
## Definition (fixed)
A = mean over BTC/ETH/SOL/XRP of logit(E2 walk-forward p_up at the window open, `iw15/e2wf_octnov_v1.parquet` column E2wf), signed to w15's side (+ = agrees).
opposed: A <= -0.12; aligned: A >= +0.12; neutral: rest (reported).
## Data
Dip-rule fills (`imp7_pmd6_rule.parquet`, WF-M) on the PMData days covered by E2wf: 6 Oct, 20 Oct, 3 Nov (spent; diagnostic).
## Reading
Continue (live logging of A with every w15 decision, judge 19-25 Dec) only if opposed c/share - aligned c/share <= -4c AND the same sign on all three days.
Otherwise drop. No live filter from this either way.

## RESULT (12 Dec ~04:17 UTC, one run): **DROP**
372 dip fills on 6 Oct / 20 Oct / 3 Nov: aligned 111 fills +1.33c (66.7% won); neutral 194, -1.10c; opposed 67, +0.58c (68.7%).
opposed - aligned = -0.75c (needed <= -4c); by day opposed - aligned: 6 Oct -12.0, 20 Oct +13.7, 3 Nov -4.5 (signs differ) -> DROP.
w15 fills against E2's lean were not worse; the 13:15 / 13:45 windows are anecdote. No live change; no logging needed.
