**Six points**

1. **15m before 09:45 = unknown** — deliberately not adopted; script matches the amendment: `roll_band` flattens across days, `band_at` walks back over prior-day candles, so early decisions use the previous day's last completed 15m. Consistent, no lookahead (rolling is backward-only). OK.
2. **Unknown z excluded and counted** — `z_known = all finite`, `stretched = not z_known or max(zz) > 1`; primary uses `~stretched`, `excluded_unknown_z` reported. OK (but see b).
3. **Keep every candidate, de-cluster per variant** — `job` emits all ≥2x candidates; `V(mask) = declust(A[mask])` re-runs the 10-min/day/side rule inside each variant. Correct.
4. **"No stretch filter" shown** — `ratio2_no_stretch_filter = share(V(A.ratio>=2))`. OK.
5. **Unresolved by reason** — `P["why"].value_counts()`; `share` drops `ft==0`. OK.
6. **Empty groups guarded** — `share` n<20 → insufficient, `yr` guards empty year, paired guards <2 days, `ctl_n.where(>0)`, `max(1,·)`, pass requires all guards. OK.

**Control** — drawn per candidate (20 minutes, same day/side, causal `first_touch` at each control minute), stored on every candidate, but the paired test uses only de-clustered `P`, per day, entry-day mean minus control-day rate, day-bootstrap LB. Matches the amendment. Minor, acceptable: control minutes may hit the signal minute itself (biases toward null); entry side weights entries equally while control weights by resolved count.

**Threshold** — primary 2x, 3x/4x shown, gate unchanged (count≥200, share>50, LB>50, both years>50, paired LB>0). OK.

**Two problems**

a. **`ratio = body / max(prev_body, 1.0)`** — a $1.00 floor on the denominator is not the prereg's "body ≥ 2× previous body". On 1m bodies of a few cents this makes ratio ≈ body itself, so nothing reaches 2 and the run dies at "no candidates"; on any scale it silently converts a relative threshold into an absolute-size filter. Replace with the literal ratio, and state the zero-body-prev rule explicitly (e.g. require `prev_body > 0`, count exclusions) instead of a hidden floor.

b. **`ratio2_stretched_only` uses `A.stretched`**, which folds unknown-z candidates in with genuinely stretched ones. That contaminates the one contrast the stretch condition is being judged on. Use `z_known & (max z > 1)` for "stretched only" and report unknown-z as its own line.

FIX FIRST