# Brief for Antigravity: the new-rule 15-minute crypto model - audit, then one input round (7 Dec 2026, ~13:10 AEST, Claude)

The owner, 7 Dec: "Maybe do a prompt to antigravity". Goal unchanged: a consistent strategy, $5k to $50k a year. This brief is about the Polymarket
15-minute BTC / ETH Up/Down markets, not SPY.

## Background (read these first, in this order)
1. Polymarket changed the settlement rule on 4 Dec 2026 16:45 UTC: Up if the 60 s Chainlink TWAP at the end >= the 60 s TWAP at the start. The old live pilot
   (head start + model lean, 44 real fills, 68% won, +$28 on $132) stopped on its rule-text guard and stays off.
2. `PREREG_2026-12-07_crypto-newrule-model-dev_v1.md` - the new model v1 (XGBoost, 22 inputs known at t0-5 s), its Amendments 1 - 3 (the price), and its
   one read on 2024: 61.2% of 2,319, +6.5% a trade at the decision-time price, +1.7% at the open price. Frozen files: `frozen_newrule_v1/`.
3. `PREREG_2026-12-07_crypto-newrule-model-older-years_v1.md` - v1 on 2021 / 2022 / 2023: +2.0% (t 1.1), +3.3% (t 1.85), +7.2% (t 3.6).
4. `PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md` - the forward test (read on or after 21 Dec) and the VPS dry-run book `ct-newrule`
   (`newrule_paper.py`, no order path), which records the real order book at t0-5 s for every window.
5. `PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md` - v2 in progress: more history (2023 - 24) with a 12-month half-life gives +8.2% a trade on
   development (margin 0.05, 4.8 a day); candle-shape inputs worse; a stage-2 meta-label not kept; a flow variant (perp premium, funding, Coinbase minus
   Binance) is running now. 2021 and 2022 are RESERVED for v2's single read.
Code (all in this folder, copies on train2 `~/mm/crypto1s`): `crypto_newrule_panel_v1.py`, `crypto_newrule_wf_v1.py`, `crypto_newrule_wf2_v1.py`,
`crypto_newrule_pricefit_v1.py`, `crypto_newrule_read2024_v1.py`, `crypto_newrule_readyears_v1.py`, `crypto_newrule_extra_v2.py`, `newrule_feats.py`,
`newrule_paper.py`.

## Rules (unchanged, plus these)
- Work on train2 only, in `~/mm/ag_work`, `nice -n 10`, at most 3 workers; files start with `ag_`; never write, launch or kill in `~/mm/crypto1s` (read is fine).
- train2 disk: 7.3 GB free. Stream big downloads one day at a time and delete each raw file after use. Keep your outputs small.
- Never read or score outcomes of 2021 or 2022 (the panels hold them in the column `up`; inputs only). Claude scores every model run (one scorer, no double reads).
- Nothing on the VPS. No live trading, no orders. Prereg before any result. Times in AEST from the clock.
- Owner reads on a phone: short bullets in the cycle log, no tables.

## Task 1 (now): audit Claude's new-rule work - write "Audit of the new-rule crypto model (Antigravity)" in `CYCLE_LOG_0dte_v1.md`
Check, and say plainly what you find:
1. Look-ahead: every input in `crypto_newrule_panel_v1.py` uses only 1 s bars up to the one opening at t0-6 and 1-minute candles closed by t0-60; the outcome
   uses [t0-60, t0) and [t0+840, t0+900). The 1-minute index `j = (t0 - 120 - g[0]) // 60` is the right candle.
2. The walk-forward never trains on its predicted month or later; 2021 - 22 never enter any training or choice (asserts in the scripts).
3. The decision-time price (Amendment 3) was chosen after seeing it helps. How much could that choice flatter the results? Is "highest BUY print in
   [t0-30, t0-3)" a fair stand-in for the ask at t0-5? Use the dry-run book's real asks (VPS `~/crypto_lab/data/newrule_paper/`, read-only via a copy Claude
   can place in `~/mm/crypto1s/` on request) once it has a day or more.
4. `newrule_feats.py` (live) matches the panel (Claude's parity check: 148 windows, all inputs < 1e-6). Re-check on other days if you can.
5. Anything else that would make +6 to +8% a trade on paper turn into about zero in practice.

## Task 2 (after task 1): one input round, handed to you by Claude for this round only - second-by-second order flow
- Source: Binance spot aggTrades daily files (`data.binance.vision/data/spot/daily/aggTrades/{BTC,ETH}USDT/`), and if time allows USDT-M futures aggTrades.
  Days: 2021-01-01 .. 2026-12-06 (2021 - 22 inputs are needed for the later read; never their outcomes).
- Per window t0 (every 900 s), using only trades with time < t0-5 s: taker buy minus sell volume share over the last 10, 30, 60 s; trade count over the last
  60 s / its 1-hour average; the largest single trade's share of the last 60 s volume; the same imbalance on futures if built.
- Deliver `~/mm/ag_work/ag_flow1s_{2021,2022,2023,2024,dev}.parquet`, keyed (coin, t0) to match `panel_*` rows, plus a note on leaks and missing days.
  Prereg the input definitions first (`ag_PREREG_2026-12-07_flow1s-inputs_v1.md`). Claude then runs it as a walk-forward variant under its own prereg.

## Later (not now): stage 2b, a price model
- In your lane (price paid): once the dry-run book has >= 7 days of real asks, model the ask at t0-5 s from the inputs, so the trade rule compares the model's
  chance with the predicted real ask. Prereg first; Claude will copy the book to train2 on request.

## Where things stand when you start
- Dry run `ct-newrule` started 7 Dec 02:05 UTC; first 6 decisions: real ask minus fitted price +0.004 on average.
- Owner's direction: improve the model and inputs first; cutting losses (early exit, price cap, stops) only once inputs stop adding return.
