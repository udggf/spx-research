**Fixes**
1. **Early ties** — `early = hold_v < hold_OWN`; same entry `m` for both, so strict `<` on holds ⇔ strictly earlier exit minute. ✓
2. **Engulfing warm-up** — `j >= 20`, slice `c[j-20:j]` = exactly the 20 bars *before* j (matches "20 bars before it"), NaN/`mb>0` guarded, colour strict, body-cover inclusive, ≥1.5×. ✓
3. **Trade set** — `abs(rate/rate_at_cA - 1) > 0.01` → hard abort; `assert DAYS == full 2019‑2020 calendar` prevents silent day loss. ✓ (Denominator is all sessions; if calib used days-with-trades it aborts loudly rather than passing wrongly — fine.)

**XR / XBR**
- Reversal sign reads only o/c of j‑1, j (and the XE engulfing) → known at close j, filled at open j+1. No look-ahead. Colour test `side*(c-o)<0` is green-for-put / red-for-call. ✓
- Loop starts at the entry bar `je` (its close is post-entry), consistent with XB's "first bar after entry"; j‑1 can be the pre-entry decision bar, which the amendment's wording permits (sign completes after entry). Note, not a defect.
- **Arming order is right**: `armed = armed or at_band` sits *after* the BR exit test, so no arm-and-exit on the same bar; `armed` persists, so exit is the first reversal on a strictly later bar. XBR exit minute ≥ XB exit minute + 1 always. ✓
- `at_band` = profit (`side*(c-px_in)>0`) AND outer-band touch (`h>=UP` call / `l<=DN` put), identical expression to the XB trigger; mode "BR" does not take the plain band exit. ✓
- OWN reasons tested first each bar in a chronological loop ⇒ variant exit never later than OWN; same-bar collisions give identical fill. OWN vs book asserted ≤1e‑9. ✓
- Bands: backward rolling on compressed finite closes — no look-ahead, but the 20-bar window **crosses day boundaries** (ddof=0). Prereg doesn't specify an intraday reset, so it's compliant; state the convention in the writeup.

**1.25% bound**
- Day-cluster resample, ratio of sums = trade-weighted mean (matches `mean_diff`), `percentile(bt, 1.25)` = Bonferroni 2.5%/2 for two primaries. Pass flag uses `lb_1_25`, not the 2.5% `lb`. Both year means > 0 required. Flags only on XB/XBR; XE/XBE/XR shown. ✓
- Caveat: 4000 draws ⇒ ~50 points in the 1.25% tail; if the bound lands within ~0.1–0.2 bp of 0, re-draw with more resamples before calling it either way.

Nothing blocking; the two notes (band window convention, tail MC noise) are reporting items.

**RUN**