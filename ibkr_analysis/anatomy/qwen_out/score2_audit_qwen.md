## Audit — scorecard v2 vs PREREG

**Clean (checked, no action):** bar mapping `j=m-571` with END-labelled bars → `first_touch` entry `o[j+1]` is the open *at* clock m, no forward bar; `band_at` q/floor and flat `i*n+q` are the last *closed* 5m/15m candle; `U(m)`, swings, EMA, volume median `v[j-20:j]`, `wick`, `mom`, `rev`, `call` all causal and correctly signed; `band_ok` veto is side-correct (upper-band hold + close≤mid for calls, lower + close≥mid for puts, only when `t5==-side`); de-clustering clock resets only on gate-passing candidates; fit uses 2019-2020 rows only, judge re-uses frozen mu/sd/coef/cuts (no refit, no re-cut); GroupKFold on `di`; day-clustered and paired-day bootstraps resample days, 2.5th percentile; pass rule matches (1)-(4).

### Problems

**1. `ft, tm, why = first_touch(day, sec, m, side, 1.0)` (in `job`) — outcome-dependent day dropout.**
`load_sec` returns `None` when `{d}.parquet` is missing, and its unit audit `assert abs(...)<0.01` can raise. With `sec=None` every same-minute ±1U tie returns `ft=0`, so that day contributes **zero resolved rows** and silently vanishes from `share()`, from both paired tests, and from `npos`. Days are dropped *by outcome availability*, which biases the share and the bounds in an unknown direction.
*Fix:* build `SECOK = {d for d in DAYS if os.path.exists(...)}` once, run fit and judge on the same explicit day list, catch the audit assert per day into that exclusion list, and report `days_used / days_dropped` + `why` counts in both JSONs.

**2. `FZ = {...}` / `json.dump(FZ, open(FROZEN,"w"))` — freeze is not write-once and not bound to the data.**
Only `JUDGED` is gated. `fit` can be re-run any number of times, overwriting `FROZEN` (new C, new cuts) until someone likes the CV number; and `cands.parquet` is never hashed, so the engine can be re-generated with different candidates under the same engine hash `059c7ca342e2c470`.
*Fix:* `if os.path.exists(FROZEN): raise SystemExit` in fit; add `sha256(cands.parquet)` (and the resolved-day list) to `FZ` and re-verify it in judge.

**3. `if m - last < 10 or j < 21 or ...: continue` — window is 09:52–15:44, not the preregistered 09:36–15:44.**
`j>=21` forces `m>=592`; the whole 09:36–09:51 opening block is silently excluded from both fit and judge.
*Fix:* either state the amended window in the prereg before running, or use `j>=20` and let the band/volume finiteness guards do the work.

**4. `mu, sd = X.mean(0), X.std(0)` before `GroupKFold(5)` — scaler fitted on the validation folds.**
No 2022-2025 leak, but the reported CV log-loss and `fit_top_third_cross_validated` are mildly optimistic, and C is picked on that.
*Fix:* compute mu/sd inside each fold from `X[tr]`, apply to `X[te]`; keep the full-fit scaler for the frozen weights.

**5. `rng = np.random.default_rng(d)` then `rng.integers(...)` inside the candidate loop — control minutes depend on how many candidates preceded them that day.**
Reproducible, but the control arm shifts if the candidate list changes for any reason, and controls are drawn from 577-944 while candidates start at 592.
*Fix:* seed per candidate, e.g. `np.random.default_rng([d, m, side])`, and draw controls from the same realised candidate window.

No side flips, no look-ahead, no 2022-2025 information in weights or cuts found. Items 1 and 2 change what the judged number *means* and must be closed before the write-once run; 3-5 are cheap to do in the same edit.

**FIX FIRST**