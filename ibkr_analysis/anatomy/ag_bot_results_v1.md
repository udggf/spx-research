# Results: Clarifications 5–7 Replication & Multi-Branch Plan Bot (v1)

**Date:** 28 Nov 2026 AEST | **Pre-reg:** [ag_bot_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_prereg_v1.md) | **Scripts:** [ag_bot_core_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_core_v1.py), [ag_bot_replicate_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_replicate_v1.py), [ag_bot_plan_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_plan_v1.py)

**Headline Verdict:** **NO PRE-REGISTERED LEAD/PASS** at `n=96` (`64` priced trades vs `140–200` needed at `sd ≈ 57%`). However, independent replication uncovered a **`NaN`-bid pricing bug** on `s013` (a worthless `-100%` loss silently dropped from `Own` and `Fixed 60`). Once fixed, the `1m` reversal exit (`Rev1m`) beats `Fixed 60` on every unedited SPX desk run by **`+4.8` to `+9.6` points**, and **`kNN-Plan (k=5)` + `Rev1m`** was the only bot to stay positive on unedited SPX (`+0.32%`, `35/35` nested folds).

---

## 1. Replication of Claude's Tests 1–4 (`m069–m119` + `s000–s044`)

Built strictly from written rules in `PREREG_2026-11-28_bot-rerun-clarif5-7_v1.md` before viewing Claude's `.out`/`.csv`.

| Test / Slice | Claude PREREG | AG Raw (`max(nan,0)`) | **AG Fixed (`NaN bid = \$0`)** | Verdict & Reason for Diff |
|---|---|---|---|---|
| **T1 Pooled ALL (`n=64`)** | Own `+10.0` (t `+6.2`) / F60 `+4.2` / Rev `+2.5` (t `+2.1`, `18m`, `11/64 <=5m`) | Own `+10.01` (t `+6.23`) / F60 `+4.22` / Rev `+2.50` (t `+2.10`, `17.5m`, `11/64`) | **Own `+8.29` (t `+4.99`) / F60 `+2.59` (t `-1.10`) / Rev `+2.50` (t `+2.10`)** | **Exact match pre-fix (`0.01%`)**. `s013` (`15:56` `bid=NaN, ask=0.05`) is `-100%`, not `NaN`! **No lead pooled.** |
| **T1 Pooled EX-ED (`n=62`)** | Own `+7.9` / F60 `+4.5` / Rev `+2.3` | Own `+7.89` / F60 `+4.52` / Rev `+2.31` | **Own `+6.15` (t `+2.59`) / F60 `+2.84` (t `-0.96`) / Rev `+2.31` (t `+1.88`)** | **Exact match pre-fix.** Fixed `Rev1m` beats `F60` by `+2.84` pts trimmed. |
| **T1 SPX EX-ED (`n=26`)** | Own `+1.8` / F60 `-2.8` / Rev `+0.1` | Own `+1.78` / F60 `-2.83` / Rev `+0.05` | **Own `-2.13` (t `-5.61`) / F60 `-6.57` (t `-10.85`) / Rev `+0.05` (t `-1.03`)** | **Bug flips SPX ranking:** `Rev1m` beats BOTH Own (`+2.2` pts) & `F60` (`+6.6` pts) on unedited SPX! |
| **T1 Exit Variants (Pooled)** | — | — | `Rev1m_120m/EoD`: `+1.44%` \| `Rev1m_Profit`: `+0.47%` (`19m`) \| `Rev5m_Mid`: `+1.27%` (`15m`) | Both delayed variants underperformed raw `Rev1m` (`+2.50%`) — slower stops bled more on 0DTE losers. |
| **T2 Confirm Entry (`n=5`)** | Once `+12.3` vs Conf `-8.1` (`0` skip) | Once `+12.33` vs Conf `-8.37` (`0` skip) | Once `+12.33` vs Conf `-8.37` (`0` skip) | **Matches (`-0.27%` from ATM at `m_ent` vs `t+1`). No lead (`n=5`).** |
| **T3 Copy Bot (`n=96`)** | Click `53.1%` (`k +0.238`) / Adj `46.9%` (`k +0.187`) | `L2=0.2`: Click `55.2%` (`+0.291`) / Adj `51.0%` (`+0.259`) \| `L2=1.0`: `51.0%` (`+0.212`) / `45.8%` (`+0.176`) | Same (`ex-ed L2=0.2`: `+0.324 -> +0.253`) | **Same verdict: No lead.** Small `L2`/feature-scaling delta; note-adj hurts kappa at both `L2`s. |
| **T4 Bot Money (LOO Adj)** | `n=79`: F60 `-2.7` / Rev `-0.8` | `L2=1.0` (`n=73`): F60 `-4.82` / Rev `-1.32` | `L2=1.0`: F60 `-6.13` / Rev `-1.32` \| `L2=0.2` (`n=67`): F60 `-8.42` / Rev `-2.59` | **Same verdict: bot loses either way**, though `Rev1m` cuts `F60` losses by `~5` pts. |

