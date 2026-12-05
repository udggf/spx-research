# Tree direction assessment: how well do v2 (N6) and book T call SPY's direction? (5 Dec 2026, written before any run)

Owner, 5 Dec 2026: "i want to assess understand how well is our tree in directionality assessment". Claude. A description of saved out-of-sample predictions: nothing is fitted, tuned or changed; no pass / fail.

## Predictions
- **v2 = N6** (chart model, ridge "surfaces"): `n6_out/n6_wf_scores_v1.parquet`, walk-forward (each test year predicted by a fit on earlier sessions only), SPY, every 5 minutes 09:45-15:40, 10 Jan 2022 - 19 Nov 2025. Lean = call score - put score (volatility units); confidence = |lean|.
- **T** (A-line tree): `ag_a16_score_train2_v1.score_fold` arm T, SPY rows of folds 1-4 (Jan 2022 - Oct 2025), its ensemble score and chosen action on every decision row; side = call for actions 0-2, put for 3-5; confidence = score.
- Allowed dates only (`holdout_2021.keep`; nothing after 19 Nov 2025).

## Outcome
SPY move from the close of the decision bar m to the close of bar m + H, H = 15, 30, 60 minutes (END-labelled bars, `lw_common`), in basis points; also with the mean move of all rows at that horizon removed (so a model that just leans "up" gets no credit for the drift).

## Measures (each model, each horizon)
1. Hit rate: share of rows where the lean's sign matches the move's sign, all rows and by confidence tenth (top tenth, top 1%).
2. AUC of the lean (signed) for "up" against "down".
3. Mean signed move in bp (following the lean), all rows and by confidence tenth, with day-clustered 95% intervals.
4. The same split by year, by time of day (to 11:00 / 11:00-14:00 / after 14:00), and by lean side (call vs put).
5. Baselines on the same rows: always "up"; the last 15-minute move (momentum); its opposite (reversal).
6. Cost lines for reading the bp: about 1.3 bp (measured round-trip cost of a next-day ATM option in SPY terms) and about 4 bp (break-even of a same-day ATM option).
