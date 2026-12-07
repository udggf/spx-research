# PREREG: scorecard blend and candle inputs re-judged under the real-ask rule (7 Dec 2026, ~04:36 AEST, Claude) - written before the run

**Owner, 7 Dec:** asked whether anything from the SPY work (scorecards, trend prediction) can improve the model; "Go" to this test.

## Why
The candle-shape inputs and the learned scorecard (Carbon designs M1 / M2) were judged at the print stand-in price, now known to be wrong. Under the
real-ask rule what counts is how good the chance is against the recorded ask. The scorecard blend had a slightly better logloss on development.

## Data and candidates (nothing new is trained; no reserved year; no forward window)
- 3,482 BTC / ETH windows with a recorded t0-5 s book and the ACTUAL settlement (16 Nov - 4 Dec 2026, `books_oldrule_rich_v1.json`).
- Walk-forward chances already on disk: S1-base (the pilot's model family, the reference), S1-candle, S1-flow (`wf_s1*_preds.parquet`);
  M1 mechanics + lean, the scorecard alone, M2 scorecard blend (`wf_mech_base_preds.parquet`: p_m1, p_sc, p_m2).
- The two under test: M2 (scorecard blend) and S1-candle. Shown only: S1-flow, M1, scorecard alone.

## Rule and reading
- Same rule for every candidate: buy its likelier side at the recorded ask if p_side >= ask + fee + margin (fee 0.07 p (1 - p), as the rule was
  written); return at the actual settlement. Margins 0.02 / 0.03 / 0.04 / 0.05, the three weeks, logloss on all windows, and the return re-costed at
  the published fee beside it.
- A candidate REPLACES S1-base in the dry run only if ALL hold: logloss lower than S1-base on these windows; at margin 0.03 at least 150 trades and
  mean at least 2 points above S1-base's; also above S1-base at 0.02 and at 0.05; positive in all three weeks. It would then still need the
  SOL / XRP sample before the order path changes.
- Otherwise S1-base stays and the candidate is closed under this rule.

## Expected, written first
- No candidate replaces S1-base: differences within noise on 18 days (about 240 trades). M2 closest.
