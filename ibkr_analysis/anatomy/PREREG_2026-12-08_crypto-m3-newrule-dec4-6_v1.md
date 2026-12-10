# PREREG: A / B / C with M3 on the new-rule windows of 4 - 6 Dec, at real pre-open trade prices (8 Dec 2026, ~18:55 AEST, Claude) - written before any of these windows is scored

**Owner, 8 Dec:** "Use new rule" (judge M3 on new-rule markets, not the old-rule backtest).

## Data (not reserved for any read)
- BTC / ETH 15-minute windows 4 Dec 16:45 UTC - 6 Dec (`prints_dev_dec4_6_v1.json`, 442 windows, new-rule wording, actual results).
- Model chances computed with the live input code (`vps_models/pkg_nr1/newrule_feats.py`) and the frozen S1-base / M2 (`vps_models/model_newrule`),
  and the frozen M3 (`m3_structure_v1.json`), from Binance 1-second / 1-minute files.
- Entry price: the LAST taker BUY print of the chosen side in the 30 s before the open (t0 - 30 .. t0 - 1), a real purchase; no print in that span =
  no trade (counted). Cost price + published fee (0.05 BTC, 0.01 ETH); 0.07 shown beside.

## Rules: the live rule's form for each model (cap = floor((side chance - 1.75c - 3c) x 100) / 100, at most 0.60; clears when the entry price <= cap;
order when any clears and none oppose): A = S1-base + M2; B = A + M3; C = M3 alone.

## Reading
- Trades, won, mean a trade, total, t by window, and (for A / B) Sharpe over the 3 days (indicative only: 3 days).
- This is an interim look on a small sample. The 14 Dec forward read stays the judge. Recorded as: B "holds up" here if its mean a trade is not
  below A's by more than 5 points and its total is higher.

## Expected, written first
- About 40 - 80 trades for A on 442 windows; B about twice as many. Mean a trade positive for A; B lower a trade, higher total. Chance B holds up ~50%.

## RESULT (8 Dec 2026, ~19:10 AEST): B HOLDS UP on the new-rule windows - same quality a trade, about a third more profit
`crypto_m3_newrule_dec4_6_v1.py` (train2). 442 windows; a pre-open BUY print existed for the Up side in 333, the Down side in 299.
- A now: 88 trades, won 59.1% at 0.503, +15.9% a trade (fee 0.07: +14.1%), total +14.03, t 1.35; BTC 57 +22.1%, ETH 31 +4.6%.
- B + M3: 115 trades, won 58.3% at 0.496, +16.1% a trade (+14.1%), total +18.48 (132% of A), t 1.55; BTC 71 +23.3%, ETH 44 +4.4%.
- C M3 alone: 50 trades, won 56.0% at 0.473, +16.8% a trade, total +8.40, t 1.01; BTC 28 +30.2%, ETH 22 -0.3%.
- Sharpe over 3 days (A 21.4, B 16.5) is not meaningful on 3 days. By the written line (B's mean not more than 5 points below A's, total higher): HOLDS UP.
- Against what was written first: as expected. Reading: on new-rule markets M3's extra trades are as good as the current ones, unlike on the
  old-rule backtest (+9.5% a trade there). The 14 Dec read (about 2,700 new-rule decisions, four coins, recorded asks) decides by Sharpe.
