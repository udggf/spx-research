**Audit — learned v2 → 2022‑2025 OOS**

**Clean**
- Fit uses only `A` (2019‑2020 parquet), all rows, no folds; `B` never enters `.fit`. Label `y`, `call`, `put`, `cheat3`, `di`, `m`, `grid` excluded from `FEATS`; column-order assert against `B` present.
- Selection is `|pred|` only, quantile computed on the outcome-free prediction column → no outcome in the top fifth.
- Moments: `range(580,931,5)` = 09:40–15:30 every 5th min; `BLIND/ANS` emptied so no extra minutes; `grid==1` filter is a no-op here (harmless).
- Arithmetic: `sk=(chosen−other)/2`, `r=chosen`, both in bp (`pc*100`), consistent with each other and with `always_call_top_fifth = top.call.mean()`.
- Bootstrap: resample **days** with replacement, Σsums/Σcounts (row-weighted day-cluster mean), 2.5th pct → correct one-sided bound. `npos` from `di//10000`. Pass = mean>0 & lb>0 & npos≥3 & top result>0 — matches prereg exactly. Nothing is re-tuned or re-run after the look.

**Problems**
1. **Fit block is retyped, not reused.** v2's own fit was produced by `exec`-ing v1's fit source; here hyperparameters are hardcoded (`depth3/lr.05/200/leaf200/rs0`) and the training frame is unfiltered. You cannot see from this script that v1's block used the same params *and* the same training-row filter (e.g. it may fit on `grid==1` or `sec_ok==1` only). "Same settings, fitted on ALL 2019‑2020 rows" is unverified — reuse the identical fit block (as v2 does) or assert equality against the frozen v2 artifact.
2. **No `sec_ok` check on the OOS rows.** Prereg asserts 1‑second data present for every session; `sec_day` returns `None` silently and `flow` then emits all-zero flow features with `sec_ok=0`. The v2 rows step printed `sec_ok.mean()`; this one doesn't. Add `assert B.sec_ok.eq(1).all()` (and log dropped-row counts) or "features match exactly" is not established.
3. **`BLIND={}, ANS={}` may change inputs, not just the minute set.** If `feats`/`his_exit` read those globals anywhere (the presence of `cheat3` suggests they do), zeroing them alters feature values relative to the 2019‑2020 build. Confirm they only affect `mins`; otherwise keep them and filter to grid minutes instead.
4. Minor, pre-specify now: `s==0` falls into the put branch (a side chosen with no signal), and `>= quantile(0.8)` admits ties so "top fifth" can exceed 20%. State the tie/zero rule before looking.

**FIX FIRST**