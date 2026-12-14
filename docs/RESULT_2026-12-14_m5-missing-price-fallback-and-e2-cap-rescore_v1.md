# RESULT 14 Dec 2026: 5m missing-price fallback (FAIL) and E2 cap +3c at real size (PASS in-sample, candidate)

Rules: PREREG_2026-12-14_m5-missing-price-fallback-and-e2-cap-rescore_v1.md (committed before these numbers). Each part was recomputed from the raw files by an independent checker; both checkers agree with the verdicts. No live bot was changed.

## Verdicts

| Part | Verdict | Key numbers |
|---|---|---|
| A. 5m fallback F1 (book mid) | FAIL (G1, G3) | median gap to VWAP35 3.2c (1c allowed); 2 trades in the missing windows (30 needed) |
| A. 5m fallback F2 (last trade, 90 s) | FAIL (G1, G2, G3) | same windows +4.4c vs +13.5c for VWAP35; missing windows 15 trades, -6.1c (se 12.7) |
| A. follow-up named in the pre-registration: Binance-only chance (p_n2) at a 6c margin, missing windows | FAIL | 15 trades, 6 won, +0.1c (se 13.1); at a 3c margin 49 trades, +5.9c (se 7.2): noise |
| A. feed or truth | trades truly absent | all 834 no-price windows say 'no trade in t0-35..t0-5'; BTC and ETH on the same connection normal; 20 of 20 sampled windows show no trade in Polymarket's public history (twice, two samples) |
| B. E2 limit = cap + 1c | FAIL | 57 incremental trades (60 needed), +14.5c |
| B. E2 limit = cap + 2c | FAIL | clustered t 1.49, +6.6c (154) |
| B. E2 limit = cap + 3c | PASS, in-sample | incremental trades +9.75c (se 3.18, t 3.07, 287 trades, 172 windows); 11/12/13 Dec +11.8c / +5.9c / +11.6c; paying the full limit on every share still +9.1c (t 2.85) |

## What it means

- 5m SOL and XRP: the missing signal is not a bug. Pre-open trading in those two markets dried up from about 11:00 UTC on 12 Dec (spread in those windows about 20c against 4c normally). No stand-in price tested here recovers it. Pre-open SOL/XRP 5m signals will stay rare while those markets are this thin.
- E2: walking the book at real size does not remove the lead. The candidate is 'limit = cap + 3c'. Weak points, stated by tester and checker: found on these same three days; not monotone (1c above cap +14.9c, 2c +1.5c, 3c +13.5c); almost all from Up (+17.0c, 143) against Down (+2.6c, 144); 12 Dec alone t 1.0; only BTC individually beyond 2 se; no live order has ever been sent above the cap, so missed fills on winners are untested; the cap already leaves 4-5c of model edge, so cap + 3c is a 1-2c model margin.
- No held-out E2 data with book depth exists (reserve ledger), so the candidate's next score is the fresh week 19-25 Dec.

## Next tests (added to the fresh-week list by the addendum below)

- E2 'limit = cap + 3c, walked at $4', same gate; named secondaries: Up vs Down, and the 1c / 2c / 3c bands.
- 5m missing-price windows: p_n2 at a 3c margin, paper only (XRP +14.2c on 19, SOL -0.8c on 21 here).
- Correction to the pre-registration text: the live v3 model is the ensemble enh_final_v1 (sha-checked, logged chances reproduced to 6e-8), not pm5m_R1live_v2.json.

---

# Part A: 5m fallback: tester

**Verdict:** FAIL for both fallbacks. F1 (book mid) fails G1 and G3 (passes G2 on only 24 trades). F2 (last trade) fails G1, G2 and G3. No v3.3 build. The trades were truly absent (not a feed drop). Pre-registered next test: the same replay with the Binance-only chance (p_n2) at a 6c margin for the missing-price windows.

Plain language.

1. Parity first: the logged model chance is reproduced exactly. Re-running the 10-model ensemble on the logged inputs plus logged VWAP35 gives the logged p_r1 on all 2,206 rows, max abs difference 6.0e-8. Re-running the decision rule on the logged chance and books matches the logged decision (ok / side / ask) on 2,206 of 2,206 rows. Note: the pre-registration names the file pm5m_R1live_v2.json, but that is the older single model (bot v2.x). The v3.x bot that wrote these rows uses the ensemble enh_final_v1 (meta sha 5655aeca..., the sha hard-coded in m5_feats.py). It is not in ~/m5fix/pkg_m5; I used the copy at ~/mm/crypto1s/pm5m_hist/enh_final_v1, whose sha matches. Parity confirms it is the right model.

2. Feed or truth: truth. The trades were really absent. (a) Every "no price" window (834 of 3,040 v3 rows) carries the note "no trade in t0-35..t0-5"; none is a feed-down / feed-broke / feed-lag note, and the recorded trades agree with the note in every window (0 mismatches). (b) BTC and ETH ride the same websocket connection and stayed normal (BTC 0% missing every day). (c) 20 sampled SOL/XRP no-price windows (10 each, 12-13 Dec, random seed 7) checked against Polymarket's public trade history from the laptop: 20 of 20 show zero trades in t0-35..t0-5, and the count of trades in t0-90..t0-5 matches the websocket in 19 of 20 (the one difference is 2 public vs 3 recorded, where the websocket count also includes the last 5 seconds). SOL/XRP pre-open trading simply dried up from about 11:00 UTC on 12 Dec (SOL recorded trades per day 1,230 on the 12th to 459 on the 13th; XRP 1,183 to 534). In the missing windows the SOL/XRP Up book has a median spread of 21c / 19c (4c in normal windows). So the fix is not the feed; the fallback test is the primary result.

3. Fallback replay (v3.x rows 11-14 Dec, 3,029 coin-windows with an official outcome, v3.2 rules, $4 at the best ask, entry at the best ask, in-sample):
- F1 book mid: FAIL. G1 fails (median gap to VWAP35 3.17c vs 1c allowed; order agreement 94.1% passes). G2 passes numerically (+20.7c on 24 trades vs +13.5c on 141 VWAP trades) but 24 trades is thin. G3 fails: only 2 trades in the missing windows (need 30), mean -2.25c. Reason: the 5c spread condition is met in only 12% of SOL and 18% of XRP missing windows.
- F2 last trade: FAIL. G1 fails on all four coins (median gap 1.57c; on ETH/SOL/XRP alone it is 0.97c, which would pass, agreement 96.0% passes). G2 fails: +4.4c (145 trades) vs +13.5c for VWAP35, 9.0c worse against a 2c allowance. G3 fails: 15 trades, mean -6.05c (se 12.7), 6 wins of 15. Only 44% of SOL/XRP missing windows have any trade in the last 90 s, and the trade is 31-85 s old (median 49 s).

4. What this says for the next step: neither market-price stand-in is good enough, and stale prices hurt (F2 trades that VWAP35 would not have taken made +2.6c; VWAP35 trades that F2 dropped made +32.7c). The pre-registered next test is the same replay with the Binance-only chance (p_n2) at a 6c margin on the missing windows. Ceiling for it: 365 of the 831 missing windows (46 ETH, 164 SOL, 155 XRP) have at least one side with ask below 0.54 and $4 at the top, so 30 trades is reachable there.

Could not be computed / limits: F2's window is t0-120..t0-5 in the pre-registration, but the websocket only connects at about t0-90, so F2 is effectively t0-90..t0-5. BTC has no missing windows, so G3 is ETH/SOL/XRP only. 11 rows had no official outcome and were dropped. Daily cap and "too late" are not replayed. Fills are assumed at the logged best ask (same assumption for VWAP35 and fallbacks). All numbers are in-sample on used data.

