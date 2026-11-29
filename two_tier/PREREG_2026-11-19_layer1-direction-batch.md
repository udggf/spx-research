# Pre-registration: layer 1 batch, DIRECTION signals for single call / put buying (19 Nov 2026, before any number)

Owner, 19 Nov 2026: "i want to see strategies for single options buying ... after there is 5 strategies passes ...
then we look at layer 2; all approved for layer 2 investigation". Single calls and puts need a DIRECTION signal, so this
batch tests direction only, on SPY alone. Layer 2 (which call or put, which strike) follows for the passes.

**Fixed list (8 signals; no additions after the first number is read).** Times ET; "price at 10:00" = close of the
09:59 bar; open = 09:30 bar's open; previous close = the last bar of the previous session. Every input is known at entry.

| # | Signal | Direction | Window (entry -> exit) | Source of the idea |
|---|---|---|---|---|
| D1 | first half-hour momentum | sign(price 10:00 / prev close - 1) | 15:30 -> 16:00 | Gao, Han, Li, Zhou (2018), intraday momentum |
| D2 | same, rest of day | sign(price 10:00 / prev close - 1) | 10:00 -> 16:00 | same |
| D3 | last half-hour momentum, short-gamma days only | sign(price 15:30 / prev close - 1) | 15:30 -> 16:00 | Baltussen, Da, Lammers, Martens (2021), hedging demand |
| D4 | gamma-switched opening move | sign(price 10:00 / open - 1) on short-gamma days, the opposite on long-gamma days | 10:00 -> 12:00 | GEX layer-1 PASS + dealer-hedging story |
| D5 | gap fade | -sign(gap) when |open / prev close - 1| >= 0.3% | 09:35 -> 12:00 | classic gap-fill |
| D7 | VIX jump reversal | up when VIX open / prev VIX close - 1 >= +10% | 10:00 -> 16:00 | fear overshoot |
| D9 | pre-FOMC drift | up on FOMC statement days | 10:00 -> 13:55 | Lucca & Moench (2015) |
| D10 | turn of month | up on the last trading day and first 3 trading days of a month | 10:00 -> 16:00 | turn-of-month effect |

(D6, D8, D11 were dropped before writing: opening-range breakout and "buy after down days" were already tried on 18 Nov
(`orb_rules.py`, `dip_calls.py`), so they are not clean; D8 had no stated source.)

**Data.** SPY 1-minute bars 2018-01-02 .. 2023-12-29 (full sessions); dealer gamma (D3, D4) and FOMC flags (D9) exist on
the 1,025 days of the gamma file (days with a 0DTE expiry before Nov 2022). VIX daily. 2024 locked.

**Measure.** For each day, SPY's return over the window in basis points; regression ret = a + b * dir (dir = +1 / -1 on
signal days, 0 otherwise), so the intercept takes out SPY's normal drift; standard errors clustered by week.

**PASS for a signal (all four; t bar raised for 8 tests, Bonferroni):**
1. b > 0 with t >= 2.8;
2. b > 0 in both halves (2018-2020, 2021-2023);
3. b > 0 in at least 4 of the 6 years;
4. b > 0 in 2022-2023.

FAIL otherwise; no variants of a failed signal. Combinations of PASSED signals may be tested later, each pre-registered.
Each pass goes to layer 2 (buy a 0DTE call or put at entry, sell at the window's end, calibrated costs, the agreed pass
rules), already approved by the owner.

## Results (run 19 Nov 2026, `ml/l1_direction_batch.py`, `ml/l1_direction_batch.log`)

**VERDICT: 0 of 8 pass.** Best t: D4 +1.07, D10 +0.91, D2 +0.74. Right-way rates 47-54%. D5 (gap fade) and D7 (VIX
jump) point the wrong way (t -1.3, -1.2). No signal reached t 2.8; none is positive in 2022-2023 with any strength
(best D10 +12.7 bp, t +1.1). No variants.
