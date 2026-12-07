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

## RESULT (7 Dec 2026, ~04:37 AEST): NO CANDIDATE REPLACES S1-base by the rule - but both missed on one line each and both forecast better
Script `crypto_realask_variants_v1.py`, 3,482 BTC / ETH windows, actual settlements, assumed fee (published fee about 2 points higher on every line).
- S1-base (reference): logloss 0.68684. Margin 0.02 / 0.03 / 0.04 / 0.05: +3.2% (437) / +10.5% (241, t 1.7) / +6.2% (121) / +20.1% (60). Weeks +12.7 / +10.9 / +7.2.
- M2 scorecard blend: logloss 0.68595 (better). +5.3% (237) / +19.0% (113, t 2.2) / +25.8% (50) / +35.1% (21). Weeks +21.2 / +19.3 / +16.6.
  Met every line except the count: 113 trades at margin 0.03, 150 needed. It trades less than half as often. DOES NOT REPLACE.
- S1-candle: logloss 0.68563 (best). +7.2% (464, t 1.6) / +13.3% (266, t 2.3) / +21.2% (127, t 2.5) / +28.4% (65, t 2.4). Weeks +18.1 / +22.9 / -4.0.
  Met every line except "positive in all three weeks" (last week -4.0%). DOES NOT REPLACE.
- Shown only: S1-flow about zero at 0.03 (-0.2%, 300 trades): the perp / funding / Coinbase inputs hurt under real asks. M1 +8.8% (216).
  Scorecard alone +19.5% (94), weeks +20.8 / +17.3 / +20.8, logloss 0.68623.
- Against what was written first ("no candidate replaces, M2 closest"): as expected by the rule. What was not expected: both candidates beat the
  reference at every margin and rise in order with the margin, which S1-base does not.
- Reading: on this one sample the scorecard blend and the candle inputs both look better than the pilot's model; one sample cannot say which of the
  three is truly best (the rule exists so a lucky 18 days does not pick the model). The independent sample decides.
- Next, named: the same three models on SOL and XRP (candle inputs and the M2 design built for those coins, November / December walk-forward
  models as before), then four coins together. Prereg first; the model with the best four-coin result that also holds on SOL / XRP goes into the
  dry run beside S1-base.