| gate | what | number | result |
|---|---|---|---|
| PARITY | Logged p_r1 reproduced from logged feats + VWAP35 with the frozen ensemble (2,206 rows); decision rule reproduced | max abs diff 5.96e-08; decision mismatches 0 of 2,206 | PASS |
| FEED | Feed-or-truth: were trades truly absent in t0-35..t0-5 (public history sample, 20 SOL/XRP windows) | 20 of 20 windows have zero public trades in the span; 0 of 834 missing rows have a feed-fault note; t0-90..t0-5 counts match in 19 of 20 | PASS |
| F1-G1 | F1 book mid: median abs gap to VWAP35 <= 0.01 and order agreement >= 85% (all four coins, 2,198 windows; F1 exists in 85.0%) | median gap 0.0317; agreement 94.1% (strict incl. model side 75.9%) | FAIL |
| F1-G2 | F1: mean c/share of v3.2 trades >= VWAP35 version minus 2c (threshold 11.45c) | F1 +20.71c (se 9.06, 24 trades, thin) vs VWAP35 +13.45c (se 4.57, 141 trades) | PASS |
| F1-G3 | F1 in missing-VWAP35 windows: >= 30 trades and mean c/share > 0 | 2 trades, mean -2.25c (se 49.0); SOL 1 trade -51.25c, XRP 1 trade +46.75c, ETH 0 | FAIL |
| F1 | F1 overall (G1 and G2 and G3) | G1 fail, G2 pass (thin), G3 fail | FAIL |
| F2-G1 | F2 last trade: median abs gap to VWAP35 <= 0.01 and order agreement >= 85% (all four coins, 2,198 windows) | median gap 0.0157 (ETH+SOL+XRP only: 0.0097); agreement 96.0% (strict 92.6%) | FAIL |
| F2-G2 | F2: mean c/share of v3.2 trades >= VWAP35 version minus 2c (threshold 11.45c) | F2 +4.44c (se 4.65, 145 trades) vs VWAP35 +13.45c; 9.01c worse | FAIL |
| F2-G3 | F2 in missing-VWAP35 windows: >= 30 trades and mean c/share > 0 | 15 trades, mean -6.05c (se 12.72), 6 wins; ETH 4 at -19.25c, SOL 8 at -8.12c, XRP 3 at +17.08c | FAIL |
| F2 | F2 overall (G1 and G2 and G3) | G1 fail, G2 fail, G3 fail | FAIL |

### T1. Parity
| Check | Rows | Result |
|---|---|---|
| p_r1 re-computed (ensemble enh_final_v1, logged feats + VWAP35) vs logged | 2,206 | max abs diff 5.96e-08, mean 1.4e-10, 0 rows over 1e-6 |
| decide() re-run on logged p_r1 + books vs logged decision (ok, side, ask) | 2,206 | 0 mismatches |

### T2. Share of windows with no VWAP35 (v3.x rows), and recorded trades
| Day | BTC | ETH | SOL | XRP | SOL trades recorded | XRP trades recorded | windows/coin |
|---|---|---|---|---|---|---|---|
| 11 Dec (v3 part of day) | 0.0% | 8.5% | 16.5% | 22.6% | 1,163 | 758 | 164 |
| 12 Dec | 0.0% | 7.6% | 50.3% | 50.7% | 1,230 | 1,183 | 288 |
| 13 Dec | 0.0% | 5.2% | 74.0% | 67.0% | 459 | 534 | 288 |
| 14 Dec (thin) | 0.0% | 0.0% | 80.0% | 30.0% | 11 | 56 | 20 |

All 834 missing rows: reason = "no trade in t0-35..t0-5"; feed-down / broke / lag reasons = 0. Note vs recorded trades: 0 mismatches. Step change at 11:00 UTC 12 Dec (SOL+XRP missing 4-29% per hour before, 54-88% after).

### T3. Public history check (laptop, data-api v2, about 1 request/s, 20 windows)
| Coin | Windows | Public trades in t0-35..t0-5 = 0 | t0-90..t0-5 count equal to websocket |
|---|---|---|---|
| SOL | 10 | 10 / 10 | 10 / 10 |
| XRP | 10 | 10 / 10 | 9 / 10 (2 public vs 3 recorded incl. last 5 s) |

### T4. Gates, all four coins (gate scope)
| Gate | F1 book mid | F2 last trade |
|---|---|---|
| G1a median abs(fallback - VWAP35) <= 0.01 | 0.0317 FAIL | 0.0157 FAIL |
| G1b order agreement >= 85% (trade/no trade, side of order) | 94.1% PASS (strict incl. model side on no-trade windows: 75.9%) | 96.0% PASS (strict 92.6%) |
| G1 | FAIL | FAIL |
| G2 fallback c/share >= VWAP35 (+13.45c, se 4.57, n 141) - 2c = 11.45c | +20.71c (se 9.06, n 24, thin) PASS | +4.44c (se 4.65, n 145) FAIL |
| G3 missing windows: >= 30 trades and mean > 0 | 2 trades, -2.25c (se 49.0) FAIL | 15 trades, -6.05c (se 12.72) FAIL |
| Overall | FAIL | FAIL |
| Sharpe per trade (VWAP windows) | 0.446 (VWAP35: 0.275) | 0.088 |

### T5. Per coin, windows where VWAP35 exists
| Coin | Windows | VWAP35 trades: n, c/sh (se) | F1 exists | F1 median gap | F1 agree | F1 trades: n, c/sh (se) | F2 median gap | F2 agree | F2 trades: n, c/sh (se) |
|---|---|---|---|---|---|---|---|---|---|
| All 4 | 2,198 | 141, +13.45 (4.57) | 85.0% | 0.0317 | 94.1% | 24, +20.71 (9.06) | 0.0157 | 96.0% | 145, +4.44 (4.65) |
| ETH+SOL+XRP (live coins) | 1,440 | 86, +12.00 (5.54) | 77.2% | 0.0314 | 94.4% | 10, +20.95 (15.41) thin | 0.0097 | 97.0% | 85, +2.01 (5.76) |
| BTC (not ordered live) | 758 | 55, +15.72 (6.47) | 99.9% | 0.0319 | 93.5% | 14, +20.54 (12.43) thin | 0.0274 | 94.1% | 60, +7.87 (6.45) |
| ETH | 706 | 36, +15.45 (8.27) | 98.6% | 0.0311 | 95.2% | 6, +35.42 (16.75) thin | 0.0150 | 97.5% | 36, -1.25 (8.45) |
| SOL | 358 | 22, +7.30 (10.98) | 61.5% | 0.0304 | 94.1% | 1, +46.75 thin | 0.0055 | 95.8% | 25, +4.67 (10.32) |
| XRP | 376 | 28, +11.25 (9.45) | 52.1% | 0.0340 | 93.4% | 3, -16.58 (33.69) thin | 0.0050 | 97.3% | 24, +4.13 (10.37) |

F2 vs VWAP35 overlap (all 4): both trade 99; VWAP35-only 42 at +32.68c; F2-only 46 at +2.60c.

### T6. G3 per coin, windows where VWAP35 is missing (all thin)
| Coin | Missing windows | F1 exists | F1 trades: n, c/sh | F2 exists | F2 trades: n, c/sh (se), wins | A side with ask < 0.54 and $4 at top |
|---|---|---|---|---|---|---|
| ETH | 51 | 50 (98%) | 0 | 51 (100%) | 4, -19.25 (25.04), 1/4 | 46 |
| SOL | 399 | 48 (12%) | 1, -51.25 | 175 (44%) | 8, -8.12 (17.86), 3/8 | 164 |
| XRP | 381 | 69 (18%) | 1, +46.75 | 167 (44%) | 3, +17.08 (32.20), 2/3 | 155 |
| BTC | 0 | - | - | - | - | - |
| All | 831 | 167 | 2, -2.25 (49.0) | 393 | 15, -6.05 (12.72), 6/15 | 365 |

F2 per day in missing windows: 11 Dec 3 trades -14.91c; 12 Dec 9 trades +9.20c; 13 Dec 3 trades -42.91c; 14 Dec 0 trades.
Why F2 gives few trades there: of 393 windows with an F2 price, the model's side has ask < 0.54 in 55, the 3c edge passes in 27, and $4 is at the top ask in 15. Median ask on the model's side is 0.63.

