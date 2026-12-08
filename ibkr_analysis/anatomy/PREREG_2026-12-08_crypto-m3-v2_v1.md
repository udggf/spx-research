# PREREG: M3 version 2 - the owner's reversal signs, volume, the bigger frame, the other coin's structure, and the Up-lean fix (8 Dec 2026, ~19:50 AEST, Claude) - written before any v2 input is computed

**Owner, 8 Dec:** "Maybe we'll need to consider adding more things on M3" - "Yes. Go ahead." (to the list below).

## Known before the test
- M3 v1 (33 inputs, candle structure only), frozen: Mar - Oct 2026 unseen (245 days): log loss 0.69008 vs base 0.69314, AUC 0.5468, right 56.1% where
  side chance >= 0.55; says Up 54.8% against 49.8% settled. At recorded asks 16 Nov - 4 Dec its added trades earned +3.9% a trade (t 0.8).
- The SPY session's lesson: about 180 extra inputs added nothing on unseen years. So the additions are fixed here, few, and judged on unseen months.

## v2 inputs (v1's 33 plus, fixed now; all from Binance 1-second prices and volume, candles ending 5 s before the open)
For each of the 1-, 5- and 15-minute candles:
- vol_rel: the last candle's volume over the mean of the 8 before (log). vol_at_low / vol_at_high: the volume of the candle with the lowest low / highest
  high among the last 8, over their mean volume (log) (a selling / buying climax). vol_slope: slope of the last 4 volumes over their mean.
- wick_lo / wick_hi: the last candle's lower / upper wick over its range; wick_lo3 / wick_hi3: the largest in the last 3 candles (rejection tails).
- stall: the last candle's range over the mean of the 3 before (log); shrink: how many of the last 3 candles had a smaller range than the one before.
Bigger frame (60-minute candles): hh, ll, lh, hl over the last 3; trend (slope of the last 4 closes over volatility); pos (place in the 4-candle range).
The other coin (BTC for every other coin, ETH for BTC, as the live models): its m1_ret, m5_trend, m5_pos, m15_trend, m15_pos.

## Up-lean fix (fixed now)
- Mirror training: every fit window is also given upside-down (lower lows <-> higher highs, turn up <-> turn down, lower wick <-> upper wick, volume at
  the low <-> at the high, trend / move / body sign-flipped, position p -> 1 - p, label flipped). The model then cannot prefer Up as such.

## Models (same settings as v1: XGBoost depth 3, 300 trees, rate 0.05, subsample 0.8; fit BTC + ETH 2025; nothing tuned on 2026)
- v1 (frozen, reference) / v1s = v1's inputs + mirror training / v2 = all inputs + mirror training.

## Reading and bars
1. Unseen months Mar - Oct 2026 (BTC + ETH): log loss, AUC, hit rate where side chance >= 0.55, share saying Up, by month.
   **v2 is BETTER THAN v1 only if:** log loss below v1's AND AUC at least 0.003 above v1's AND its Up share within 2 points of the settled share.
   (v1s is read the same way, to see what the mirror alone does.)
2. Recorded asks, 16 Nov - 4 Dec, four coins, new-rule results (proxy), published fee, live rule form: the trades a model ADDS to A (S1-base + M2) as a
   third vote: count, won, mean a trade, t by window. **A vote candidate only if** bar 1 holds AND its added trades earn at least +5% a trade and more
   than v1's added trades on the same basis.
- If bar 1 holds, v2 replaces v1 as the recorded model (live code to be built and dry-run first). A vote needs bar 2, then the forward read, then the owner.

## Expected, written first
- The mirror removes the lean at little cost. Volume, wicks and the bigger frame add a little (AUC +0.002 to +0.008). Chance bar 1 holds for v2 ~45%;
  bars 1 and 2 together ~20%.
