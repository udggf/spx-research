# Results: Full-Screen Clone & Real-Option Exit Optimisation (v3)

**Date:** 28 Nov 2026 AEST | **Pre-reg:** [ag_clone_prereg_v3.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_clone_prereg_v3.md) | **Design:** [ag_clone_design_v3.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_clone_design_v3.md)

**Headline Verdict:** **BOTH PART 1 AND PART 2 FAIL** on strict pre-registered gates (`n=51` / `36`). However, the index-fixed clarified exit (`F4b_clarif_fixed`) won `36/36` nested folds on the Clone calls (`+5.97%`, positive after 2-best/2-worst trim) and beat the older v2 rule on both sets, making it the cleanest single hypothesis to test next on the 80-moment SPX desk.

---

## 1. Part 1 Scores: Full-Screen LOO (`n=51`, `m069–m119`)

Pass gate requires ALL three: Exact Decision `>= 65%`, Joint Decision+Hold `>= 39.0%` (`2x` Random-in-Mix `19.5%`), AND Hold Bucket `> 56.8%` (`always-60`). Brackets show `90%` bootstrap CIs (`10,000` runs).

| Model (`n=51`, `44` owner trades) | Exact Decision | Joint (Dec+Hold) | Buy vs Sell (`44`) | Hold Bucket (`44`) | Kappa (`3-cl` / `9-cl`) | Holds Pred (Hit) | Pass? |
|---|---|---|---|---|---|---|---|
| **Random-in-Mix** (`10k`) | `39.2%` | `19.5%` | `43.2%` | `43.4%` | `0.000 / 0.000` | `~7 (1.0)` | — |
| **Most-Common + Always-60** | `45.1% [33,57]` | `17.6% [10,28]` | `52.3%` | `56.8% [44,69]` | `0.000 / 0.000` | `0 (0)` | Fail |
| **v1-Refit51** (`62` inputs) | **`62.7% [51,75]`** | **`39.2% [28,51]`** | **`72.7%`** *(both `72.7%`)* | `52.3% [40,64]` | **`+0.344 / +0.201`** | `0 (0)` | **Fail** *(misses 65% & hold)* |
| **Logit-2Stage (Desk 51)** | `49.0% [37,61]` | `29.4% [20,39]` | `54.5%` *(both `64.9%`, `37`)* | `52.3% [40,64]` | `+0.171 / +0.094` | `8 (1)` | **Fail** |
| **Logit-2Stage (Desk+TB 30)** | `49.0% [37,61]` | `27.5% [18,37]` | `56.8%` *(both `67.6%`, `37`)* | `52.3% [40,64]` | `+0.161 / +0.074` | `7 (0)` | **Fail** |
| **kNN-Clone k=7 (Desk 51)** | `41.2% [29,53]` | `29.4% [20,41]` | `45.5%` *(both `51.3%`, `39`)* | `52.3% [40,64]` | `+0.022 / +0.126` | `6 (1)` | **Fail** |
| **kNN-Clone k=7 (Desk+TB 30)** | `45.1% [33,57]` | `33.3% [24,45]` | `50.0%` *(both `56.4%`, `39`)* | **`59.1% [47,71]`** | `+0.092 / +0.173` | `6 (1)` | **Fail** |
| **StumpBoost-2Stage (Desk 51)** | `51.0% [39,63]` | `27.5% [18,37]` | `59.1%` *(both `63.4%`, `41`)* | `45.5% [33,58]` | `+0.163 / +0.106` | `3 (0)` | **Fail** |

- **Why the 2-stage split fell behind `v1-Refit51`:** Stage 1 (`Trade vs Hold`) flagged `8` Holds across `51` moments, but only `1/8` was a real Hold (`7` were real trades). Those `7` false Holds immediately cost **`-13.7%`** on accuracy (`62.7% -> 49.0%`). Adding `24` extra inputs on only `44` trades also diluted Stage 2 (`both-trade 64.9%` vs `72.7%`); adding Teach-back (`+TB`) lifted Stage 2 `both-trade` back up (`64.9% -> 67.6%`) and lifted `kNN` Hold-time accuracy to **`59.1%`** (only model to beat `always-60`).
- **Pre-`4h/D` sanity check (`m000–m068`, `n=69`, never trained on):** `Logit-2Stage` scored `39.1%` (`55.1%` baseline; `48.1%` Buy/Sell) — confirming `m000–m068` without `4h/D` does not share the full-screen rule.

---

## 2. What the Clone Learned (Plain Words)

- **Buy vs Sell (`Stage 2`):** The owner is mainly a **mean-reverting lower-wick buyer / stretched-top seller**:
  - Strongest **BUY** pulls: lower rejection wicks across `5m` (`+0.15`), `1h` (`+0.13`), `D` (`+0.10`), and `15m` (`+0.07`), plus `1m` green body (`+0.07`).
  - Strongest **SELL** pulls: high long/mid Daily & `4h` `NEW0` (`D_n0l -0.11`, `4h_n0l -0.09`, `D_n0m -0.07`), steep Daily slope (`-0.08`), and multiple timeframes overstretched up (`-0.07`).
- **Trade vs Hold (`Stage 1`):** Weak linear separation (`1/8` hits). Tends to **Hold** after large overnight gaps (`-0.07`), when all timeframes are stretched (`-0.05`), or during straight 1-way `1m/5m` spikes (`eff_5m -0.08`, `eff_1m -0.07`); tends to **Trade** when Daily/`4h` trend slopes are clear (`+0.06`, `+0.05`) and timeframes diverge (`tf_disp +0.08`).
- **Holding `60m` vs `5m` (`Stage 3`):** Confirms his **Clarification 5** (`room_cont +0.074`, `D_band_dir -0.082`, `4h_band_dir -0.064`): he stays **`60m`** when trading earlier in the day (`tod -0.085`), with strong higher-timeframe room (`D/4h` low in band for buys, high for sells) and steady `15m/5m` efficiency (`+0.06`), rather than chasing an already-sloped `1h` (`-0.13`).