### T7. Sensitivity, $3 at the best ask instead of $4 (not the gate)
| | VWAP35 trades | F1 trades | F1 G3 |
|---|---|---|---|
| All 4 | 145, +11.78c (4.57) | 24, +20.71c (9.06) | 2 trades, -2.25c |
Verdicts unchanged.

## Definitions

Data: m5_paper decisions 11-14 Dec, versions m5_paper_v3.0 / v3.1 / v3.2 only (3,040 coin-windows; 0 carry a skip reason; 11 without an official outcome dropped; 3,029 used: 2,198 with VWAP35, 831 without). The v2.x rows of 11 Dec (144 rows) are left out: they ran a different model (single R1-live on LAST) and have no VWAP35 logged, so G1/G2 are undefined for them. This is my reading of "current model family"; say if v2.x rows should be added with VWAP35 rebuilt from pmtrades.

Model: 10-model ensemble enh_final_v1 (meta sha256 5655aeca456c...), mean of predict_proba with base_margin = logit(price clipped to 0.02..0.98), inputs = 103 logged feats + mk_lo + rule_new = 1. Only the price is swapped.

F1: (best bid + best ask)/2 of the Up token in the logged book snapshot (taken about t0-3.2 s), only if both sides exist and ask - bid <= 0.05.
F2: last recorded websocket trade of the coin with whole-second stamp in [t0-120, t0-5), Up-equivalent (1 - price on the Down token). The recording starts at about t0-90, so the effective span is t0-90..t0-5.

v3.2 trade: model side = Up if chance >= 0.5; side chance >= best ask + fee + 0.03; ask <= 0.60; best-ask size x ask >= $4 (the live cover on 14 Dec; conservative vs the $3 used before); ETH ask < 0.50; ask < 0.54 for all coins. Entry = best ask (the limit, capped at 0.53, is never below it). Fee per share = rate x ask x (1 - ask), rate 0.05 BTC, 0.01 others. Cents per share = 100 x (1 if the side won else 0 - ask - fee). Daily cap, "too late" and the coin list are not applied; BTC is scored and shown separately because the live bot does not order BTC.

G1 agreement: share of VWAP35 windows where trade/no-trade is the same and, when both trade, the side is the same; a window where the fallback has no price counts as "no trade". The strict figure also requires the same model side on no-trade windows (shown; with it F1 would fail agreement too). Conservative readings taken: gate scope = all four coins; $4 cover; G1 needs both the median and the agreement.
G2: mean cents per share of all v3.2 trades under the fallback vs under VWAP35, same windows.
G3: v3.2 trades under the fallback in windows where VWAP35 is missing, pooled; per coin shown.
se: window-clustered (cluster = t0 across coins). Sharpe = mean / sd per trade.

Scripts and outputs (research server train2, folder ~/m5fix/work_a/): common.py (loader, ensemble predict), parity.py (T1), feed.py (T2; writes feed_rows.csv), replay.py (gates; argument = cover in dollars; writes replay_rows_stake4.csv and replay_rows_stake3.csv), diag.py (decision parity, thin-count diagnosis).
Laptop (public history sample): <scratchpad>\pull.py, <scratchpad>\samp.txt, <scratchpad>\api_trades.jsonl. Endpoint that worked: https://data-api.polymarket.com/v2/trades?condition=<conditionId>&limit=500 (the v1 path with market= is retired). 22 requests in total, none from the VPS. Nothing written to D:/0dte; host "vps" not contacted; no orders.

# Part A: 5m fallback: independent checker

Plain summary: I rebuilt everything from the raw files with my own code (own loader, own ensemble call through xgboost Booster, own rule, own gates) and could not refute the tester. Every gate number reproduces to the printed digit. Verdict stands: FAIL for F1 and FAIL for F2; no v3.3 build. The missing prices are real absence of trades, not a feed drop (my own separate sample of 20 SOL/XRP windows against the public history: 20 of 20 have zero trades in t0-35..t0-5, and the t0-90..t0-5 counts match the websocket record in 20 of 20). Pre-registered next test: the same replay on the missing-VWAP35 windows with the Binance-only chance (p_n2) at a 6c margin; the count ceiling for it is 360 windows under the full v3.2 rules (not 365).

No look-ahead found: F1 uses the logged book at about t0-3 s (before the order), F2 uses whole-second stamps below t0-5, VWAP35 rebuilt from pmtrades equals the logged value (max diff 4e-16, 3,040 rows). Joins are clean (0 duplicate coin-windows, 0 conflicting outcomes, 11 rows without outcome dropped). Fees are right (0.05 BTC, 0.01 others, times ask x (1 - ask)). The model was trained on t0 before 11 Dec 08:30 and the v3 rows start 11 Dec 10:20, so no training overlap; the 0.54 and ETH 0.50 cuts were chosen on this data, so all figures are in-sample.

| Gate | Tester | Mine | Result |
|---|---|---|---|
| PARITY p_r1 | 5.96e-08, 2,206 rows | 5.96e-08, 2,206 rows; decisions 0 mismatches of 3,040 | PASS |
| FEED | 20/20 zero trades | own sample 20/20 zero; 0 of 834 with feed fault; BTC traded in all 834 | PASS (true absence) |
| F1-G1 | gap 0.0317; agree 94.1% | gap 0.0317; agree 94.1% lenient, 75.9% strict | FAIL |
| F1-G2 | +20.71c (24) vs +13.45c (141) | same; ordered coins only: +20.95c (10 trades) vs +12.00c (86) | PASS, thin |
| F1-G3 | 2 trades, -2.25c | 2 trades, -2.25c (se 49.0) | FAIL |
| F2-G1 | gap 0.0157; agree 96.0% | gap 0.0157; 96.0% / 92.6% strict; ETH+SOL+XRP gap 0.0097 | FAIL on all four coins (scope-dependent) |
| F2-G2 | +4.44c (145) vs +13.45c | same; ordered coins: +2.01c (85) vs +12.00c (86) | FAIL |
| F2-G3 | 15 trades, -6.05c | 15 trades, -6.05c (se 12.72), 6 wins | FAIL |

| Sensitivity (all four coins) | F1 G3 | F2 G2 (vs VWAP35) | F2 G3 |
|---|---|---|---|
| $4 cover, v3 rows (headline) | 2 trades, -2.25c | +4.44c vs +13.45c | 15, -6.05c |
| $3 cover | 2, -2.25c | +3.41c vs +11.78c | 17, -10.01c |
| v2.x rows added (VWAP35 rebuilt) | 3, -18.58c | +3.55c vs +12.07c | 17, -11.07c |
| F2 ties broken by arrival time | n/a | +3.78c vs +13.45c | 15, -6.05c |

| Missing-VWAP35 share | 11 Dec | 12 Dec | 13 Dec | 14 Dec (17 windows, thin) |
|---|---|---|---|---|
| SOL | 16.5% | 50.3% | 74.0% | 82% |
| XRP | 22.6% | 50.7% | 67.0% | 29% |
| ETH | 8.5% | 7.6% | 5.2% | 0% |
| BTC | 0% | 0% | 0% | 0% |
Jump confirmed at 11:00 UTC 12 Dec (SOL 8% -> 83%, XRP 33% -> 92% hour on hour); SOL/XRP trades per window in t0-95..t0-5 fell from about 6 to about 1.5 while BTC and ETH did not change.

Definitions used: same as pre-registration. Rows = m5_paper v3.0/3.1/3.2, 3,040 coin-windows, 3,029 scored (2,198 with VWAP35, 831 without). Model = 10-model enh_final_v1 mean, base margin = logit(price clipped 0.02..0.98). F1 = Up-book (bid+ask)/2 when spread <= 0.05. F2 = last websocket trade with whole-second stamp in [t0-120, t0-5), Up-equivalent, research sort order inside a second. Trade = model side chance >= ask + fee + 0.03, ask <= 0.60, top-ask dollars >= cover, ETH ask < 0.50, ask < 0.54; entry = best ask; cents = 100 x (win - ask - fee). se clustered by window (t0) with G/(G-1). Sharpe = mean / sd per trade. Conservative readings: all four coins for the gate, $4 cover, strict agreement shown beside the lenient one.

