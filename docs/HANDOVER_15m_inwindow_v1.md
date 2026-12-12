# HANDOVER - 15m in-window entries (more trades from E2's edge by also entering DURING the 15-min window)

Session 12 Dec 2026 (Claude sub-agent). Read this first to continue cold. Scripts: `crypto_15m_inwindow/` (repo) = train2 `~/mm/crypto1s/iw15/` (copied with scp).
Outputs on train2 `~/mm/crypto1s/iw15/`. train2 disk is ~97% full (5 GB free): keep outputs small.

## Plan and rules
- Coordinator brief: step 1 model (fair value for 900 s + E2-style mirror residual, Binance-only training before 1 Oct); step 2 rules on pm_ud prints, dev Oct,
  judge ONCE 1-15 Nov; step 3 confirm at REAL asks on our full-window recordings once >= 5 days exist.
- Fable design critique BEFORE building: `crypto_15m_inwindow/reviews/fable_design_{prompt,answer}_v1.*`, thread `iw15-design`, cost $0.23 (Fable total $184.76 / $190).
  Adopted: step 2 can only kill or license step 3; conservative fill (only taker-BUY prints of our side, worse of print and estimated ask); delay at the measured
  timestamp lag (+5/10/20 s shown); one primary cell (tau 840-300, ask 0.55-0.80, side ahead); margin search only {0.02, 0.03, 0.05}; bar +3c/share.

## Status by step
0. Facts (no outcomes):
   - data-api trade timestamps = match time rounded (api - websocket exchange ts: median +0.30 s, p90 +0.99, p99 +1.27; sides agree 100% on 1,618 matched trades).
     NOT block time. `iw15_apilag_v1.py`, output train2 `iw15/apilag_20261211_v1.parquet`.
   - ask minus print on our recordings (11 Dec 14-22 UTC, 121 markets): p75 BTC 1c, ETH 1c (2c at 0.45-0.70), SOL 1.45c, XRP 2c -> h = 0.01 BTC, 0.02 others.
     `iw15_rec_parse_v1.py` (recordings -> quotes/trades parquet, ~8 min per day), `iw15_rec_gap_v1.py` (log `iw15/rec_gap_20261211_v1.log`).
   - pm_ud Oct - 15 Nov: 17,386 15m markets, 5.7 M in-window prints, none capped (`iw15_pmtrades_v1.py`).
1. **STEP 1 DONE.** PREREG `crypto_15m_inwindow/PREREG_2026-12-12_iw15-step1-model_v1.md`. Code `iw15_feats_v1.py` (features + fair value), `iw15_build_v1.py train|fit|grid`.
   1.47 M training rows (4 coins, 6 random seconds per quarter-hour window, 1 Jan 2025 - 30 Sep 2026); fit to 30 Jun, validation Jul-Sep.
   Validation logloss: P_fair 0.43513, P_fair recalibrated 0.43450, **residual 0.43127** (better in all tau buckets: 600-871 0.6100 -> 0.6076; 300-600 0.4652 -> 0.4610;
   120-300 0.3035 -> 0.3000; 0-120 0.1204 -> 0.1181); calibration slope of the residual 0.97-1.06. Raw P_fair slope 1.04-1.11 (> 1 = slightly UNDER-confident, i.e. V a bit too large - as in the 5m implied-sd check).
   **Choice (prereg rule): residual.** Model train2 `iw15/model_v1/iw15_resid.json` (sha256 in `step1_model_meta_v1.json`), 560 rounds. Log `crypto_15m_inwindow/step1_fit_v1_log.txt`.
