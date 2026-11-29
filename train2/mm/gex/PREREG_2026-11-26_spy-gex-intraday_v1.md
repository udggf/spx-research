# SPY dealer gamma (GEX) from open interest + our quotes: does it tell direction or how SPY moves? (plan fixed before any data)

Filed 2026-11-26 18:29 AEST (clock-read: 08:28 UTC), BEFORE the open-interest data is bought or read. Owner, 26 Nov 2026: "approved"
(the US$12.50 pull). Research, not advice.

## Data
- **Bought:** Databento OPRA.PILLAR `statistics` for SPY contracts expiring within 7 calendar days at strikes within 5% of SPY's first
  regular-hours quote of the day, every day 3 Nov 2025 - 29 Oct 2026 (~US$0.05 a day; hard cap US$13 in its own ledger; free cost check
  per day first). Open interest = stat_type 9 (published before the open, so known at every decision of the day).
- **Owned:** the same days' cbbo-1m chain quotes and SPY 1-second quotes (train2 `~/mm/in/owner_spy_chain_20251103_20261030`).
- Not a fresh sample for prices (see that folder's README); open interest has never been read.

## GEX at decision minute T (every 5th minute 10:00-15:00)
For each contract in the band: mid at T (carried at most 5 minutes), implied volatility from Black-Scholes on the mid (rate 4%, no dividend,
time to 16:00 of expiry), gamma; **GEX = sum over calls of gamma x OI x 100 x S^2 x 0.01 minus the same over puts** (the usual convention:
dealers long calls, short puts). Inputs:
- **GEXN**: GEX / its median absolute value over the previous 20 days (scale-free);
- **FLIP**: distance (bp) from SPY to the price where GEX would change sign, from re-pricing GEX at S x (1 +- k), k in 0.1% steps to 3%;
- **PIN**: distance (bp) from SPY to the strike with the largest absolute gamma x OI;
- **SIGN x MOVE**: the dealer-hedging forecast = sign(SPY 30-min move) x (+1 if GEX < 0, -1 if GEX > 0): momentum when dealers are short
  gamma, reversion when they are long.

## Questions and reading (fixed)
Fit half 3 Nov 2025 - 30 Apr 2026, read half 1 May - 29 Oct 2026.
1. **Direction** (next 15 / 60 min, to 15:55): AUC of SIGN x MOVE, and of a logistic model on GEXN, FLIP, PIN, SIGN x MOVE (fit half).
   PASS = owner's bar on the read half: AUC >= 0.60, day-block 95% interval above 0.50, >= 5 of 6 read months above 0.50.
2. **Movement** (descriptive): absolute SPY move over the next 60 min when GEX < 0 vs GEX > 0, as a ratio, per half; and the same for
   VIX-matched moments (VIX tercile). The hedging story predicts larger moves when GEX < 0 in both halves.
3. **Pinning** (descriptive): when |PIN| < 15 bp at 14:00, is SPY at 15:55 closer to that strike than at 14:00, more often than on other days?
