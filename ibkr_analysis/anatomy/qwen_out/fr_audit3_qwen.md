**FIX FIRST — 1 blocking bug.** All Amendment‑4 fixes verified present and correct (look‑ahead book comparison, pre‑close zones for continuation, `ext_before` day extreme, doji tie‑break, 3‑candle spacing + 2×tol cap, observed‑bar indicators, pattern‑end fallback U, plant ramp `j+2..j+4` + 0.98 found, 50‑minute random control, rate guard, hash gate, case‑day/4h splits). U(m) indexing, entry/exit clock arithmetic, mirror affine‑invariance of EMA/BB/VWAP/wick/engulf, and the causal zone/swing timestamps all check out.

**BLOCKING: arm B feature vector is built from a different column set in the book path than in the fit path → predictions (and therefore every arm‑B trade) are wrong.**

- `to_rows()` keeps the candidate's `u`; `from_rows()` **drops `u`** and substitutes `u_rel = r_.get("u_rel", 1.0)`.
- `book_job(kind="B")` calls `feats(pd.DataFrame(rows))` on the **raw** rows (has `u`, no `u_rel`). `m_fitB`/`m_calibB` call `feats()` on `load_cands()` = `add_urel(...)` (has `u_rel`, no `u`).
- pandas ≥1.3 fills a missing column with NaN in `.map()`. So in every book/`m_real` call: `hb = df["m"].map(HB)` → NaN → `h1=h2=h3=0` (all rows forced into bucket 0), and `df["u_rel"]` → NaN → the whole prediction is NaN.
- Consequence: `m_calibB` grid gets NaN scores → `SystemExit` (best case), or, if `u_rel` happens to exist, arm B is scored with the wrong hour dummies and `u_rel=1.0`, i.e. a different model from the frozen fit → wrong result, silently.
- Example: judged candidate 2023‑04‑12 m=705 (bucket 2), u=0.42, base=0.35 → fit-time row has `h2=1, u_rel=1.2`; book-time row has `h1=h2=h3=0, u_rel=NaN` → pred NaN, `score_fn(best) < cut` is False, `max()` picks an arbitrary candidate.

**Fix (one line, keeps the feature contract identical everywhere):**
```python
def book_job(args):
    d, rows, cuts, kind, beta, tie = args
    day = Day(WORLD, d); cs = from_rows(rows) if rows else []
    if kind == "A": fn = clarity
    else:
        pr = feats(add_urel(pd.DataFrame(rows))) @ np.asarray(beta) if rows else []
```
(or, equivalently, have `from_rows` carry `u` through and call `add_urel` on the reconstructed frame before `feats`). Re‑run `fitB → calibB → checks → plant → real` after the edit; the engine hash changes, so `AUDIT_OK` must be re‑issued.

Non‑blocking, noted only: the first `def m_real` is dead code (shadowed); `m_plant`'s docstring still says 80% while the code uses 0.98; `manage`'s ceiling touch uses zones known at `m-1` rather than `m` (conservative, no look‑ahead).