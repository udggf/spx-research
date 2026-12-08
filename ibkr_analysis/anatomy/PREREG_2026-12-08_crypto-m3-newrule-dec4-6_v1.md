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
