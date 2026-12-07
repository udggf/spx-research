# PREREG 7 Dec 2026: Carbon round 2, intraday idea: a large HYG 5-minute bar against SPY in fast markets, share stage

Source and record check: `research/CARBON_2026-12-07_round2-ideas.md` (nearest test: cycle 21, HYG's last 30 minutes, nothing). Free: SPY and HYG 1-minute bars
held from Nov 2018. Written and committed before any number.

## Rule (Carbon's, fixed now)
- 5-minute bars on the clock (09:31-09:35 is the first). At the close of a bar ending 10:05 to 14:45 ET:
  1. Fast market: SPY's 30-minute range (highest high less lowest low of the last 6 bars, over the last close) is above the 90th percentile of the same bar on
     the previous 60 sessions (no window crosses the reserved gap).
  2. Shock: HYG's 5-minute return is <= -0.20% while SPY's 5-minute return is >= 0 (sell SPY), or HYG >= +0.20% while SPY <= 0 (buy SPY).
- Entry: the open of the next 1-minute bar. Exit: the close 60 minutes later (12 bars). One trade at a time.
- Data: 20 Nov 2018 - 19 Nov 2025, reserved rows dropped, sessions both funds have; missing minutes carry the last price.

## Reading (fixed now; no "without the best N" bar)
- Unit: cents on SPY at $680 (1 bp = 6.8 cents). The record's cost wall is about 12 cents for an intraday option trade.
- **FOUND (share stage):** at least 15 trades a year, mean signed move >= +20 cents, t >= 2.5, right >= 53.5%, positive in >= 60% of the years with >= 5 trades.
  Only then an option-quote stage (paid: the owner's yes first).
- NOT FOUND: closed, and with cycle 21 the HYG-leads-SPY line is closed at 5 minutes.
- Carbon's own falsifier, reported: if SPY had already moved in HYG's direction over the 30 minutes before the shock, HYG is catching up (stale), not leading.
- Full profile (information): holds 5 / 10 / 15 / 30 / 60 / 90 minutes; thresholds 0.10 / 0.15 / 0.20 / 0.25%; the same rule in slow markets (range at or below
  the median) and with no speed gate; the shock without the "SPY flat or against" condition.

## Expected, written first
- Far fewer than 20 trades a year outside March 2020 (a 0.20% HYG bar is rare). NOT FOUND about five in six.