Scripts (research server train2): ~/m5fix/check_m5_2/load.py, s1_parity.py, s2_replay.py (args: cover, optional v2), s3_extra.py; outputs rows_cover4.csv, rows_cover3.csv, rows_cover4_v2.csv. Laptop: <scratchpad>\check_m5_2\pull.py and <scratchpad>\check_m5_2\samp.txt (21 public requests at about 1 per second, endpoint data-api.polymarket.com/v2/trades?condition=...). Host vps not contacted, no orders, nothing written to D:/0dte.

| gate | verdict | checker's number | note |
|---|---|---|---|
| PARITY | CONFIRMED | max abs diff 5.96e-08 over 2,206 rows; decide() reproduced on 3,040 of 3,040 v3 rows (cover read from each row: $3 on v3.0/3.1, $4 on v3.2); logged VWAP35 rebuilt from pmtrades, max diff 4e-16 | Own Booster-based ensemble call. Ensemble meta sha 5655aeca... matches m5_feats.py. |
| FEED | CONFIRMED | Own random sample of 20 SOL/XRP missing windows: 20 of 20 zero public trades in t0-35..t0-5; t0-90..t0-5 counts equal the websocket record in 20 of 20; 834 of 834 notes are 'no trade'; 0 of 834 pmtrades records show a late start, gap or stalled stamp; BTC traded in the span in all 834 | True absence, not a feed drop. |
| F1-G1 | CONFIRMED | median gap 0.0317; agreement 94.1% lenient, 75.9% strict; F1 exists in 85.0% of 2,198 windows | FAIL on the median. On the strict (more conservative) reading the agreement fails too. |
| F1-G2 | CONFIRMED | F1 +20.71c (se 9.06, 24 trades) vs VWAP35 +13.45c (se 4.57, 141 trades); ordered coins only: +20.95c (se 15.41, 10 trades) vs +12.00c (86 trades) | PASS but thin; the pooled figure includes BTC (14 of the 24 F1 trades, 55 of the 141 baseline trades), which the live bot does not order. |
| F1-G3 | CONFIRMED | 2 trades, mean -2.25c (se 49.0); SOL 1 at -51.25c, XRP 1 at +46.75c, ETH 0; F1 exists in 20.1% of missing windows (SOL 12.0%, XRP 18.1%, ETH 98%) | FAIL (needs 30 trades). |
| F1 | CONFIRMED | G1 fail, G2 pass (thin), G3 fail | FAIL. Same under $3 cover and with v2.x rows added. |
| F2-G1 | CONFIRMED | all four coins: median gap 0.0157, agreement 96.0% (strict 92.6%); ETH+SOL+XRP: 0.0097 and 97.0%; BTC alone 0.0274 | FAIL only on the all-four-coins scope; on the three ordered coins this gate would pass (0.0097, or 0.0100 with ties broken by arrival time). The tester disclosed this. It does not change the F2 verdict because G2 and G3 fail on every scope. |
| F2-G2 | CONFIRMED | F2 +4.44c (se 4.65, 145 trades) vs +13.45c, threshold 11.45c; ordered coins: +2.01c (85 trades) vs +12.00c, threshold 10.00c | FAIL on both scopes. |
| F2-G3 | CONFIRMED | 15 trades, mean -6.05c (se 12.72), 6 wins; ETH 4 at -19.25c, SOL 8 at -8.12c, XRP 3 at +17.08c; F2 exists in 47.3% of missing windows | FAIL (count and sign). $3 cover: 17 trades, -10.01c. |
| F2 | CONFIRMED | G1 fail (all-four scope), G2 fail, G3 fail | FAIL. |
| C1 | CONFIRMED | 5.96e-08; 0 decision mismatches |  |
| C2 | CONFIRMED | sha256 of ~/mm/crypto1s/pm5m_hist/enh_final_v1/meta.json = 5655aeca456c..., the value m5_feats.py checks; pkg_m5 holds only pm5m_R1live_v1/v2.json | The pre-registration names the wrong file; the right model was used. |
| C3 | CONFIRMED | 834 of 834 no-trade notes; BTC 0 missing; 20 of 20 in my own public sample |  |
| C4 | CONFIRMED | SOL 16.5 / 50.3 / 74.0%; XRP 22.6 / 50.7 / 67.0%; ETH 8.5 / 7.6 / 5.2%; BTC 0%; jump in the 11:00 UTC hour of 12 Dec | 11 Dec covers v3 rows only (from 10:20 UTC). |
| C5 | CONFIRMED | gap 0.0317; 2 trades at -2.25c; G2 +20.71c on 24 trades; F1 exists in 12.0% SOL and 18.1% XRP missing windows |  |
| C6 | OVERSTATED | pooled: 0.0157, +4.44c on 145, 15 trades at -6.05c (all confirmed) | 'Fails all three gates on all four coins' is true only pooled: on ETH+SOL+XRP the G1 median is 0.0097 (pass), and XRP's 3 missing-window trades average +17.08c. Recording starts at t0-89.8..-89.4 in every window, so the effective span t0-90..t0-5 is right. |
| C7 | OVERSTATED | median Up spread SOL 0.21, XRP 0.19 (ETH 0.02); 365 windows (46 ETH, 164 SOL, 155 XRP) without the ETH ask < 0.50 rule; 360 (41 ETH) with it | The ceiling under the full v3.2 rules is 360, not 365. |
| C8 | CONFIRMED |  | Matches the pre-registration text: same replay with p_n2 for those windows at a 6c margin. |
| C9 | CONFIRMED | 3,040 v3 rows, 11 without outcome, 3,029 scored; v2.x 144 rows left out | The data files start 11 Dec (not 10 Dec). The pre-registration says v2/v3 rows; adding the v2.x rows with VWAP35 rebuilt from pmtrades gives the same verdict (F1 G3: 3 trades, -18.58c; F2 G3: 17 trades, -11.07c; F2 G2: +3.55c vs +12.07c). |

## Problems and limits

No gate number or verdict is wrong. Points the report should carry:
1. G2 and G1 headline figures pool BTC, which the live bot does not order (55 of 141 baseline trades, 14 of 24 F1 trades), although the definitions say BTC is shown separately. On ETH+SOL+XRP: VWAP35 +12.00c (86 trades); F1 +20.95c on 10 trades (pass, thinner still); F2 +2.01c on 85 trades (fail). Verdict unchanged.
2. F2-G1 is scope-dependent: fails on all four coins (0.0157), passes on the three ordered coins (0.0097; 0.0100 with arrival-time tie-break). All-four is the conservative reading and was disclosed; F2 fails G2 and G3 either way.
3. G1 agreement headline (94.1% for F1) is the lenient reading; the strict reading is 75.9%. Not decisive, F1 fails G1 on the median.
4. C7 ceiling is 360, not 365, once the ETH ask < 0.50 rule is applied (ETH 41, not 46).
5. v2.x rows of 11 Dec were left out although the pre-registration says v2/v3; with them added the verdict is the same (table above).
6. The pre-registration names pm5m_R1live_v2.json; the live v3 model is enh_final_v1 (sha-checked). Correct model used; the pre-registration text should be corrected in an addendum, not edited.
7. Fill assumption for both arms: full fill at the best ask logged about t0-3 s. This is optimistic versus live, equally for baseline and fallbacks, so it does not rescue either fallback. F1 needs the book, which the live bot reads after the model run (t_feat about -3.3 s, book about -3.0 s); a live F1 would need a second model run after the book read. Not look-ahead against the order, but a timing cost the replay does not charge.
8. All figures are in-sample (the 0.54 and ETH 0.50 cuts were set on these days); G3 cells are thin (2 and 15 trades; per coin 0 to 8).
Could not compute: nothing material. The public history was checked on 20 windows only, as the pre-registration allows.
Next test (pre-registered): same replay on the missing-VWAP35 windows with the Binance-only chance p_n2 at a 6c margin; at most 360 windows qualify on price and size, so the 30-trade bar is reachable but should be stated before the run.

