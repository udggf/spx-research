# PREREG 14 Dec 2026: 5m missing-price fallback (SOL, XRP) and E2 cap re-score at real size

Written before either result. Source of both leads: REPORT_2026-12-14_paper-trades-by-coin_v1.md (used data, 10-14 Dec). Nothing here changes a live bot; a passing result is a candidate for the 19-25 Dec fresh week and a staged build for the owner, who makes any live switch.

## A. 5m bot: no model chance when no Polymarket trade printed in t0-35..t0-5 s

Fact to explain first: the share of windows with "no R1 chance" rose 11 -> 13 Dec (SOL 14% -> 74%, XRP 16% -> 67%). Before testing a fallback, establish whether trades were truly absent (compare pmtrades_*.jsonl per coin per day; sample up to 20 windows against Polymarket's public trade history from the laptop at low rate, never from the VPS) or the trade feed dropped them. If the feed dropped them, the fix is the feed, and the fallback test below is still run but reported as secondary.

Fallbacks, named now (the model takes the market price only as its starting logit, so the replay re-runs the frozen R1 ensemble pm5m_R1live_v2.json on the logged inputs with a different price):
- F1: Up-token book mid at the logged book snapshot, (best bid + best ask)/2, only when both sides exist and the spread is <= 0.05.
- F2: last recorded trade in t0-120..t0-5 s (Up-equivalent), if the recorded trades allow it.

Data: m5_paper decisions and outcomes 11-14 Dec, current model family rows only (v2/v3). Trades scored under the v3.2 live rules (edge >= 3c after fee, ETH ask < 0.50, all asks < 0.54, limit <= 0.53), fee 0.05 p(1-p) BTC, 0.01 p(1-p) others, window-clustered standard errors.

Gates, per fallback:
- G1 parity (windows where VWAP35 exists): median |fallback - VWAP35| <= 0.01 and the order decision (trade / no trade, and side) agrees in >= 85% of windows.
- G2 same windows: mean cents per share of v3.2 trades using the fallback >= the VWAP35 version minus 2c.
- G3 target (windows where VWAP35 is missing): >= 30 v3.2 trades and mean cents per share > 0. Reported per coin.
PASS = G1, G2 and G3. Two passes: the higher Sharpe (mean / sd per trade) is taken. A pass means: build v3.3 from the live file with the fallback used only when VWAP35 is missing, test it, stage it, add it to the fresh-week list; it is supported, not proven. FAIL: report which gate, and the next test is the same replay with the Binance-only chance (p_n2) for those windows at a 6c margin.

## B. E2: asks 1-3c above the cap, re-scored at real order size

Lead: on E2-model rows, asks 1-3c above the live cap made +9.0c (se 2.6, 345 trades), but 144 of 345 had fewer shares at the top ask than a $4 order needs.

Re-score: newrule_paper decisions 10-14 Dec, rows where the voting model is E2. For k = 0, 1, 2, 3c: limit = cap + k; the order walks the logged ask levels of the chosen side up to the limit for the stake the live bot would use (taken from the live ledger's stake rule; if it cannot be reconstructed, $4), minimum 5 shares, unfilled remainder dropped; entry = size-weighted fill price; fees as above. Report per k and per coin: trades, fill share, cents per share, dollars, window-clustered se, per day.

Gate: the incremental trades of a k (those not taken at k = 0) have clustered t >= 2, are positive on each of 11, 12, 13 Dec, and >= 60 of them fill at least 5 shares. Two k pass: higher Sharpe. A pass makes that k a candidate: next it is scored on E2's held-out data (check RESERVE_DATA_LEDGER_crypto_v1.md for which days have books with depth; say so if none do) and on the fresh week. FAIL: report why; next test is the same walk on the 3c-margin (take_m03) set with a per-coin split.

Both parts: an independent checker recomputes from the raw files. Cuts were found on this data, so in-sample numbers are stated as such.
