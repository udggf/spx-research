# Pre-registration: GEX signal, option STRUCTURE search (expiry 0-5 days, strike, exit) (19 Nov 2026, before any number)

Owner, 19 Nov 2026: "strategies tested was too simple and often missed the key": exits, the choice of 0-5 DTE, OTM vs
ITM / ATM. Layer 1 already passed for dealer gamma (`PREREG_2026-11-19_gex-layer1-volatility.md`: short dealer gamma at
the open -> bigger SPY moves than implied; long gamma -> smaller). Layer 2 so far tried only one structure each
(0DTE ATM straddle held to the close on short-gamma days, $3 iron fly on long-gamma days: both FAIL). This test searches
a FIXED grid of structures on train, with the bar raised for the number tried, then confirms once on unseen data.

**Days.** Nights in the gamma file (`ml/gx/extra_2018_2023.parquet`, `gx_net_open`; days with a 0DTE expiry, before
Nov 2022 mostly Mon/Wed/Fri). Short gamma (gx_net_open < 0) -> BUY configs; long gamma (>= 0) -> SELL configs.
Train: entry 2018-01-02 .. with exit on or before 2023-06-30. Validation: entries 2023-07-01 .. with exit in 2023, run
in the same script ONLY for configs that pass train. Locked 2024: once, on the owner's word, for a validation pass.

**Prices.** `hf_0dte_*.parquet` (0DTE) and `hf_dte15_*.parquet` (1-5 business days), 1-minute last-trade bars.
Entry 10:00 = last trade 09:55-09:59 of every leg (all legs needed, else skipped and counted). K = SPY 09:59 close rounded
to the dollar; c, p = ATM call / put; w = max(1, round(0.5 (c + p))) (half the straddle price, in dollars).
Buy at last + $0.01, sell at last - $0.01, $0.65 a leg each way; at exit a leg worth < $0.05 is left to expire (no fee).
Exit value of a leg: last trade 15:50-15:54 of the exit day; else last trade that day before 15:55; else intrinsic at
SPY 15:54 (SPY options are physically settled, so everything is closed by 15:55, never held through the bell).

**Grid (N = 56 configs).** Expiry b in {0, 1, 2, 3, 5} business days.
- BUY (short-gamma days): straddle (K call + K put); strangle (K + w call, K - w put, out of the money).
- SELL (long-gamma days): iron fly (short K call + put, long K + 2w call, K - 2w put); iron condor (short K + w call,
  K - w put, long K + 2w call, K - 2w put).
- Exits: X1 same day 15:55; X2 take profit, same day only: buys when the legs' last-known value >= 1.5 x entry value,
  sells when the structure's value <= 0.5 x entry credit, checked each minute 10:01-15:54 at last-known trades, else X1;
  X3 hold to the expiry day 15:55 (b >= 1 only).
  -> buy 5 x 2 x 2 + 4 x 2 = 28, sell 28.

**Measure and PASS (per config, `l2common.score` with n_trials = 56):** $ per trade, one structure. All of: mean > 0 with
t >= 2 (week-clustered); deflated Sharpe >= 0.95 (N = 56); mean > 0 in >= 4 of 5 equal windows; both halves
(2018-2020, 2021-2023H1) > 0; 2022-2023H1 > 0. Reported for every config (a table), failures included.
Validation (once, train passes only): mean > 0. No changes to the grid after seeing results.

**Power, stated now.** Short- and long-gamma days ~ 500 each in train (fewer at b with sparse expiries). For a config
to show t 2 over ~450 trades its per-trade Sharpe must be ~0.10; the deflated-Sharpe bar with N = 56 raises that to
about 0.12-0.15. Earlier evidence: ATM 0DTE straddle on short-gamma days -$9.29 (t -1.0); 1-5 DTE straddles lose
0.7-4.4% held to expiry on all days. A pass needs a structure that cuts costs / decay a lot; expected: most configs fail.

## Results (run 19 Nov 2026, `ml/gex_structure_search.py`, `ml/gex_structure_search.log`, rows `ml/gex_structure_rows.parquet`)
First run crashed on an expiry day without SPY data (half days / beyond 2023); fixed (spot falls back to the day's
last bar; such X3 rows skipped, 14 counted) before any result was printed.
**VERDICT: 0 of 56 pass on train.** 899 gamma nights, 17,301 config-trades. Only 2 of 56 configs have a positive mean:
- SELL iron fly, 2-day expiry, held to expiry: +$3.30 a trade (t 0.40), 2018 -16.6, 2022 -28.1, 2023 H1 +43.0.
- BUY OTM strangle, 3-day expiry, take profit +50%: +$1.46 (t 0.28); positive only because of 2018 (+35.6).
Pattern: buying loses more the longer it is held (straddles held to a 5-day expiry -$67); same-day sells lose about
$4-11 (the median same-day sale is -$8.20: the fees and spread of four legs when SPY barely moves). Take-profit exits
change little. The structure choice did not find money the simple versions missed. Validation not run (no train pass).
