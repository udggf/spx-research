# PREREG 2026-11-27: SPX Replay Desk, 50 fresh moments: does the owner's read pay on real SPX same-day options? (v1)

Filed 2026-11-27 22:40 AEST (Python zoneinfo clock), BEFORE the owner sees any moment. Owner: "ok build the 50 spx moments".
Why: on the first desk, his calls made with the 4h / daily charts and held about 60 min earned +12% to +22% of premium a trade on real
options (PREREG_2026-11-27_owner-calls-real-options_v1.md), but that split was chosen after the results. This is the clean, out-of-sample check.

## Moments
- 50 moments, one per day, on SPX-quote days (train2 `~/mm/gex/friend_spx`, 3 Apr 2023 - 29 Oct 2026) not used in Replay Desk 1 or either
  teach-back round. Random time on a 5-minute grid, 10:00-15:00 New York (so 60 minutes always follow). Seed fixed in the builder.
- Charts as on Desk 1 (1m / 5m / 15m / 1h / 4h / D, Bollinger, RSI 6, NEW0, MACD), SPY candles (moomoo 1m, bad-print wicks clamped) standing in
  for SPX (same % moves). Dates hidden. All six timeframes available from the start.
- He picks Buy / Hold / Sell, and a holding time of 30 or 60 minutes only.

## Pricing (fixed now; same method as the v1 test)
- Buy -> SPXW same-day call, Sell -> put, strike nearest SPX from put-call parity at the quote stamped t+1; ask at t+1 in, bid at t+1+h out
  (last two-sided quote before it if missing; bid <= 0 counts as 0). Minutes without a two-sided ATM pair: the next strike in.
- Commissions not included (SPX: about $1-2 a contract round trip against premiums of a few hundred to a few thousand dollars).

## Pass rule (all must hold)
1. At least 25 Buy / Sell calls (fewer: inconclusive, add moments).
2. Mean return after the bid / ask > 0.
3. Above the 95th percentile of 10,000 random Buy / Sell placebos on the same moments, strikes and holding times.
4. Still > 0 without the 2 best trades.
Pass -> forward paper (live US sessions, recorded), no real money (owner has no trading capital). Fail -> his read, as it is, does not pay for
same-day SPX options; stop the desk work.
Also reported (no verdict): direction right %, 30 vs 60 min, buys vs sells, holds (what SPX did), time spent per call.

## AMENDMENT 1 (2026-11-27 22:59 AEST, before the owner made any call; the desk had 0 saved decisions)
Owner: "sure" to the change I recommended (a real edge of +12% a trade would fail the 50-moment test ~4 times in 10 by chance; simulation in chat):
- **80 moments** instead of 50 (same builder, same seed; all 80 drawn fresh, still unseen); pass rule 1 becomes at least 40 Buy / Sell calls.
- **Rule 4 becomes a symmetric trim** (the owner's test rules v2): mean > 0 after dropping the 2 best AND the 2 worst trades.
- Rules 2 and 3 unchanged. Expected chance a real +12% edge passes: about 90%.