---

## 3. Part 2 Exit Results: Real ATM Option Quotes (`N=36`, `m069–m119`)

Reproduced `owner_calls_priced_v1.csv` across all `36/36` quoted owner trades to `1.42e-14` max diff.

| Exit / Benchmark | Set (a): Owner Calls (`N=36`) Mean / Med / Win / **Trim2** | Set (b): Clone LOO Calls (`N=36`) Mean / Med / Win / **Trim2** | Notes |
|---|---|---|---|
| **Owner's own chosen holds** | **`+12.13%`** / `-5.6%` / `47%` / `+5.48%` | — | Target bar for Set (a) |
| **Fixed 60m (`F1_fix60`)** | `+9.63%` / `-14.0%` / `44%` / `+3.57%` | `+2.60%` / `-9.3%` / `47%` / `-5.22%` | Best in-sample on Set (a) |
| **Fixed 30m (`F1_fix30`)** | `+5.42%` / `-8.3%` / `44%` / `+3.07%` | `+3.27%` / `-7.0%` / `39%` / `+0.58%` | Smooth median & trim |
| **In-Sample BEST *(optimistic)*** | `F1_fix60`: `+9.63%` / trim `+3.57%` | `F4b_clarif_fixed`: **`+5.97%`** / trim **`+1.81%`** | Not out-of-sample |
| **NESTED LOO (stitched OOS)** | **`-2.36%`** / `-19.7%` / `36%` / `-5.07%` | **`+5.97%`** / `-6.5%` / `39%` / **`+1.81%`** | (a): `32` `fix60`, `4` switches; (b): **`36/36` `F4b`** |
| **Random-dir `10k` 95th pct** | `-1.11%` *(beats `92.7%`)* / full-nest `+6.30%` | `+7.85%` *(beats `91.2%`)* / full-nest `+7.70%` | Bar `> 95%` missed |
| **Part 2 PASS?** | **FAIL** (`0/4` checks) | **FAIL** (`3/4` checks; missed `95th` rand) | Hypothesis only |

**Selected Settings Breakdown (In-Sample Reference across 26 rules):**
- **Clarified Rule (`F4b` vs Claude's `F4a`):** Fixing Claude's `bp[4,5]` vs `bp[0,1]` bug (`copy_model_v2_rules.py` line 72) improved returns by **`+2.7%`** on *both* sets: Set (a) `+1.82% -> +4.51%` (trim `-1.01% -> +2.12%`), Set (b) `+3.27% -> +5.97%` (trim `-1.32% -> +1.81%`, `1st/26` on all `36/36` nested folds).
- **Wide TP/SL & Trails:** On Set (a), wide TP `+80%` with `-20/-35/-50%` stop (`+7.0%..+7.3%`, trim `+4.1%..+5.9%`) and trailing `+60%` w/ `35%` give-back (`+4.94%`, trim `+5.15%`) came close to `F1_fix60`; `F1_fix05` lost on both (`-1.54%` / `-3.46%`). Yet on Set (b), every dynamic TP/SL/trail except `tp20_sl35` (`+0.59%`) was negative.
- **Why Set (a) Nested LOO collapsed (`+9.63% -> -2.36%`):** Leaving out a single right-tail winner (`+257.9%` `m097` or `+75.9%` `m073`) lowered `F1_fix60`'s training mean below `F2_tp80_sl20` on 4 folds (`m073, m097, m103, m108`), which triggered `-20%` stops or `+80%` caps on those exact big winners (`-432%` total = `-12.0%` per trade). With `skew = +2.47`, `N=36` cannot support argmax search over tail exits.

---

## 4. Chosen Exit Rule (One Sentence — Copy-Paste for 80-Moment SPX Desk Pre-Reg)

> **Exit rule (`F4b_clarif_fixed`, hypothesis for 80-moment SPX desk alongside `F1_fix60`):** Buy the ATM option at `t+1` ask, check once at minute `t+30`: hold to exit at `t+61` bid (`60m`) ONLY IF at entry `t` the `1m` or `5m` Bollinger position exceeds `0.8` in the trade's direction while the Daily band is below middle (`< 0` for Buy, `> 0` for Sell) **OR** a finished `1m` close in `[t, t+30)` breaks the pre-`t` session extreme (`high` for Buy, `low` for Sell); otherwise exit at `t+31` bid (`30m`).

---

## 5. Sample-Size Limit & What Could Not Be Checked

1. **Severely underpowered (`N=36` vs `140–200` needed):** At empirical `sd ≈ 57%` (`64%` at `60m`), `36` trades have `< 25%` power to detect a real `+10%` edge. Even Set (b)'s `+5.97%` (`36/36` nested consistency) only reached the `91st` percentile of random direction — strictly a forward hypothesis, **not** proof.
2. **Intra-minute path unseen:** Option quotes are `1m` snapshots; intra-minute spikes would trigger TP/SL stops *more* often than `1m` closes show.
3. **Commissions & SPY proxy:** Desk pre-2024 uses SPY options (`24` of `36` calls vs `12` SPX); commissions (`~1.2%/trade`) are not deducted in the 26-rule scan.
4. **Teach-back R1 (`t000–t029`) has no owner horizon labels** and `23/30` followed Claude's cue, so Stage 3 holding time could only train on `44` Desk trades.