2. **STEP 2 DONE - FAIL (judged once).** PREREG `crypto_15m_inwindow/PREREG_2026-12-12_iw15-step2-rules_v1.md`; RESULT `crypto_15m_inwindow/RESULT_2026-12-12_iw15-step2-judge_v1.md`.
   Inputs: E2 walk-forward Oct/Nov all coins `iw15_e2wf_v1.py` -> `iw15/e2wf_octnov_v1.parquet`; per-second model grid `iw15/grid_2026-10-01_2026-11-16_v1.parquet` (15.3 M rows).
   Evaluator `iw15_step2_v1.py dev | judge M | explore | judgediag M` (~1 min, 8 procs).
   - DEV Oct: margin 0.03 chosen; P +0.80c, 102/day, 70.8% won, Sharpe 2.9, info b 0.05 [-0.32, 0.42].
   - **JUDGE 1-15 Nov: P -1.34c/share, 81/day, won 69.6% at 0.703, $-72.68 at $3, Sharpe -4.6, boot [-3.80, +1.12], b 0.21 [-0.17, 0.59] -> FAIL.**
     G2 early breakout -1.36c, G3 last 12-45 s -1.06c (40 trades), G4 favourites -3.27c (280/day) -> FAIL. Low-fee coins not better (G5 not supported).
   - Causes: no information beyond the in-window price (b ~ 0 both months); edge decays monotonically with delay 2 -> 20 s (latency, not information);
     filled signals lose vs unfilled (+5.8c would-have) = adverse selection / price drift at the fill.
   - Arm F (model-gated favourite, PREREG `PREREG_2026-12-12_iw15-F-favourite-gate_v1.md`, Oct only, 30 cells): best -0.04c, none >= +1c -> dropped, not taken further.
   - Post-judge bound (Fable's suggestion; cannot change the verdict): all Nov P signals priced at last print + h: **+3.38c (d2), +2.08c (d5)**; unfilled won more
     than filled at the same price band (selection, not only drift). So executable truth for P is somewhere in [-1.3c, +3.4c]: only real asks can settle it.
   - Fable review of the result: `crypto_15m_inwindow/reviews/fable_result_{prompt,answer}_v1.*` ($0.25): reading = "no slow information beyond the in-window price;
     what remains is a seconds-scale lead a 150 ms-held taker cannot keep"; prior 5-10% that real asks clear +1c at d5; suggests E2 capacity instead.
     NOTE: Fable also suggested resting pre-open bids - that conflicts with the owner's rule (no resting / maker bids on crypto); not proposed.
3. **STEP 3 (pre-registered, NOT run yet - needs 7 recorded days):** PREREG `crypto_15m_inwindow/PREREG_2026-12-12_iw15-step3-realask_v1.md` - cell P unchanged at REAL
   recorded asks, match at n + 0.25 s (filled only if the ask has not risen), first 7 full UTC days from 12 Dec (~19 Dec), once. Bar: >= 50 fills, >= +2c, b lower > 0, d5 > 0.
   Simulator `iw15_step3_v1.py` (dry-run on random inputs passed; real code path untested on real model values because Binance 11 Dec 1 s was not yet published).
   E2 universe needs `iw15/rec/e2side_v1.parquet` (coin, t0, e2side) - not built; without it all markets count as "E2 did not trade" (stated in the output).

## Owner inputs received mid-session (12 Dec)
- Gemini practitioner claims (unverified) -> pre-registered as secondary arms G2 (early breakout >= 0.80 in first 5 min), G3 (last 12-45 s, model >= 0.96, ask <= 0.89),
  G4 (favourite 0.75-0.92 at tau 540-60), G1 avoid-variant (minute 9-11 at 0.70-0.80), G5 per-coin split.
- Data lead "Ligengxin96/polymarket-data-samples" (checked metadata only, 12 Dec): it is a COMMERCIAL vendor (outcometick.com). Free sample = ONE day
  (2026-12-09, all products, tarball 488,731,639 bytes, sha256 fc2a72de...d875, from github.com/outcometick/polymarket-data-samples releases) with tick books,
  last trades, Chainlink 1 s and Chainlink TWAP-60 s; the full archive (from ~8 Aug) is PAID per day. So it cannot replace the 5-day wait unless the owner buys it.
  The one free day (9 Dec) would be one extra out-of-sample real-ask day for step 3 - NOT downloaded: needs the owner's explicit go (file download rule).

4. **FIRST LOOK at real asks (owner, 12 Dec; NOT the judge)** - PREREG step 3 ADDENDUM 1 (committed before scoring): 11 Dec ~14:00-22:00 UTC recordings,
   arm A = cell P as frozen, arm B (owner, added before any scoring) = same with ask <= 0.60. Binance 11 Dec from the public API -> `iw15/spot1s_recent/`
   (`iw15_fetch_recent_v1.py`; the feature loader uses it only for days missing in spot1s_full). Strike check `iw15_strike_check_v1.py` (Gamma priceToBeat via the
   shared-close cache `sameclose/strikes_v1.json`; also writes `iw15/rec/outcomes_v1.parquet`). Result: see section FIRST LOOK below.

## FIRST LOOK at real asks - 11 Dec 2026 ~14:00-22:30 UTC recordings (one session; NOT the judge) - log `crypto_15m_inwindow/firstlook_20261211_v1_log.txt`
- Coverage: 140 recorded 15m markets (35 per coin, BTC/ETH/SOL/XRP; hour 14 partly unreadable - corrupt gzip on the VPS file too); 156 Gamma outcomes.
- Strike check: official priceToBeat / finalPrice vs Binance 60 s mean: sd ~0.75-1.3 bp, still falling at k = 3 s (Chainlink window sits >= 3 s behind Binance);
  official up == (final >= strike) in 156/156. Effect < 1 bp vs a 15-min sd of ~20-30 bp: not material for s <= 600.
- Arm A (P as frozen, FAK at seen ask, match at +0.25 s): **79 trades, fill 95%, won 79.7% at mean 0.661, +13.2c a share** (d5: 99, 77.8% at 0.656, +11.7c).
  Per coin c/share (n): BTC +14.1 (23), ETH +7.9 (22), SOL +9.0 (15), XRP +21.6 (19). Unfilled 4 (+27c would-have). Quote survival through 0.25 s 81%.
- Arm B (ask <= 0.60): **34 trades, fill 90%, won 73.5% at 0.567, +16.4c** (d5: 47, 70.2% at 0.567, +13.0c). Unfilled 4 (-6.7c).
- Up share 65% (A) - a one-session sample of ~35 correlated windows per coin on a single trend can produce this; bootstrap/Sharpe are undefined with one day.
  It contrasts with the Nov print judge (-1.34c), which is consistent with the print proxy being pessimistic (bound up to +3.4c) - but proves nothing yet.
  The 7-day judge (12-18 Dec) stays the decision.

## External order books (owner-approved downloads, 12 Dec; PREREG step 3 ADDENDUM 2, committed before scoring)
- **HF aliplayer1/polymarket-crypto-updown - SKIPPED:** 29 GB total (15m order book BTC/ETH/SOL/XRP 4.2 GB). markets.parquet 15m end 27 Dec 2025 - 21 Apr 2026;
  sampled 15m order-book parts hold 26 Apr 2026 data. Nothing after 7 Aug (pre-TWAP) -> not used; only markets.parquet + README kept in `~/mm/crypto1s/ext_hf_updown/`.
  Its fetcher `iw15_ext_hf_v1.py` (stream + reduce + delete) is unused.
- **Zenodo PolyOrderBooks 15m** (`~/mm/crypto1s/ext_zenodo_polyob/`, md5 verified): 21-24 Aug 2026 (50 ms hold regime), BTC 33 / ETH 31 / SOL 34 / XRP 31 markets;
  labels agree with pm_ud official 129/129. 1 s change-only snapshots -> scored as **COARSE UPPER BOUND, not a judge** (about a 1 s match delay).
  Model `iw15/model_cut20260807` (same recipe, 560 rounds, rows before 7 Aug - nothing from these days trained on). `iw15_ext_zenodo_v1.py`; log `crypto_15m_inwindow/zenodo_coarse_v1_log.txt`.
  | arm | d | trades | fill | won | mean price | c/share |
  |---|---|---|---|---|---|---|
  | A (0.55-0.80) | 2 | 84 | 98.8% | 63.1% | 0.644 | **-1.83** |
  | A | 5 | 85 | 92.4% | 68.2% | 0.644 | +3.34 |
  | B (0.55-0.60) | 2 | 43 | 93.5% | 58.1% | 0.572 | +0.35 |
  | B | 5 | 38 | 88.4% | 65.8% | 0.571 | +8.05 |
  Up share 32-40%. Per coin A d2: BTC -14.8c (24), ETH -0.1 (22), SOL +9.8 (19), XRP +0.9 (19). Four days, ~130 correlated windows: noise dominates
  (d2 vs d5 flip sign). Together with the 11 Dec first look (+13c A / +16c B on one session) and the Nov print judge (-1.3c): no consistent edge shown yet.
- Owner's lead (3) - polydata5/polymarket-updown-5m-ws Chainlink TWAP files - not needed (labels are official; Gamma strikes); not downloaded.

## PMData L2 JUDGE (tick books, 150 ms regime; PREREG step 3 ADDENDUM 3, committed before any download) - judged ONCE: **both arms FAIL the bar**
- Data: PMData Day Bundles l2 (Yes = Up book; Down ask = 1 - Up bid), days 8 Sep, 22 Sep, 6 Oct, 20 Oct, 3 Nov, 17 Nov 2026 x BTC/ETH/SOL/XRP = 24 bundles,
  **quota used 576 of 600 free units (24 left = one bundle)**. Key read inside `iw15_pmdata_v1.py` only. Zips deleted; compact book states (state at n and n + 0.25 s)
  `iw15/rec/quotes_pmd6.parquet` (`iw15_pmd_compact_v1.py`). Labels: PMData market_resolved yes/no == Gamma Up/Down 2,304 / 2,304. Model `model_cut20260905`
  (rows before 5 Sep; nothing from the judged days trained on). Log `crypto_15m_inwindow/pmd6_judge_v1_log.txt`; trades train2 `iw15/pmd6_trades_v1.parquet`.
  | arm, delay | fills | fill rate | won | mean price | c/share | boot 95% | info b [95%] | Up share |
  |---|---|---|---|---|---|---|---|---|
  | A 0.55-0.80, d2 | 1,139 | 97.2% | 67.1% | 0.647 | **+1.82** | [-1.27, +4.94] | 0.38 [-0.18, 0.94] | 45% |
  | A, d5 | 1,494 | 98.2% | 65.5% | 0.643 | +0.75 | [-2.19, +3.82] | 0.12 | 48% |
  | B <= 0.60, d2 | 497 | 95.2% | 59.2% | 0.571 | **+1.45** | [-1.66, +4.76] | 0.28 [-0.21, 0.76] | 49% |
  | B, d5 | 689 | 95.7% | 58.9% | 0.569 | +1.47 | [-1.94, +4.71] | 0.32 | 48% |
  - Bar (>= +2c, info lower > 0, d5 > 0): A fails (+1.82 < 2; b lower < 0); B fails (+1.45; b lower < 0).
  - By month (A d2): Sep +6.87c (363), Oct +1.76c (399), **Nov -2.98c (377)**; B d2: Sep +6.17, Oct +1.65, Nov -3.24. By day A d2: +8.1, +5.9, -1.8, +6.3, -2.2, -4.0.
    The edge fades with distance from the model's training cut (5 Sep) - possible model ageing, or noise (6 days).
  - By coin A d2: BTC +2.25 (371), ETH +1.43 (288), SOL +1.47 (252), XRP +2.00 (228). Filled vs unfilled A d2: 1,139 filled +1.8c vs 33 unfilled (81.8% won, +18.0c):
    with real books the fill rate is ~97% and quote survival through 0.25 s ~88%, so last-look loss is small; the print proxy (63-66% fill) was too harsh.
- Reading: at real tick books the in-window cell earns about +1.5-2c before any monthly decay - positive but below the bar and not significant; the Nov print judge (-1.3c)
  was pessimistic by ~3c. Clustering at ~0.65: the cell requires the side to be ahead and the model's chance >= ask + fee + 3c, which happens mostly once a side leads.

## THE JUDGE TO RUN - 19 Dec 2026 (train2 shuts 22 Dec) - PREREG step 3 ADDENDUM 4
Frozen model `iw15/model_cut20261201` (Binance rows 1 Jan 2025 - 30 Nov 2026, 1,605,666 rows, 560 rounds, sha256 b223911754638a8fcbe3c4e7696800bd61f227f151c4fbc1ff0080d42126eb79;
copy of meta in `crypto_15m_inwindow/model_cut20261201_meta.json`). Judge = 12-17 Dec at 150 ms (LAT 0.25); 18 Dec separately at 100 ms (LAT 0.20). Arm A primary, B secondary.
Exact commands (on 19 Dec, after ~04:00 UTC so Binance's 18 Dec file exists):
```
# 1 local (read-only copy from the VPS)
bash crypto_sameclose/sync_bookstream3_v1.sh
# 2 train2
cd ~/mm/crypto1s
# hours recorded per day (drop days with < 20 h from the judge list below)
for d in bookstream3/2026121[2-8]; do echo $d $(ls $d | wc -l); done
nice -n 5 ~/mm/venv/bin/python crypto_spot1s_full_fetch_v2.py BTC,ETH,SOL,XRP 2026-12-11 2026-12-18
for d in 20261212 20261213 20261214 20261215 20261216 20261217 20261218; do nice -n 5 ~/mm/venv/bin/python iw15/iw15_rec_parse_v1.py $d & done; wait
IW15_MODEL=model_cut20261201 nice -n 5 ~/mm/venv/bin/python iw15/iw15_build_v1.py grid 2026-12-12 2026-12-19
nice -n 5 ~/mm/venv/bin/python iw15/iw15_step3_v1.py outcomes 20261212 20261213 20261214 20261215 20261216 20261217 20261218
# 3 THE JUDGE (once): 12-17 Dec, 150 ms
nice -n 5 ~/mm/venv/bin/python iw15/iw15_step3_v1.py sim iw15/grid_2026-12-12_2026-12-19_model_cut20261201_v1.parquet 20261212 20261213 20261214 20261215 20261216 20261217 | tee iw15/judge_1217_v1.log
# 4 18 Dec separately, 100 ms hold
IW15_LAT=0.20 nice -n 5 ~/mm/venv/bin/python iw15/iw15_step3_v1.py sim iw15/grid_2026-12-12_2026-12-19_model_cut20261201_v1.parquet 20261218 | tee iw15/judge_1218_100ms_v1.log
```
Disk: train2 ~2-4 GB free; each parsed recording day ~1-2 GB of quotes - parse, run, then delete `iw15/rec/quotes_2026121*.parquet` if space runs short
(or compact them like `iw15_pmd_compact_v1.py` does). Monthly refit rule for any live use: addendum 4 (1st UTC day of each month, Binance rows to month end).

## NEXT (after the judge)
- Model ageing test (new PREREG; uses no new quota): refit with a cut just before each judged month (monthly walk-forward, like E2) and re-score the same 24 bundles'
  compact books ONLY as a diagnostic (they are spent as a judge); the real test then = the 7-day recording judge (12-18 Dec) with a model refit to ~10 Dec.
- ~19-20 Dec (7 full recorded days 12-18 Dec), step 3 exact commands:
  1. local: `bash crypto_sameclose/sync_bookstream3_v1.sh`
  2. train2: `nice -n 5 ~/mm/venv/bin/python crypto_spot1s_full_fetch_v2.py BTC,ETH,SOL,XRP 2026-12-11 2026-12-18` (Binance publishes a day ~1 day late)
  3. `iw15/iw15_rec_parse_v1.py 20261212 20261213 20261214 20261215 20261216 20261217 20261218` (~8 min/day; run days in parallel processes)
  4. `iw15/iw15_build_v1.py grid 2026-12-12 2026-12-19`
  5. `iw15/iw15_step3_v1.py outcomes 20261212 ... 20261218` then ONCE `iw15/iw15_step3_v1.py sim iw15/grid_2026-12-12_2026-12-19_v1.parquet 20261212 ... 20261218`
  (optional before 5: build `iw15/rec/e2side_v1.parquet` from the live bot's decision rows, read-only copies.)
  train2 shuts off 22 Dec - run before then or move `~/mm/crypto1s/iw15` + bookstream3 to the new server.
- If step 3 fails: close the 15m in-window taker line; next effort = E2 capacity at real asks (size vs displayed depth, margin / ask-cap relaxation, more coins).
- outcometick free sample (owner approved the download, 12 Dec): NOT downloaded because the full manifest (`samples/manifest.json`, read 12 Dec) lists only
  7 files: BTC Chainlink 1 s + TWAP-60 s and **BTC-5m** markets/book/price_change/best_bid_ask/last_trade_price for 9 Dec. It has **no 15m markets and no other coin**,
  so it cannot score the 15m cell. A 15m day exists only in the PAID archive (purchase = owner's decision). Step 3 on our own recordings remains the test.
  (The sample could serve the 5m in-window / shared-close work only for BTC, one day.)

## Budgets used this session
Fable: $0.23 (design) + $0.25 (result review) = $0.48 (total ledger $185.01 / $190). Gemini: not used.

## Commands (train2, cd ~/mm/crypto1s, prefix nice -n 5 ~/mm/venv/bin/python)
- `iw15/iw15_build_v1.py train` (1 min, 8 procs) ; `fit` (~25 min) ; `grid 2026-10-01 2026-11-16`
- `iw15/iw15_pmtrades_v1.py` ; `iw15/iw15_e2wf_v1.py` (~5 min)
- `iw15/iw15_step2_v1.py dev` ; then ONCE `iw15/iw15_step2_v1.py judge <margin from dev>`
- recordings: `bash crypto_sameclose/sync_bookstream3_v1.sh` (local, read-only from VPS), then `iw15/iw15_rec_parse_v1.py <YYYYMMDD ...>`

## Owner's deep research (12 Dec) - RESEARCH_2026-12-12_owner-deep-research-15m-inwindow_v1.md - takeaways for the real-ask test
- Public evidence: no taker shown profitable in-window after fees; delay-aware projects see the edge sit in orders that never fill
  (e.g. filled -0.8% vs killed +8.1%) - the same pattern as our Nov judge (filled lost, unfilled +5.8c).
- Opening price window: community test says the official opening TWAP = 60 one-second prices ending 1-2 s BEFORE the boundary (60/60).
  CHECK our strike/label alignment against official priceToBeat on recorded markets before the real-ask judge.
- Clean regime for fees starts 20 Nov 2026; taker hold drops to 100 ms on 18 Dec - tag every observation by regime.
- Build first a calibration table (realised Up frequency by executable ask bucket x seconds remaining, per coin) from our own recordings;
  require 200+ fills before judging; fill only if the level survives latency + hold.
- An unmatched marketable GTC order is placed on the book after the hold (our bot cancels the remainder ~0.5 s later) - FAK would avoid it
  (needs the owner's root change to the signer).

## NEXT IMPROVEMENTS for the w15 in-window model (written 12 Dec, coordinator out of usage) - run in order, each with a PREREG first
1. Walk-forward monthly refits on Binance (cut at each month start) and re-score the PMData Sep-Nov days per month with the model that
   was current then (no training on PMData). Tells whether the Nov -3.0c was ageing (refits fix it) or makers catching up.
2. Add features that matter in-window: Chainlink-vs-Binance gap (train2 Chainlink recordings), seconds-left x volatility interaction,
   last-60 s locked share, 5m/15m same-close strike gap; keep mirror training + 10-model ensemble.
3. Entry rule: price-band and time-band grid chosen on the PMData Sep-Oct days only; judge on Nov + our 12-18 Dec recordings once.
4. Fill model: use our live w15 order logs (send/ack/fill) from 12 Dec to calibrate the real fill rate and slippage; re-score with it.
5. Coins: add DOGE/BNB once the model covers them (fee 0.01).
Judge rule unchanged: real recorded asks, 150 ms (100 ms from 18 Dec), >= +1c a share after fees and information > 0.

### Progress on NEXT IMPROVEMENTS (12 Dec, autonomous sessions; TWO sessions ran in parallel: item 1 by one, item 2 by the other)
- **Item 1 DONE - reading MARKET, not ageing** (diagnostic on the spent PMData days). PREREG `crypto_15m_inwindow/PREREG_2026-12-12_iw15-imp1-walkforward-refit_v1.md`
  (commit 51d6420), RESULT `crypto_15m_inwindow/RESULT_2026-12-12_iw15-imp1-walkforward-refit_v1.md`, logs `crypto_15m_inwindow/imp1_{run,report}_v1_log.txt`.
  Arm A d2 c/share, ref (cut 5 Sep) / WF-M (monthly cuts 1 Sep, 1 Oct, 1 Nov) / WF-D (cut at 00:00 of each day):
  Sep +6.87 / +5.67 / +6.39; Oct +1.76 / +1.55 / +2.26; **Nov -2.98 / -3.29 / -2.05**; all 6 days +1.82 (1,139) / +1.30 (1,166) / +2.18 (1,144).
  Rule: Nov gain <= +1c for both WF-M (-0.31) and WF-D (+0.93) -> MARKET. Early-in-month days (-0.2c) did worse than late days (+2.9c), the opposite of ageing.
  Consequence: refits are hygiene only; no w15 model swap. Models train2 `iw15/model_cut{20260901,20261001,20261101,20260908,20260922,20261006,20261020,20261103,20261117}`
  (sha in each meta.json; 1 Sep cut is also item 2's v1 baseline). Re-run: `cd ~/mm/crypto1s && nohup bash iw15/iw15_imp1_run_v1.sh > iw15/imp1_run_v1.log 2>&1 &` (~16 min; skips existing models/grids).
  `iw15_step3_v1.py` now takes `IW15_TRADES_OUT=<file>` (default unchanged `step3_trades_v1.parquet`).
- **Item 2: owned by the parallel session** - its PREREG `crypto_15m_inwindow/PREREG_2026-12-12_iw15-imp2-features-ensemble_v1.md` (commit a7afcb7), driver train2
  `iw15/iw15_imp2_run_v1.sh` -> `iw15/imp2_run_v1.log` (started 01:01 UTC; it waited for item 1's "IMP1 DONE"). My own item-2 PREREG (`..._imp2-features_v1.md`) is WITHDRAWN
  (never built or scored) so there is one test per item.

## IMPROVEMENTS - who runs what (12 Dec ~01:15 UTC, session "0dte-30"; read before starting any item)
- Item 1 DONE: RESULT_2026-12-12_iw15-imp1-walkforward-refit_v1.md -> MARKET, not ageing.
- Items 2, 3, 5 are RUNNING on train2 as one unattended chain (do not start copies): `iw15/iw15_imp2_run_v1.sh` -> `iw15_imp3_run_v1.sh` -> `iw15_imp5_run_v1.sh`
  (logs `iw15/imp{2,3,5}_run_v1.log`; each waits for "IMPn DONE" of the previous). PREREGs: imp2-features-ensemble, imp3-entry-grid, imp5-doge-bnb (all committed before results).
  Verdicts are computed by code (`iw15_imp2_gates_v1.py`, `iw15_imp3_select_v1.py`, `iw15_build_v5.py val`).
- Item 4 waits for >= 40 LIVE w15 orders (PREREG imp4-fill-model; `iw15_imp4_fill_v1.py <live intents.csv copy> <trades.parquet>`).

## JUDGE WEEK CHANGED (12 Dec ~02:20 UTC, owner): judge = 13-17 Dec at 150 ms (12 Dec used for the item-7 dip check; step 3 ADDENDUM 5)
In "THE JUDGE TO RUN" commands: drop 20261212 from the step-3 judge day list (use 20261213 ... 20261217); 18 Dec unchanged.
12 Dec dip check runs by itself after 13 Dec 00:20 UTC: laptop `crypto_15m_inwindow/iw15_dec12_local_v1.sh` (needs the laptop on) -> train2 `iw15/iw15_dec12_job_v1.sh`
-> log `iw15/imp7_dec12_v1.log`, pushed to GitHub branch iw15-results (train2_results/). If the laptop was off, run the local script by hand.

## GO LIVE w15 v1.3 (cell A + DIP FILTER, item 7) - owner's steps (12 Dec)
State: VPS pkg_w15/w15_bot.py = v1.3 (md5 a18366ec2e57f2d33fa83dd960dc58b8); v1.1 kept as pkg_w15/w15_bot_v11_backup.py (md5 949bd226...).
v1.3 is RUNNING IN DRY RUN (restarted with w15_dry.sh). Steps 1-3 of GO_LIVE_W15_STEPS_2026-12-12.md are DONE (vault cap $200, w15 in CRYPTO_LIVE_STRATEGIES).
Evidence: spent PMData +2.6c (621 fills, Oct -0.5 / Nov +0.3); out-of-sample 11 Dec +12.3c (49) and Zenodo Aug +3.7c (35) -> SUPPORTED but small;
post-hoc rule; confirmatory test = 19 Dec judge (13-17 Dec). 12 Dec check runs ~00:20 UTC 13 Dec (log iw15/imp7_dec12_v1.log): if CONTRADICTED, go back to v1.1.
1. On the VPS as weatherbot:  export XDG_RUNTIME_DIR=/run/user/$(id -u)
2. Check the dry bot is v1.3:  grep "started" ~/crypto_lab/logs/w15_bot.log | tail -1     (must show w15_v1.3)
3. Go live:  ~/crypto_lab/go_live_w15.sh   -> type GO -> must end with "unit: active" and "order path: LIVE"
4. Stop new orders any time:  touch ~/crypto_lab/data/w15_live/HALT      Back to dry run:  ~/crypto_lab/w15_dry.sh
5. Back to v1.1 (if the 12 Dec check is CONTRADICTED or the owner wants it):
   cp ~/crypto_lab/pkg_w15/w15_bot_v11_backup.py ~/crypto_lab/pkg_w15/w15_bot.py && ~/crypto_lab/w15_dry.sh   (then step 3 again if live is wanted)
Expect ~half of v1.1's trades (dip seconds are rarer). Watch: won % vs average price paid (break-even ~ price + fee), fills vs refusals, the edge alarm.

## LIVE since 12 Dec 02:42:04 UTC: w15 v1.3 (order path LIVE, wallet $64.75 at start, budget $60, $120/24 h)
- Discord: separate notifier `pkg_w15/w15_discord.py` (unit ct-w15discord, log logs/w15_discord.log, state data/health/w15_discord_state.json) posts w15 ON/OFF,
  HALT, every final order and every settled result (sender "w15 LIVE - real money"). The existing ct-discord notifier (E2) is unchanged.
  Restart if needed: systemd-run --user --unit ct-w15discord /usr/bin/bash -c "cd /home/weatherbot/crypto_lab && exec nice -n 10 venv/bin/python -u pkg_w15/w15_discord.py --root /home/weatherbot/crypto_lab >> logs/w15_discord.log 2>&1"
- Stop monitor: 10 s markout (PREREG markout-stop), first run in tonight's 12 Dec job; recommend HALT after >= 40 fills if mean <= -1.5c.

## w15 v1.4 staged 12 Dec ~04:55 UTC (owner: ask band 0.55-0.65; DECISION_2026-12-12_w15-v14-band-055-065_v1.md)
VPS pkg_w15/w15_bot.py = v1.4 (md5 71092ba6...); v1.3 kept as w15_bot_v13_backup.py (a18366ec...). Order-path test 10/10. The running live process is still v1.3 until the
owner restarts it with ~/crypto_lab/go_live_w15.sh (type GO; expect "w15_v1.4 started ... ask 0.55-0.65" and "order path: LIVE"). Back to v1.3:
cp ~/crypto_lab/pkg_w15/w15_bot_v13_backup.py ~/crypto_lab/pkg_w15/w15_bot.py, then go_live_w15.sh again.

## SCHEDULED, no Claude session needed (12 Dec ~05:45 UTC, owner: "rely on program where possible") - laptop Windows Task Scheduler (laptop on + logged in)
- iw15-shadow-1605: 12 Dec 16:05 AEST - scores the w15 signals blocked by the owner's HALT (crypto_15m_inwindow/iw15_shadow_push_v1.sh -> train2_results/imp_w15_shadow_v1.log) and pushes.
- iw15-dec12-job: 13 Dec 10:20 AEST - crypto_15m_inwindow/iw15_dec12_local_v1.sh: copies bookstream3/20261212 read-only VPS -> train2 (deletes train2's raw 11 Dec copy first),
  runs iw15_dec12_job_v1.sh (12 Dec dip check, flow split, imp9 early/late, late take-profit, 5-minute reversal check), the markout + live-fill checks, the live-vs-sim
  comparison, the paused-signal scoring, then pushes. Logs: crypto_15m_inwindow/train2_results_dec12_local.log; train2 iw15/imp*_v1.log.
- iw15-results-push (owner's task): every 30 min until ~25 Dec, results-only branch iw15-results.
Results to read on GitHub: branch iw15-results, folder train2_results/ (imp7_dec12_v1.log, imp_markout_v1.log, imp_live_vs_sim_v1.log, imp_w15_shadow_v1.log).
If the laptop was off at 10:20: run  bash /d/0dte/ibkr_analysis/anatomy/crypto_15m_inwindow/iw15_dec12_local_v1.sh  in Git Bash (it runs at once after 00:20 UTC).

## STATE AT END OF SESSION (12 Dec ~07:05 UTC / 17:05 AEST)
- w15 LIVE = v1.5 (since 06:40:43 UTC): v1.3 dip rule, BTC/ETH/SOL asks 0.55-0.80, XRP asks <= 0.65. $3 / 5 shares, $120 per 24 h, $60 budget, edge alarm 1.0.
  Backups on the VPS: pkg_w15/w15_bot_v13_backup.py (v1.3), w15_bot_v14_backup.py (v1.4, band 0.55-0.65).
- E2 live (unchanged, newrule v1.21). Shared risk guard REMOVED by the owner (live_exec.py = original 974f6ff5...); guard code kept in pkg_nr1/risk_guard.py for later.
- Discord: ct-w15discord posts w15 orders, provisional + market-decided results (>= 99%) ~5-10 s after the end, writes data/health/wallet_cash.json; !today shows E2 + w15 and the
  vault at $200 (E2 + w15).
- Live w15 so far (12 Dec): see Discord / !today. Diagnostics today found no fault (feed 122 ms, decision price fresh 21/21, fills never worse than the ask, settlement source agrees
  17/18, model not over-optimistic on 705 past fills, Up/Down no difference); 5 of 6 early losses were ahead 70-87% with 5 min left and turned late (one correlated window).
- Owner sold E2's BNB Down (16:45 window) by hand at 0.999 at 16:59:29 - the ledger books it as held (difference ~$0.005).
- SCHEDULED (Windows, laptop): iw15-dec12-job 13 Dec 10:20 AEST (all 12 Dec checks incl. live-vs-sim), iw15-results-push every 30 min. Results: GitHub branch iw15-results/train2_results.
- PREREGISTERED: 19 Dec judge (13-17 Dec, primary v1.3 cell A + S1 dip + S2 band, E2 guard applied); fresh week 19-25 Dec: imp9 early window, C1 skip 60-65, C2 XRP <= 0.60.
- Owner's research prompt: PROMPT_2026-12-12_high-price-entry-preconditions_v1.md (preconditions for buying 0.70-0.85 favourites).
