# Peer Review: "Copy the Owner into a Bot" (Steps 1–10)

**Date:** 28 Nov 2026 AEST | **Scope:** Read-only recomputation & audit ([ag_kt_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_kt_prereg_v1.md), [ag_kt_audit_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_kt_audit_v1.py)).

## 1. Step-by-Step Audit Table

| Step | Reproduced? | Issues Found | Conclusion Stands? |
|---|---|---|---|
| **1. Replay Desk (120 calls)** | **Yes.** 98 trades, 61.2% right (`55.6%` early `m000–068`, `68.2%` late `m069–119`; `5m` 41.7%, `60m` 71.7%). | Clean zero look-ahead. **Screen shift:** `4h/D` charts were added at `m069`, so `m000–068` and `m069–119` come from two different screens. | **Stands** (directional skill on SPY looks real, especially `60m` & with `4h/D`, though early/late split is post-hoc). |
| **2. Real Options Pricing (74 priced)** | **Yes.** Mean `+2.24%`, win `35.1%`, `sd 51.3%` (`57.1%` late), placebo `p=0.113`, ex-top-2 `-3.43%`, `60m +11.2%`, `5m -8.0%`. | Commissions (`\$1.30` SPY / `\$2.50` SPX RT) omitted: net drops to **`+1.05%`**. Strict `t+1` entry delay heavily hurts `5m` scalps (see Doubt #3). | **Stands** (**FAIL** at `p=0.113`; option P&L is unproven and too noisy at `n=74`). |
| **3. Teach-back R1 (30 graded)** | **Yes.** Call: `20` Right / `7` Partly / `3` Wrong; Why: `19 / 10 / 1`; `16` notes; median **`32s`/moment**. | Client JSON (`t0..t2.json`) bundles `next` bars (UI-hidden; fine for owner, unsafe for an agent). `60m` rule itself was coin-flip (`0.00%`). | **Stands** (grading is fast and surfaces rules, but hand-written v1 rules had no market edge). |
| **4. Teach-back R2 (30 built)** | **Yes (ungraded).** 30 moments in `teachback_r2_src` (`r0..r2.json`); `0` local answer files. | Same UI-hidden `next` key in JSON. No grading data yet. | **Stands** (nothing to claim yet). |
| **5. Copy Model v1 (62 inputs, 120 calls)** | **Yes.** 3-class LOO `53.3%` (`L2=0.2`) / `55.8%` (`L2=1.0`); 2-class Buy vs Sell `70.4%`. | **Two big issues:** (a) Feeds `4h/D` inputs to `m000–068` when the owner *could not see* `4h/D` — training only on late `m069–119` (`n=51`) jumps LOO to **`62.7%`**! (b) At `L2=1.0`, predicts **`0/22` Holds** (never says Hold). | **Too strong on 3-class; stands on Buy/Sell.** Mixing pre- and post-`4h/D` screens diluted the fit; Hold is unmodeled. |
| **6. Copy Bot Scaled (63k marks, 12-grid)** | **Yes.** Confirm chosen (`top30%+dslope`, `60m`): `n=4,085`, `54.4%` right, `+0.0087%`. | **Three severe flaws** (see Doubt #4): `99.5%` long-only vs 50/50 sign-flip placebo; `4,085` overlapping 10m rows across `515` days (`day t=1.65`); `58/120` training calls overlap `2020–23`. | **FAIL stands; "beats placebo 0.004%" is WRONG.** Even the tiny `+0.0087%` is just bull-market SPY drift (`+0.0089%` on same rows). |
| **7. Real Trades Split (562 trades)** | **Reproduced original, but 2 bugs break it.** IBKR has `0` dup `(et, contract)`. | **Bug A:** `groupby("code")` merged `580` (`556` US) moomoo round-trips into `312` (`288` US) chunks (`114` codes had `>1` trade). **Bug B:** `mv(m-1 -> exm-1)` includes pre-entry move (`+0.0160%`, **29%** of reported `+0.0549%`). | **WRONG / Too strong.** Exit-skill claim collapses once bugs + multiple testing are fixed (see Doubt #1). |
| **8. Exit Bot (moomoo → IBKR)** | **Yes (FAIL).** Calibration bug confirmed (`w["logheld"] = -0.09 < 0`). | Flat hazard threshold jumps from `1–3m` to `120m` and cannot hit `12m`. Fixed diagnostics `D1` & `D2` still fail on IBKR (see Doubt #2). | **Stands (FAIL).** Proper calibration does not rescue it. |
| **9. Blind Agent (30 of `m060–119`)** | **Yes.** `30.0%` agree vs `24.3%` chance (`kappa +0.07`); `4/9` same dir; Agent SPY `33.3%` (`-0.030%`), Owner `52.0%` (`-0.008%`). | **Zero leakage** (`0` test IDs/dates in `materials.json` or `OWNER_PROCESS.md`). Minor fairness issue: `m000–059` teaching set had *no* `4h/D` on screen, and `7/30` test items are pre-`4h/D` (`m060–068`); `2` dates overlap train/test. | **Stands.** Written notes alone failed to transfer his chart reading. |
| **10. Data Audit** | **Verified.** Clean `hf_spy_stock_1m_clean.parquet` and moomoo `clean` used throughout. | Bad wicks were properly stripped; all conclusions above use clean SPY data only. | **Stands.** |

---

## 2. Verdicts on the Four Specific Doubts

1. **Step 7 — Is his moomoo exit edge (`+0.055%`, `98%` beats shuffle) real?**
   - **No — it collapses under two concrete bugs plus multiple testing.** (Interestingly, it was *not* a bull-drift illusion: moomoo calls were `50.3%` and raw post-entry SPY drift was `-0.0118%`.)
   - **Bug A (merged round-trips):** `groupby("code")` glued multiple same-day trades in the same contract into one fake long hold (`114` codes merged; `312 → 580` true flat-to-flat trades, `556` in US hours, same `\$17,071` P&L).
   - **Bug B (sub-minute pre-entry look-ahead):** Moomoo `time_key` is bar-end; subtracting 1 min gave bar start `m`, and `mv(m-1, exm-1)` priced entry at `m:00` *before* the actual entry second (median `26s`). That entry minute alone added `+0.0160%` (**29%** of the original `+0.0549%`).
   - **Fixed result (`n=556` flat-to-flat, strict post-entry `mv(m -> exm)`):** mean drops **5×** from `+0.0549%` to **`+0.0101%`** (vs shuffle `-0.0005%`), and beats-shuffle falls from `98.4%` (`p=0.016`) to **`90.4%` (`p=0.096`)**. Across ~15 subset/test checks in Step 7 (5 subsets × 3–6 tests), Bonferroni `p ≈ 1.0`. On a martingale, optional stopping averages `0`; the tiny leftover `+0.010%` is indistinguishable from noise.

2. **Step 8 — Would fixing the Exit Bot calibration bug flip the FAIL?**
   - **No (DIAGNOSTIC ONLY).** Root cause: `logheld` weight `-0.09 < 0` makes predicted exit probability *fall* with time held, so a flat threshold `tau` jumps between firing at minute `1–3` and never firing (`120m`).
   - **Diagnostic D1** (drop `logheld`, `L2=0.01`, `tau=0.0535`): train med `11.5m`, IBKR test med `5.0m`, mean `-0.0029%` (fixed `-0.0316%`, beats shuffle `93.4%`) → **FAIL**.
   - **Diagnostic D2** (cumulative hazard `1 - prod(1-p_j) >= 0.460`): train med `12.0m`, IBKR test med `11.0m`, mean **`-0.0332%`** (worse than fixed `-0.0316%`, beats shuffle `18.4%`) → **FAIL**. Combined with Step 7, there is no proven 1m-bar exit edge to copy.

3. **Step 2 — Do the `t+1` entry delay and pre-2024 SPY proxy bias `5m` holds against him?**
   - **Yes on `5m`, no on `60m` — but `5m` is still negative even at `t0`.**
   - **`t+1` delay (`n=74`):** On `5m` (`n=28`), ask drifts `+2.76%` in that 1 minute, cutting return from **`-2.61%` (`t0`) to `-7.97%` (`t+1`)** (a **`-5.36%`** penalty!). On `60m` (`n=34`), delay actually *helped* (`+7.36% → +11.20%`).
   - **SPY vs SPX on `5m`:** SPY `5m` (`n=16`, pre-2024 proxy) = **`-12.00%`** (median spread `1.91%`) vs SPX `5m` (`n=12`) = **`-2.60%`** (spread `1.59%`). Even with zero delay and SPX spreads, `5m` loses money because his `5m` directional accuracy was only `15/36` (`41.7%`). Overall FAIL (`p=0.113`, `+1.05%` after commissions) stands.

4. **Step 6 — How much does `2018–2025` training overlap matter on Build/Confirm?**
   - **Overlap is moderate; long-only drift and row overlap are the real killers.**
   - `58/120` (`48%`) of `CORE`'s training calls sit inside `2020–23` Confirm. Refitting `CORE` excluding `2020–23` (`n=62`) keeps high lean correlation (`0.888`, weight corr `0.819`, `2020–23` desk acc `53.4%`); strictly causal `<=2019` (`n=29`) drops weight corr to `0.548` (lean corr `0.642`).
   - **Far bigger bugs in Step 6:** Confirm's chosen filter fires **`99.5%` Buy / `0.5%` Sell**. Its `+0.0087%` equals raw 60m SPY drift on those same rows (`+0.0089%`), while the random-sign placebo forces 50/50 Buy/Sell (zero drift!). Worse, `4,085` 60-min trades sampled every 10 min across `515` days are heavily overlapping: **day-clustered `t = 1.65`** (`p ≈ 0.10`), not `p = 0.004%`.

---

## 3. Bottom Line from Part A

- **What is real:** His `60m` directional calls with `4h/D` charts (`71.7%` on `60m`, `68.2%` late; `62.7%` copy-model LOO on late-only `n=51`) are the **only** promising signal from the evening.
- **What is dead / mirage:** Step 7 moomoo exit edge (merged trades + entry-minute leak + multi-testing), Step 8 exit bot (still fails calibrated), Step 6 Copy Bot Confirm pass (99.5% long SPY drift + overlapping days), and text-only notes transfer (Step 9 blind agent `kappa +0.07`).
