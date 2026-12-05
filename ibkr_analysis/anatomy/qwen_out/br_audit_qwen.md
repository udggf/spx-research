## BLOCKING

**1. `brent_at` + `inputs` (L22–26, 32–33): the "k‑minute" Brent move is not k minutes, and can be identically zero.**
`STALE=5` lets `b1` be up to 5 min old, and `b0` is "last bar ≤ m−k", not "bar at m−k". Example: quiet midday, Brent bars end only at 12:05 and 12:11. For m=12:10, k=5: `b1`=12:05 (stale 5, passes), `b0`=`brent_at(12:05)`=12:05 → **same bar, b5 = 0.0 bp**. For k=5 the realized span can be anywhere in 0–5 min. ICE Brent 1‑min bars are sparse (the plan even says price-less rows were dropped), so this hits many rows and attenuates/mismeasures the predictor. `STALE` is also not in the plan.
Fix: require exact end-minute matches — `mm[k]==m` and `mm0==m-k`, else NaN; or return the timestamp and drop rows where `end1-end0 != k`. Report the drop count.

**2. Date window (L16): 3–7 Jan 2022 is inside the sample.** The filter is only `>=20181226 & <=20251119` plus `HO.keep`. Unless `HO.keep` explicitly excludes it, the plan's "10 Jan 2022" start is violated (5 sessions × 70 slots ≈ 350 rows in the "2022" period, which is one of the 5 sign votes).
Fix: `r = r[HO.keep(...) & ((r.di<=20201231) | (r.di>=20220110))]`; assert `min(di[year==2022]) >= 20220110`.

**3. Look-ahead check is a no-op on the Brent side (L22 with L49).** `ok = mm <= min(m, cut)` and the test passes `cut=m`, so the spoiled and unspoiled calls are byte-identical; no Brent bar after m is ever corrupted. The mandated Brent look-ahead test therefore cannot fail. (The SPY half is real, since `Cd[j+1:]=nan` would catch a future index.)
Fix: build a spoiled copy of the day's Brent arrays (`c[mm>m]=np.nan`, or truncate `mm,cc,ii` to `mm<=m`), inject it into `BR` for that call, and compare. Keep `cut` out of the production path.

**4. Big-move tails are not "top or bottom 5%" (L79).** `|z| >= quantile(|z|,0.90)` gives 10% two-sided only for a symmetric distribution. Brent 5‑min returns are right-skewed; you can easily get 7% upper / 3% lower, so the 4 bp break-even test is run on a different set than the plan specifies.
Fix: `hi = groupby(year)[b].quantile(.95)`, `lo = ...quantile(.05)`, `big = (b>=hi)|(b<=lo)` per year.

## MINOR

- **L45 period label:** 26–31 Dec 2018 rows get `period="2019_2020"` but `year=2018`, so they are z-scored against ~4 sessions (~280 rows) — noisy z, and a mislabeled vote. Label 2018 separately or drop those 4 days.
- **L57–61 `ols_t`:** CR0 with `G/(G−1)` only; missing `(N−1)/(N−K)`. Negligible at N~10⁵ but state it. Also `np.linalg.inv` will throw on a singular subset (e.g. a period with all-NaN Brent) — use `pinv`/guard.
- **L70–72 null:** the day permutation destroys the *contemporaneous* Brent–SPY correlation, so permuted Brent is less collinear with `zs` than real Brent → null variance slightly too small → p99 anti-conservative. Consider a circular time shift within day, or report the collinearity. Also `np.percentile(nt,99)` from 200 draws rests on ~2 points; 2000 shifts is cheap relative to the rest.
- **L79–80 sample mismatch:** `big` rows include observations with NaN `zs` that the regression dropped, and `sign(b)` is estimated in-sample. Restrict `big` to the regression's `ok` mask.
- **L66 `pos`:** dict comprehension silently keeps the last row if `(di,m)` duplicates. Assert uniqueness.
- **L11–15 Brent frame:** no `sort_index()` and no dedup. `k[-1]` assumes chronological order; on a roll minute both contracts can print the same minute, and `i1==i0` (endpoint-only roll test) can then pass while the window spans the roll. Sort, drop duplicate timestamps, and check `iid` constant over `[m-k, m]`.
- **L54 / docstring:** plant is added to `f15`, i.e. all three H=15 cells, not "one cell"; the plan's "others not found" is untestable for H=15. Also 0.3·std gives t≈27–51 — a plant near the threshold (t≈3) would actually calibrate the detector.
- **Process:** 6 of 9 cells were unblinded in the rehearsal, and the rule is per-cell with no multiplicity control across 9 cells (family-wise ≈ several %). Pre-commit to reporting all 9 and note the partial unblinding in the result JSON.
- **L47:** `rng.integers(...,300)` samples with replacement → fewer than 300 distinct decisions; use `choice(len(F),300,replace=False)`.
- **L72:** the `if (perm[a],b) in pos` fallback never fires (every day has every slot); dead code, fine, but `big`/`nulls` are recomputed per H unnecessarily.

No look-ahead found in the timing itself: Brent bar ending at m and SPY END-labelled close at m are both known at m, and the target `[m, m+H]` does not overlap the predictor `[m−k, m]`; `j+H<390` and `j−k>=0` guards are correct.