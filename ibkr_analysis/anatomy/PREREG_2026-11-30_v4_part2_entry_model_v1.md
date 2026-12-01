# Pre-Registration: `v4` Part 2 — Small Entry-Timing Model (`0.60 AUC` Gate Before Money Test)

- **Filed:** `2026-11-30 22:46 AEST` (strictly BEFORE fitting or scoring any `v4` entry model)
- **Script:** `D:\0dte\ibkr_analysis\anatomy\ag_v4_part2_entry_model_v1.py`

## 1. Objective & Strict Non-Reuse Rules
Learn what separates the owner's **entry minutes (`enter = 1`)** from **watched flat minutes (`wait = 0`)** — both overall and inside his best setup conditions (`Calls 10:00–11:00 NY` and `Puts in bottom 1/3 of day's range`) — using **only small tabular models** (`L2 Logistic Regression` and `Shallow NumpyGBDT`, `max_depth = 2`).
- **Zero reuse of spent `v3` TEST days:** None of the `37` owner trading days `>= 2025-10-13` are used in validation or money scoring.
- **Owner's `0.60 AUC` Gate (23 Nov, `BRIEF` §2):** **Out-of-sample Entry-Timing `AUC >= 0.60` is strictly required BEFORE running any money test on Pool D.** If held-out `AUC < 0.60`, we STOP and do NOT run a Pool D money test.

## 2. Label Construction & Chronological Splits (Local Only, Zero Rows Printed)
1. **Pre-cutoff Real US-Hours Dataset (`< 2025-10-13`, `84` trading days, `533` entries):**
   - `enter = 1`: Owner's real US-hours entries (`m >= 575`, `< 2025-10-13`).
   - `wait = 0`: Exact pre-entry flat minutes (`e - k` for `k in {5, 10, 15, 20, 25, 30}` not overlapping any open hold `[m, exm)` and `>= 4` min from any entry, identical to `ag_m2_stage2_laptop_v1.py`) PLUS flat 5-min session grid points between the owner's first and last action of that day (`>= 5` min away from any entry and not inside an open hold) so post-first-trade pauses (`W3`) are represented too.
   - **Chronological 70/30 Day Split:** First `59` days = `REAL_TR`; **last `25` pre-cutoff days = `REAL_VAL` (clean chronological out-of-sample real-money timing test)**.
2. **Playback Dataset (`47` clean charts after `BRIEF` §A exclusions: drop `excluded`, `p008`, `watched < 15`, `practice`, `exit_m == m`):**
   - `enter = 1`: Usable Playback entries (`m < 945`, `~117` entries).
   - `wait = 0`: Sampled every 3 minutes along `[t0 + 2, t0 + watched]` while flat (`not inside [m, exit_m)` and `>= 3` min from any entry).
   - **Chronological 70/30 Chart Split:** First `33` played charts (by play timestamp / `mid`) = `PB_TR`; **last `14` played charts = `PB_VAL`**.

## 3. Compact Causal Feature Set (`<= t - 1`, `24` Features, Zero `3YI29` Indicators)
Built strictly from closed 1m bars `<= t - 1` (`spy_1m_clean_2016_2026.parquet`):
- **Fast Momentum & Candle Shape (`S1`, `7` feats):** `ret_1m`, `ret_3m`, `ret_5m`, `ret_15m`, `ret_30m` (all normalized by `ATR20_1m`), `1m` signed body/range, `1m` signed rejection wick/range, `1m` volume surge (`vol / med20_vol`).
- **Intraday Location & Time (`S3, S4, W5, W8`, `6` feats):** `pos_in_day_range` (`[0, 1]`), `dist_vwap / ATR5m`, `day_range / ATR20_daily`, indicator `is_10_11` (`10:00–11:00`), `sin/cos` of RTH minute.
- **Multi-TF Structure & Guardrails (`Chart-21` / `Sharp`, `9` feats):** `1m` & `5m` Bollinger-band position (`[-1.5, +1.5]`), `5m` 20-bar midline hold/reject balance, `5m` 3-bar BB delta, `45m` sideways-box compression ratio (`range_45m / ATR5m`), `30m` midline slope, forming `1h / 4h / D` body-to-range ratios, and `D/4h` outside-band stretch flag.

## 4. Models Evaluated (`6` Pre-Registered Looks Total)
Trained on `REAL_TR` (`M_real`) and on `REAL_TR + PB_TR` (`M_joint`, with `PB` sample weight `0.5` since `BRIEF` warns Playback alone has weaker timing):
1. `E1_Logit_RealTr`: L2 Logistic (`C = 0.1` standardized) trained on `REAL_TR`, scored on `REAL_VAL` and `PB_VAL`.
2. `E2_GBDT_RealTr`: Shallow `NumpyGBDT` (`n_trees=50, max_depth=2, lr=0.05, lam=20.0, min_child_weight=8.0, seed=42`) trained on `REAL_TR`, scored on `REAL_VAL` and `PB_VAL`.
3. `E3_Blend_RealTr`: `50/50` rank-average of `E1 + E2` on `REAL_VAL` and `PB_VAL`.
4. `E4_GBDT_JointTr`: Same shallow `NumpyGBDT` trained on `REAL_TR + PB_TR`, scored on `REAL_VAL` and `PB_VAL`.
5. `E5_CallGate_10_11`: Dedicated Call-Timing `50/50` (`Logit + depth-2 GBDT`) inside `10:00–11:00` NY (`REAL_TR` -> `REAL_VAL`).
6. `E6_PutGate_Bot3rd`: Dedicated Put-Timing `50/50` (`Logit + depth-2 GBDT`) inside `pos_in_day_range < 1/3` (`REAL_TR` -> `REAL_VAL`).

## 5. Gate & Conditional One-Shot Pool D Money Test
- **Primary Gate Metric:** Out-of-sample Entry-Timing **ROC-AUC `>= 0.60`** on **`REAL_VAL`** (also reporting PR-AUC vs chance, `PB_VAL` AUC, and Side-Cloning model AUC on `REAL_VAL`).
- **Conditional Money Test (ONLY if `REAL_VAL` Timing `AUC >= 0.60`):**
  - Pick the single highest-`REAL_VAL`-AUC model clearing `>= 0.60` (using its `REAL_TR`-calibrated threshold matching the owner's `REAL_TR` entry rate — zero TEST threshold tuning!), pair with a Side `50/50` (`Logit + GBDT`) trained on `REAL_TR` (or fixed `CALL` for `E5`, fixed `PUT` for `E6`), exit `E2_15` (plus `f10` and `f5`), and score **once** on Clean Pool D (`141` days / `120` 0DTE option days) with all Part 1 controls.

---
## RESULTS (`ag_v4_part2_entry_model_v1.py`, `2026-11-30 23:00 AEST`, `6` Timing Looks + `3` Conditional Money Looks = `9` Looks)

- **Gate Verdict: PASS (`4 of 6` models cleared OOS `REAL_VAL` Timing `AUC >= 0.60`, led by `E5_CallGate_10_11` at `AUC = 0.6290` / `PR-AUC 1.49x` chance and `E6_PutGate_Bot3rd` at `AUC = 0.6276` / `1.38x`; Side OOS `AUC = 0.7140`).**
- **Conditional One-Shot Pool D Money Verdict: FAIL (`E5_CallGate_10_11` improved over unconditional `10:00–11:00` Calls — reducing `Opt1` loss from `-1.5% / -$15,471` to `-0.3% / -$2,414` — but remained negative overall: `SPY -0.0095%, t = -1.15`, `Opt1 Ex3 = -1.4%`). Closed without re-tuning.**
- *(Audit note: initial run had swapped `(y_true, y_score)` arguments into an imported `auc_score(scores, y)` helper, returning the constant base rate `0.3172` for all models; replaced immediately with explicit Mann-Whitney `auc_score(y_true, y_score)` before reading real model rankings.)*

### 1. Out-of-Sample Entry-Timing & Side Cloning Scores (Zero Use of the 37 Spent `v3` Days)
- `REAL_TR` (`first 59 pre-cutoff days < 2025-10-13`): `820` rows (`402` entries, `418` waits).
- `REAL_VAL` (`held-out last 25 pre-cutoff days < 2025-10-13`): `309` rows (`98` entries, `211` waits).
- `PLAYBACK` (`47` clean charts): `TR = 34` charts (`63` entries), `VAL = 14` charts (`54` entries).

| Model | `REAL_VAL` ROC-AUC (`>= 0.60` gate) | `REAL_VAL` PR-AUC / Chance | `PB_VAL` ROC-AUC | `PB_ALL` ROC-AUC | Clears `0.60` Gate? |
|---|---:|---:|---:|---:|---|
| `E1_Logit_RealTr` | `0.5973` | `1.10x` | `0.5335` | `0.5361` | No |
| **`E2_GBDT_RealTr`** *(depth 2)* | **`0.6217`** | **`1.31x`** | `0.4979` | `0.5094` | **YES** |
| **`E3_Blend_RealTr`** *(50/50)* | **`0.6088`** | `1.16x` | `0.5125` | `0.5209` | **YES** |
| `E4_GBDT_JointTr` *(Real+PB)* | `0.5905` | `1.30x` | `0.5261` | `0.5599` | No *(adding PB diluted Real AUC)* |
| **`E5_CallGate_10_11`** *(50/50)* | **`0.6290`** *(n=119, 31 pos)* | **`1.49x`** | — | **`0.8620`** | **YES (Winner)** |
| **`E6_PutGate_Bot3rd`** *(50/50)* | **`0.6276`** *(n=107, 25 pos)* | **`1.38x`** | — | **`0.7251`** | **YES** |
| *(Side Model `Logit+GBDT`)* | **`0.7140`** *(on 98 `REAL_VAL` entries)* | — | — | — | — |

### 2. Conditional One-Shot Pool D Money Test (`E5_CallGate_10_11`, `REAL_TR` Threshold `0.476`, `141` Days)

| Exit | `N` | SPY Mean | `t_cl` | `p_shift` | `H1` / `H2` | Paired Diff vs All `10–11` Calls | Opt `lag=1` Mean (`Ex3`) | Flat `$` (`lag=1`) | Verdict |
|---|---:|---:|---:|---:|---|---:|---|---:|---|
| `E2_15` | 402 | -0.0095% | -1.15 | 0.886 | `-0.0068%` / `-0.0122%` | `+0.0034%` | `-0.3%` (`-1.4%`) | -$2,414 | **FAIL** |
| `f10` | 629 | -0.0078% | -1.36 | 0.989 | `-0.0043%` / `-0.0113%` | `-0.0093%` | `-0.2%` (`-0.9%`) | -$2,323 | **FAIL** |
| `f5` | 1080 | -0.0028% | -1.02 | 0.978 | `-0.0031%` / `-0.0025%` | `-0.0079%` | `-0.5%` (`-0.8%`) | -$10,711 | **FAIL** |

- **Why `AUC = 0.629` still lost on Pool D:** Firing every day on a 5-min grid (`402` trades across `141` days = `2.85` calls/day) trades through bearish/choppy `2025–2026` mornings where the owner stayed completely out (`121` active days out of `~320` RTH days), and 1-minute summary bars miss the sub-minute order-flow read behind his `0–2 min` scalps (`S1`).

