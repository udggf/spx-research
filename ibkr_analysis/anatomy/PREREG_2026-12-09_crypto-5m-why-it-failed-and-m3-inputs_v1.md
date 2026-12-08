# PREREG: why the 5-minute model lost on 8 Dec, is XRP a lasting weak spot, and do M3's inputs help (9 Dec 2026, 08:17 AEST, Claude) - before any number

**Owner, 9 Dec:** keep recording the 5-minute books; find why it failed last night; if it is something general about XRP, aim a fix at XRP; see if the
M3 idea helps. A one-week 5-minute pilot is decided around 14 - 15 Dec.

Background: the early look (PREREG_2026-12-08_crypto-5m-1h-models_v1.md) lost -1.4% a trade on 224 rule trades at the real asks (XRP -9.4% on 67).

## Part 1 - why it failed (frozen model m5h_model_5m_v2.json, rule unchanged; `crypto_5m_why_failed_v1.py`, train2)
1a. Last night, each coin: the Binance stand-in result (mean of the 60 s before the open against the last 60 s) against the official result. Agreement
    per coin.
1b. Last night, each coin: said vs got by side chance band, and rule trades by margin band (side chance - ask - fee: 0.03 - 0.06 / 0.06 - 0.10 / 0.10+)
    and by ask band (<= 0.45 / 0.45 - 0.52 / 0.52 - 0.60). Descriptive only.
1c. History (Binance stand-in results, no prices): the same model on 14 Nov - 7 Dec 2026 for BTC / ETH / SOL / XRP (SOL / XRP 1-second files start
    13 Nov), and on Mar - Oct 2026 for BTC / ETH (never used for the 5-minute model). Per coin: log loss against the base rate, AUC, hit rate where
    side chance >= 0.55.

**"XRP is a lasting weak spot"** only if BOTH: on 14 Nov - 7 Dec XRP's hit rate where side chance >= 0.55 is at least 3 points below BTC + ETH's on the
same days, AND XRP's log loss is not below its base rate's. Then the fix aimed at XRP (Part 3) is drawn up in its own prereg; otherwise XRP is treated
as last night's noise and stays in.
**"Stand-in result is the problem"** for a coin if 1a agreement is below 97% (the 15-minute check was 933 / 936).

## Part 2 - do M3's inputs help a 5-minute model (`crypto_5m_m3inputs_v1.py`, train2)
- v3-5m = the v2 inputs + M3 v2's inputs (1m / 5m / 15m candle structure, volume, wicks, stall / shrink, 60-minute frame, the other coin's structure:
  ETH for BTC, BTC for the others), computed at each 5-minute open 5 s before, exactly as crypto_m3_v2_v1.build does at 15-minute opens; trained with
  the mirror (Up / Down flipped copies) as M3 v2 was. XGBoost depth 3, 300 trees, rate 0.05, subsample 0.8; label = the 5-minute stand-in result.
- Fit BTC + ETH 2025 (same as v2). v2-5m (frozen) and v3-5m judged on Mar - Oct 2026 BTC + ETH (unseen by both).
- **v3 HELPS only if:** log loss below v2's AND AUC at least 0.003 above v2's AND its Up share within 2 points of the settled share.
- Then, shown for both (not a pass or fail): rule trades at the real asks on the BTC hs5m books 20 Nov - 6 Dec (v2 made +10.7% a trade on 185 there)
  and on last night's books, all four coins.
- If v3 helps, it is added to the 15 Dec real-ask read beside v2, judged only on windows from 9 Dec 08:00 AEST on (after this file), same rule and
  bar (50+ trades, +4% a trade, t 1.5). Frozen before that data is read.

## Expected, written first
- 1a: agreement 97 - 99% on BTC / ETH, a little lower on XRP (thinner Chainlink / Binance match).
- 1c: v2 hit rate where >= 0.55 about 56 - 58% on Mar - Oct BTC / ETH; XRP a little lower. Chance XRP meets "lasting weak spot" ~30%.
- 2: M3's inputs added +0.006 AUC at 15 minutes; at 5 minutes the start average dominates, so expect +0.001 to +0.005. Chance v3 HELPS ~35%.