---

# Part B: E2 cap re-score: tester

**Verdict:** PASS for k = 3c only (in-sample, cut found on this data). k = 1c FAIL (57 incremental trades fill 5+ shares, gate needs 60). k = 2c FAIL (clustered t 1.49, gate needs 2). k = 3c: clustered t 3.07, positive on 11, 12 and 13 Dec, 287 incremental trades fill 5+ shares. Only one k passes, so no Sharpe tie-break is needed. Per the pre-registration k = 3 becomes a candidate, supported not proven; no held-out E2 data with book depth exists, so the next score is the fresh week 19-25 Dec.

Plain language.

1. What was tested. On the 1,652 decision rows where E2 is the voting model (11 Dec 04:30 UTC to 14 Dec, 1,640 with an outcome), the limit was moved to cap + 0, 1, 2, 3 cents and a real-size order was walked through the logged ask levels of the chosen side.

2. Books and order structure. Every row logs 8 ask levels with sizes per side, snapshot about 4.5 s before the open. Depth logging is not the limit here: 0 trades ran out of logged levels. What limits fills is the shares actually resting at or below the limit.

3. Stake rule, reconstructed exactly. stake = base x max(1, edge / 0.0601) on BTC/ETH/SOL/XRP, where edge = E2 chance of the side - best ask - fee; BNB and DOGE use the flat base. Base was $3 until 13 Dec 10:30 UTC and $4 after. This reproduces 50 of 50 ledger stakes to the cent (max error $0.0000). No upper cap on the multiplier could be seen (largest observed 1.36x). Incremental trades have edge below 0.06, so all of them use the flat base. I used $4 for every window as the primary (current live base, harder to fill = conservative) and the historical $3/$4 as a sensitivity; the verdicts are identical.

4. Result at $4. k=0: 56 trades, +4.9c/share (se 7.0). k=1: 113 trades, +9.7c (se 5.0). k=2: 210, +6.1c (se 3.8). k=3: 343, +9.0c (se 2.9), $214 total. Fill share (shares got / shares wanted) 90-95%.

5. Incremental trades (the ones the live cap does not take). k=1: 57 trades, +14.5c, t 2.28. k=2: 154 trades, +6.6c, t 1.49. k=3: 287 trades, +9.8c, se 3.2, t 3.07, $191; by day +11.8c / +5.9c / +11.6c on 11 / 12 / 13 Dec.

6. Does real size kill the lead? No. Of 289 incremental signals at k=3, 114 had fewer shares at the top ask than the order needs; after walking, 228 fill in full, 59 fill partly but at least 5 shares, 2 fill under 5 shares. Walking costs 0.05c per share on average, because the next level is usually above the limit so the order just fills smaller. Trades that needed deeper levels made +9.8c (112), top-ask-sufficient ones +9.7c (175). Paying the full limit on every share still gives +9.1c, t 2.85.

7. Honest weak points. (a) In-sample: the cut was found on these same days. (b) Not monotone: asks 1c above cap +14.9c (58), 2c above +1.5c (96, t 0.3), 3c above +13.5c (133); that shape looks partly like noise, and it is why k=2 fails while k=3 passes. (c) Side split: Up +17.0c (143, t 3.98), Down +2.6c (144, t 0.53); Up share of all windows was only 50-54%, so this is not just drift, but it is unexplained. (d) Per coin every cell is positive but only BTC is individually significant (+16.2c, t 2.77); coin x day cells are all thin (6-23 trades), 6 of 18 negative. (e) 12 Dec is weak alone (+5.9c, t 1.0). (f) Only about 3 days, 172 windows. (g) The snapshot is at -4.5 s; live at k=0 had 3 NOT_FILLED of 51 where the walk says fillable, so expect some percent of paper trades not to fill. Live fill price vs walk price on the same windows: -0.02c mean, so the walk prices are realistic.

8. Held-out data with depth. None. The reserve ledger says the 15-minute live model line (S1 / E2) has no untouched data left: the SOL + XRP Jan-Sep 2025 reserve was spent on 11 Dec and is Binance price history without books anyway. Books with depth elsewhere are either spent (pre-open books 7-9 Dec; Zenodo / PMData books) or belong to a different line and are reserved (in-window recorded books 12-18 Dec, the single judge for the iw15 line on ~19 Dec, not to be touched). So the pre-registered next step for the k=3 candidate is the fresh week 19-25 Dec only.

9. Next concrete step. Add "E2 limit = cap + 3c, walked at $4" to the 19-25 Dec fresh-week list with the same gate, and record the Up/Down split and the 1c / 2c / 3c bands as named secondaries before that week is read. Any live change is the owner's switch. Independent checker still has to recompute from the raw files, as pre-registered.

Could not be computed: an upper cap on the stake multiplier (never reached in the ledger); k=1 gate day cells are thin (14, 18, 25 trades); 14 Dec has only 0-2 incremental trades and is not a gate day.

| gate | what | number | result |
|---|---|---|---|
| B-k1-t | k=1c incremental trades: window-clustered t >= 2 | t = 2.28 (+14.47c/share, se 6.34, 57 trades) | PASS |
| B-k1-days | k=1c incremental trades positive on each of 11, 12, 13 Dec | +6.0c (14), +7.9c (18), +24.0c (25) - all cells thin | PASS |
| B-k1-count | k=1c: at least 60 incremental trades fill 5+ shares | 57 (58 signals, 1 under 5 shares) | FAIL |
| B-k1 | k=1c overall | count 57 < 60 | FAIL |
| B-k2-t | k=2c incremental trades: window-clustered t >= 2 | t = 1.49 (+6.61c/share, se 4.43, 154 trades) | FAIL |
| B-k2-days | k=2c incremental trades positive on each of 11, 12, 13 Dec | +5.2c (44), +2.9c (48), +11.6c (61) | PASS |
| B-k2-count | k=2c: at least 60 incremental trades fill 5+ shares | 154 | PASS |
| B-k2 | k=2c overall | t 1.49 < 2 | FAIL |
| B-k3-t | k=3c incremental trades: window-clustered t >= 2 | t = 3.07 (+9.75c/share, se 3.18, 287 trades, 172 windows) | PASS |
| B-k3-days | k=3c incremental trades positive on each of 11, 12, 13 Dec | +11.8c (90), +5.9c (91), +11.6c (104) | PASS |
| B-k3-count | k=3c: at least 60 incremental trades fill 5+ shares | 287 (289 signals, 2 under 5 shares) | PASS |
| B-k3 | k=3c overall (in-sample) | t 3.07, 3 of 3 days positive, 287 trades; Sharpe/trade 0.203 | PASS |
| B-heldout | Score the passing k on E2 held-out data with book depth | 0 held-out days with depth exist for the E2 line per the reserve ledger | NOT_COMPUTABLE |
| B-stake | Live stake rule reconstructed from the ledger | 50 of 50 ledger stakes within 1 cent; multiplier cap not observable | PASS |
| B-depthlog | Result limited by how many ask levels are logged | 8 levels logged per side; 0 trades ran out of logged levels | PASS |

All tables: stake base $4 for every window (primary), trade counted when at least 5 shares fill, in-sample 11-14 Dec, E2-model rows only. c = cents per share after fee; se and t clustered by window.

**T1. Each limit, all trades**

