**Real problems**

1. **De-cluster off-by-one** — `if (m-1)*60 < free: continue` tests the *minute start*, not the trigger second, so the blackout is 600–660 s (11 minutes for any trigger not at :00) and whole minutes that are partly free are skipped. Also `free = s_tr + 600` is set only after a fill, but the prereg blocks after a *trigger*. Fix: locate `s_tr` first, then `if s_tr < free: continue`, and set `free = s_tr + 600` at the trigger (before the 5 s fill test).

2. **MINUTE arm conditioned on post-trigger info** — `if t0 is None: continue` drops the setup before `mo` is computed, so MINUTE is measured only on setups where SECOND filled within 5 s. That is not "the same armed setups" and biases the headline SECOND-vs-MINUTE gap. Fix: when `conf`, compute/record the m-horizons (entry `O0[i, m-571+1]`, `t0 = m*60`) even if SECOND has no fill; emit the event with NaN s-horizons.

3. **`at()` has no freshness bound** — `searchsorted(...)-1` returns the last price arbitrarily far before `t`, and can return the entry second itself. Missing/sparse seconds then silently become 0 bp or short horizons, pulling every mean toward zero on a screen whose effect size is 1–2 bp. Fix: return NaN unless `t - sod[k] <= 2` (and require `sod[k] > t0` for outcome horizons); same guard for the `pre5` denominator.

4. **Year restriction not enforced** — `DAYS = [d for d in ALLD if TRAIN(d) and ...]` never states 2019–2020; `TRAIN` is the engine's train set, and `st()` splits at `di < 20200101` assuming exactly those two years. Prereg forbids reading 2021/2022-2025. Fix: add `and 20190101 <= d <= 20201231` (and assert it).

5. **No timezone handling in `load_sec`** — `sod` is built from `x["ts"].dt.hour/minute/second`; Alpaca SIP timestamps are UTC. If `ts` is UTC (or UTC-aware), `m = sod//60+1` is off by 4–5 h and every second is mis-mapped or dropped. Fix: `ts.dt.tz_convert("America/New_York")` (or assert the column is already NY-local) before computing `sod`.

6. **`st()` short-sample path breaks the decision line** — `if len(x) < 20: return {"n": ...}` omits `mean`/`lb`, so `s["mean"]`/`s["lb"]` raise; `pairs` also crashes on `len(dd) == 0` (`integers(0,0,...)`, `dd.mean()` NaN). Fix: always return the keys (NaN when unusable) and skip/NaN the paired block when `len(dd) < 2`; make `worth_taking_further` False on any missing field.

7. **Prereg output missing** — "the share of means above 4 bp" is never computed. Fix: add the share of per-day means > 4 bp for SECOND (and MINUTE) to `out`.

FIX FIRST