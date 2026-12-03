# PREREG (DRAFT for review): learned candle-wick check (LW) and the re-entry breakout test (PX), 4 Dec 2026

Owner, 4 Dec 2026: the model "dont have to learn me i get things wrong but it needs those info"; candles (wick shape, body, direction) across timeframes, the forming daily candle, the EMA stack and earlier levels must be in the inputs; no hardcoded rules; "Go" to one combined preregistration. Designs: Antigravity (`AG_DESIGN_2026-12-04_learned-wick-and-reentry_v1.md`, pass 2 `AG_DESIGN_2026-12-04_learned-wick-inputs-pass2_v1.md`) and Claude Fable 5.2, independently (`fable_out/FABLE_2026-12-04_learned-wick-design_independent.md`). Combined by Claude (A-line). Follows the failed hardcoded wick map (`PREREG_2026-12-03_wick-map-multitimeframe_v1.md`, all nine NO PASS). Every allowed year has been used before: this is a SCREEN; a pass buys only a frozen forward test.

## 0. Data, dates, symbols
- Bars, split adjustment, `holdout_2021.keep`, eras (E1 Nov 2018 - 22 Dec 2020, E2 10 Jan 2022 - 19 Nov 2025), the 380-bar day rule, the missing-minute rule and the u definition are exactly those of the wick map (`wm_lib.py`, `wm_run_train2_v1.py`, audited). Regular hours only (the owner's charts may include extended hours; EMAs here will differ slightly from his).
- Training pool (15): SPY, AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA, QQQ, IWM, DIA, SMH, XLF, XLE, XLK. Scored only, never trained on: GLD, TLT. Excluded: HYG, VXX, UVXY.
- Daily EMAs 60 / 120 / 250 need long history: daily closes come from the 1-minute-built dailies, with 2021 closes used ONLY as price history (the standing rule: lookback bars from the reserved year are allowed as history, never as moments or outcomes), plus the free daily files for SPY / QQQ / DIA before Nov 2018. A daily EMA is missing (NaN) until it has at least its own span of closes; trees take NaN as is.
- VIX: prior-day close and 5-day change from `~/mm/in/cboe_vix_daily_pre20251103.csv` (prior day only).

## 1. Moments and label
- Training / scoring rows: every 5m close 09:50 - 15:25 (end minutes 590 - 925) on kept sessions, from the 23rd kept session of each era, per symbol (about 1.4 million rows).
- Features are kept in raw up/down orientation. Every training row is added twice: as is, and mirrored (up and down swapped: signed features negated; upper and lower wicks swapped; levels above and below swapped; label negated). A prediction for a trade in direction d is d x pred.
- Label: y = (close of the 1-minute bar t+16 - close of t+1) / u15, clipped at +-4 (p0 = close of t+1, H = 15 minutes; u15 as registered). Shown only: two binary heads (stall vs not; continue-first vs reverse-first at +-1u), and H = 30, 60.

## 2. Inputs (causal: only 1-minute bars labelled at or before the decision minute m; a 15m / 1h bar is closed only after its scheduled end, otherwise it is "forming"; sizes in ATR of their own timeframe unless stated)
**B0, momentum + volatility + structure (no candle shape):**
- Returns over 1, 5, 15, 30, 60 minutes, since the session open, and the overnight gap, in ATR5 units. Bollinger z(20) and RSI(14, Wilder) of closes on 5m, 15m, 1h. The registered run and distance from the push extreme.
- Volatility: ATR1 / ATR5, ATR5 / ATR15, ATR15 / ATR60; the regime v; day range so far / mean daily range of the previous 20 sessions; 20-minute path efficiency (net 1m move / sum of |1m moves|); 5m band width vs its 100-bar median.
- Volume: last 5m volume and the session's volume so far, each vs the same clock time over the previous 20 sessions; 60-minute relative volume.
- Clock (m - 570) / 390; FOMC day afternoon flag (13:55 - 15:30; dates listed before the run); 10:00 data slot flag; prior-day VIX and its 5-day change.
- EMA stack from closes: (close - EMA_k) / ATR for k = 8, 20, 60, 120, 250 on 5m, 15m, 1h, and daily EMA 8, 20, 60, 120, 250 / daily ATR; slopes of the 5m and 15m EMA20 and EMA60 over 5 bars; stack order (Spearman correlation of the five EMA values with their spans) on 5m and daily.
- Levels: signed distance / ATR5 to prior-day high, low, close, today's open, opening range high / low (09:31 - 10:00; missing before 10:00), day high / low so far, session VWAP (cumulative typical price x volume); for the last 4 closed 5m bars, the minimum distance of their CLOSES to the nearest level above and below.
**B1, bars without wicks (B0 +):**
- Per closed bar: close-to-close return, range, volume vs the same clock time: last 8 bars on 1m and 5m, 6 on 15m, 4 on 1h, 3 daily.
- Forming 15m, forming 1h (scheduled grid), rolling 60-minute window, forming daily: move since the bar's open, range so far, share of the bar elapsed.
**B2, full candles (B1 +):**
- Upper and lower wick (and open-to-close body) for every bar and forming bar listed in B1.
- For the last 3 closed 5m and 15m bars: high and low relative to each 5m / 15m EMA (8, 20, 60) and to the nearest level above and below (so "wick touched, body held" can be learned).
- Antigravity's couplings, in raw orientation (mirroring handles the other side): thrust efficiency (3-bar body progress / 3-bar total range), upper wick / 6-bar run, change in upper wick minus change in body over 3 bars, relative-volume-weighted (lower wick - upper wick) over 2 bars.
- Inside the last two 5m bars, from their 1-minute bars: which came first, the high or the low (minutes apart / 4, signed), the share of 5m volume traded in 1m bars whose midpoint lies in the upper wick and in the lower wick, and the 5m close minus the volume-weighted typical price, over the range.
**Sequences for the networks:** raw bars (gap, body, upper wick, lower wick, close location, relative volume) for the last 30 x 1m, 24 x 5m, 16 x 15m, 14 x 1h, 10 daily, plus the forming bars.

## 3. Models (settings fixed here, identical on every rung, no search)
- Trees (LightGBM regression, Huber loss): num_leaves 31, max_depth 6, min_data_in_leaf 2,000, learning rate 0.03, up to 1,500 trees with early stopping on an inner time split (last 15% of training days), feature_fraction 0.5, bagging_fraction 0.5 (bagging_freq 1), 5 seeds averaged. Rungs: B0, B1, B2.
- Networks (PyTorch, CPU): N0 = MLP on B0 (2 x 64); N2 = one 3-layer 1-D conv encoder per timeframe (16 channels) on the sequences, concatenated with a 32-unit B0 context layer; 20 - 50 k parameters; dropout 0.1, weight decay 1e-4, Adam 1e-3, 5 seeds averaged, early stopping on the inner time split. Shown only: FiLM (N2's encoders scaled and shifted by the B0 context), the two-stage veto.
- Not run: interaction-constrained trees.

## 4. Split
- Leave-one-period-out, six folds: Nov 2018 - Dec 2019, 2020, 2022, 2023, 2024, Jan - 19 Nov 2025; 20 kept sessions on each side of the test fold are purged from training. Every fold trains on all 15 training symbols' other periods.
- Walk-forward check: train E1 -> score 2022; E1 + 2022 -> 2023; ... -> 2025.
- GLD / TLT are scored by the fold models, never trained on (shown only).

## 5. Gate 1, information (named tests, p < 0.01 each)
- Population: SPY's registered 5m push moments (the wick map's 27,070 at z = 1.25), out-of-fold scores in the push direction (s x pred). G(model) = mean signed outcome (s x y) of the lowest-scoring 15% minus the rest; the 15% cut is fixed on the full sample.
- **C-tree:** B2 vs B0. **W-tree:** B2 vs B1. **C-net:** N2 vs the better of B0 and N0 (better = larger G). Gated, tested only if C-tree passes and W-tree fails: **S-tree** B1 vs B0 (bodies and sequences without wicks).
- Pass, per test: (1) G(larger) <= -0.10u; (2) G(larger) - G(smaller) <= -0.05u with p < 0.01 (registered block bootstrap: 5-session blocks within era, 20,000 resamples, seed 20261204, p = (1 + resamples with the difference >= 0) / 20,001); (3) the same sign of (2) in E1, E2, the seven stocks' push moments pooled, the walk-forward, and with every bar's high and low rebuilt from its 1-minute opens and closes (features rebuilt, both models of the pair retrained).

## 6. Gate 2, use on N6 (only for a model that passes Gate 1)
- N6's 907 gate entries, out-of-fold scores in the trade direction, N6's own after-cost result. Skip the lowest 15% (threshold = the 15th percentile of the model's scores on N6 entries in the training folds); 10% and 25% shown.
- Report: share taken, value per opportunity (kept after-cost cents / 907), value per accepted trade, mean of the skipped.
- Pass, all of: skipped trades average below zero; skipped below kept, one-sided p < 0.05 (day-block bootstrap); value per opportunity above unfiltered N6, above N6 with its own entry threshold raised to the same coverage, and above the smaller model's filter; the same sign in E1-era and E2-era entries and without the 52 reviewed entries (12 on `n6_moments_v1.html`, 40 of the blind read).
- Power note (fill in from data before the run): detectable skipped-vs-kept gap = 2.5 x SD(N6 result) x sqrt(1/136 + 1/771). If it is above 20 cents, say here that Gate 2 can only catch a large effect.

## 7. PX, re-entry breakout (Perdomo 2026, adapted; same machinery as the wick map)
- Up side (mirrored for down): P = max high of the previous 20 same-session bars (5m signals therefore from 11:15). Breakout bar: high > P. Event: a breakout bar with close <= P and a big upper wick (>= 0.4 ATR and >= 40% of range; SPY 1m also >= $0.03) larger than its lower wick. Small body not required. Group 2: all other breakout bars.
- p0, u, horizons (PX1: 1m bars, H = 10; PX5: 5m bars, H = 15), path labels, strata (volatility regime x distance tercile), D and bootstrap exactly as in the wick map.
- **PX1:** D <= -0.15u; **PX5:** D <= -0.10u and <= -12 cents; p < 0.01 each; both also need a higher reverse-first rate in events than in group 2, the same sign in E1, E2 and the seven stocks, and the registered minimum counts; PX5 also the closes-only check.
- Shown only: the raw gap vs clean breakouts without strata; continuation measured from the bar's open and from P (the head start Fable suspects in the paper); with the small-body condition; by pierce depth; N6 entries with an event in the trade direction in the last 3 closed 5m bars.

## 8. Before any outcome
1. Count-only dry run (moments, events, missing features by block).
2. Truncation test on every feature: 200 random rows, all features recomputed with every bar after m deleted, identical.
3. Noise rehearsal (outcomes replaced by seeded noise; whole pipeline end to end); its spread of G differences gives the null SD. If 0.05u is under 2.5 null SDs, write here before the run that the test is under-powered.
4. Planted-effect rehearsal: add -0.15u to the outcome where the last closed 5m bar's upper wick crossed its EMA20 while its close stayed below it (up orientation, mirrored for down; about 10% of moments). C-tree and W-tree must fire; with the wick columns shuffled across days they must stay silent. If not, fix or do not run.
5. Independent code audit (Antigravity; Fable at max effort if Antigravity is unavailable).
6. One run; results appended; one log entry.
- Trip-wire: an out-of-fold R^2 gain above 0.5%, or a skip bucket worse than -0.3u, is treated as look-ahead until an audit clears it.

## 9. Stop rules and expectation (written first)
- All named tests fail (LW and PX): candle shape from OHLC bars is closed. No new labels, horizons or architectures on the same bars; reopen only with new information (order flow, volume at price, option quotes).
- Gate 1 passes and Gate 2 fails: real but useless to N6; coverage is not tuned to rescue it. One run; a FiLM-only win changes nothing.
- Expectation: Antigravity 80% fail; Fable about 1 in 6 passes Gate 1 and about 1 in 20 ends as a useful N6 filter; PX expected to fail. Even a pass reaches the $5k -> $50k goal only as a filter on N6, confirmed forward.
