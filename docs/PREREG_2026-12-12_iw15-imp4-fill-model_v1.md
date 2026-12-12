# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 4: fill model from the live w15 orders, v1

Item 4 of "NEXT IMPROVEMENTS". Written before any live w15 order exists (12 Dec 01:10 UTC: ct-w15 runs DRY RUN; the live switch is the owner's, planned 02:00 UTC).

## Data
Live ledger `~/crypto_lab/data/w15_live/intents.csv` (VPS), rows `mode == live`, read-only copy. Columns used: best_ask_decision, best_ask_send, fill_shares, fill_avg,
filled_full, decided_at, sent_at. **Run only when >= 40 live orders exist** (about 1-2 days at ~40/day); before that nothing is computed.

## Measured (program `iw15_imp4_fill_v1.py`)
Fill rate overall and by ask band (<=0.60, 0.60-0.70, 0.70-0.80, >0.80); slippage = fill_avg - decision ask (mean, p90); ask move decision -> send; latency; partial fills.

## Re-score (a correction to simulated numbers, not a new judge)
Each simulated fill pays the live mean slippage (+ fee on the higher price); expected fill count = live fill rate of its band. Applied to:
(a) improvement 1 WF-M trades (spent PMData days) and (b) the 19 Dec recording judge's trades, reported NEXT TO the simulator's numbers.
Rule: if the live mean slippage is >= +1c, or the live fill rate is < 80%, the simulator's assumption (price = decision ask, ~95% fills) is called optimistic in every
report and the judge bar is applied to the slippage-adjusted number as well (both must pass). Otherwise the simulator stands.
Caveat stated: 40-100 live orders give a slippage mean to about +-0.5c; won/lost of live trades is NOT used here (too few for an edge read).

## ADDENDUM 1 (12 Dec ~03:40 UTC): live fills vs recordings, descriptive, from 12 Dec (Carbon's biggest-risk point: live fill selection)
Program `iw15_livefill_v1.py`: per live w15 order, the recorded ask at the decision second and at send + 0.25 s, the simulator's fill verdict vs the live status
(2x2 table) and price paid minus the recorded ask. Runs in tonight's 12 Dec job and after each later sync. Descriptive; the >= 40-order rule of this PREREG still governs any correction.
Diagnostic done before this addendum (spent data + 11 Dec): in 660 of 670 dip fills the ASK itself fell >= 1c over the 30 s (mean -9.3c), so the dip is not a
bid-pull artefact (Carbon's second concern) - recorded in RESULT_2026-12-12_iw15-imp7-oos-check_v1.md.