| k | limit | signals (ask <= limit) | trades (5+ sh) | under 5 sh | filled in full | fill share | c/share | cl. se | t | win% | $ total | Sharpe/trade | windows | ran out of logged levels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | cap | 56 | 56 | 0 | 35 | 89.9% | +4.94 | 7.00 | 0.70 | 55.4% | +31.20 | 0.097 | 44 | 0 |
| 1 | cap+1c | 114 | 113 | 1 | 80 | 91.2% | +9.71 | 5.00 | 1.94 | 61.1% | +77.60 | 0.197 | 85 | 0 |
| 2 | cap+2c | 210 | 210 | 0 | 165 | 93.8% | +6.14 | 3.80 | 1.61 | 58.1% | +104.17 | 0.124 | 141 | 0 |
| 3 | cap+3c | 345 | 343 | 2 | 281 | 94.5% | +8.95 | 2.94 | 3.05 | 61.5% | +214.23 | 0.184 | 189 | 0 |

**T2. Incremental trades (taken at k, not taken at k=0) - the gate set**

| k | signals | fill 5+ sh | under 5 sh | filled in full | fill share | mean sh | c/share | cl. se | t | win% | $ total | $ t | Sharpe | 11 Dec c (n) | 12 Dec c (n) | 13 Dec c (n) | 14 Dec c (n) | same trades at top ask only | walk cost c |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 58 | 57 | 1 | 29 | 84.5% | 6.60 | +14.47 | 6.34 | 2.28 | 66.7% | +54.32 | 2.27 | 0.304 | +6.0 (14, thin) | +7.9 (18, thin) | +24.0 (25, thin) | n/a (0) | +14.47 | 0.00 |
| 2 | 154 | 154 | 0 | 112 | 91.9% | 7.05 | +6.61 | 4.43 | 1.49 | 59.1% | +80.51 | 1.66 | 0.135 | +5.2 (44) | +2.9 (48) | +11.6 (61) | -56.2 (1, thin) | +6.66 | 0.05 |
| 3 | 289 | 287 | 2 | 228 | 93.6% | 7.10 | +9.75 | 3.18 | 3.07 | 62.7% | +191.02 | 2.89 | 0.203 | +11.8 (90) | +5.9 (91) | +11.6 (104) | -5.7 (2, thin) | +9.81 | 0.05 |

**T3. Sensitivities on the gate set (c/share, t, trades)**

| reading | k=1 | k=2 | k=3 |
|---|---|---|---|
| $4 base, 5+ shares (primary) | +14.47, t 2.28, 57 -> FAIL (count) | +6.61, t 1.49, 154 -> FAIL (t) | +9.75, t 3.07, 287 -> PASS |
| ledger base ($3 to 13 Dec 10:30 UTC, then $4), 5+ shares | +14.47, t 2.28, 57 -> FAIL | +6.63, t 1.50, 154 -> FAIL | +9.78, t 3.08, 287 -> PASS |
| $4 base, any fill counted | +15.05, t 2.41, 58 -> FAIL (58 < 60) | +6.61, t 1.49, 154 -> FAIL | 289 trades, PASS (all-trade t 3.04) |
| every share paid at the limit price | +14.47, t 2.28 | +6.28, t 1.42 | +9.07, t 2.85 |
| k=3 leave one day out | | | without 11 Dec +8.8 t 2.28; without 12 Dec +11.5 t 3.05; without 13 Dec +8.7 t 2.16 |
| k=3 leave one coin out | | | t between 2.29 (without BTC) and 3.15 (without DOGE) |

**T4. Incremental trades at k=3 by coin**

| coin | trades | c/share | cl. se | t | win% | $ | mean sh |
|---|---|---|---|---|---|---|---|
| BTC | 61 | +16.2 | 5.9 | 2.77 | 70% | +74.61 | 7.45 |
| ETH | 43 | +7.3 | 7.5 | 0.98 | 60% | +21.45 | 7.46 |
| SOL | 51 | +8.3 | 6.8 | 1.23 | 61% | +27.19 | 7.15 |
| XRP | 59 | +10.5 | 6.3 | 1.66 | 63% | +40.48 | 7.17 |
| BNB | 30 | +10.7 | 8.9 | 1.20 | 63% | +19.23 | 6.42 |
| DOGE | 43 | +3.0 | 7.7 | 0.39 | 56% | +8.05 | 6.60 |

**T5. Incremental trades at k=3 by day**

| day (UTC) | trades | c/share | cl. se | t | win% | $ |
|---|---|---|---|---|---|---|
| 11 Dec | 90 | +11.8 | 5.7 | 2.10 | 64% | +74.73 |
| 12 Dec | 91 | +5.9 | 5.8 | 1.01 | 59% | +35.14 |
| 13 Dec | 104 | +11.6 | 5.2 | 2.23 | 64% | +81.27 |
| 14 Dec | 2 (thin) | -5.7 | 50.5 | -0.11 | 50% | -0.13 |

**T6. Incremental trades at k=3, coin x day (every cell thin, under 30 trades)**

| coin | 11 Dec c (n) | 12 Dec c (n) | 13 Dec c (n) |
|---|---|---|---|
| BTC | +31.0 (21) | -8.5 (20) | +25.4 (20) |
| ETH | +1.3 (15) | -4.9 (10) | +19.1 (18) |
| SOL | -5.3 (13) | +9.5 (16) | +15.6 (22) |
| XRP | +14.5 (18) | +18.8 (18) | +0.9 (23) |
| BNB | -1.3 (10) | +18.2 (14) | +13.3 (6) |
| DOGE | +16.7 (13) | +0.8 (13) | -5.9 (15); 14 Dec -5.7 (2) |

**T7. Incremental trades at k=1 and k=2 by coin and day**

| cell | k=1 trades | k=1 c/share (t) | k=2 trades | k=2 c/share (t) |
|---|---|---|---|---|
| BTC | 9 thin | +34.3 (2.99) | 32 | +11.2 (1.33) |
| ETH | 3 thin | -18.6 (-0.55) | 19 thin | +6.3 (0.55) |
| SOL | 14 thin | +26.8 (2.37) | 28 thin | +1.9 (0.20) |
| XRP | 16 thin | +10.6 (0.86) | 37 | +12.8 (1.61) |
| BNB | 6 thin | -17.4 (-0.83) | 15 thin | +1.2 (0.10) |
| DOGE | 9 thin | +14.5 (0.84) | 23 thin | -0.2 (-0.02) |
| 11 Dec | 14 thin | +6.0 (0.41) | 44 | +5.2 (0.58) |
| 12 Dec | 18 thin | +7.9 (0.68) | 48 | +2.9 (0.36) |
| 13 Dec | 25 thin | +24.0 (2.78) | 61 | +11.6 (1.70) |

**T8. All trades per k by coin (c/share, trades)**

| coin | k=0 | k=1 | k=2 | k=3 |
|---|---|---|---|---|
| BTC | +18.9 (7 thin) | +27.6 (16 thin) | +12.6 (39) | +16.5 (68) |
| ETH | +48.4 (3 thin) | +14.9 (6 thin) | +12.1 (22 thin) | +10.0 (46) |
| SOL | +3.4 (15 thin) | +14.7 (29 thin) | +2.4 (43) | +7.2 (66) |
| XRP | -12.3 (16 thin) | -0.8 (32) | +5.2 (53) | +5.6 (75) |
| BNB | +24.1 (8 thin) | +6.2 (14 thin) | +9.1 (23 thin) | +13.5 (38) |
| DOGE | -6.9 (7 thin) | +5.1 (16 thin) | -1.9 (30) | +1.5 (50) |

**T9. All trades per k by day (c/share, trades)**

| day | k=0 | k=1 | k=2 | k=3 |
|---|---|---|---|---|
| 11 Dec | -6.8 (14 thin) | -0.5 (28 thin) | +2.3 (58) | +9.3 (104) |
| 12 Dec | +16.9 (21 thin) | +12.7 (39) | +7.1 (69) | +7.9 (112) |
| 13 Dec | +0.8 (21 thin) | +13.4 (46) | +8.8 (82) | +9.8 (125) |
| 14 Dec | none | none | -56.2 (1 thin) | -5.7 (2 thin) |

**T10. Shape checks on k=3 incremental trades (diagnostic, not gates)**