*Post-write check of `bot_rerun_clarif5_7_v1.out` confirmed `0.0%` diff on every Test 1 slice/cap pre-fix (confirming Claude's `n=28`/`64` silently dropped `s013`'s `-100%` `NaN` bid from `own`/`F60`); Test 3–4 deltas come from Claude's `70`-input setup (`gap`/`tod` omitted, `10` Holds -> `79` bot trades) vs our `72` inputs.*

---

## 2. Multi-Branch Plan Bot Agreement Scores (LOO `n=96`, with `90%` Bootstrap CIs)

Pre-registered note parser (`ag_bot_prereg_v1.md`) yielded **`42` buy / `33` sell / `21` wait**, **`9` conditional `confirm_1m`** (`s002, s011, s013, s016, s022, s024, s025, s033, s041`; `5` unedited), and **`42` `rev_room` / `33` `rev_tight`**.

| Model (`78` causal inputs) | `ALL96` Side Acc / **Kappa `[90% CI]`** | `ALL96` Entry Acc (k) | `ALL96` Exit Acc (k) | `ALL96` Full Plan `[90% CI]` | `Uned90` Side k / Full | `SPX45` Side k / Full | `SPX39` (ex-ed) Side k / Full |
|---|---|---|---|---|---|---|---|
| **Random-in-Mix (`10k`)** | `35.8%` / `0.000` | `52.9%` (`0.00`) | `35.8%` (`0.00`) | `19.3%` | `0.000` / — | `0.000` / — | `0.000` / — |
| **Majority Baseline** | `43.8%` / `0.000` | `68.8%` (`0.00`) | `43.8%` (`0.00`) | `28.1% [21,37]` | `0.000` / `30.0%` | `0.000` / `24.4%` | `0.000` / `28.2%` |
| **kNN-Plan `k=5` (96)** | `46.9%` / `+0.152 [+0.03,+0.27]` | `61.5%` (`+0.01`) | **`47.9%` (`+0.18`)** | `30.2% [23,38]` | `+0.168` / `32.2%` | `+0.129` / `26.7%` | `+0.156` / `30.8%` |
| **kNN-Plan `k=5` (96+TB)** | `50.0%` / `+0.207 [+0.08,+0.33]` | **`65.6%` (`+0.15`)** | `43.8%` (`+0.12`) | **`31.2% [24,40]`** | `+0.210` / **`33.3%`** | `+0.213` / **`28.9%`** | `+0.223` / **`33.3%`** |
| **Logit-Plan (96)** | **`55.2%`** / `+0.257 [+0.14,+0.38]` | `67.7%` (`+0.04`) | `39.6%` (`-0.03`) | `29.2% [22,37]` | `+0.252` / `31.1%` | `+0.303` / `20.0%` | `+0.293` / `23.1%` |
| **Logit-Plan (96+TB)** | `54.2%` / **`+0.274 [+0.15,+0.40]`** | `61.5%` (`+0.03`) | `38.5%` (`-0.01`) | `29.2% [22,37]` | **`+0.267`** / `31.1%` | **`+0.349`** / `22.2%` | **`+0.343`** / `25.6%` |
| **StumpBoost-Plan (96)** | `47.9%` / `+0.154 [+0.03,+0.28]` | `62.5%` (`+0.06`) | `39.6%` (`+0.03`) | `28.1% [21,37]` | `+0.160` / `28.9%` | `+0.197` / `26.7%` | `+0.213` / `28.2%` |

---

## 3. Real-Option Money: Nested LOO Across 8 Pre-Registered Plan Variants (`NaN bid = \$0`)

