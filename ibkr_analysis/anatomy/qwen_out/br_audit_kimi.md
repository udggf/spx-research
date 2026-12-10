**Not ready to read: three blockers.**

### BLOCKING

- **L79–80 (`big`, `sgn`, `bigm`) — wrong big-move estimand.** `abs(z) >= annual q90(abs(z))` selects the 10% largest absolute z-scores, **not** the upper and lower 5% of Brent moves. In a skewed year it could select 8% upper-tail and 2% lower-tail observations, changing `big_move_bp` and potentially the money decision. **Fix:** per year, compute q05/q95 of raw `b{k}` (equivalently lower/upper z quantiles), select `(b <= q05) | (b >= q95)`, and use tail direction −1/+1 multiplied by the regression-coefficient sign.

- **L45 — 2018 contaminates the `2019_2020` split.** Every year `<=2020` receives that label, so a decision on `20181226` enters the first period regression. That can change its coefficient sign and therefore `same_sign_periods` and `lead`. **Fix:** retain 2018 in the full-sample regression if intended, but construct the first split strictly with `year.isin([2019, 2020])`; run exactly the five planned period regressions.

- **L10/L25 — unpreregistered stale-data exclusion.** The plan says to use the last known Brent close; `STALE=5` instead discards it. Example: at 09:45, a last close from 09:39 is valid under the plan but returns `None` here, potentially dropping the regression observation and changing `n`, `t`, and tails. **Fix:** remove this filter for the preregistered run, or first prove using data-only diagnostics that it never changes any input. Any alternative stale rule belongs in a separately labelled sensitivity.

### MINOR

- **L71 — null permutations can retain the real session.** `permutation(udays)` does not ensure `perm[d] != d`; e.g. a fixed 20240103 leaves that day’s actual Brent in the null, slightly contaminating p99. **Fix:** use a derangement or explicitly resample any self-mapped donor days.

- **L84 — economic gate uses a rounded value.** `bigm=3.996` is stored as `4.0`, so `lead_worth_money` can pass although the actual mean is below 4 bp. **Fix:** evaluate `bigm >= 4` before rounding; round only for JSON display.

- **L11/L22–24 — Brent ordering is assumed, not enforced.** `k[-1]` means “last in parquet order,” not necessarily latest time; out-of-order rows `10:00, 09:59` can select 09:59. **Fix:** `B = B.sort_index()` before constructing `BR` and verify timestamp uniqueness/ordering.

Rerun the real and rehearsal checks after these fixes before using the result.