**Audit — massive engulfing screen**

Look‑ahead: clean. `j=m-571`, entry `o[j+1]`, `q=(m-575)//5` / `(m-585)//15` are the correct completed candles, `M1[i,j]` includes only bars ≤ j, volume median is `v[j-20:j]`, `level_score(..., ext_before=m)` excludes bar j, `f5/f15` are outcomes. Engulfing/side logic (green/red via `side*(c-o)`, inclusive body coverage, put mirror) is right. Bootstrap in `share` and the paired per‑day test are correctly day‑clustered.

Real problems:

1. **`band_at`, line `q = ... ; k = i*n + q`** — for 15m at m=577–584, `q=(m-585)//15 = -1`, so `k=i*n-1` silently reads *yesterday's last* 15m candle; the `ks` walk‑back (`k-ks < n`) can also cross into the prior day. Fix: `if q < 0: return np.nan, np.nan, np.nan` and bound the walk with `ks >= i*n`.

2. **`stretched = bool(np.isfinite(zz).any() and np.nanmax(zz) > 1)`** — a missing band is treated as "not stretched"; if all three are NaN the entry passes the primary gate unverified. Prereg needs side·z ≤ 1 on **all three**. Fix: `stretched = not (all(np.isfinite(zz)) and max(zz) <= 1)` (unknown ⇒ excluded), and report the excluded count.

3. **`if m < free ... continue` + `free = m+10` only inside the primary branch** — cooldowns from *primary* entries delete non‑primary candidates from `A`, so the shown 2x / stretched‑only variants are both incomplete and thinned by a decision they don't share, and they are never de‑clustered themselves. Fix: append every ratio≥2 candidate to `out` (no `free` skip), and apply the 10‑min per day/side rule separately to each variant at analysis time.

4. **`"ratio3_stretched_only"`** — prereg asks for "with the stretch condition removed", i.e. all ratio≥3, not the stretched complement. Fix: add `"ratio3_no_stretch_filter": share(A[A.ratio >= 3])` (de‑clustered per #3); keep stretched‑only as an extra if wanted.

5. **Unresolved outcomes invisible** — `share` drops `ft==0` with no `unresolved_share` / `why` counts (the audited sibling reports them). Massive engulfings are volatile bars, so `tie_no_seconds` drop‑out is plausibly non‑random. Fix: emit `unresolved_share` and `why` value counts for P (and R).

6. **`bi = ...integers(0, len(dd), (4000, len(dd)))`** — with zero primary entries `len(dd)==0` raises before any output. Fix: guard `if len(dd)==0: out["paired_vs_control"]={"days":0,"insufficient":True}` and make `pass` False.

**FIX FIRST**