| Plan Source & Subset | `N` | Fixed 60 (`P1`) Mean (Trim2) | In-Sample BEST *(optimistic)* | **Nested LOO (OOS) Mean (Trim2)** | Fold Picks | Rand `10k` Beats | Pass? |
|---|---|---|---|---|---|---|---|
| **Owner Parsed \| Pooled EX-ED** | `62` | `+2.84%` (`-0.96%`) | `P6_branch_rev5m_fix60`: `+4.91%` (`+0.71%`) | `-1.80%` (`-2.63%`) | `60 P6, 2 P2` | `87.0%` | **Fail** |
| **Owner Parsed \| SPX EX-ED** | `26` | `-6.57%` (`-10.85%`) | `P5_branch_rev1m_5m`: `+1.73%` (`-2.34%`) | `-10.89%` (`-11.16%`) | `22 P5, 3 P2, 1 P7` | `16.6%` | **Fail** |
| **kNN-Plan `k=5` \| Pooled EX-ED** | `71` | **`+3.22%`** (`-0.27%`) | `P1_direct_fix60`: `+3.22%` (`-0.27%`) | `-6.46%` (`-8.95%`) | `67 P1, 2 P2, 2 oth` | `69.8%` | **Fail** |
| **kNN-Plan `k=5` \| SPX ALL** | `40` | `-6.37%` (`-11.28%`) | `P2_direct_rev1m`: **`+3.27%` (`+1.60%`)** | **`+3.27%` (`+1.60%`)** | **`40/40 P2`** | `93.4%` | **Fail** *(bar 95%)* |
| **kNN-Plan `k=5` \| SPX EX-ED** | `35` | `-7.54%` (`-13.68%`) | `P2_direct_rev1m`: **`+0.32%`** (`-1.07%`) | **`+0.32%`** (`-1.07%`) | **`35/35 P2`** | `88.6%` | **Fail** |
| **Logit-Plan \| Pooled EX-ED** | `77` | `-2.95%` (`-6.27%`) | `P2_direct_rev1m`: `-2.09%` (`-2.47%`) | `-11.65%` (`-11.94%`) | `64 P2, 10 P7, 3 oth` | `13.5%` | **Fail** |
| **Logit-Plan \| SPX EX-ED** | `37` | `-7.09%` (`-10.57%`) | `P2_direct_rev1m`: `-2.28%` (`-2.50%`) | `-4.06%` (`-4.50%`) | `36 P2, 1 P4` | `68.5%` | **Fail** |
| **StumpBoost \| SPX EX-ED** | `36` | `-11.79%` (`-15.97%`) | `P2_direct_rev1m`: `-6.78%` (`-6.89%`) | `-20.08%` (`-19.73%`) | `24 P2, 11 P4, 1 P7` | `3.2%` | **Fail** |

- **Key pattern:** On SPX (`s000–s044`), `Fixed 60` bled `-6.4%` to `-11.8%` across every model and owner calls; `P2_direct_rev1m` cut `6.6–9.6` points of drawdown on every run. Conditional `1m` confirmation entry (`confirm_1m`) did **not** add value on its own (`n=5` unedited is tiny and hurt by waiting past the initial move).

---

## 4. What the Plan Bot Learned (Plain Words)

- **Buy vs Sell:** Still strongly driven by **lower rejection wicks** (`5m +0.22`, `15m +0.17`, `1h +0.11`) + green `1m` body (`+0.15`) for **Buy**, versus **stretched upper bands** (`n_up_str -0.12`), high Daily/`4h` `NEW0` (`-0.10`), and steep Daily slope (`-0.11`) for **Sell**.
- **Wait vs Trade:** Waits when `1h` shows rejection/flip (`1h_lwick +0.16`, `flip_dn_1h +0.09`) or `1m` fails its middle line (`+0.07`) while `15m` is choppy (`eff_15m -0.08`) and timeframes lack clean divergence (`tf_disp -0.09`).
- **Exit Plan (`rev_room` vs `rev_tight`):** `kNN-Plan` matched his exit-plan split (`47.9%`, `kappa +0.18`) where linear Logit failed (`-0.03`). Example `kNN-5` neighbors for `s011` (`buy/confirm_1m/rev_room`): `s002, s044, m079, m088, s041` — all 5 were `buy/rev_room` reversals and 2/5 were `confirm_1m`!

---

## 5. Frozen Rule for Fresh Out-of-Sample SPX Desk (`s045–s079`, 35 Moments)

Freeze **ONE** simple, interpretable rule before the owner answers `s045–s079` (zero peeks):
> **Frozen Plan Bot:** Train **`kNN-Plan (k=5)`** on the `90` unedited full-screen moments (`m069–m119` + `s000–s044` ex-6-edited) + `30` Teach-back moments (`78` causal inputs, standardized L2 distance; outputs `side` + top-5 similar moments & owner notes). For every `buy`/`sell` call, enter ATM SPXW at `t+1` ask and exit on **`P2_direct_rev1m`** (2 straight finished `1m` closes across the `1m` 20-bar middle line against the trade OR forming `1h` candle flipping from a 20-hour extreme, cap `60m`, `NaN` bid priced at `\$0.00`). **Fresh OOS Pass Bar on `s045–s079` (`n=35`):** side `kappa >= +0.25` AND mean option return `> 0%`, `> Fixed 60`, and `> 0%` after symmetric 2-best/2-worst trim (note: `35` moments is still a screening lead toward `140–200` trades, not live-money proof).
