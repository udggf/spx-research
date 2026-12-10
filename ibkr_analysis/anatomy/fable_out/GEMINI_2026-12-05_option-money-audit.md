### BLOCKING

1. **Missing-exit fallback drops total-loss trades and uses the wrong entry price**
   - **Lines:** `om_build_train2_v1.py:49-55`, `om_test_train2_v1.py:24-28,72`
   - **What goes wrong:** `pin` (the actual entry trade in minute `m`) is never saved. `om_test` guesses whether a fill happened via `has_entry = np.isfinite(Y[:, :, k0:k0 + 5]).any(2)`. Example: at `m = 885`, a call fills at `pin = $0.20`, SPY drops $3, and the call goes worthless with no trade in any exit window (`5, 15, 60, eod`). All five `r_C*` values are `NaN`, so `has_entry` is `False`; the `-115%` loss is never booked at intrinsic value and `trade()` skips it as "no fill". Even when one horizon did trade (`has_entry == True`), the fallback books `(iv - prem_c - 0.03) / prem_c` using pre-decision `prem_c` (`m-3..m-1`) instead of actual entry `pin` (minute `m`), and `at_5c` also divides by `prem_c` instead of `pin`.
   - **Exact fix:** In `om_build_train2_v1.py`, save `pin_c = last("C", i, m, m)` and `pin_p = last("P", i, m, m)` in `base`. In `om_test_train2_v1.py`, load them into `PIN`, set `has_entry = np.isfinite(PIN[:, :, k]) & (PIN[:, :, k] > 0)`, fill missing exits with `(iv - PIN[:, :, k] - 0.03) / PIN[:, :, k]`, and pass `PIN[d, j, k]` into `trade()` for `at_5c`.

2. **Look-ahead filter on post-decision entry price `pin >= 0.05`**
   - **Line:** `om_build_train2_v1.py:55`
   - **What goes wrong:** `scores()` decides eligibility using pre-decision `PR >= 0.05`, but `om_build` sets `r = np.nan` whenever future entry `pin < 0.05`. Example: at decision `m`, `prem_c = $0.06` so the model triggers a buy; in minute `m` (after decision), SPY moves against the call and it fills at `pin = $0.04` (where the 3c cost is 75% of premium). Because `r` is `NaN`, `trade()` drops it as "no fill", while keeping trades where price moved up to `$0.08`.
   - **Exact fix:** In `om_build_train2_v1.py:55`, change `pin >= 0.05` to `pin > 0`, and filter eligibility only on pre-decision `PR >= 0.05` in `om_test_train2_v1.py:56`.

3. **`EXIT` is 1 minute early for non-EOD plans (overlapping trades, wrong SPY exit price, wrong `hold`)**
   - **Lines:** `om_test_train2_v1.py:23,27,36,63,66`
   - **What goes wrong:** Option bars carry minute START labels. For decision `m = 590` (09:50) and `h = 5`, entry bar `590` ends at `591` (09:51) and exit bar `595` ends at `596` (09:56). Setting `EXIT = MIN + h = 595` (instead of `596`) causes three errors:
     1. `free = 595` with `if MIN[j] < free: continue` opens a new trade at `m = 595` (entry bar `595`, `09:55–09:56`) while the first trade is still open and exiting in bar `595`.
     2. Intrinsic-value exit reads `CM[:, 595 - 571]` (SPY at 09:55, 1 minute before exit bar `595` ends; `eod` uses `955` = 15:55 matching bar `954`).
     3. At `m = 894`, `h = 60` and `eod` are the exact same trade (exit bar `954`), yet `hold = EXIT - MIN` is `60` for `h = 60` and `61` for `eod`.
   - **Exact fix:** On line 23, change `MIN + h` to `MIN + h + 1` inside `np.where(MIN + h <= 954, MIN + h + 1, 9999)`. On line 36, compute `hold` as `EXIT[:, k] - (MIN + 1)`. With `EXIT` equal to the exit close minute (`596`), `free = EXIT[j, k]` lets the next trade enter in bar `596` (`09:56–09:57`), after the prior trade closed.

4. **Negative slice `cm[j - 30:j + 1]` sets `cheap = 0.0` every day from 09:50 to 10:00**
   - **Line:** `om_build_train2_v1.py:46`
   - **What goes wrong:** For `m = 590..600`, `j = m - 571 = 19..29`, so `j - 30` is `-11..-1`. In NumPy, `cm[-11:20]` wraps `-11` to `379` and returns an empty slice `cm[379:20]`, making `rv = 0.0` and `cheap = 0.0` for all 11 minutes `09:50–10:00` every day (including training minutes `590, 595, 600`).
   - **Exact fix:** Replace `r5 = cm[j - 30:j + 1]; rv = np.sqrt(np.nansum(np.diff(r5) ** 2))` with:
     `r5 = cm[max(j - 30, 0):j + 1]; dr = np.diff(r5); nd = int(np.isfinite(dr).sum()); rv = np.sqrt(np.nansum(dr ** 2) * (30 / nd)) if nd >= 15 else np.nan` (or set `cheap = np.nan` when `j < 30`).

