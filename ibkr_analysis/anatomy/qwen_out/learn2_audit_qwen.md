## Look‑ahead: clean

- `t1 = m*60`, `b = np.searchsorted(sod, t1)` (side='left') → slice is `[t1-w, t1)`, i.e. strictly `sod < m*60`. Both windows and the 1800 s window are correct and exactly `w` seconds long. No boundary second leaks in.
- `sec_day` minute map `j = sod//60 + 1 - 571` is the right one for END‑labelled 1 m bars, and the stray filter only touches bars ≤ m, all complete at the decision clock. No future information.
- `hlo` sign is right (high‑second − low‑second > 0 when the low came first); tick‑rule alignment `sign(diff(cc)) * vv[1:]` is right; `u` comes from the same `at(S5,i,m)` convention v1 uses, and `p5 = -1` is already killed by `feats` returning `None`.
- Nested windows mean the `w==300` early return is unreachable, so `sec_ok=0` really does imply all‑zero inputs. Fine.

## Real problems

1. **`act60` is not the preregistered formula.** Prereg: `log(n60 / (n1800/30))`. Code: `log((b-a60+1) / ((b-a30)/30 + 1))`. The numerator count is `b-a60`, not `b-a60+1` (off‑by‑one), and neither `+1` smoother was preregistered. The two offsets only cancel when the 60 s and 30 min rates are equal — exactly the case where the feature carries no information — so the distortion is concentrated in the sparse/active rows the feature is meant to describe. Fix to the stated ratio (guard the denominator explicitly rather than by `+1`).
2. **`imb` denominator deviates.** Prereg says "divided by the volume in that window"; code divides by `sum(vv[1:])`, dropping the first second's volume. Small, but it is a different normalisation on sparse windows; either use `sum(vv)` or amend the prereg text before running.
3. **Unit consistency of the seconds array (verify before run).** `c = round(x["c"]*1e4)` is in 1e‑4 ticks, and it is compared to `L0/H0 ± 200` and its diffs divided by `S5["U"]`. This is only correct if `C0/L0/H0/U` are stored in the same tick units. If they are dollars, the stray filter drops every second (v2 silently degenerates to v1 with constant zero columns) and `rv300` is 10⁴× too large. One assert on a sample day settles it.

## Fit step: genuinely v1's fit

`src.index('        from sklearn.ensemble')` slices the whole validated fit body at uniform 8‑space indent, `"if True:\n"` makes it a legal block, both filename substitutions match v1's literals exactly, and all needed globals (`np/pd/OUT/BLIND/ANS`) exist via the `exec(_l1)`. `FEATS` is derived from the v2 columns, so the six new inputs plus `sec_ok` are in the model, `cheat3` stays excluded, and folds / controls / pass rule are byte‑identical to v1. Row set, label and exits are unchanged from `row_job`. No issue here.

**FIX FIRST** (items 1–2 are prereg deviations; item 3 is a one‑line check).