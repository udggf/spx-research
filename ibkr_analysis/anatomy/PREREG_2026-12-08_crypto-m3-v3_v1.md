# PREREG: M3 version 3 - chart structure TOGETHER WITH the settlement-side inputs, one model (8 Dec 2026, 20:17 AEST by the VPS clock, Claude) - written before v3 is fitted

**Owner, 8 Dec:** "V3 for m3" (after: M3 v2's win rate at real prices is too low - 53.5% - and asking it for more edge does not raise it).

## Why this design
- v2 reads direction (AUC 0.553 on the unseen Mar - Oct 2026) but the market already prices most of what candle structure shows. S1-base and M2 win
  more (58.6% / 61.4%) because their inputs include the settlement side: where the price sits against the 60 seconds that form the start average.
- On the same unseen months S1-base (walk-forward) has AUC 0.5575, log loss 0.68811; M2 0.5582 / 0.68805 (measured before this was written).
- v3 asks: does chart structure ADD to the settlement-side inputs when both are in one model? If yes, v3 is a better core model than S1-base, with
  S1-base's kind of win rate; if no, structure has nothing left to give beyond what the pilot already uses.

## Inputs and models (fixed now; XGBoost depth 3, 300 trees, rate 0.05, subsample 0.8; fit BTC + ETH 2025 with mirror training; nothing tuned on 2026)
- v3 = v2's 74 inputs + S1-base's 22 inputs (H30 / H60 / H90, late share, last 5 s, 60-second range, moves over 1 - 240 minutes, RSI, volatility,
  volume ratio, taker shares, the other coin's head start and 5-minute move, hour, weekday, coin flag), from the development panel.
- S1m (the fair comparison) = S1-base's 22 inputs alone, same fit year, same mirror training.
- Mirror for S1's inputs: head starts, last-5-s and all moves sign-flipped; RSI -> 100 - RSI; taker share -> 1 - share; the rest unchanged.

## Reading and bars
1. Unseen months Mar - Oct 2026 (BTC + ETH, 47,040 windows): log loss, AUC, right where side chance >= 0.55 and >= 0.60, share saying Up.
   **v3 is A BETTER CORE MODEL only if** AUC >= S1-base walk-forward's 0.5575 + 0.003 AND log loss < 0.68811 AND AUC >= S1m's + 0.003 (so the gain is
   from structure, not from the mirror or the fit year).
2. Alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement, the 7 Dec test (side chance >= ask + 0.07 p (1 - p) + 0.03):
   **v3 is a pilot candidate only if** bar 1 holds AND it passes the 7 Dec bar (>= 100 trades, >= +4%, t >= 1.5) AND wins at least 58.6% AND earns at
   least +11.2% a trade (S1-base's figures on the same test).
- Both: an independent review, then recorded-only, then the forward read, then the owner. Bar 1 only: recorded-only. Neither: the structure line
  is closed as "nothing beyond what S1-base and M2 already use", and the next test is named.

## Expected, written first
- Structure overlaps S1-base's inputs (v1 correlated 0.69 with S1-base). AUC gain over S1m +0.001 to +0.004. Chance bar 1 holds ~30%; both ~12%.

## RESULT (8 Dec 2026, 20:18 AEST by the VPS clock): v3 is NOT a better core model - chart structure adds nothing to the settlement-side inputs
`crypto_m3_v3_v1.py` (train2; output `research/m3_v3_v1.out`).
1. Unseen Mar - Oct 2026 (47,040 windows): S1-base walk-forward log loss 0.68811, AUC 0.5575 (right 57.2% where >= 0.55, 61.4% where >= 0.60);
   M2 walk-forward 0.68805 / 0.5582; M3 v2 0.68902 / 0.5529; S1m (S1-base's inputs, mirror, fit 2025 only) 0.68866 / 0.5543;
   **M3 v3 (structure + S1-base's inputs) 0.68861 / 0.5544**: +0.0001 over S1m, -0.0031 under S1-base walk-forward. BAR 1 NOT MET.
   v3 puts 70% of its importance on structure inputs and still gains nothing: they repeat what the head start and RSI already say.
2. Alone at the recorded asks (7 Dec test): S1-base 500 trades, won 58.6%, +11.2%, t 2.65; M2 277, 61.4%, +18.2%, t 3.21; S1m 419, 55.1%, +7.5%, t 1.57;
   M3 v3 420, won 53.8%, +4.8%, t 1.01. BAR 2 NOT MET.
- Against what was written first: at the low end of expected (gain +0.0001 against +0.001 to +0.004).
- **The structure line is closed** as written: v1, v2 and v3 show candle structure carries no information beyond what S1-base and M2 already use.
  M3 v2 stays recorded-only (cheap), nothing more is built on it.
- **A lead from the comparison rows:** the same S1-base inputs fitted once on 2025 (S1m) score AUC 0.5543 and +7.5% a trade; the walk-forward S1-base
  (refitted as time moves) scores 0.5575 and +11.2%. How recently the model was fitted is worth about a third of the edge.
  **Next test (rules first):** fit age - S1-base and M2 refitted with data ending 1 week / 1 month / 3 months / 11 months before each test week,
  scored on the unseen months and at the recorded asks; if fresher is better, the live snapshots get a refit schedule (owner's call).

## CORRECTION to the "lead" above (8 Dec 2026, 20:21 AEST): the S1m / walk-forward gap is NOT clean evidence about fit age
S1m differs from the walk-forward S1-base in three ways, not one: the fit data (2025 only), the tree settings (depth 3 with no minimum leaf weight
against depth 4 with min_child_weight 500 and column sampling) and mirror training. "Worth a third of the edge" was overstated. The fit-age test
(`PREREG_2026-12-08_crypto-fit-age_v1.md`) changes only the fit data.
