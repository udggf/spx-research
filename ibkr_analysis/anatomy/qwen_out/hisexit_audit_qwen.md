**Look‑ahead / fill**
- Exit loop reads only `o/h/l/c` at ≤ k, `UP/DN` are backward rolling (include k's close, known at close), swing level frozen at entry, fill `o[k+1]` — structurally clean. Two caveats:
  - `sw = [x for x in day.swings[5] if x[0] <= m]` is only look‑ahead‑free if `x[0]` is the **confirmation** minute, not the pivot bar minute. If it's the pivot time, a 5m swing is used before it was confirmed. Must be verified in `Day`.
  - Fallback `px = c[k]` when `o[k+1]` is missing fills at the decision bar's close, not the next open. Rare, but it's a same‑bar fill; label those trades or drop them.
- `MID/SD` roll over `C0.reshape(-1)` with NaNs compressed out: the band at 09:31 uses the previous day's closes (and skips gaps). Not look‑ahead, but it isn't an intraday 1m band.

**Sides**
- `against`, `big_eng`, profit, TP band, swing break, outcome sign are all correct for +1/−1.
- `solid()` has the wick **inverted**: for a call (`side>0`) it takes `min(o,c)-l` (lower wick, away from the trade); for a put it takes the upper wick. Prereg says "wick toward the trade" → call should use `h-max(o,c)`, put `min(o,c)-l`. This changes every "three solid candles" cut.

**Control**
- `rng.integers(577,945)` = 09:37–15:44; prereg says 09:36–15:44 → should start at 576. Draws are with replacement (duplicate minutes possible).
- `top_minus_random` pairs day means computed over different trade subsets (`pct` non‑NaN vs `ctl` non‑NaN); pair on the intersection.

**Statistics**
- Prereg pass requires the **day‑clustered bound above 0 in both years**. `st()` only returns per‑year means; `screen_pass` tests the pooled `lb` plus `y2019>0 / y2020>0`. Per‑year bounds are never computed — the pass rule as coded is weaker than preregistered.
- `st()` returns `{"n":...}` when n<20 → `screen_pass` raises KeyError instead of failing cleanly.

FIX FIRST