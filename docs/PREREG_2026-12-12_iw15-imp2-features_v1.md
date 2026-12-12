# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 2: in-window features + 10-seed mirror ensemble, v1

> **WITHDRAWN (12 Dec ~01:02 UTC), never built or scored.** A second session was running the same task in parallel and committed its own item-2 PREREG
> (`PREREG_2026-12-12_iw15-imp2-features-ensemble_v1.md`, commit a7afcb7) and replaced `iw15_feats_v2.py` / `iw15_build_v2.py` with its version a minute later.
> To keep ONE pre-registered test per item, this file is void; the other PREREG is the item-2 test. (The parity-checked v2 rows I built at 00:59 UTC used my
> feature set and are overwritten by the other session's build; no outcome was computed from them.)

Written before any v2 row is built or scored. Item 2 of "NEXT IMPROVEMENTS" (HANDOVER_15m_inwindow_v1.md). Code `iw15_feats_v2.py`, `iw15_build_v2.py`.

## Inputs added (Binance 1 s only; bars ts <= n-1; mirror-consistent)
- `lsdrem` = log(sig sqrt(Vf)): expected sd of the rest of the closing-TWAP move = seconds-left x volatility.
- `z_fast` = z / sig_ratio_1s: distance to strike in units of the last-5-min 1 s volatility over the time left (second seconds-left x volatility interaction).
- `lock` = share of the 60 closing samples already observed (0 before s = 840; inert in the s <= 600 cell, kept as listed).
- `D5` = c - K5 and `K5_K` = K5 - K, K5 = Binance strike of the 5m market open at n (t5 = t0 + 300 floor(s/300), capped at t0+600 = the 5m market
  that closes with this 15m one): the 5m/15m same-close strike gap.
- **Chainlink-vs-Binance gap: NOT added.** Chainlink history on train2 covers only 21 Nov - 5 Dec 2026 (+ December ticks) - cannot be trained over
  2025-2026 without using the judge period, and the strike check (11 Dec) put Chainlink vs Binance strikes at ~1 bp (sd 0.75-1.3 bp) vs a 20-30 bp window sd.
- Recipe otherwise unchanged (mirror rows, P_fair base margin, depth 4, eta 0.05, mcw 500, subsample/colsample 0.7, 560 rounds). Ensemble = seeds 0-9, mean chance.
- Training rows: the SAME sampled seconds as v1 (same seed rule and chunks), so v1-vs-v2 is paired; parity of z / pfair / y vs v1 rows is checked.

## Stage A - model quality on Binance labels (no Polymarket data)
Fit on rows t0 < 1 Jul 2026, validate on Jul-Sep 2026 rows. Arms: v1_s0 (= the deployed recipe), v1_ens, v2_s0, v2_ens.
Primary metric: logloss on validation rows with tau 300-871 (the cell trades s 60-600). Paired per-day bootstrap (10,000) of the gain vs v1_s0.
**Choice rule:** among v1_ens, v2_s0, v2_ens, the lowest tau 300-871 logloss whose day-bootstrap gain vs v1_s0 has lower 95% > 0.
If none qualifies -> step 2 FAILS at stage A (v1_s0 stays; stated).

## Stage B - executable diagnostic on the spent PMData days (no training on them)
The chosen arm refit monthly exactly like improvement 1 WF-M (cuts 1 Sep / 1 Oct / 1 Nov, Binance rows before the cut), scored with the unchanged simulator
on `rec/quotes_pmd6.parquet` (cell P, arms A/B, d2/d5, 0.25 s match). Compared with improvement 1's WF-M v1 run on the same days.
**Bar B (arm A d2):** all-days c/share >= WF-M v1 + 1.0c AND Nov c/share >= WF-M v1 Nov. Diagnostic only (data spent) - it can only stop the line, not license it.

## Stage C - the judge (our recordings, once)
If A and B pass: freeze the chosen arm refit on Binance rows t0 < 1 Dec 2026 (`model2_<fs>e<n>_cut20261201`, sha256 per seed in meta) and score it as a
SECONDARY arm "A-v2" in the 19 Dec recording judge (12-17 Dec at 150 ms, LAT 0.25; 18 Dec separate at LAT 0.20), same simulator, cell A unchanged,
run once alongside the frozen primary (model_cut20261201). The primary judge of addendum 4 is not changed.
**Swap bar (A-v2):** >= 50 fills, >= +2c a share after fees, info b lower 95% (day-clustered) > 0, d5 > 0, and c/share >= the primary arm's on the same days.
Only then is the w15 model swap proposed to the owner (exact steps in the handover; not deployed by Claude).
