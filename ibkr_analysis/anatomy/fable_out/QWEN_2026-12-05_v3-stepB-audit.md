## BLOCKING

**1. VIX is looked up by position in an unsorted Series.**
Builder: `vd = np.sort(VIX["di"].to_numpy()); vc = VIX.set_index("di")["CLOSE"]` then `vix = float(vc.iloc[vi])`, `vix5 = ... vc.iloc[vi-5]`.
`vd` is sorted, `vc` is still in file order. If the CSV is newest‑first (or has any out‑of‑order row), `vi` is a position in the *sorted* dates but `vc.iloc[vi]` returns a different date's close. The guard `vd[vi] >= days[k-1]` still passes, so inputs 10/11 are silently wrong for every row. Example: file descending, d=20240610 → `vd[vi]`=20240607 (guard OK) but `vc.iloc[vi]` is a 1990s close.
Fix: `VIX = VIX.sort_values("di").reset_index(drop=True)` before building `vd`/`vc` — or use the already-built but unused `vmap`: `vix = vmap[int(vd[vi])]`, `vix5 = vmap[int(vd[vi])] - vmap[int(vd[vi-5])]`.

## MINOR

**2. Day filter reads the future.**
Builder: `FULL = np.isfinite(C[:, 389-10])` and `if k is None or k < 25 or not FULL[k]: continue`.
Column 379 = m 950 = 15:50. A day is admitted at 10:00 only if its 15:50 bar exists, so days with an afternoon halt/gap are dropped whole — selection on the outcome side. The spoil rehearsal cannot catch it (×1.37 stays finite).
Fix: drop `FULL[k]` from the day gate; per-row `np.isfinite(S)` / `np.isfinite(Se)` already handle missing prices.

**3. Input 2 compares unequal windows before 10:30.**
Builder: `a = slice(max(j-59,1), j+1)` … `ds = 2*(rr[rr<0]**2).sum()` … `iv60 = Vrem*w[j+1:j+61].sum()/cv_rem`.
At m=600 the numerator has 29 minutes of downside variance, the denominator has 60 implied minutes → `dsemi60` is mechanically ~half size at 10:00 and drifts up to 10:30. Amendment 1 shortens the realised side only.
Fix: `iv60 = Vrem * w[j+1:j+1+len(rr)].sum() / cv_rem` (same number of minutes on both sides).

**4. Duplicate (di, m, h) rows.**
Builder: `HOLDS = (60,120,240,9999)` with `e = 955 if h==9999 else m+h` and `h=float(e-m)`.
m=715: h=240 → e=955, and the 9999 hold → e=955, h=240. Same for m=835 with h=120. Two identical rows per day; the TR merge `on=["di","m","h"]` turns them into 4 rows, and training/test double-count them.
Fix: `if h==9999 and (955-m) in (60,120,240): continue`, or add a `hold_kind` column and key on `["di","m","hold_kind"]` everywhere.

**5. Hold buckets in the report are wrong.**
Test: `{str(int(h)) if h<300 else "close": ... for h in (60.0,120.0,240.0)}` with mask `F["h"]==h`.
The to‑15:55 hold has h = 955−m, e.g. m=835 → h=120, m=715 → h=240: those rows are reported inside the "120"/"240" buckets, and every to‑close row with h<300 is missing from "close".
Fix: carry `hold_kind` from the builder and bucket on it, not on the numeric h.

**6. Rehearsals run on a different sample than the real run.**
Test: `F.loc[ix,"y"] = [key.get((mp[d],m,h), np.nan) ...]` then `F = F[F["y"].notna()]`.
A donor day missing that option minute gives NaN → row deleted, so noise/planted see fewer rows than real (and a different leaf minimum). Also `rng.permutation` allows a day to map to itself (~1 day/year keeps its true label).
Fix: print the dropped-row count, and redraw the permutation until `all(mp[d]!=d)` (derangement).

**7. Crash with no argument.**
Test: `MODE = sys.argv[1]`.
`python vb_test_train2_v1.py` → IndexError before the assert.
Fix: `MODE = sys.argv[1] if len(sys.argv)>1 else ""; assert MODE in (...)`.

**8. Registered side check is not produced.**
Neither script computes the FOMC 10:00→13:50 straddle change vs non‑FOMC Wednesdays; the row set has no 13:50 end (holds from m=600 are 660/720/840/955), so it cannot be derived from `vb_rows.parquet` either.
Fix: emit it in the builder as a separate small table (m=600 and m=830 closes, 9c/