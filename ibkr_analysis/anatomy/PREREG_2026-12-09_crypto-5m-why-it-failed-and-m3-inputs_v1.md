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

## Part 2b (owner 9 Dec, "M3 model on itself, M3 model by blend"; added ~08:20 AEST (commit 71bf3c8), while Part 2 runs and before any Part 2 number is read)
- M3-5m = M3 v2's inputs only (no v2 inputs), mirror training, same settings, fit BTC + ETH 2025.
- BLEND-5m = v2-5m and M3-5m averaged in log-odds, equal weights (as D1 in PREREG_2026-12-08_crypto-m3-blend_v1.md).
- Judged on the same Mar - Oct 2026 check and by the same bar as v3 (log loss below v2's AND AUC >= v2's + 0.003 AND Up share within 2 points);
  shown at the real asks the same way. Each that HELPS goes to the 15 Dec read beside v2 on windows from 9 Dec 08:00 AEST on; if more than one helps,
  the highest Sharpe at the real asks on those 15 Dec windows is the one proposed for a pilot (owner's standing rule), and the bar still applies.
- No resting / maker bids in any of this (owner, 9 Dec).
- Script: `crypto_5m_m3_alone_blend_v1.py`, using the window cache from Part 2.

## RESULT Part 2b (9 Dec 2026, ~08:23 AEST): M3-5m alone and BLEND-5m both HELP on the unseen months; M3-5m alone is the only one positive at the asks on both sets
`crypto_5m_m3_alone_blend_v1.py` (train2; early5m/m3_alone_blend_v1.out; model m5_m3alone_v1.json, frozen now).
- Check Mar - Oct 2026 (141,120 windows): v2-5m AUC 0.5775 (log loss 0.68370) | **M3-5m 0.5916 (0.67992), >= 0.55 on 55.4% right 59.9%** |
  **BLEND-5m 0.5897 (0.68066), >= 0.55 on 46.5% right 60.4%, >= 0.58 right 63.2%**. Both HELP by the bar. M3's inputs alone carry v3's gain (v3 0.5917).
- At the real asks (shown, not pass / fail):

  | model | BTC hs5m 20 Nov - 6 Dec | last night, four coins | both |
  |---|---|---|---|
  | v2-5m | 185, +10.7%, t 1.21 | 223, -2.0%, t -0.29 | 408, ~+3.8% |
  | v3-5m | 118, +8.4%, t 0.88 | 129, -0.1% | 247, ~+4.0% |
  | M3-5m | 117, +12.1%, t 1.25 | 124, +8.7%, t 0.95 | 241, ~+10.4% |
  | BLEND-5m | 104, +17.7%, t 1.62 | 110, -8.2%, t -0.84 | 214, ~+4.4% |

- All of v3-5m, M3-5m and BLEND-5m go to the 15 Dec read beside v2, on windows from 9 Dec 08:00 AEST on only, same rule and bar; four models on the
  same days, so the winner's figure is read with that in mind (a pilot candidate must clear the bar on its own, not just beat the others).

## RESULT Part 2 (9 Dec 2026, ~08:22 AEST): v3-5m HELPS on the unseen months; at the real asks it is mixed
`crypto_5m_m3inputs_v1.py` (train2; early5m/m3inputs_v1.out; model m5_m3inputs_v3_v1.json, frozen now).
- Check Mar - Oct 2026, 141,120 BTC + ETH windows on 245 days (Up 49.7%; base log loss 0.69313):
  v2-5m log loss 0.68370, AUC 0.5775, >= 0.55 on 42.9% right 59.3%, says Up 50.1% |
  **v3-5m 0.67991, AUC 0.5917 (+0.0142), >= 0.55 on 55.5% right 59.9%, >= 0.58 on 31.8% right 62.5%, says Up 50.2%. HELPS: YES.**
  Strongest inputs: the last 1-minute candle's body (0.313), its return, lower / upper wicks and stall.
- Shown at the real asks (not a pass or fail): BTC hs5m books 20 Nov - 6 Dec v2 185 trades +10.7% (t 1.21), v3 118 trades won 53.4% +8.4% (t 0.88);
  last night four coins v2 223 trades -2.0%, v3 129 trades won 49.6% -0.1% (BTC 19 -21.8%, ETH 32 +24.5%, SOL 45 +9.2%, XRP 33 -24.0%).
- Reading: v3 reads direction clearly better, but the extra reading is mostly the last minute's candle, which the market also sees; at the asks it
  trades less and earns about the same. Against what was written first: AUC gain +0.014, above the +0.001 to +0.005 expected.
- Per the rule above, v3-5m goes to the 15 Dec read beside v2, judged only on windows from 9 Dec 08:00 AEST on.
- Note from the crypto session's ledger (side-session-notes/crypto_failed_ideas_2026-12-09.md): a purpose-built BTC 5m model (E3, old single-price rule)
  was right 58.6% at 0.582 and lost -1.8% per $ on 6,235 trades; candle / pattern input blocks lowered the 15m v4.2 Sharpe. Same lesson here so far:
  better reading, not yet better profit at the ask.

## RESULT Part 1 (9 Dec 2026, ~08:20 AEST): a bad night, not a broken model; XRP is NOT a lasting weak spot
`crypto_5m_why_failed_v1.py` (train2; early5m/why_failed_v1.out).
- 1a. Stand-in vs official result last night: BTC 99.2%, ETH 99.6%, SOL 99.2%, XRP 98.4% (all >= 97%): the label is not the problem.
- 1c. History, stand-in results: where side chance >= 0.55 the model was right BTC 59.3%, ETH 59.0%, SOL 59.9%, XRP 59.7% (14 Nov - 7 Dec, ~3,000
  windows each; log loss below base on every coin), and 59.3% on 60,598 BTC + ETH windows Mar - Oct 2026 (never used; AUC 0.5775). The model reads
  direction steadily, on all four coins, including the two it never saw in fitting.
- XRP LASTING WEAK SPOT: **no** (XRP 59.7% vs BTC + ETH 59.1%). No XRP fix is drawn up; XRP stays in.
- 1b. Last night was an off night for the reading itself: 54.8% right where >= 0.55 (438) against ~59% normally (about 2 standard errors low); XRP
  said 0.573 got 0.447 in the 0.55 - 0.60 band (85), ETH said 0.570 got 0.537. By coin the rule trades split by margin and ask band with no steady
  pattern (e.g. margin 0.03 - 0.06 won on BTC / ETH / SOL, lost on XRP; 0.06 - 0.10 lost on all four, 76 trades) - too few to act on; noted only.
- Against what was written first: agreement as expected; XRP not weak (chance written 30%); v2's history hit rate at the top of 56 - 58%.

## Expected, written first
- 1a: agreement 97 - 99% on BTC / ETH, a little lower on XRP (thinner Chainlink / Binance match).
- 1c: v2 hit rate where >= 0.55 about 56 - 58% on Mar - Oct BTC / ETH; XRP a little lower. Chance XRP meets "lasting weak spot" ~30%.
- 2: M3's inputs added +0.006 AUC at 15 minutes; at 5 minutes the start average dominates, so expect +0.001 to +0.005. Chance v3 HELPS ~35%.
- Times in this file corrected 9 Dec 08:33 AEST: three result times and the Part 2b time were written from a wrong guess of the clock; the commit times (08:18 - 08:23) are the true ones.
