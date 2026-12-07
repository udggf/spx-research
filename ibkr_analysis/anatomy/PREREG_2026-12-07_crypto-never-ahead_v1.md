# PREREG: tackling the "never ahead" losses (7 Dec 2026, 22:45 AEST, Claude) - written before any rule below is scored

**Owner, 7 Dec:** "Can we tackle never ahead?" Earlier: "The highest Sharpe ratio, like I always say."

## What is known before the test
- The 574 either-model trades of 16 Nov - 4 Dec (four coins, entry at the recorded ask, actual settlement): 233 lost. Of those, 127 (55%) were
  "never ahead": the bought token's minute price never reached 0.60 in minutes 1 - 14 (`crypto_realask_loss_factors_v1.py`).
- Already scored on the same paths (`PREREG_2026-12-07_crypto-newrule-exit-rules_v1.md`): price-level stops SL30 / SL20 at ANY minute cut both total
  and Sharpe (HOLD +76.2, Sharpe 12.0; SL30 +21.4, 4.7; SL20 +40.1, 7.5). The rules below differ: one fixed checkpoint minute, and two families that
  act before or instead of the pre-open entry. Their results are unknown.
- All 23 entry factors together could not tell losses from wins on unseen days (AUC 0.516). Whether they can tell "never ahead" from the rest is unknown.
- How many winners are behind at minutes 1 - 5, and how the minute-1 / minute-2 prices sit against the entry ask, have NOT been looked at.

## Data (as the exit test)
- `exit_paths_v1.json` (train2 ~/mm/crypto1s): Polymarket minute price history of the bought token for each trade; minute k = the last print in
  seconds 60k to 60k + 59 after the open. Market prices, NOT recorded bids or asks: a sale is charged 2c under the minute's price, a purchase 2c over
  it, and the taker fee 0.07 p (1 - p) on each side. A trade with no price at the minute a rule needs is held (A) or skipped (C), counted.
- Entry inputs for B: the same 23 factors as the loss-factor script, turned to the side bought.

## Rules, fixed now (flat stake; return per $1 = proceeds / cost - 1; HOLD = buy at the pre-open ask, hold to settlement)
- **A. Early cut at one checkpoint** (bought at the pre-open ask as now; looked at once, at minute k; sold there if the price is at or below X):
  A1 k=2 X=0.40; A2 k=2 X=0.30; A3 k=3 X=0.40; A4 k=3 X=0.30; A5 k=5 X=0.40; A6 k=5 X=0.30.
- **B. Skip trades predicted to be "never ahead"** (logistic regression C=0.3 on the 23 standardised factors, target = never ahead; scores only from fits
  that never saw that day, GroupKFold 6 by UTC day, as the loss-factor script): B1 skip the top quarter of predicted risk; B2 skip the top half.
- **C. Confirm, then enter** (no pre-open purchase; at minute k buy at the minute's price + 2c + fee only if that price is at or above the trade's
  pre-open ask, i.e. not behind): C1 k=1; C2 k=2; C3 k=1 and the price + 2c at most 0.60 (the live price ceiling); C4 k=2 with the same ceiling.

## Reading (same bar as the exit test)
- Daily Sharpe (annualised, every calendar day, days without trades 0), total, worst drop, worst day, weeks.
- A rule is WORTH A FORWARD TEST only if all hold: Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; better than HOLD in at least two of
  the three weeks; and still above HOLD's Sharpe when every in-window price is charged 4c instead of 2c (A and C; B has no in-window price).
- Also reported for each rule: how many of the 127 never-ahead losses it avoided or cut, and how many winners it cut or skipped.
- If one or more qualify, the single best by Sharpe is named; nothing goes into the live pilot without the owner, and it gets a forward read first.
  If none qualifies: recorded as no gain, and the next idea is named.
- Twelve rules on one sample: the best will look better than it is. Minute prices are coarse.

## Expected, written first
- A: no rule qualifies (a market price that is roughly fair costs the spread and fee to sell; the any-minute stops already failed). Chance ~10%.
- B: no rule qualifies (the same inputs could not tell losses apart; never ahead is most of the losses). Chance ~10%.
- C: removes a large share of the never-ahead losses but pays more for the trades it keeps and skips the ones that start behind and win; total most
  likely below 90% of HOLD. Chance a C rule qualifies ~20%.
- Chance that at least one of the twelve qualifies: ~30%.

## RESULT (7 Dec 2026, ~22:55 AEST): NONE OF THE TWELVE QUALIFIES - every rule lowers both the total and the Sharpe ratio; holding is still best
`crypto_never_ahead_v1.py` (train2). Check: 127 never-ahead losses reproduced. HOLD: total +76.2, Sharpe 12.0, worst drop 18.5, worst day -13.4.
- A, early cut: A1 (min 2, <= 0.40) +49.1, Sharpe 9.2; A2 (min 2, <= 0.30) +54.3, 9.8; A3 (min 3, <= 0.40) +44.0, 9.5; A4 (min 3, <= 0.30) +62.8, 10.2;
  A5 (min 5, <= 0.40) +35.1, 6.2; A6 (min 5, <= 0.30) +51.2, 8.7. They do cut never-ahead losses (A3: 102 of 127) but also 26 - 59 winners, and every
  sale is at a roughly fair price less spread and fee. Worst day improves (-13.4 to -6.8 / -10.3); better than HOLD in at most 1 of 3 weeks.
- B, skip predicted never-ahead: the inputs cannot see it coming (AUC 0.531 on unseen days). B1 skips 144 trades, of which 35 never-ahead losses and
  83 winners: +53.7, Sharpe 9.6. B2 +31.2, 7.3.
- C, confirm then enter: avoids almost all never-ahead losses (113 - 117 of 127) but skips 152 - 294 winners and pays more for the rest:
  C1 +16.7, Sharpe 7.9 (worst day -1.3); C2 +13.2, 4.3; C3 +8.7, 6.4; C4 +8.1, 5.0.
- Descriptive (after the rules): behind the entry price at minute 2 - 5: never-ahead losses 91 - 92%, winners 29 - 36%. Being behind early is common
  for winners too, and the market's price already says how likely a comeback is.
- Against what was written first: A and B as expected; C failed harder than expected (total 11 - 22% of HOLD). Chance written ~30%; none qualified.
- Reading: the never-ahead losses are the cost of the 40% the rule expects to lose. They are not visible before entry, and getting out early or waiting
  to confirm gives up more from winners than it saves. **Next:** the lever left is what is bought and how much, not when to leave: (1) the 5-minute
  momentum split on the forward rows (already written as a forward read); (2) stake by which model cleared, weights written before the 14 Dec read.
