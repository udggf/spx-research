# PREREG: total profit decides - S1-base, M2 and "either model clears" read forward (7 Dec 2026, ~15:20 AEST, Claude) - written before any forward window is scored with M2 or the either rule

**Owner, 7 Dec:** "do an independent review on this. I don't care if it trades ... half or so often. The only key is that it makes more profit."

## What the independent review found (`REVIEW_2026-12-07_m2-scorecard-blend-independent_v1.md`; its own code, both models retrained, no leakage found)
- Every number of the M2 result reproduces. But the swap rule judged profit per trade; the owner's test is TOTAL profit. On the 18 days, four coins,
  margin 0.03, units = sum of returns per $1 staked:
  - S1-base 500 trades +55.9 units; M2 277 trades +50.5 units. $50 fills: +37.9 against +39.4. $100 fills: +24.8 against +31.6.
    No gap is distinguishable from zero (paired by window t -0.26 / +0.08 / +0.35).
  - The 298 trades only S1-base takes made money: +8.7% a trade, +26.0 units (by-window t 1.11; XRP and the last week slightly negative).
  - The 75 trades only M2 takes: +25.8% a trade, +19.4 units (t 2.33, all three weeks positive).
  - "Either model clears": 575 trades, +13.1% a trade, **+75.2 units** ($50 fill +54.6, $100 fill +39.4); against S1-base alone +19.4 units (by-window t 2.06).
- **So the swap to M2 alone is not supported by the owner's test. It was my rule that was wrong for his question, not the arithmetic.**
- The either rule was built AFTER seeing this sample (by the reviewer). It is the union of two rules that each passed on SOL / XRP, but as a rule it is unproven.

## Rule E (the dry run's order rule from v1.8)
- For each model (S1-base snapshot, M2 snapshot): its side, cap = floor((p_side - 0.0175 - 0.03) x 100) / 100, never above 0.60; the model "clears" if the
  best ask of its side is at or below its cap.
- Order if at least one model clears: that side, limit = min(best ask + 1c, the larger cap of the clearing models). If the two clear OPPOSITE sides: no order
  (1 window in the old sample). Late guard, token check, one order per coin per window, stops: unchanged.

## Forward read (same rows and dates as `PREREG_2026-12-07_crypto-newrule-realask-rule_v1.md`: interim on or after 14 Dec 11:00 AEST, decision on or after 21 Dec)
- From the recorded rows (inputs, both chances, both books, actual settlements), four coins, fee 0.07 p (1 - p), $10 fill from the recorded book
  (best ask and $50 fill and the published fee shown): total and per-day profit of S1-base, M2 and E; each window counted once for t; by-day bootstrap.
- Two questions decide the order rule, by group of trades:
  - "S1-base only" (S1-base clears, M2 does not) and "M2 only" (M2 clears, S1-base does not).
  - A group is DROPPED from the order rule when it has at least 60 trades and a mean at or below -2% a trade.
  - A group is CONFIRMED at 100 trades or more with mean at least +4% and by-window t at least 1.5.
  - Otherwise it stays and the read repeats every 14 days. Rule E as a whole is judged by the real-ask PREREG's PASS / FAIL lines (model A's lines).
- Honest size of the job: the direct S1-base against M2 gap has a standard error of about 20 units per 18 days; two weeks will not separate them.
  The group questions are the ones that can be answered.

## Expected, written first
- Forward returns smaller than the old sample: E +3 to +7% a trade. Chance that a group is dropped by 21 Dec: S1-base only about 20%, M2 only about 15%.
  Chance E passes the real-ask lines on 21 Dec: about 35%.
