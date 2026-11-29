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

---

## Pull (26 Nov 2026 18:31-19:19 AEST): 249 days, ledger US$12.64 of the US$13 cap
`spy_oi_pull_v1.py` -> train2 `~/mm/gex/oi/` (ledger `spend.json`; includes the reservations for 6 retried gateway timeouts, so the real
charge may be up to ~US$0.30 lower). The first run stopped by rule on a gateway timeout after 11 days; restarted with 4 requests at a time
and one retry for gateway timeouts (each retry reserved in the ledger first). Open interest is stamped ~06:00 New York (before the open).

## RESULT (26 Nov 2026 19:22 AEST, clock-read 09:22 UTC; `spy_gex_intraday_v1.py` -> `optB_out_v1\spy_gex_intraday_v1.json`)
15,146 decisions on 249 days, median 617 contracts priced a decision; GEX negative at 53% (fit) / 51% (read) of moments.
**1. Direction: no pass.**
| Next | Hedging rule (momentum if GEX < 0, reversion if > 0) read | 4-input model fit / read [95%] | months > 0.5 |
|---|---|---|---|
| 15 min | 0.494 | 0.526 / 0.518 [0.497, 0.538] | 6 / 6 |
| 60 min | 0.479 | **0.559 / 0.549 [0.513, 0.588]** | 5 / 6 |
| to 15:55 | 0.483 | 0.566 / 0.510 [0.454, 0.563] | 3 / 6 |
- The textbook hedging rule is slightly WRONG-way at every horizon (0.48-0.49).
- The model's 60-min score comes from the GEX LEVEL: higher (more positive) dealer gamma -> SPY more often up over the next hour
  (GEXN alone 0.553 fit / 0.540 read). Follow-up check (not in the plan; done after the result): price-only model (day so far + last
  30 min) reads 0.487; adding GEXN reads 0.544; GEXN on up-so-far days 0.555 / 0.580, on down days 0.548 / 0.503. So GEX carries
  direction information of its own, not just the day's trend. Still below 0.60, and one year only.
**2. Movement: the hedging story holds clearly.** Mean absolute 60-min move when GEX < 0 vs > 0: 21.2 vs 13.8 bp (x1.54, fit) and
17.0 vs 11.9 bp (x1.43, read); with VIX held to a tercile x1.23-1.48 (fit) and x1.16-1.78 (read). Negative dealer gamma = bigger moves.
**3. Pinning: the test as filed cannot be read.** Within 15 bp of the max-gamma strike at 14:00, SPY was closer to it at 15:55 on 24% /
30% of days vs 50% / 48% for other days, but a price that starts within 15 bp has little room to get closer, so the comparison is biased by
design. Not re-tested.
**Reading.** Dealer gamma is the first new input today with a real, steady effect on BOTH direction (60 min, ~0.54-0.55, one year) and size
of moves (x1.4-1.5). Not a pass. A forward record would need same-day open interest (Databento next day ~US$0.05 a day for paper scoring,
or the owner's broker live).
