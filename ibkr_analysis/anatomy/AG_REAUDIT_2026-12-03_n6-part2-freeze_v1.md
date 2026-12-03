A RESULT IS AFFECTED

# Re-Audit of N6 Part 2, the Freeze, and the Forward Code (Antigravity, 3 Dec 2026)

**Scope:** Independent re-audit requested in `PROMPT_2026-12-03_antigravity_n6-reaudit-before-reserved-year_v1.md` (sections 2, 3, and 6): (A) `n6_gate_train2_v1.py` as run for null and gate (commit `8045889`, sha256 `07226ea92d0a9478`); (B) commit `e3c6f68` (sha256 `0b0f61daba2af2de`) and `n6_out/frozen_v1/`; (C) null-run drift (`avg t +0.77`, seed 1005 `+2.57`); (D) forward code (`n6_fwd_prep_train2_v1.py`, `n6_fwd_score_train2_v1.py`, `n6_fwd_daily_train2_v1.sh`); and (Section 3) ruling on whether and how to read the reserved year `2 Dec 2025 - 25 Nov 2026`.

**Rules observed:** No fitting, no reserved-period prices or outcomes opened, forward mode not run, `a17_fwd/` ledgers and `~/mm/gex/` untouched, no existing files edited.

---

## Summary of What Is Affected (Read First)

1. **One published gate number is wrong (BLOCKER A-B1):** `day_permutation_p_after_cost` in `n6_gate_results_v1.json` (reported as `0.0` / "below 0.001 on the after-cost result" in `PLAN §17` and `PROMPT §1`) actually tested the **before-cost** mean because `n6_gate_train2_v1.py` L287–288 subtracts `COST` from **both** sides of the inequality, where `- COST` cancels identically.
   - **Before-cost permutation p (what the code actually computed):** `0.0000` (10,000 draws; `perm_raw` mean `-0.42c`, SD `4.57c` vs `+18.00c`).
   - **True after-cost permutation p (`mean(Y_perm) >= mean(Y_real) - 9c`, testing whether skill above random-day entry beats the 9-cent cost):** **`0.0203`** on the coded day pool (all test days), and **`0.0257`** on counted test days only (excluding the 20 untraded warm-up days).
   - **Effect on the gate verdict:** Gate remains **NO PASS** — and on counted days, it actually missed **both** after-cost significance checks (`p_boot = 0.0842` and `p_perm_after_cost = 0.0257`), rather than passing permutation at `< 0.001`.