5. **Whole-day median strike filter uses future SPY prices and drops ATM strikes on big move days**
   - **Lines:** `om_build_train2_v1.py:31,41`
   - **What goes wrong:** `S0 = np.nanmedian(cm)` peeks at the full day's SPY prices and keeps only strikes within `±3%` of `S0`. On a big trend day (e.g., 9 Apr 2025, when SPY moved ~10% from ~$500 to ~$548, `S0 ≈ $515`), all strikes above `~$530` are deleted; in the afternoon with SPY at `$545`, `sorted(ks, key=lambda x: abs(x - s0))[:4]` has no distance cap and picks a `$530` strike ($15 away) as "nearest to SPY".
   - **Exact fix:** Remove `S0 = np.nanmedian(cm); g = g[(g["k"] > S0 * 0.97) & (g["k"] < S0 * 1.03)]`, and keep all strikes in `g` (optionally skip strikes with `abs(k - s0) > 2.0` inside the `for k in ...` loop).

6. **`b0_rsi15` is not centred or checked before put sign-flip `z * G["m15"]`**
   - **Lines:** `om_add_train2_v1.py:15`, `om_test_train2_v1.py:37`
   - **What goes wrong:** `om_build` explicitly centres `rsi6 = rsi - 50`, but `om_add` copies `b0_rsi15` from `feat_SPY.parquet` without `- 50` or a check. If `b0_rsi15` is stored on `0..100`, `z * G["m15"]` turns puts into `-100..0` and calls into `0..100` (e.g., `RSI = 70` becomes `-70` for a put instead of `-20`), breaking put/call symmetry and leaking call vs. put via the sign of `m15`.
   - **Exact fix:** In `om_add_train2_v1.py:15`, subtract `50` if `b0_rsi15` is on `0..100`, and add `assert abs(R["m15"].mean()) < 15 and R["m15"].min() < 0 < R["m15"].max()`.

7. **`real` permission check ignores whether `noise` failed and `planted` passed**
   - **Line:** `om_test_train2_v1.py:15-16`
   - **What goes wrong:** `MODE == "real"` only asserts that `om_noise.json` and `om_planted.json` match `SHA`. If a leak makes `noise` pass (`pass == True`) or a bug makes `planted` fail (`pass == False`), `real` still runs, deletes `OM_RUN_ALLOWED`, and burns the one-shot real run. Deleting `OM_RUN_ALLOWED` before loading/validating `om_v2.parquet` (line 17) also burns the token on a file/date crash.
   - **Exact fix:** Check `assert not json.load(open(os.path.join(OUT, "om_noise.json")))["pass"]` and `assert json.load(open(os.path.join(OUT, "om_planted.json")))["pass"]`, and move `os.remove(os.path.join(OUT, "OM_RUN_ALLOWED"))` to after line 17's parquet load and date assertion.

---

### MINOR

8. **Permutation test runs 1 seed against `seed_median` instead of the 5-seed ensemble `o["mean"]`**
   - **Lines:** `om_test_train2_v1.py:83-84`
   - **What goes wrong:** The primary result is the 5-seed average (`o["mean"]`), but each permutation fits only seed `[0]` and compares against `o["seed_median"]`. Example: if the 5-seed average is `+3.1%`, `seed_median` is `+3.6%`, and the 95th percentile of 1-seed permutations is `+3.4%`, the test passes even though the primary 5-seed result did not beat the null.
   - **Exact fix:** Run all 5 seeds per permutation (`scores(ys, (2024, 2025), range(5))` with `lambda P: P.mean(0)`) and compare against `o["mean"]` (or, if keeping 1 seed for speed, compare against `min(o["mean"], o["seed_median"])`).

9. **Shuffled training includes all-NaN afternoon rows on half-days**
   - **Lines:** `om_test_train2_v1.py:40-42,52`
   - **What goes wrong:** On a half-day (closing 13:00), `G` is `NaN` for `13:01–15:00`. When `shuffled(Y)` places a full day's returns onto that half-day, `ok = np.isfinite(t)` is `True` for `13:01–15:00`, training the shuffled tree on rows whose only non-NaN input is `hold`.
   - **Exact fix:** On line 52, change `ok = np.isfinite(t)` to `ok = np.isfinite(t) & np.isfinite(f[:, 0])`.