| cell | trades | c/share | cl. se | t | win% | $ |
|---|---|---|---|---|---|---|
| best ask 1c above cap | 58 | +14.9 | 6.2 | 2.39 | 67% | +66.35 |
| best ask 2c above cap | 96 | +1.5 | 5.2 | 0.29 | 54% | +7.10 |
| best ask 3c above cap | 133 | +13.5 | 4.2 | 3.21 | 67% | +117.57 |
| top ask alone covers the order | 175 | +9.7 | 3.9 | 2.48 | 63% | +125.58 |
| needed deeper levels / partial | 112 | +9.8 | 4.7 | 2.08 | 62% | +65.44 |
| side Up | 143 | +17.0 | 4.3 | 3.98 | 70% | +165.36 |
| side Down | 144 | +2.6 | 4.9 | 0.53 | 56% | +25.66 |

**T11. Depth at k=3 (289 incremental signals, $4 order)**

| item | count |
|---|---|
| top ask size smaller than the order | 114 |
| filled in full after walking | 228 |
| partial fill, 5+ shares | 59 |
| under 5 shares (not counted as a trade) | 2 |
| ran out of the 8 logged levels | 0 |
| used 1 level / 2 levels | 236 / 53 |
| top ask size: min / p25 / median / p75 (shares) | 3.1 / 6.0 / 17.0 / 48.0 |

**T12. Stake rule and realism checks**

| check | number |
|---|---|
| ledger stakes reproduced by base x max(1, edge/0.0601) | 50 of 50 within 1 cent |
| largest edge still at base / smallest edge scaled up | 0.0579 / 0.0625 |
| base stake in ledger | $3 to 13 Dec 10:30 UTC, $4 after |
| k=0 walk signals with a ledger row | 51: 36 FILLED, 10 PARTIAL, 3 NOT_FILLED, 1 ERROR, 1 BLOCKED |
| live fill price minus walk price, same windows | -0.02c mean, +5.0c max |
| Up share of all E2 windows 11 / 12 / 13 Dec | 49.7% / 53.9% / 52.3% |

## Definitions

Definitions and readings used (conservative choices flagged).

- E2-model row: order.rule contains "S1 as E2" (BTC/ETH/SOL/XRP, voter slot "S1-base") or "E2 alone" (BNB/DOGE). 1,652 rows, 11 Dec 04:30 UTC - 14 Dec; 10 Dec rows are older model versions and are excluded. One voting model per row.
- Signal at k: the voting model's side and cap; limit = cap + k cents; signal exists when the best logged ask of that side (books snapshot, about -4.5 s) is at or below the limit.
- Order size: shares = floor(stake / limit, 2 decimals), minimum 5 (this is how the ledger sizes orders: fill_shares = stake / limit). Walk the logged ask levels in price order up to the limit; unfilled remainder dropped.
- Stake: base x max(1, edge / 0.0601) for BTC/ETH/SOL/XRP with edge = E2 chance of the side - best ask - fee at best ask; flat base for BNB/DOGE. Primary base $4 in every window (current live base; conservative because larger orders fill worse). Sensitivity: the ledger's own base. No upper cap applied because none was observable.
- Trade: a signal that fills at least 5 shares (reading of "minimum 5 shares"). Ambiguity flagged: a real FAK order could partially fill under 5 shares; the "any fill" reading is shown as a sensitivity and changes no verdict (k=1 has 58, still under 60).
- Entry: size-weighted fill price. Fee per share: 0.05 p(1-p) BTC, 0.01 p(1-p) others, computed per level. c/share = payout (1 or 0) - entry - fee. Dollars = shares filled x that.
- Fill share: shares filled / shares wanted over all signals.
- Incremental trades of k: (coin, window) pairs traded at k and not traded at k = 0.
- Clustered se / t: equal weight per trade on c/share, cluster-robust by window start (several coins share a window), with G/(G-1) correction. Sharpe/trade = mean / sd of c/share per trade.
- Gate (fixed before results): incremental trades have clustered t >= 2, mean > 0 on each of 11, 12, 13 Dec, and >= 60 fill at least 5 shares.
- Depth-truncated: all 8 logged levels at or below the limit and the order still not full. Count 0 everywhere.
- Thin: fewer than 30 trades.
- Days are UTC days of the window start.
- In-sample: the cap+k cut was found on these same days; nothing here is out-of-sample.

Not done / not computable: stake multiplier cap; any held-out score (no held-out E2 data with book depth exists per D:/0dte/ibkr_analysis/anatomy/RESERVE_DATA_LEDGER_crypto_v1.md); the independent checker's recomputation (pre-registered, still to run). Nothing was written into D:/0dte; no connection to the VPS; no orders.

# Part B: E2 cap re-score: independent checker

PLAIN SUMMARY
I rebuilt Part B from the raw files with my own script (stdlib only, no tester code) and tried to break each number. Every gate number reproduces to the cent and every verdict stands: k=1c FAIL (57 incremental trades, gate needs 60), k=2c FAIL (clustered t 1.49, gate needs 2), k=3c PASS (t 3.07, positive 11/12/13 Dec, 287 trades). Only one k passes, so no Sharpe tie-break. This is an in-sample pass: the cut was found on these same days.

I found no look-ahead, no bad join, no fee error and no changed gate. Books are stamped -4.64 to -3.59 s before the window opens (never after), all 3,304 side-books log 8 ask levels, no (coin, window) duplicates, the voting model's side equals side2e on all 1,652 rows, outcomes are stamped after window end, and 12 rows without an outcome are dropped.

What weakens the pass (none of it flips a gate):
- Fragile shape. The k=3 set contains the failing k=2 set. By distance above the cap: 1c +14.9c (58), 2c +1.5c (96, t 0.29), 3c +13.5c (133). The pass rests on the 1c and 3c buckets.
- One-sided. Up +17.0c (143, t 3.98) vs Down +2.6c (144, t 0.53), on 3 days only. Window clustering does not cover day-level or side-level dependence.
- 12 Dec alone is weak: +5.9c, se 5.8, t 1.0. Positive, so the gate is met, but only just.
- Per coin only BTC has t above 2; DOGE is about zero (+3.0c, t 0.39).
- Fill assumption is still optimistic for the new trades. The walk uses a book about 4.5 s old. Live evidence exists only for at-cap orders (k=0): 46 of 51 filled or part-filled, live price within 0.01c of the walk. No live order has been sent above the cap, so adverse selection on the 289 new signals is untested. Paying the full limit on every share still gives +9.07c, t 2.85.
- The cap leaves about 4-5c of model edge after fee at the cap price (p2e_side; 1,640 of 1,652 rows), not 3c as the rule name says. So "cap + 3c" is roughly a 1-2c model margin.

Small disagreements with the tester:
- Stake rule: I match 52 ledger rows to E2 rows and reproduce 51. One early row (XRP, t0 1796963400, 11 Dec) has stake $3.00 where the rule gives $3.70. The tester says 50 of 50.
- Up share per day: I get 49.2-54.2% over all outcome rows; tester 49.7-53.9%.
- Live minus walk price at k=0: I get +0.006c (46 fills); tester -0.02c.

Held-out: the reserve ledger says nothing untouched is left for the 15-minute S1/E2 family, forward data only. So there are 0 held-out E2 days with book depth. The pre-registered next score for the k=3 candidate is the fresh week 19-25 Dec; it is supported, not proven.

GATES (primary: stake rule at base $4, trade = 5+ shares filled, incremental = not traded at k=0)
| k | inc trades | c/share | clustered se | t | 11 Dec | 12 Dec | 13 Dec | count >= 60 | Gate |
|---|---|---|---|---|---|---|---|---|---|
| 1c | 57 | +14.47 | 6.34 | 2.28 | +5.97 (14, thin) | +7.92 (18, thin) | +23.95 (25, thin) | 57 FAIL | FAIL |
| 2c | 154 | +6.61 | 4.43 | 1.49 FAIL | +5.22 (44) | +2.85 (48) | +11.60 (61) | 154 | FAIL |
| 3c | 287 | +9.75 | 3.18 | 3.07 | +11.85 (90) | +5.90 (91) | +11.61 (104) | 287 | PASS (in-sample) |
14 Dec: k=2 has 1 trade (-56.3c), k=3 has 2 (-5.8c); thin, not a gate day.

