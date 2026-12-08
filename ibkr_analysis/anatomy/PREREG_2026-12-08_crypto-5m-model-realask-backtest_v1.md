# PREREG: the frozen 5-minute model at real recorded asks, on the BTC windows the old 5-minute recorder kept books for (8 Dec 2026, ~11:35 AEST, Claude) - written before any outcome or ask is joined to the model

**Owner, 8 Dec:** "Really? Cant we do backtest" (rather than wait a week for the new recorder).

## Data
- Model: `m5h_model_5m_v1.json` as saved (sha256 c9291c61d82bf96e...), no refit. Rule unchanged from `PREREG_2026-12-08_crypto-5m-1h-models_v1.md`.
- Books: the old recorder `hs5m_v1.0` read ONE side's book about 0.8 s before the open in 1,606 BTC 5-minute windows (20 Nov - 8 Dec), only when
  its own head-start signal fired. The side it read: ask = its best ask; the other side's ask = 1 - its best bid (Polymarket matches an Up bid
  against a Down buy; a buy of the other side at 1 - bid is executable).
- Results: each market's settled result read from Gamma by market id; its rules text read with it (to see which rule it settled on).
- Model inputs from the Binance 1-second files on train2 (to 6 Dec 2026), as in the model build.

## Rule (fixed): buy the model's side when its chance >= ask + fee + 0.03 and ask <= 0.60; fee 0.05 x ask x (1 - ask) (published BTC rate; 0.07 shown
beside); hold to the settled result.

## Reading
- Trades, won, mean ask, mean a trade, total, t; by week; split by the rule each market settled on.
- PASS (worth a live-pilot discussion with the owner, after the 15 Dec read on all windows confirms): at least 50 trades, mean at least +4% a trade,
  t at least 1.5. FAIL: mean <= 0. Otherwise UNCLEAR.
- Caveat written first: these windows were picked by another model's signal (a sizable move just before the open), so they are not a random
  sample of windows; the 15 Dec read on every window stays the judge.

## Expected, written first
- Asks near 0.52 - 0.57 on the picked side; the model's 55.7% will clear ask + fee + 3c in few windows. Trades 30 - 120; mean -5% to +8%.
  Chance of PASS ~25%.
