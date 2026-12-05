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

## RESULT (5 Dec 2026; `td_assess_train2_v1.py`, `td_result_v1.json`; descriptive)
- Rows: v2 (N6) 69,840 decisions on 970 days; T 68,904 on 957 days. N6 leans call 72% of the time, T 60%.
- **Hit rate** (sign right), 15 / 30 / 60 min: N6 51.5 / 51.8 / 52.2%; T 51.0 / 51.7 / 51.8%. **"Always up" on the same rows: 51.8 / 52.3 / 52.9%.** AUC 0.510-0.517 (0.50 = coin).
- **bp per decision following the lean**, 15 / 30 / 60: N6 +0.18 / +0.30 / +0.67 (drift removed +0.15 / +0.23 / +0.52; 60-min interval +0.12 to +1.26); T +0.07 / +0.19 / +0.39 (intervals include 0). Always up +0.07 / +0.15 / +0.35; 15-min momentum +0.11 / +0.27 / +0.59.
- **Most confident tenth**, 60 min: N6 +1.96 bp (interval -0.27 to +4.79), T +1.92 bp (+0.04 to +3.90). **Top 1%**, 60 min: N6 +2.35 bp (-1.5 to +6.0), T +5.24 bp (-1.2 to +11.6). Tenths 1-8 are flat and jumpy (no smooth ranking).
- **Calls vs puts:** call leans are right 52-54%; put leans are right only 48.4-49.3%, yet earn slightly more bp than calls with the drift removed (fewer, larger right calls).
- Years: N6 above 0 in every year at every horizon (small); T negative in 2022 at 60 min (-0.63). Time of day: N6 strongest before 11:00 (60 min +0.86); T strongest 11:00-14:00.
- **Reading:** both trees have a real but tiny direction skill, 1-2 points of hit rate above a coin and about the same as "SPY drifts up" plus 15-minute momentum. Only the most confident tenth moves enough to be visible (about 2 bp in 60 minutes), which is about the cost of a next-day option (1.3 bp) and under a same-day option (about 4 bp).

## Addendum (owner, after the result: "1m 5m 15m"): the same measures at 1, 5 and 15 minutes (`TD_HS=1,5,15`, `td_result_short_v1.json`)
- 1 minute: N6 hit 49.9%, -0.02 bp; T 49.8%, +0.02 bp; AUC 0.505 / 0.502: a coin. No tenth differs.
- 5 minutes: N6 50.8%, +0.05 bp (top tenth 51.9%, +0.22); T 50.0%, -0.01 bp (top tenth +0.28); always up 51.0%.
- 15 minutes: as in the main result (N6 51.5%, +0.18 bp; T 51.0%, +0.07; top tenth N6 +0.42, T +1.00).
- Reading: neither tree reads the next 1-5 minutes at all; what little skill exists appears only from about 15 minutes and grows to 60.
