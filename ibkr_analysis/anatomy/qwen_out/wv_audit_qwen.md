## BLOCKING

**1. Bootstrap does not bootstrap the plan's statistic (line 68, `boot_lb(...) - allm`; helper lines 56–58).**
The plan's statistic is *kept mean − all-trade mean*, day-clustered. The code resamples days for the **kept** mean only and subtracts a **frozen** `allm`. Since kept ⊂ all, the two means move together within a resample; freezing one gives the wrong interval, in either direction.
*Example:* day D has 1 kept trade (+0.1) and 4 vetoed trades (+2.0). A resample drawing D twice should raise the all-mean much more than the kept mean, so the true `kept−all` shrinks — the code's `allm` never moves, so its 5% bound is too high and can print `V1_helps=true` when the paired day bootstrap says "not shown". (Also line 57 `dropna()` deletes days whose trades are *all* vetoed from the resampling frame, though those days belong to the all-trade mean.)
*Fix:* resample days once and recompute both means:

```python
def boot_lb_diff(x, vt, days, n=5000, q=5.0):
    s = pd.DataFrame(dict(x=x, k=np.where(vt, np.nan, x), d=days)).dropna(subset=["x"])
    g = s.groupby("d")
    sa, na = g["x"].sum().to_numpy(), g["x"].count().to_numpy()
    sk, nk = g["k"].sum().to_numpy(), g["k"].count().to_numpy()
    i = np.random.default_rng(7).integers(0, len(sa), (n, len(sa)))
    nk_s = nk[i].sum(1); ok = nk_s > 0
    return float(np.percentile((sk[i].sum(1)/nk_s - sa[i].sum(1)/na[i].sum(1))[ok], q))
```

and use it directly (no `- allm`).

**2. Extra gate not in the plan: `len(yrs) == 4` (line 74).**
Plan: "vetoed below kept in at least 3 of 2022–2025". Code additionally requires *all four* years to contain ≥1 vetoed trade. If 2025 has 0 vetoes but 2022–2024 all satisfy vetoed < kept, the plan says "helps" and the code prints `false`. Conservative, but a mismatch.
*Fix:* drop `len(yrs)==4`; keep `sum(...) >= 3` over the years present (and report `n_vetoed==0` years explicitly).

## MINOR

- **Line 53:** only `V1` is checked for merge NaNs; line 63 `M[v].astype(bool)` maps NaN→**True**, i.e. an unmatched trade would be silently counted as *vetoed* for V2. Add `M[["V1","V2"]].notna().all().all()`.
- **Line 45:** `if d not in px.row: continue` silently drops trades; plan says all 985. Add `assert len(A)==985 and len(M)==852` after line 52.
- **Line 19/22/32:** `np.nanmin/nanmax` over a window with missing bars quietly uses <15 bars (or <5 for V2), making the old extreme easier to break → over-veto; an all-NaN window warns and returns NaN. Require a full count, e.g. `w=l[b-15:b]; if np.isnan(w).any(): continue` (or `return False`/flag).
- **Line 17:** `max(15, ej-2)` silently checks fewer than 3 bars for very early entries (e.g. `em=587 → ej=16` checks b=15,16 only). Those b's lack 15 prior bars anyway, but log the count so the deviation from "last 3 bars" is visible.
- **Line 66:** `dif` is computed and never used — dead code, delete (it also invites the misreading that the paired difference was bootstrapped).
- **Line 63 / 73:** the "≥40 vetoed" gate uses the **priced 852** count, while the plan's veto-count reporting is over 985. State which in the JSON (`vetoed_priced` vs `vetoed_all985`).
- **Line 44:** side sign is assumed (`<0` = put) but never asserted; a flipped convention inverts the whole test. Add `assert set(T.side) <= {-1,1}` and one hand-checked put example.
- **Lines 48–50:** the look-ahead test nulls only bars `> ej`, which both vetoes provably never read, so it passes by construction. Add a positive control (recompute with `ej+1` and confirm some vetoes change) so a silent off-by-one in `ej = em-571` would be caught.

Verified correct: 15-bar/3-bar windows and mirror logic (17–23), 5-minute END-label alignment `e=em-em%5`, candle `end-4..end`, close `c[j1]`, 3 prior candles (28–37), `spy_bp = mv_c/6.8` (50), date filter and one-to-one merge.