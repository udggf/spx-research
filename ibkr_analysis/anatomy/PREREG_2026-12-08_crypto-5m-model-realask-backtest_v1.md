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

## RESULT (8 Dec 2026, ~11:50 AEST): FAIL - at the real asks the 5-minute model loses on these windows
`crypto_5m_books_outcomes_fetch_v1.py` (VPS: 1,606 results, 1,373 markets settled on the single-price rule, 233 on the 60-second TWAP rule - the
5-minute markets moved to TWAP only recently) and `crypto_5m_model_realask_backtest_v1.py` (train2). 1,530 windows had model inputs (1-second data to 6 Dec).
- Model side chance: median 0.518, >= 0.55 in 9.4%. The model's side cost 0.491 on average: these windows were picked by the old recorder's
  signal after a sizable move just before the open, so one side was usually dear and the other cheap.
- Published fee: 837 trades, won 37.2%, mean ask 0.369, -2.7% a trade, total -22.3, t -0.60. Single-rule markets: 754, -0.2%; TWAP markets: 83, won
  28%, -25.0%. Weeks: -17.0% / +5.7% / -7.4%. At 0.07: -3.5%.
- On all 1,530 windows the model was right 48.8%; where its side chance >= 0.55, 45.1% (144). On the check months it was right 55.7%.
- Against what was written first: worse than expected (mean -2.7% against -5% to +8%, but hit rate under 50%). FAIL by the written rule.
- Reading: on windows that follow a big pre-open move, the model's lean does not hold, and it mostly buys the cheap side that the market has
  already marked down. Two limits stand: the windows are not a random sample, and 90% settled on the old rule the model was not built for.
  **Next:** the 15 Dec read on every 5-minute window (new recorder, TWAP rule, four coins) stays the judge, unchanged. If that also fails, the
  5-minute line is closed for this model, and the reason (the market already prices 1 - 5 minute moves) is written there.

## RERUN WITH THE CORRECTED MODEL (8 Dec 2026, ~16:45 AEST): UNCLEAR (between FAIL and PASS) - the market already prices most of what the model sees
The FAIL above used the v1 model, fitted with the wrong start window (see the 5m / 1h prereg's erratum). `crypto_5m_model_realask_backtest_v2.py`,
model v2 (sha256 45df074a...), same windows, rule and bar:
- On all 1,530 book windows the model is right 62.4% (side chance >= 0.55: 63.9% on 937). But the market priced the model's side at 0.619 on average.
- Published fee: 185 trades, won 47.0%, mean ask 0.417, +10.7% a trade, total +19.7, t 1.21. Single-rule markets 172 (+9.8%), TWAP markets 13 (+21.9%).
  Weeks: -33.5% (25) / +27.7% (90) / +4.5% (70). At 0.07: +10.1%, t 1.12.
- By the written rule (PASS needs t >= 1.5): UNCLEAR. Reading: the model sees the same thing the market sees (where the start average already sits),
  so the trades that clear are mostly the cheap side at about 0.42; they win 47% and pay. Picked windows, 90% old rule: the 15 Dec read on every
  TWAP-rule window is the judge.
