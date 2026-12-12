# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 1: walk-forward refits re-scored on the PMData days (DIAGNOSTIC), v1

Written before any model below is fitted or scored. Item 1 of "NEXT IMPROVEMENTS" in HANDOVER_15m_inwindow_v1.md.

## Question
On the PMData L2 judge (addendum 3, one model cut 5 Sep) arm A d2 faded Sep +6.87c -> Oct +1.76c -> Nov -2.98c a share. Is that MODEL AGEING
(a refit close to the traded day fixes it) or the MARKET catching up (makers price the same information; a fresh model does not help)?

## Status of the data
The 24 PMData bundles (8 Sep, 22 Sep, 6 Oct, 20 Oct, 3 Nov, 17 Nov x BTC/ETH/SOL/XRP) are SPENT as a judge. This is a diagnostic only: it cannot license
a live change by itself and nothing here is trained on PMData or on our recordings (Binance 1 s rows only). No new PMData quota is used.

## Models (same recipe as model_cut20260905: features iw15_feats_v1, mirror rows, XGB depth 4, eta 0.05, mcw 500, subsample/colsample 0.7, seed 0, 560 rounds)
Training rows = `train_rows_v1.parquet` + `train_rows_2026-10-01_2026-12-01_v1.parquet` (Binance only), rows with t0 < cut (`iw15_build_v1.py fitcut <cut>`).
- **WF-M (monthly, primary):** cut 1 Sep -> scores 8 Sep, 22 Sep; cut 1 Oct -> 6 Oct, 20 Oct; cut 1 Nov -> 3 Nov, 17 Nov (the live rule of addendum 4).
- **WF-D (daily, secondary):** cut = 00:00 UTC of each scored day (6 models) = the freshest model possible.
- Reference: the spent run with cut 5 Sep for all days (`iw15/pmd6_trades_v1.parquet`), re-reported by month/day by the same code.

## Scoring (unchanged simulator `iw15_step3_v1.py sim`, quotes `rec/quotes_pmd6.parquet`, outcomes `rec/outcomes_v1.parquet`)
Cell P, arms A (ask 0.55-0.80) and B (0.55-0.60), d = 2 primary and 5, match at n + 0.25 s, fee 0.05 BTC / 0.01 others, one entry per market, all markets.
Reported per arm x month and per day: fills, won %, mean price, c a share, and the difference to the cut-5-Sep reference on the same day.

## Reading rule (fixed now; arm A d2)
- **AGEING supported** if WF-M Nov >= reference Nov + 2.0c AND WF-M Oct >= reference Oct (refit helps where the old model was oldest, does not hurt elsewhere).
- **MARKET (not ageing)** if WF-M Nov <= reference Nov + 1.0c AND WF-D Nov <= reference Nov + 1.0c.
- Otherwise UNDETERMINED (6 days, ~380 fills a month: +-3c noise per month is expected; stated).
- Secondary: early-in-month days (8 Sep, 6 Oct, 3 Nov; 2-7 days after the monthly cut) vs late days (22 Sep, 20 Oct, 17 Nov; 16-21 days after) under WF-M.
  Ageing predicts early > late.

## Consequence
- AGEING -> keep the monthly refit rule (addendum 4) and pre-register (separately) a semi-monthly refit for the live w15 model; no change to the 19 Dec judge.
- MARKET -> refits cannot rescue the cell; effort shifts to items 2-3 (features, entry band) and the fill model; the 19 Dec judge stays as frozen.
- UNDETERMINED -> no change; noted.
No model swap for the w15 bot can come from this diagnostic alone (the live model is already the 1 Dec refit).
