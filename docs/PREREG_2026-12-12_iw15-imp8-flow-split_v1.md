# PREREG 2026-12-12 (~02:50 UTC) - IMPROVEMENT 8: does a dip come from taker FLOW or from a maker REQUOTE? (Fable's item-2 suggestion) - DIAGNOSTIC, v1

Source: Fable review `reviews/fable_enh_review_answer_v1.md` (point 1). Owner's go in chat. Written before any flow or depth number is computed.

## Definitions (per dip-rule fill of item 7, our side X, entry second n)
- F30 = net signed taker shares AGAINST our side in [n-30, n): taker SELLs of X + taker BUYs of the other token, minus taker BUYs of X and taker SELLs of the other token
  (recorded last_trade_price events, `side` = the taker side as sent; checked equal to the websocket side earlier).
- DEPTH = total displayed size (bids + asks) of token X within 2c of X's mid, from the book rebuilt from the recorded `book` snapshots and `price_change` levels,
  at the whole second n-30 (program `iw15_rec_depth_v1.py`). Fable wrote "depth within 2c of mid on our side"; both sides of our token's book is OUR reading (stated).
- r = F30 / DEPTH. **flow-driven: r >= 1.0** (takers pushed it; hypothesis: reverts, buy). **quote-driven: r < 0.25** (makers requoted; hypothesis: skip). middle = rest.
## Data
11 Dec recordings (dip rule already run on them out of sample) and 12 Dec recordings (tonight's job). PMData compact books hold no trades: not usable.
13-17 Dec are the judge and are NOT used. Program `iw15_imp8_flow_v1.py`.
## Reading (decides only whether a split rule is pre-registered for a FRESH week 19-25 Dec; never a license)
Report fills, c/share, won, price per class per day. "Worth a fresh-week test" if flow-driven c/share > quote-driven c/share on BOTH days.
Expected size: ~40-50 dip fills a day split three ways -> ~10-20 per class: this is a direction check only (Fable's own prior on the sign: ~55%).
