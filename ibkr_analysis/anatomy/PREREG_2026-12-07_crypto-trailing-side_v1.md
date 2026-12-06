# PREREG 7 Dec 2026: buy the TRAILING side part-way through a 15-minute crypto Up/Down window (owner: "Test now")

Written and committed before any trailing-side price is read and before any window of the test samples is opened. Research only: public data, paper, no orders.

## Where the idea came from (seen data, so not a test)
- `PREREG_2026-12-07_crypto-inwindow-newrule_v1.md`: at minute 10 the side ahead by >= 5 bp won 79.7% but cost about 0.85 (both rules, 1 - 7 Dec). If the side
  ahead is dear, the side behind may be cheap. Windows 1 Dec - 7 Dec 00:00 UTC are where this was seen: they are shown as description only.

## Trade (fixed; same machinery as the in-window script, `crypto_inwindow_newrule_v1.py`)
- BTC and ETH. s0 = mean log Binance 1-second close over t0-60 .. t0-1. Lead L at minute 10 = log close of second t0+599 minus s0, in bp.
- If |L| >= 5 bp, buy the side BEHIND (Down if L > 0, Up if L < 0).
- Price: the HIGHEST BUY print on that side's token in [t0+600, t0+630) (data API v2). No print = no trade (counted); price <= 0.03 or >= 0.97 = no trade (counted).
- Fee 0.07 x p x (1 - p) a share. Per $1: win -> 1 / (p + fee) - 1; loss -> -1. Outcome = the settled market (Gamma).

## Samples
- TEST A (now): windows 1 Nov 2026 00:00 - 30 Nov 2026 23:45 UTC (old settlement rule; not opened by either earlier check).
- TEST B (later, the new rule): windows from 7 Dec 2026 00:00 UTC on, scored once there are at least 300 trades (about three days).
- Description only: 1 Dec - 6 Dec 23:45 UTC (where the idea was seen).

## Reading (fixed now)
- Each test: PASS if the mean per $1 > 0 with t >= 2.0 AND positive for BTC and for ETH on their own; FAIL if the mean <= 0; otherwise UNCLEAR.
- Payoffs are lopsided (about one win in five pays about 4 to 5 times), so the t value is what counts, not the mean alone.
- The idea goes to a paper book only if A passes AND B does not fail; live money only after a paper record and the owner's word.

## Expected, written first
- The highest-print price is dear on a cheap token (1 cent is about 7% of a 0.15 price), so a real but small edge could be hidden. Most likely UNCLEAR.
