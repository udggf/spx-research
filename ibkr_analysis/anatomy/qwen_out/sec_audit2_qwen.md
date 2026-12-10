**Fixes — verified**

- **De-cluster (Q1):** `free = s_tr + 600`, tested on `s_tr`, per side, not reset by suppressed setups; no-fill triggers still block. Correct.
- **MINUTE kept (Q2):** `mo` computed from `conf` + next-bar open regardless of `t0`; `so` NaN when no fill; gate counts `s300.notna()`. Correct.
- **Stale prices (Q3):** `at()` rejects >30 s old and `sod[k] <= after`; horizons strictly after entry. `entry_after` = first priced second > trigger, ≤5 s. Correct.
- **Years (Q4), tz (Q5):** filter + min/max assert; `dt.tz` string assert (naive → fails). Correct.
- **Short samples (Q6/K3):** `st` <20 → NaN, pairs <2 → NaN, short day encoded `nstray + 1e9` and decoded by `%`/`//`. Correct (1000 s is a loose threshold, but the 30 s staleness rule covers the rest).
- **4 bp (Q7):** share of per-day means >4 bp. Matches the amendment.
- **Kimi zones/unrounded:** window slice `m-5-571 : m-571` = minutes m-5..m-1; `level_score(m-6, …, ext_before=m-5)` → dayext uses bars ≤ m-6, zones frozen strictly before the window; comparisons on raw floats. Correct.

**Stretch (Amendment 1) — index/causality clean**

- 5m: `c5=C[:,4::5]` ends at 575+5q ⇒ `q=(m-1-575)//5` ✓ (m=581→q=1, 09:35–09:40).
- 15m: ends 585+15q ⇒ `(m-1-585)//15` ✓; for m≤585 floor gives **−1**, not 0 — falls to prior day's last candle, as intended.
- 60m: `E60-571 = [59,119,179,239,299,359,389]` ✓; `sum(E60<=m-1)-1` ✓ (m=631→q=0; m=577→q=−1).
- `k=i*n+q`, q=−1 → previous day; `ks>=0` guard prevents negative-index wrap on day 0; back-skip is backward-only, bounded by n. Rolling mid/sd over observed candles in row-major time order = causal, no future rows touched. Max q at m=945: 73/23/5 < 78/26/7. No look-ahead, no off-by-one.

**Remaining defects**

1. **Crash on the expected outcome:** if no event survives, `E` is an empty DataFrame and `E["s300"]` raises KeyError *before* the JSON is written — the "fewer than 300, stop" branch the prereg anticipates never gets reported. Guard `len(E)==0` first.
2. **NaN z silently labelled not-stretched:** early-sample events (20-candle warm-up on 5m/15m/60m, missing candles) land in the "not stretched" bucket, contaminating the shown split. Emit a third `z_unknown` bucket or report its share.
3. Notes, not blockers: the 60m series mixes the 15:30–16:00 half-hour with full hours and drops the 12:30–13:00 stub on early closes; `st()`'s <20 dict omits `days`; the 1e-4 scale shared by `O0/H0/L0/C0` and the second bars is assumed (200 = 2 c) — a one-line median-ratio assert would make it explicit.

Items 1–2 are two lines each; 1 can destroy a full two-year run.

FIX FIRST