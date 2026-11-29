# Pre-registration: single-leg slippage gate (written 18 Nov 2026, before any number is computed)

**Question.** Does blindly buying one SPY call (no model, no filter) with 1-5 trading days left still make money once
fills are realistic? If not, no model on top of it is worth building, and the single-leg line closes.

**Data.** `ml/w_2018.parquet` .. `ml/w_2023.parquet` (built by `ml/build_w.py`): every 15-minute entry 10:00-15:00,
at-the-money and $2 in-the-money, holds to today's close (eod), next morning 10:00 (on), next close (d1), two closes (d2),
expiry (exp). 2018-2023 only. 2024 stays LOCKED and is not read.

**Recomputed fills** (exact, from the stored values; script `ml/slip_gate.py`):
- Entry: last trade + s; commission $1.04.
- Exit before expiry: last trade - s (floored at 0); commission $1.04.
- Expiry: a $1,000 account sells before the close, so an in-the-money option exits at intrinsic - s with $1.04
  commission (the old file settled at intrinsic with no fee); a worthless option costs nothing more.
- Only entries costing at most $300 are kept (affordable on $1,000).
- s = $0.02 (reproduces the old file), **$0.05 (primary)**, $0.08 (stress).

**Slices (fixed, 10 primary):** calls x {eod, on, d1, d2, exp} x {at the money, $2 in the money}. Puts are reported
beside them but cannot pass (they lost in every earlier test). Days-to-expiry 1..5 is reported, not tested.

**Statistic.** Mean dollars per contract. Because entries overlap within a day and holds overlap across days, the
test unit is the calendar WEEK: average all entries in the slice per ISO week, then t = mean / (sd / sqrt(weeks)).

**PASS (single-leg line continues to the next step)** if at least one primary call slice at s = $0.05 has:
1. week t >= 3.0 (about a Bonferroni bar for 10 slices), AND
2. a positive mean in at least 5 of the 6 years, AND
3. a positive mean after 16 May 2022 (daily expiries).

Otherwise **FAIL**: the single-leg call/put line closes, with no variants afterwards; work moves to the agreed GEX and
volatility-risk-premium tests. The $0.08 column is reported as a stress test only.

Reminder: blind calls in a rising market mostly earn SPY's own drift; a PASS here is a necessary condition for a model,
not an edge by itself.

## Results (run 18 Nov 2026 on train2, `ml/slip_gate.log`, `ml/slip_gate_results.csv`)

**VERDICT: FAIL.** 0 of 10 primary call slices pass at $0.05.

| Calls, at the money, $0.05 | mean $/contract | week t | years positive (of 6) | after May 2022 |
|---|---|---|---|---|
| close same day (eod) | -15.16 | -8.06 | 0 | -12.17 |
| next morning (on) | -9.32 | -3.91 | 0 | -9.08 |
| next close (d1) | -10.10 | -2.78 | 0 | -4.75 |
| two closes (d2) | -5.53 | -2.88 | 2 | +3.49 |
| expiry (exp) | +1.44 | -1.38 | 3 | +10.04 |

Even at the old $0.02 no call slice passes (best: expiry +$6.27, week t -0.95, 4 of 6 years). Puts lose in every slice.
The only positive means are holds to expiry with 4-5 days left (+$6.88 / +$23.47 at $0.05), i.e. SPY's upward drift
2018-2023, not timing. As pre-registered, the single-leg call/put line is CLOSED; no variants.