ALL TRADES PER k ($4 base)
| k | signals | trades | fill share | c/share | se | t | dollars | Sharpe/trade |
|---|---|---|---|---|---|---|---|---|
| 0 | 56 | 56 | 89.9% | +4.94 | 7.00 | 0.70 | 31.20 | 0.097 |
| 1 | 114 | 113 | 91.2% | +9.71 | 5.00 | 1.94 | 77.60 | 0.197 |
| 2 | 210 | 210 | 93.8% | +6.14 | 3.80 | 1.61 | 104.17 | 0.124 |
| 3 | 345 | 343 | 94.5% | +8.95 | 2.94 | 3.05 | 214.23 | 0.184 |
Depth-truncated (all 8 levels used, order still short): 0 at every k.

k=3 INCREMENTAL PER COIN
| coin | trades | c/share | se | t | dollars |
|---|---|---|---|---|---|
| BTC | 61 | +16.24 | 5.85 | 2.77 | 74.61 |
| ETH | 43 | +7.29 | 7.46 | 0.98 | 21.45 |
| SOL | 51 | +8.33 | 6.79 | 1.23 | 27.19 |
| XRP | 59 | +10.51 | 6.34 | 1.66 | 40.48 |
| BNB | 30 | +10.72 | 8.93 | 1.20 | 19.23 |
| DOGE | 43 | +2.97 | 7.68 | 0.39 | 8.05 |

k=3 INCREMENTAL SPLITS
| split | trades | c/share | t |
|---|---|---|---|
| Up | 143 | +16.97 | 3.98 |
| Down | 144 | +2.58 | 0.53 |
| 1c above cap | 58 | +14.91 | 2.39 |
| 2c above cap | 96 | +1.51 | 0.29 |
| 3c above cap | 133 | +13.45 | 3.21 |

SENSITIVITIES (k=3 incremental; no verdict changes at any k)
| variant | trades | c/share | t | gate |
|---|---|---|---|---|
| any-fill counts as a trade | 289 | +9.67 | 3.06 | PASS (k=1: 58, still FAIL) |
| ledger base $3 then $4 | 287 | +9.78 | 3.08 | PASS |
| flat $4 | 287 | +9.75 | 3.07 | PASS |
| pay the limit on every share | 287 | +9.07 | 2.85 | PASS |

DEFINITIONS
- E2 row: order.rule contains "S1 as E2" (voter slot S1-base) or "E2 alone" (slot E2). 1,652 rows, 11-14 Dec. 10 Dec has none; 16 rows with no rule are excluded.
- Signal at k: best logged ask of the voter's side <= cap + k cents. Shares wanted = floor(stake/limit to 2 dp), at least 5. Walk asks up to the limit, drop the remainder. Trade = 5+ shares filled (conservative reading).
- Stake: base x max(1, edge/0.0601) for BTC/ETH/SOL/XRP, edge = p2e_side - best ask - fee; flat base for BNB/DOGE. Base $4 primary. Largest multiplier seen in the ledger is 1.36, so any upper cap is not observable.
- Fee per share 0.05 p(1-p) BTC, 0.01 p(1-p) others, per level. c/share = payout - entry - fee.
- Clustered se: equal weight per trade, clusters = window start, G/(G-1) correction. Days are UTC. Thin = under 30 trades.

NOT COMPUTED: any held-out score (none exists); stake multiplier cap; live fill quality above the cap (no such live orders).

FILES
- My script: <scratchpad>/paper/check_E2_2/chk.py (run: py chk.py <paper dir>)
- Pre-registration: D:/0dte/ibkr_analysis/anatomy/crypto_15m_inwindow/PREREG_2026-12-14_m5-missing-price-fallback-and-e2-cap-rescore_v1.md
- Reserve ledger: D:/0dte/ibkr_analysis/anatomy/RESERVE_DATA_LEDGER_crypto_v1.md
Nothing written into D:/0dte, no VPS connection, no orders.

| gate | verdict | checker's number | note |
|---|---|---|---|
| B-k1-t | CONFIRMED | t 2.28 (+14.47c, se 6.34, 57 trades, 51 windows) |  |
| B-k1-days | CONFIRMED | +5.97c (14), +7.92c (18), +23.95c (25) | All three cells thin; 11 and 12 Dec have t 0.41 and 0.68. |
| B-k1-count | CONFIRMED | 57 (58 signals, 1 under 5 shares) | Any-fill reading gives 58, still under 60. |
| B-k1 | CONFIRMED | FAIL on count 57 < 60 |  |
| B-k2-t | CONFIRMED | t 1.49 (+6.61c, se 4.43, 154 trades) |  |
| B-k2-days | CONFIRMED | +5.22c (44), +2.85c (48), +11.60c (61) |  |
| B-k2-count | CONFIRMED | 154 |  |
| B-k2 | CONFIRMED | FAIL on t 1.49 < 2 |  |
| B-k3-t | CONFIRMED | t 3.07 (+9.75c, se 3.18, 287 trades, 172 windows) |  |
| B-k3-days | CONFIRMED | +11.85c (90), +5.90c (91), +11.61c (104) | 12 Dec is positive but weak on its own: se 5.84, t 1.01. |
| B-k3-count | CONFIRMED | 287 (289 signals, 2 under 5 shares) |  |
| B-k3 | CONFIRMED | PASS in-sample; t 3.07, 3 of 3 days positive, 287 trades, Sharpe/trade 0.203 | Pass is fragile: 2c-above bucket +1.5c (t 0.29), Down side +2.6c (t 0.53), only BTC has t above 2, and no live fills above the cap exist to test the 4.5 s-old book assumption. |
| B-heldout | CONFIRMED | 0 held-out days | Ledger: nothing untouched left for the 15-minute S1 family, forward data only. The reserved 12-18 Dec books belong to the in-window (w15) line, not E2. |
| B-stake | OVERSTATED | 51 of 52 matched ledger rows within 1 cent | One miss: XRP t0 1796963400 (11 Dec), ledger stake $3.00, rule gives $3.70. Tester reports 50 of 50. Largest multiplier seen 1.36. No effect on any gate (flat $4 and ledger-base runs give the same verdicts). |
| B-depthlog | CONFIRMED | 8 ask levels on all 3,304 side-books; 0 depth-truncated trades at every k |  |

## Problems and limits

No gate number or verdict is wrong. Issues found:
1. B-stake is slightly overstated: I reproduce 51 of 52 matched ledger stakes, not 50 of 50. The miss is XRP t0 1796963400 (ledger $3.00, rule $3.70), probably from before the stake-by-edge build. It changes no gate.
2. C10 Up-share range differs slightly: I get 49.2-54.2% per day over all outcome rows (tester 49.7-53.9%). C15 price gap: I get +0.006c, tester -0.02c. Both immaterial.
3. Not flagged strongly enough by the tester: the k=3 pass contains the failing k=2 set and rests on the 1c and 3c buckets (2c bucket +1.5c, t 0.29); it is almost all Up side (+17.0c vs +2.6c Down) over only 3 days, which window clustering does not cover.
4. Fill optimism remains for the new trades: the book is about 4.5 s old and live confirmation exists only for at-cap orders (46 of 51 filled or part-filled). No live order above the cap has been sent. Pay-the-limit stress still passes (t 2.85), but that does not test missed fills on winners.
5. The cap leaves about 4-5c of model edge after fee, not the 3c in the rule name, so cap + 3c is about a 1-2c model margin. Worth stating in the report so the candidate is described correctly.
6. No look-ahead, join, fee or gate-change errors found. In-sample only; the pre-registered next score is the fresh week 19-25 Dec.
