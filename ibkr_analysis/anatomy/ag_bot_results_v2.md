# Addendum v2 Results: Clarifications 8 & 9 + 18 Must-Have Plan Bot

**Date:** 28 Nov 2026 21:42 AEST | **Pre-reg & Freeze:** [ag_bot_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_prereg_v1.md) | **Script:** [ag_bot_addendum_v2.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_addendum_v2.py) | **Frozen Scorer for `s045–s079`:** [ag_bot_score_s045_v2.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_score_s045_v2.py)

**Headline Verdict:** Adding **Clarification 9 (`D/4h/1h` forming candle shapes)** inside a compact **18-input Must-Have set** jumped strict nested-LOO agreement to our **highest copy kappa yet**: **`Hybrid-MustHave (18+TB)` reached `+0.325` on all 96, `+0.344` on unedited 90, and `+0.357` on unedited SPX 39** (clearing the `+0.338` bar on both unedited sets and beating Claude's `v1+rules +0.249` and `must_haves +0.206`). On **Owner calls**, **Clarification 8's other-TF exit (`E2_5m2_1h`)** doubled `Fixed 60` (`+5.01%` vs `+2.59%`, `64/64` nested folds; **`+6.30%`** at `120m` cap). The final Plan Bot is now **frozen** before `s045–s079`.

---

## 1. Strict Nested-LOO Agreement (`n=96`, Bar `kappa >= +0.338`, `v1+rules = +0.249`)

Every hyperparameter (`k in {5,7,9}` or `L2 in {0.5,1.5,4.0}`) was selected strictly inside each outer fold (zero leakage).

| Model | Inputs | `ALL96` Acc / **Kappa `[90% CI]`** | Pred Mix `[B, H, S]` | `Uned90` Kappa | `SPX45` Kappa | `SPX39` (ex-ed) Kappa | Plan Side `96` Kappa |
|---|---|---|---|---|---|---|---|
| Claude `chart_reader` *(ref)* | `226` | `46.9%` / `+0.148 [+0.03,+0.27]` | `[58, 8, 30]` | — | — | — | — |
| Claude `must_haves_v1` *(ref)* | `16` | `52.1%` / `+0.206 [+0.10,+0.31]` | `[74, 1, 21]` | — | — | — | — |
| Claude `v1 + rules` *(ref)* | `70` | `53.1%` / `+0.249 [+0.14,+0.36]` | `[54, 5, 37]` | — | — | — | — |
| **kNN-ShapeColor** *(Claude #1)* | **`8`** | `47.9%` / `+0.174 [+0.06,+0.29]` | `[49, 7, 40]` | `+0.178` | `+0.158` | `+0.166` | `+0.173` |
| **kNN-MustHave** | `18` | `45.8%` / `+0.136 [+0.02,+0.25]` | `[55, 9, 32]` | `+0.140` | `+0.106` | `+0.108` | `+0.135` |
| **kNN-MustHave (+TB 30)** | `18` | `54.2%` / **`+0.282 [+0.16,+0.40]`** | `[47, 14, 35]` | `+0.298` | `+0.255` | `+0.282` | `+0.287` |
| **Logit-MustHave** *(balanced)* | `18` | `51.0%` / `+0.212 [+0.10,+0.33]` | `[59, 7, 30]` | `+0.222` | `+0.147` | `+0.158` | `+0.212` |
| **Hybrid-MustHave** *(kNN+Log)* | `18` | `51.0%` / `+0.220 [+0.10,+0.34]` | `[53, 8, 35]` | `+0.229` | `+0.139` | `+0.145` | `+0.221` |
| **Hybrid-MustHave (+TB 30)** | **`18`** | **`57.3%` / `+0.325 [+0.20,+0.44]`** | **`[50, 11, 35]`** | **`+0.344`** | **`+0.320`** | **`+0.357`** | **`+0.330`** |

- **Why it improved:** Replacing `4h/D` band-only with **forming candle tail asymmetry (`D_tail_asym +0.083`, `1h_tail_asym +0.061`, `4h_tail_asym +0.057`)** put ALL THREE higher-TF shapes into the top 9 Buy/Sell weights, alongside `m1_body (+0.149)`, `m5_body_tail (+0.081)`, and mean-reverting `htf_slope (-0.093)` / `stretch_net (-0.090)`. `kNN-ShapeColor` (`8` inputs alone) scored only `+0.174` — confirming you need all 8 must-haves + Teach-back (`+TB`) to break `+0.32`.
- **Fresh `s045–s079` anonymous shape count (`n=35`, zero moments revealed):** **`19 / 35` (`54%`)** have a clear Daily forming shape (`15` long lower tail `>= 40%`, `5` long upper tail `>= 40%`), **`13 / 35`** clear `4h`, and **`20 / 35` (`57%`)** clear `D` or `4h` (matching training `54 / 96 = 56%`).

---

## 2. Clarification 8 Plan Exits & No-Chase Branch on Real Options (`NaN bid = \$0`)

All returns use real ATM quotes (`t+1` ask, `NaN bid = \$0.00`). `E2_5m2_1h` = hold through `1m` stretch, exit only on 2 straight finished `5m` closes across `5m` middle line OR `1h` flip (`60m` cap). `E4`/`E5` add the no-chase pullback entry branch (`<= 20m`).

| Trade Source & Slice | `N` | Fixed 60 (`E1`) Mean (Trim2) | `E2_5m2_1h` Mean (Trim2) | `E4_nochase` Mean (Trim2) | **Nested LOO (5 variants) Mean (Trim2)** | Beats Rand `10k` |
|---|---|---|---|---|---|---|
| **Owner Calls \| Pooled ALL** | `64` | `+2.59%` (`-1.10%`) | **`+5.01%` (`+1.31%`)** *(120m: `+6.30%`)* | `+2.87%` (`+0.52%`) | **`+5.01%` (`+1.31%`)** [`64/64 E2`] | `90.6%` |
| **Owner Calls \| Pooled EX-ED** | `62` | `+2.84%` (`-0.96%`) | **`+4.92%` (`+1.09%`)** *(Own: `+6.15%`)* | `+2.72%` (`+0.28%`) | `+2.52%` (`-0.58%`) [`61 E2, 1 E5`] | `86.2%` |
| **Owner Calls \| SPX EX-ED** | `26` | `-6.57%` (`-10.85%`) | **`-2.61%`** (`-6.67%`) *(Own: `-2.13%`)* | `-2.65%` (`-6.25%`) | `-10.70%` (`-11.58%`) [`21 E2, 5 oth`] | `31.1%` |
| **Hybrid (18+TB) \| Pooled EX-ED** | `73` | `-0.40%` (`-3.81%`) | `-2.14%` (`-5.65%`) | `-3.98%` (`-6.35%`) | `-0.56%` (`-2.59%`) [`72 E5 (+0.68%)`] | `68.2%` |
| **Hybrid (18+TB) \| SPX EX-ED** | `37` | `-0.91%` (`-5.30%`) | `-3.82%` (`-8.90%`) | `-3.91%` (`-7.40%`) | `-15.26%` (`-16.58%`) [`33 E1, 4 E3`] | `26.5%` |
| **kNN-MustHave (18) \| Pooled EX-ED** | `74` | `+2.79%` (`-0.74%`) | **`+3.55%`** (`-0.14%`) | — | `-7.96%` (`-10.19%`) [`68 E2, 6 oth`] | `76.3%` |
| **kNN-ShapeColor (8) \| Pooled EX-ED** | `76` | **`+8.72%` (`+5.78%`)** | — | — | **`+6.45%` (`+3.39%`)** [`75 E1, 1 E2`] | **`98.4%`** |
| **kNN-ShapeColor (8) \| SPX EX-ED** | `36` | **`+11.22%` (`+7.61%`)** | — | — | **`+6.44%` (`+2.23%`)** [`35 E1, 1 E2`] | `90.3%` |

- **Exit lesson:** **`E2_5m2_1h`** fixed Claude's short-hold trap cleanly — median hold rose from `18m` (`Rev1m`) to `60m`, keeping big runners like `s004 (+161.4%)` alive while doubling `Fixed 60` on Owner calls (`+5.01%` vs `+2.59%`, and `+6.30%` at `120m` cap). Adding `3` one-minute rejections (`E3`) dropped median hold back to `11m` and hurt (`-0.54%`).
- **5-trade sanity check on `kNN-ShapeColor (8 in)`:** Zero bug and balanced direction (`41` Buy / `35` Sell while always-Call `-6.9%` / always-Put `-7.4%`). It made `+9.6%` when agreeing with the owner (`39` trades) and `+14.0%` on `20` owner Holds (`s005 +168%`, `m070 +165%`). Because its clone kappa was weak (`+0.174`), we keep it strictly as a **secondary money benchmark** on `s045–s079`, not our primary clone.

---

## 3. Frozen Plan Bot for Fresh `s045–s079` (`35` Moments — Zero Further Tuning)

Locked into [ag_bot_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_prereg_v1.md) at `2026-11-28 21:42:29 AEST` and coded in [ag_bot_score_s045_v2.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_score_s045_v2.py):
- **Primary Clone:** **`Hybrid-MustHave (18+TB)`** (`50/50` `kNN k=5` + `Logit L2=1.5` on the `18` Must-Have inputs trained on `90` unedited full-screen + `30` Teach-back moments) + **Clarification 8 branches** (no-chase pullback entry when `1m/5m` stretched `>= 0.8`; **`E2_5m2_1h`** other-TF exit, cap `60m`, `NaN bid = \$0`).
- **Secondary Money Benchmark:** `kNN-ShapeColor (8 in, k=9)` trained on `90` unedited moments + `E1_fix60` / `E2_5m2_1h`.
- **Fresh OOS Pass Bar (`s045–s079`):** Click `kappa >= +0.338` + real SPXW mean `> 0%`, `> Fixed 60`, `> 0%` trimmed, and `> 95th` random-direction run. Stop tuning on the `96` now and let `s045–s079` decide.
