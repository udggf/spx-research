## Audit

**Inputs / look‑ahead** — every slice is bounded by `j+1` (`c[a:j+1]`, `h/l[:j+1]`, `v[:j+1]`, `MID/SD[i,j]`, `S["mid"][p]`, `S["trend"][p]`), prior‑day block uses `DI[n-1]`, `vrel`/`u_rel` use `range(n-20,n)` (excludes today), `gap` uses today's first open. `cheat3` is built but excluded from `FEATS`, and `FEATS` is frozen before `pred*` columns are added, so it cannot leak into the model or the shuffled fit. Clean on the grid.

### Problems

**1. `feats`, candle loop `for k, jj in enumerate((j, j-1, j-2))` — negative‑index wrap.**
Grid minutes are safe (`j≥9`), but blind minutes are injected verbatim (`mins |= {int(k["m"])…}`). Any blind `m ≤ 572` gives `j ≤ 1`, so `c[jj]`/`o[jj]`/`h[jj]`/`l[jj]` wrap to the **end of the day array** — future bars silently become "last three candles". `m < 571` makes `c[j]` itself wrap.
*Fix:* at the top of `feats`, `if j < 2 or j >= len(c): return None` (and log the dropped blind ids so head‑to‑head `n` is explainable).

**2. `feats`, `u20 = [... at(S5, ROW[DI[k]], 900, None) ...]` — clock mismatch, not leakage.**
Numerator `u` is `U` at the decision minute; denominator is prior days' `U` at 15:00. `u_rel` is then mechanically small early and large late, i.e. a second time‑of‑day variable rather than "U relative to its 20‑day average".
*Fix:* `at(S5, ROW[DI[k]], m, None)` — same clock minute, still strictly prior days.

**3. `out["pass"]` — weaker than the preregistered gate.**
Prereg: mean **and** day‑clustered 2.5% bound above 0, for result *and* side skill, **in 2019 and in 2020**. The script only checks per‑year *means* (`t["y2019"]>0 …`); the bounds are pooled over both years. A model can pass on one strong year plus a weak positive other year.
*Fix:* `for yr, sub in (("y2019", T[T.di<20200101]), ("y2020", T[T.di>=20200101])): st(sub,"r"), st(sub,"sk")` and require `lb > 0` in each. Also emit `n_days` per year inside `st` — a top‑fifth concentrated in a handful of days makes the cluster bound meaningless.

**4. Head‑to‑head, `r = X[(X.di==k["d"]) & (X.m==k["m"])]` — possible double count.**
Two blind ids sharing a day+minute append two identical rows to `H`, inflating `n`, winners and `agree_share`.
*Fix:* dedupe on `(d,m)` for the head‑to‑head table (or report both id‑level and unique‑moment counts).

**Not problems (checked):** `GroupKFold(5)` on `di` keeps blind moments out of fold; label is `his_exit(day,m,+1) − his_exit(day,m,−1)` at the same minute, both required non‑None; `sign(pred)` → own‑side result and `(own−other)/2` are correct and consistent with `bs` in the head‑to‑head; the day bootstrap is a row‑weighted cluster percentile bound matching the reported row mean; hyperparameters match the frozen values; shuffled control scores against true `call/put`, cheat control adds `cheat3` only.

**FIX FIRST** (items 1 and 3 are blocking; 2 and 4 fold into the same edit).