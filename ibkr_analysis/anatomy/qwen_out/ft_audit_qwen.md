**Audit — part 1 script vs prereg**

Checked clean (no change needed):
- `je = m-571+1` → entry bar covers `[m*60,(m+1)*60)`, open = decision clock time; `h[je:]/l[je:]` correctly include the entry bar's post-open range. No look-ahead.
- `load_sec` `j = sod//60+1-571` and `bar_m = je+t+571`, window `[(bar_m-1)*60, bar_m*60)` — consistent with END-labelled bars, ties resolve inside the right minute.
- `day.U(m)`, `q=(m-575)//5`: 5m bar q ends at clock 575+5q ≤ m, so only completed ranges; prev-day fallback matches prereg.
- Side: `first_up == (side>0)` gives +1 for call/up and put/down. Correct.
- Control window 577–945 = bars starting 09:36 … 15:44, U recomputed at each control minute, same side/k/rule. Correct.
- Day-cluster bootstrap (ratio of resampled day sums/counts, 2.5th pct), year splits on resolved-only, paired per-day mean difference bootstrapped over days, pass gate = all four prereg conditions. Correct.

Real problems:

1. **`load_sec` keep filter / units + coverage (line `c = np.round(...*1e4)`, `keep = ...`).** The ±200 tolerance is only 2 cents if `O0/H0/L0` are 1e4-scaled; if they're dollars, `keep` is empty everywhere and *every* tie silently becomes 0. Also `sec is None` (missing file) and empty `cc` are silently scored 0, which inflates "unresolved" and removes exactly the ambiguous minutes. Fix: assert units once (`np.nanmedian(c) ≈ np.nanmedian(C0[i])`), and count/report tie-minutes with no seconds file and tie-minutes with no second beyond either line, separately from true no-touch zeros.

2. **Veto merge (line `EV = E.merge(V, ...)`).** Left merge with no integrity check: duplicate `(di,m,side)` rows in V inflate E, unmatched rows fall out of *both* kept and vetoed silently. Fix: `assert not V.duplicated(["di","m","side"]).any()` and `assert EV["veto"].notna().all() and len(EV)==len(E)`.

3. **`share` small-n guard (line `if len(x) < 20`).** Returns `{"n":...}` with no `lb`, and `out["pass"]` then uses `s.get("lb",0)` — a degenerate subset reads as a fail rather than "not estimable". Fix: emit `"insufficient": True` and make the gate refuse to score rather than default to 0.

Nothing above changes the direction/label logic; items 1–2 are verification guards that must be in place before the numbers are believed.

FIX FIRST