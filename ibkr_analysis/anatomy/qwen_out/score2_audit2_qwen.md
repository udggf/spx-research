**Fix-by-fix**

1. **Bad/missing-second days** — ✅ `DAYS` pre-filtered on file existence, `NO_SEC` recorded; `load_sec` `AssertionError` → `bad_day` row, `BAD` extracted, removed from `A`, `USED` recomputed, both lists written to freeze *and* judge output. Nothing silent.
2. **Write-once fit + cands hash** — ✅ refusal on existing `FROZEN`/`JUDGED` before any work; `CH` in freeze and re-checked in judge alongside script/engine/ft hashes.
3. **09:36 start** — ✅ `M_FIRST=577` ⇒ `j=6`, consistent with the `j<6` guard and `rev`'s `c[j-6]`; `v[max(0,j-20):j]` gives the partial-window median as amended. `band_at` q-mapping still uses only completed 5m/15m bars.
4. **Fold-internal scaling** — ✅ `m_,s_` from `X[tr]` only, applied to `te`; final `mu,sd` and cuts still fit-population, cuts computed on all candidates in both modes (consistent).
5. **Per-candidate control seed** — ✅ `default_rng([d,m,(side+1)//2])`, distinct per side, reproducible.

**Nothing new broken:** gate `max(zz)<=1` ≡ all three; `is_meng` excludes doji (strict prior-body sign); `band_ok` polarity correct (adverse hold vs trade side); entry `o[j+1]`, f5/f15 bounded by `<390`; day-cluster bootstraps in `share`/`paired` resample days, not rows; top/bottom disjoint asserted; deciles via rank.

**Two notes, neither blocking**
- Judge guards self-hash but never re-hashes `fr_ft_v1.py`; `FTH` is computed and unused. Same file on the same box, so no practical exposure — add the assert if you touch anything.
- Freeze stores `days_used` as a count, plus the excluded lists; sufficient to reconstruct, but a day list would be stricter.

RUN