2. **Nothing else in the gate, null, or freeze numbers changes:** All 907 gate trades, fold means (`+20.5, -3.1, +2.6, +19.2c` after cost), pooled mean (`+18.0c` before / `+9.0 ± 6.0c` after, `day t = 1.50`, `week t = 1.38`), `p_boot = 0.0842`, `wo2 = +5,197.4c`, R1/R2, null runs, and every frozen artifact in `n6_out/frozen_v1/` are verified clean with zero leakage.
3. **Forward code (`Item D`):** The reserved-period guards in `n6_fwd_prep_train2_v1.py` are airtight (verified by in-memory forward generation + AST check), **but four concrete SHOULD FIX items** (most notably Yahoo's `13:01` bar `m = 781` on early closes creating a 1-minute phantom 15-minute bar) should be patched before enabling nightly forward mode.
4. **Reserved-year recommendation (`Section 3`):** **Option 1 (do not spend `2 Dec 2025 - 25 Nov 2026` on N6 right now; run forward paper after the four forward fixes).** If the owner elects to spend the reserved year anyway, Option 2 as drafted must be tightened in five ways (no pooling of Step 1's `2022-2024` check block or Stage-2 folds into the frozen Stage-1-only model's p-value, fixed after-cost permutation, and real option-quote check).

---

## Section 2A. Audit of `n6_gate_train2_v1.py` (commit `8045889`, sha256 `07226ea92d0a9478`)

*(Line numbers below refer to `n6_gate_train2_v1.py` commit `e3c6f68`; subtract ~3–5 lines for `bak_pre_freeze` where identical.)*

### A-B1. BLOCKER (changes a gate number): Day permutation subtracts `COST` on both sides, cancelling `COST` identically
- **File / lines:** `n6_gate_train2_v1.py` L285–288 (`bak_pre_freeze` L281–284).
- **Code:**
  ```python
  days = np.unique(dt[(dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY)]); mp = dict(zip(days.tolist(), rng.permutation(days).tolist()))
  idx = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(tf), int), tf["date"].map(mp).to_numpy(), tf["tm"].to_numpy()])).to_numpy()
  okk = np.isfinite(idx); tot += float((Y[idx[okk].astype(np.int64), tf["action"].to_numpy()[okk]] - COST).sum())
  hits += tot / len(TT) >= net.mean()
  ```
- **Why this is a bug:** `net.mean()` is `mean(Y_real) - COST`, and `tot / len(TT)` is `mean(Y_perm) - COST`. Comparing `mean(Y_perm) - COST >= mean(Y_real) - COST` is algebraically identical to `mean(Y_perm) >= mean(Y_real)` — `COST` drops out completely.
  - **Direct proof from the scrambled smoke log (`n6_smoke_out/gate_gate_A.log`):** On scrambled noise where `mean_c = +7.23c` and `after_cost_c = -1.77c` (losing money after cost), `weekly_bootstrap_p_after_cost` was properly `0.651`, yet `day_permutation_p_after_cost` came out `0.086` (testing `+7.23c` before cost, not `-1.77c` after cost).
  - **Direct impact on the real gate (10,000 draws on `n6_out/n6_gate_trades_v1.csv` + `ag_n1_dataset.npz`):**

| Permutation pool | `perm_raw` mean (c) | `perm_raw` SD (c) | Coded `p` (before-cost `>= +18.00c`) | True after-cost `p` (`perm_raw >= +9.00c`) |
|---|---:|---:|---:|---:|
| All test days (as coded, incl. 20 warm-up days) | `-0.418` | `4.565` | `0.0000` | **`0.0203`** |
| Counted test days only (`days[20:]`, matching `TT`) | `-0.058` | `4.557` | `0.0001` | **`0.0257`** |

  - The statement *"entries beat random days before cost (`p < 0.001`)"* is true. The statement *"day-permutation p on the after-cost result is below 0.001"* (`PLAN §17` L163, `PROMPT §1` L10, `n6_gate_results_v1.json`) is **false**: true after-cost permutation `p` is `0.0203` (all days) / `0.0257` (counted days only).
- **Exact change (for any future gate or confirmation script):**
  ```python
  days = np.unique(dt[(dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY)])[20:]  # counted sessions only
  ...
  tot += float(Y[idx[okk].astype(np.int64), tf["action"].to_numpy()[okk]].sum())     # NO '- COST' on permuted random days
  hits += tot / len(TT) >= net.mean()                                                # tests (mean(Y_real) - COST) > mean(Y_perm)
  ```
  *(Report both `day_permutation_p_before_cost` and `day_permutation_p_after_cost` separately so timing skill and cost-beating skill are never conflated.)*

### A-N1. NOTE: Stage-2 vs Stage-1-only mismatch between gate folds and the frozen model (relevant to Section 3)
- In `n6_gate_results_v1.json`, Stage 2 was dropped in `2022` and `2023`, fitted in `2024` (where it cut the mean from `+16.78c` to `+11.63c` before cost) and `2025` (where `put_target` had `trees_median = 1` and Stage 2 lifted `2025` from `+17.54c` on 170 trades to `+28.19c` on 182 trades — adding `+1,810` cents, or 22% of the entire 4-year after-cost total, mainly by multiplying Calls by `0.653` vs Puts by `0.802` and tilting into April 2025 puts).
- Meanwhile, the frozen model (`frozen_v1`) dropped Stage 2 for both actions. Across the four gate folds, **Stage 1 alone** (the actual frozen design) averaged `+17.07c` before cost (`+8.07c` after cost) on 887 trades (`+20.5, -3.1, +7.8, +8.5c` after cost by year) — slightly lower overall (`+8.07c` vs `+9.00c`), more balanced between `2024` and `2025`, and cleaner to compare against `frozen_v1`.

### A-N2. Everything else in `n6_gate_train2_v1.py` — VERIFIED CLEAN (no leak, no arithmetic error)
- **Holdout guard (L38):** `H.refuse(dt, "N6 gate")`, `H.keep(dt).all()`, exact key alignment between `ag_n1_dataset.npz` and `ag_n6_inputs.npz`.
- **Fold training cuts & Stage-1 OOF (L55–57, L114–156, L175–182):** `s_tr = SESS[SESS <= f["tr_end"]][:-5]` leaves a 5-session gap before every test year (and conservatively drops 5 sessions at the end of 2020 in Fold 2022). Every standardization, knot, larger-frame tercile, `med`, `cap`, and 4-block purged ridge penalty CV stays strictly inside `m_fit` / `m_tr`. Ridge Gram matrix `Pt.T @ Pt - len(Pt) * np.outer(mu, mu)` and intercept `yb - mu @ beta` are exact. *(Minor note: inner CV scales penalties by `len(PF)` rather than `len(Pt) ≈ 0.75 * len(PF)`, matching Step 1; no leak.)*
- **Stage-2 inputs, target, weights, and `bagged_trees` (L60–111, L159–192):** `stage2_inputs(m_tr)` uses `m_tr` only; `3 * XI[s] + h` matches `n6_inputs_lib.xmkt_columns`; `y2`, `w2` use only held-out OOF `p1 > 0.5`; `stop_blocks` creates four non-overlapping 30-session stop blocks purged 5 sessions each side; `leaf_days` exact bijection verified; both-or-neither drop (`L101–104`) verified.
- **`simulate` under rank-only entry (L195–204):** Chronological sort, `ENTRY_ACTIONS = [1, 5]`, `i < 20` warm-up untraded, strictly prior `<= 60` sessions `days[max(0, i-60):i]`, `su[j] >= thr and su[j] > 0.0`, one position at a time (`tm[rows[j]] >= busy` with entry at `tm + 1` gives zero overlap).
- **Gate stats, weekly bootstrap, `wo2`, R1/R2 (L207–222, L261–305):** Independently recomputed from `n6_gate_trades_v1.csv`: `N = 907`, `mean_before = +18.00c`, `mean_after = +9.00c`, day `t = 1.495 (SE 6.02c)`, week `t = 1.379 (SE 6.52c)`, `total_after = +8,160.1c`, `wo2 = +5,197.4c`, top 10 days = `+8,310.3c (101.8%)`. Rademacher weekly wild bootstrap (`p_boot = 0.0842`) and paired weekly R1 bootstrap (`p_r1 = 0.0037`) + R2 (with cents condition) are algebraically exact.

---

## Section 2B. Audit of Commit `e3c6f68` (`0b0f61daba2af2de`) and `n6_out/frozen_v1/` — **CLEAN**

1. **Exact diff `8045889..e3c6f68` (`diff -u n6_gate_train2_v1.py.bak_pre_freeze n6_gate_train2_v1.py`):**
   - Verified `bak_pre_freeze` sha256 = `07226ea92d0a947871a38dd3272a39f696cb22a08b86de4147af5b7452e28c80` and current `n6_gate_train2_v1.py` sha256 = `0b0f61daba2af2de75d6847ac6ed81bf47da2e9514656d7ddf46e788d853bd94`.
   - The only changes outside `elif STAGE == "final":` (L309–324) are adding `import hashlib, pickle`, attaching `.models` (L110), `.params` (L155), recording `stage2_inputs.params` using the exact same `q` and `sd` values (L161–172), and attaching `.pred1/.pred2/.s2params/.med/.cap/.m_tr` on `final` (L190).
   - **Confirmed:** None of these edits touches any calculation, array, or RNG state in `null` or `gate`; it is mathematically impossible for them to alter a single bit of `null` or `gate`.
2. **Independent verification of `n6_out/frozen_v1/` (read-only permissions `dr-xr-xr-x`, files `-r--r--r--`):**
   - Files present: `MANIFEST.json`, `params.pkl`, `reference_predictions.npz` (zero `s2_*.txt` files, matching `stage2_models == []`).
   - Recomputed SHA-256 of `params.pkl` (`113f2171...506bb7`), `reference_predictions.npz` (`0171b5ab...44631e08`), `_script` (`0b0f61da...853bd94`), and `_all` (`357a0660ee412bc8ba96049295c71e1e7b894bbc2a1b0a32e30ef0e8d47bdac2`): **exact match to `MANIFEST.json`**.
   - `params.pkl`: `train_rows = 423,648` (`1,471` sessions × 4 symbols × 72 decisions), `train_last_date = 20251112` (confirmed `SESS[SESS <= 20251119][:-5]` drops `2025-11-13, 14, 17, 18, 19`, leaving zero reserved or margin rows), `arm = "A"`, `penalties = [423648.0, 42364800.0]` (`1xN, 100xN`), `beta.shape = (898, 8)`, `entry_actions = [1, 5]`, `cents_hurdle = False`, `stage2_models = []`.
   - `reference_predictions.npz`: `360` SPY rows on `[20251113, 20251114, 20251117, 20251118, 20251119]` (`H.refuse` passes, `H.keep.all()` True), `max |final_units - stage1_units| = 0.0`.

---

## Section 2C. Null-Run Drift Diagnosis (`avg t +0.77`, seed 1005 `+2.57`) — **NOT A CONCERN**

To determine whether `+0.77` reflects a structural bias in `simulate()` / `shuffled_outcomes()` or simple sampling noise, I reconstructed the five exact shuffled datasets (seeds `1001..1005`, no fitting) and ran a 200-trial null Monte Carlo of `simulate()` on day-shuffled, side-flipped 2024 SPY outcomes using persistent AR(1) (`rho = 0.85`, side-tilted) independent scores:

| Seed | Shuffled 2024 SPY `call_t` / `put_t` (c) | Null action share (C / P) | Expected drift from side share (c) | Observed null mean (c) | Observed `t` |
|---:|---|---|---:|---:|---:|
| 1001 | `-0.59` / `+2.65` | 90.9% / 9.1% | `-0.29` | `+7.08` | `+1.16` |
| 1002 | `+1.80` / `-0.22` | 1.1% / 98.9% | `-0.19` | `-0.92` | `-0.16` |
| 1003 | `+2.83` / `-0.54` | 81.2% / 18.8% | `+2.20` | `+0.62` | `+0.12` |
| 1004 | `+0.97` / `-2.02` | 98.5% / 1.5% | `+0.92` | `+1.14` | `+0.17` |
| 1005 | `-0.84` / `+1.56` | 53.4% / 46.6% | `+0.28` | `+13.31` | `+2.57` |
| **Mean** | — | — | **`+0.58c` (`~+0.10 SE`)** | **`+4.25c`** | **`+0.77`** |

- **200-trial AR(1) Monte Carlo of `simulate()` on shuffled 2024 SPY:** `mean_t = +0.006 ± 0.073`, `sd_t = 1.027`, `mean_c = +0.28c`, `frac(|t| > 2.5) = 2.0%`.
- **Verdict:** There is **no structural positive bias** in `simulate()`, `cr1_t()`, or target hold-time selection (winning targets actually hold *longer* than losing targets: `31.0m vs 20.7m` calls, `25.4m vs 18.4m` puts, so `busy` does not favor winning days). Unconditional drift in the shuffled 2024 outcomes accounts for only `+0.58c` (`~+0.10 SE`), and the remaining `+0.67 SE` is ordinary 5-draw noise driven by one tail draw (seed 1005 `+2.57`, whose expected drift was `+0.28c`; the other four seeds average `+0.32`).
- **Bonus check on real gate drift:** Across the real 907 gate trades, the unconditional mean of random days at the same actions and minutes is **`-0.06c` to `-0.42c`** (essentially zero, slightly negative). Thus the gate's `+18.0c` before cost (`+9.0c` after cost) is **not** carried by unconditional drift — and `PLAN §17` L175's remark that null drift explains part of every before-cost figure is actually conservative rather than masking a problem.

---

## Section 2D. Audit of the Forward Code (`n6_fwd_prep_train2_v1.py`, `n6_fwd_score_train2_v1.py`, `n6_fwd_daily_train2_v1.sh`)

### Reserved-Period Safety of `n6_fwd_prep_train2_v1.py` — **VERIFIED SAFE**
Because `N6F_PARITY=1` does not execute the `if not parity:` branches (L29–39, L44–46, L55–56), I dry-executed all string replacements for `parity=False` in memory against `ag_n1_prep_symbol_train2_v1.py` and parsed the resulting AST (`37,885` bytes):
- Every `rep()` matched exactly once and the generated code compiled cleanly.
- L19 asserts `start >= "2026-12-03"`.
- Generated L616 restricts `target_days` to `"2026-12-03" <= d < CUTOFF_ALLOWED`; L646–647 asserts `dec_dt.min() >= 20261203` and zero rows in `20251120..20261202` or `20210101..20211231`.
- Generated L652–653 sets `keep_rth = rth_dt_int >= 20261203` and asserts zero bars in `20251120..20261202` are written to `X1m`/`X5m`.
- `n6_fwd_score_train2_v1.py` L108 independently asserts `int(dt.min()) >= 20261203` and only extracts features at `want = dt * 1000 + tm`. Nothing from `2025-11-20..2026-12-02` (or `2021`) is ever computed as a decision/outcome, written to disk, or printed to stdout.

### Concrete Forward-Path Gaps That Parity Cannot See (Fix Before Enabling Forward Mode)

#### D-S1. SHOULD FIX: Yahoo early-close `13:01` (`m = 781`) bar creates a 1-minute phantom 15-minute bar
- **Evidence:** All 1,759 moomoo SPY days in `2018-11..2025-11` (including early closes like `2024-11-29` and `2024-12-24`) have `390` bars (`min_bars = 390`). In `a17_fwd/yahoo_SPY_1m.parquet`, Black Friday `2026-11-27` has `197` bars with `min_m = 571, max_m = 781` (because `ag_a17_fetch_bars` adds `+1 min` to Yahoo's `13:00` bar timestamp).
- **Effect:** In `ag_n1_prep_symbol`, `b15 = (m - 571) // 15` maps `m = 781` to a **1-minute phantom `b15 = 14` bar** (`high - low ≈ 0`), which enters `m15_atr` (14-bar mean) and `m15_sum19`/`m15_sq19` (`b15p`, `dist_sup15`, `dist_res15` — three of the 20 Stage-1 inputs!) for the first ~3.5 hours of the following session (`2026-11-30`, and again on `2026-12-28` after Christmas Eve `2026-12-24`, right at the end of warm-up).
- **Exact change:** On listed NYSE 13:00 early closes (`EARLY_CLOSE = {"2026-11-27", "2026-12-24", "2027-11-26"}`), drop `m > 780` in BOTH `n6_fwd_prep_train2_v1.py` (inside the L38 replacement) and `n6_fwd_score_train2_v1.py` (inside `spy_bars`, L58–59):
  ```python
  EARLY_CLOSE = {"2026-11-27", "2026-12-24", "2027-11-26"}
  raw = raw[~(raw["date"].isin(EARLY_CLOSE) & (raw["m"] > 780))]
  ```

#### D-S2. SHOULD FIX: Prevent single-minute cross-vendor splice on `2026-11-20..2026-11-25`
- **File / lines:** `n6_fwd_prep_train2_v1.py` L38 and `n6_fwd_score_train2_v1.py` L58.
- **Issue:** `yahoo_SPY_1m.parquet` stores `2026-11-20, 23, 24, 25`. Filtering `raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")]` leaves Yahoo bars for those four days in `raw`; if moomoo lacked even one minute on `2026-11-20..25`, `drop_duplicates` would splice a Yahoo bar inside a moomoo session.
- **Exact change (both files):**
  ```python
  raw = raw[(~raw["_y"] & (raw["date"] <= "2026-11-25")) | (raw["_y"] & (raw["date"] > "2026-11-25"))].copy()
  ```

#### D-S3. SHOULD FIX: Filter `n >= 180` before `L.stage1_new(rth)` in `n6_fwd_score_train2_v1.py`
- **File / lines:** `n6_fwd_score_train2_v1.py` L59 & L66.
- **Issue:** `ag_n1_prep_symbol` drops any `< 180`-bar day from `rth` before computing indicators, whereas `spy_bars()` does not filter `n >= 180` before `L.stage1_new(rth)` (only at L74 for `db`). If a `< 180`-bar partial day ever entered `yahoo_SPY_1m.parquet` or `moomoo 2025-12..2026-11`, it would insert a sparse row into the 20-session `s_vol_tod5m` rolling median grid (`n6_inputs_lib.py` L66–67).
- **Exact change (end of `spy_bars`, L59):**
  ```python
  rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True).drop(columns=["time_key", "_y"])
  nb = rth.groupby("date")["m"].size()
  return rth[rth["date"].isin(nb.index[nb >= 180])].reset_index(drop=True)
  ```
  *(Parity unchanged: moomoo SPY 2018–2025 has 0 days with `< 180` bars.)*

#### D-S4. SHOULD FIX: Complete manifest hash verification and atomic ledger writes
- **File / lines:** `n6_fwd_score_train2_v1.py` L25, L112, L125–126.
- **Issue 1 (L25):** Recompute `_all` from `{k: v for k, v in man.items() if k != "_all"}` before asserting `== FREEZE`, so tampering with `MANIFEST.json` cannot slip past.
- **Issue 2 (L112, L125–126):** Write each `scores/%d.npz` and CSV via a temporary file + `os.replace` so an interrupted nightly job cannot leave a truncated `.npz` that breaks every future run.

#### D-N1. NOTE on immutability ("never rescored") — **CONFIRMED RIGHT**
- Leaving stored `scores/YYYYMMDD.npz` immutable (`if int(x) not in done`) is **correct by design**. `ag_a17_fetch_bars` already rejects incomplete sessions (`< 380` bars or `max_m < 958` except `EARLY_CLOSE`) and never overwrites stored days. If a vendor error ever required a manual historical fix, it should be a logged manual intervention, never silent nightly rescoring.

#### D-N2. NOTE on Yahoo volume, VIX, warm-up, and cron ordering — **VERIFIED CLEAN**
- **Yahoo volume (`s_vol_tod5m`):** `yahoo_vol_scale.json` has `vol_scale = 0.999998`, `open_factor = 0.184`, `block_mult = 40.0` (1,559 common bars). During warm-up (`Dec 3–22`), the 20-day median transitions smoothly from moomoo to Yahoo; by session 21 (first counted trade, early Jan 2027), all 20 prior sessions are pure Yahoo.
- **VIX (`a17_fwd/VIX_History_fwd.csv`):** Verified `9,328` rows, `0` parse errors (`%m/%d/%Y`), `1990-01-02..2026-12-01`. Moreover, the frozen chart-only model does **not** use VIX at all (L69–71 never read `ctx[:, 43]` or `ctx[:, 44]`); `n6_fwd_prep` only loads it because `ag_n1_prep_symbol` builds the full `Xctx`.
- **Warm-up rule (L116–124):** First 20 forward sessions scored and untraded; session 21+ uses `0.98` quantile over strictly prior `<= 60` forward sessions (`days[max(0, i-60):i]`), matching `simulate()` identically. Variable decision counts on early closes (`~38` on `2026-12-24`) are handled cleanly by `np.concatenate`.
- **`n6_fwd_daily_train2_v1.sh`:** Schedule strictly **after** `a17_fwd`'s nightly bar fetch finishes (15+ minutes later or chained on its exit). Before `2026-12-03` closes, `n6_fwd_prep` exits cleanly via `assert len(dec_dt) > 0` and `daily.sh` logs `"PREP FAILED or no forward day yet"` without writing any ledger.
- **`reload` & `parity` self-tests:** Both verified in `n6_fwd/n6_fwd_parity_results_v1.json` (`576` rows, `0.0` max diff across all 20 inputs, volatility unit, 8 outcomes, exit minutes, and `360` reference predictions).

---

## Section 3. Ruling on the Reserved Year (`2 Dec 2025 - 25 Nov 2026`)

### My Recommendation: **Option 1 (No read now — keep the reserved year protected; run forward paper)**

1. **The pre-registered gate failed — and is weaker than first thought.** With the permutation bug fixed, N6 missed `p_boot <= 0.025` (`0.0842`) AND sits right on or over `0.025` for after-cost permutation (`0.0203` all days / `0.0257` counted days). The frozen model is Stage 1 alone (`+8.07c` after cost across 2022–2025, `+6.4c` on 2022–2024, 102% carried by 10 volatile days) and has not been validated against real option spreads on volatile days.
2. **Option 2 as drafted has a real statistical flaw (double-counting + model mismatch).** Pooling `2022–2025` gate trades with the reserved year into a single `p <= 0.025` bootstrap after seeing the gate miss at `p = 0.084` inflates false positives in three ways:
   - `2022–2024` was Step 1's check block (where Arm A was selected over Arm B and rank-only entry was motivated).
   - Folds `2024–2025` in `n6_gate_trades_v1.csv` used Stage 2 (which added `+1,810c` in 2025 via a 1-tree put tilt), whereas `frozen_v1` has **no Stage 2**.
   - Conditioning on an existing `+8,160c` cushion lets a mediocre/lucky reserved year pull the pooled p-value below `0.025`.
3. **Opportunity cost:** `2 Dec 2025 - 25 Nov 2026` is the **only** recent confirmation year left. Spending it on a design that missed its gate — and that even at `+9c` after cost does not meet the owner's capital-growth goal — leaves zero recent confirmation data for stronger candidates (next-day option models, new non-chart inputs, or reversal rules). Running forward paper from `3 Dec 2026` (after D-S1..D-S4) keeps N6 alive at zero cost to the reserved year.

### If the Owner Explicitly Chooses to Spend the Reserved Year on N6 Anyway (Hardened Rule — Required Changes Before Any Read)

If the owner prefers to settle N6 now rather than wait a year on forward paper, **do not use Option 2 as drafted**. Replace it with **Option 3 (reserved year judged alone)**, or at minimum a strictly cleaned **Modified Option 2** with all five conditions fixed beforehand:
1. **No pooling of Step 1's `2022–2024` block or Stage-2 folds:** If any pooling is allowed at all, pool **only** the two post-Step-1 unseen stretches of the **same Stage-1-only design** (`2025 Stage-1-alone`, 170 trades, `+8.54c` after cost + `Dec 2025 – Nov 2026 frozen`, ~230 trades ≈ 400 trades total). Never pool `2022–2024` or the Stage-2 2025 trades.
2. **Reserved-year standalone bar (all required):** (a) reserved year alone positive after cost (`> 0c` on SPY moves) AND positive after cost without its 2 best days; (b) `>= 60` counted trades in the reserved year; (c) R1 (`p <= 0.05`, strongest 5% `> 0c`) and R2 (strongest 2% `> 0` in units and cents, `>= band_80_95 - 10`) pass on the reserved year alone.
3. **Significance bar (fixed permutation):** Pooled (Stage-1-only `2025 + reserved year`) — or reserved year alone under Option 3 — passes **both** weekly after-cost bootstrap `p <= 0.025` **and** the **fixed** counted-day after-cost permutation `p <= 0.025` (`mean(Y_perm) >= mean(Y_real) - COST`, no `- COST` on `Y_perm`).
4. **Real option quote check (`PLAN §6`):** Reprice the reserved-year trades on recorded 1DTE SPY option bid/ask quotes beside SPY cents, and require positive net return on actual option fills before any real-money step (flat `9c` undercharges volatile days, which is where N6 earns its money).
5. **Hard closure:** One read; if it fails, N6 is closed permanently with no parameter or entry tweak.

### Confirmation Dataset Build Requirements (Before Any Reserved-Year Read)
In addition to `SPEC_2026-12-03_confirmation-dataset-dec2025-nov2026_DRAFT_v1.md` and my three earlier additions (2026 daily files if ever needed, zero back-fill in any other-market builder, 200-row no-hindsight test with `0` mismatches on every input used):
1. **Strict vendor isolation (`moomoo` only through `25 Nov 2026`):** Assert zero Yahoo bars enter the confirmation dataset (`~/mm/in/moomoo/1m/SPY/*.parquet` only, `date <= "2026-11-25"`). Since `frozen_v1` is Stage 1 alone, only SPY bars are needed for the 20 inputs (no other-market store required unless building a shared multi-model confirmation file).
2. **Early-close and bar-count check:** Verify bar counts per session across `2 Dec 2025 - 25 Nov 2026` (no `< 180`-bar days; if any early close is unpadded, drop `m > 780` so no 1-minute phantom `b15` bar is created).
3. **Separate builder and auditor; two-file split:** Outcomes (`Y_moves`, `Y_exm`, `mv_15m`) written to a separate `chmod 000` folder with SHA-256 logged and zero outcome summary printed; builder reproduces `ag_n1_dataset.npz` (`c6ec53c8b21172f1`) and the last 20 development sessions (`0.0` max diff) under the old cutoff; audited before the single read script runs with `HOLDOUT_READ=1`.
