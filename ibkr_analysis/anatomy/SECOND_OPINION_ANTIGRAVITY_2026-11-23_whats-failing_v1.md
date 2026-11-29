# Antigravity Second Opinion: What Is Still Failing on SPY, and Is There a Credible Path to OOS AUC >= 0.60?

**Author:** Antigravity  
**Date:** 23 Nov 2026  
**In response to:** `anatomy/PROMPT_ANTIGRAVITY_2026-11-23_whats-failing-second-opinion_v1.md` + owner follow-up (*"whether we need more strategies from books"*)  
**Mode:** Strictly descriptive analysis of **already-saved** `2016–2023` outputs + design only. **Zero** new model fits, **zero** ledger trials used (`N` remains `428,617`), **zero** reads of `2024–25` lockbox or Massive holdout, **zero** paid data, **zero** edits to Claude's files, **zero** imports from `run_stage2_v2_swing.py`.

---

## Executive Summary

1. **Claude's core diagnosis is right — and our independent saved-data checks make the conclusion even sharper:**
   - The pipeline machinery is clean; the directional signal on free SPY data (`0.54–0.555` OOS AUC) is real but structurally too small (`r ≈ 0.06–0.07` actual Pearson, `ρ_equiv ≈ 0.15` Gaussian) to reach `0.60` (`ρ_equiv ≈ 0.31`, `R² ≈ 9.5%`).
   - **Critical new finding (zero trials spent):** Cross-checking ALREADY-SAVED `P2` and `C2f` OOS predictions against ALREADY-SAVED `C3` (`0.81` volatility model) OOS predictions proves that **causal predicted-volatility gating gives `+0.020` on `P2` (`0.535 -> 0.555` long, `0.546 -> 0.567` short) and `0.000` lift on `C2f` (`0.549 -> 0.549`, `0.554 -> 0.553`)** — well below `0.60`. Even the *look-ahead realized* big-move tercile tops out at `0.572 / 0.582`.
2. **Do we need more strategies from trading books? Candid answer: NO.**
   - We already tested **72 book/kit setups** across 13 families (`Nison`, `Bulkowski`, `Grimes`, `Carver`, `Crabel`, `Tharp`, `AVWAP`, `Connors`, `Davey`, `Giot`, volume sequences, 19 level touches) plus 6 classic intraday strategies (`Trend`, `VWAP Fade`, `ORB`, `Level Reversal`, `Flow`, `Kit`). Every SPY price-bar layer landed in `0.495–0.520` direction AUC. Adding more book patterns computed from the same SPY OHLCV bars adds **zero** new information while inflating the multiple-testing ledger.
3. **Honest top recommendation:** **PAUSE free-data SPY AUC-chasing at `N = 428,617`.** There is no credible free-data SPY direction or trade-bar-straddle path to unweighted `OOS AUC >= 0.60`. The only real paths forward are: (1) decide whether to acquire **NYSE/ARCA Closing Auction Imbalance** (`15:50–15:59`, the one paid feed where SPY direction `>= 0.60` is realistic) or **OPRA NBBO quotes**, (2) decide whether the owner wants to inspect `C2f`'s already-pre-registered full money test under its existing `0.554` / `+7.3 bp` top-decile edge (owner's call on the bar), or (3) deploy our validated engineering onto **less-arbitraged markets** where free microstructure edges are structurally larger.

---

## Section A: Independent Check of Claude's Diagnosis (Saved Outputs Only — Zero New Fits)

### 1. Checking Claude's 4 Claims Against Saved Parquets

| Claude's Claim | Independent Verdict | Hard Evidence from Saved `2016–23` Files |
|---|---|---|
| **1. Machinery is not the problem** | **AGREE** | P2 fixes cut IS–OOS gap from `+0.082` (`C2f`) to `+0.032–0.037` (`P2`) with zero crash and exact class balance, yet OOS AUC stayed `0.536 / 0.548`. Every audit bug is eliminated. |
| **2. Direction signal is too small (`0.55` -> `ρ≈0.15`, `0.60` -> `ρ≈0.31`)** | **AGREE (math exact)** | Exact bivariate-normal identity for binary `Y = 1(R > 0)`: $\rho = \sqrt{\pi/2}\cdot z / \sqrt{1+z^2}$ gives **`ρ = 0.156` (`R² = 2.4%`)** at `AUC = 0.55` and **`ρ = 0.308` (`R² = 9.5%`)** at `AUC = 0.60`. Measured P2 actual correlations are even tighter due to fat tails: **Pearson `r(p, net) = 0.0642 / 0.0708`**, **Spearman `= 0.0766 / 0.0832`**. |
| **3. P2 AUC jumps to `0.572 / 0.582` on realized Big moves (`64 bp`)** | **CHALLENGE / SHARPEN** | Factually reproduced (`0.567 / 0.577` on the `7,756` C3-overlap rows), **but two caveats kill this as a `0.60` path:** (i) even the **look-ahead realized** Big tercile (`66.5 bp`) is STILL `< 0.60`; (ii) conditioning on realized `|r| > c` mechanically inflates AUC even at constant SNR (extreme draws disproportionately have signal and noise aligned). When we gate **causally** using **already-saved `C3` (`0.81` vol) OOS predictions**, lift is far smaller (table below). |
| **4. P1 failed because same-day option price (`IM_m`) already prices the `0.81` vol state** | **AGREE + ADD SMALL-N OVERFIT** | Confirmed: `short_vol` base rate was `60.6%` (real VRP exists unconditionally, `50.9%–68.0%` across all 8 years!), yet `short_vol` OOS AUC was `0.497` (`0.608` IS -> **`+0.111` IS-OOS gap**!). On `n ≈ 2,300` training rows with 28 features, `IM_m` already absorbed the predictable vol variance, leaving almost pure noise that LR+LGBM overfit. Notably, `long_vol` actually *rose* under Kill Test (a) (`0.525 -> 0.538`, `7/8` years `> 0.50`) — proving there was **no** stale-print leakage, just an efficient ATM straddle market! |

### 2. Crucial Saved-Data Cross-Check: Realized Big Moves vs **Causal** `C3` Predicted Volatility

Using **only already-saved files** (`P2_{long,short}_oos_v1.parquet`, `L3F_C2_{long,short}_oos_v1.parquet`, and `stage3_C3_oos_v1.parquet` where `C3` OOS AUC = `0.8099`; `n = 7,756` exact overlapping rows):

| Partition of Same `7,756` Rows | `n` | Median `\|net\|` | P2 Long | C2f Long | P2 Short | C2f Short |
|---|---:|---:|---:|---:|---:|---:|
| **All overlapping C2-4 rows** | 7,996 | — | 0.5347 | 0.5489 | 0.5459 | 0.5539 |
| **50/50 blend `0.5*(P2 + C2f)`** (`corr = 0.427 / 0.506`) | 7,996 | — | **0.5504** | — | **0.5577** | — |
| *Causal* `C3` **Low** predicted vol tercile | 2,586 | 15.5 bp | 0.5271 | **0.5504** | 0.5398 | **0.5607** |
| *Causal* `C3` **Mid** predicted vol tercile | 2,585 | 19.8 bp | 0.5301 | 0.5491 | 0.5353 | 0.5506 |
| *Causal* `C3` **High** predicted vol tercile | 2,585 | 38.2 bp | 0.5481 | 0.5457 | 0.5611 | 0.5487 |
| *Causal* `C3` **Top 25%** predicted vol | 1,939 | 44.8 bp | **0.5546** | 0.5494 | **0.5670** | 0.5526 |
| *Look-ahead* **Small** realized `\|net\|` tercile | 2,586 | 6.2 bp | 0.5099 | 0.5184 | 0.5234 | 0.5293 |
| *Look-ahead* **Med** realized `\|net\|` tercile | 2,585 | 22.5 bp | 0.5298 | 0.5524 | 0.5413 | 0.5547 |
| *Look-ahead* **Big** realized `\|net\|` tercile | 2,585 | 66.5 bp | **0.5674** | **0.5748** | **0.5774** | **0.5767** |

**Three key takeaways from this single table:**
1. **Why P2 trailed C2f (`0.535/0.546` vs `0.549/0.554`) while their blend beat both (`0.550/0.558`):** Dropping all 41 fixed price/level features removed a small orthogonal component (`corr(P2, C2f) = 0.427 / 0.506`), even as P2 sharpened flow concentration (`72%` flow share, IS–OOS gap cut in half). Yet even combining both still stalls at **`0.550 / 0.558`**.
2. **Causal high-vol gating does NOT reproduce realized Big-move AUC on C2f (0 lift!) and only adds `+0.020` on P2 (`0.555 / 0.567`):** High causal volatility raises *both* move size AND noise variance `σ_ε²`. Only the flow-heavy P2 model benefits modestly in high-vol regimes, and still lands **3.3–4.5 points below `0.60`**.
3. **What else could be failing? Every remaining suspect checked on saved outputs:**
   - **Time of day / horizon:** P2 AUC is flat across all 8 decision times — **AM (`10:00–12:00`) = `0.532 / 0.548`** vs **PM (`13:00–15:00`) = `0.538 / 0.548`** (`by minute` long: `0.526–0.542`; short: `0.537–0.559`). Short holds already failed (`R2` 60-min = `0.523/0.526`; `L5-G` 28-min = `0.531/0.546`). Horizon is not the hidden culprit.
   - **2016 anomaly:** Excluding 2016 (`0.483/0.483`) only lifts P2 from `0.5359 / 0.5481` to **`0.5434 / 0.5565`** (`+0.008`). Sample/regime is not hiding a `0.60` model.
   - **P1 minute-of-day:** `short_vol` by minute = `{599: 0.5175, 689: 0.4844, 779: 0.4809}`; `long_vol` = `{599: 0.5138, 689: 0.5218, 779: 0.5321}` — no single hidden intraday window rescues P1 either.
   - **More strategies from books (owner's follow-up):** Already falsified across 72 kit setups + 6 intraday strategies (`0.466–0.543`). Price-bar patterns on SPY are fully arbitraged; more book setups cannot create new directional information.
   - **Label / metric:** Unweighted binary AUC *does* understate P2's economic ranking by `~0.028` relative to return-weighted AUC (`0.565 / 0.575`) — detailed factually in Section E.

---

## Section B: Most Credible Pre-Registerable Way to Use Point 3 Causally (Vol-Gated Direction)

If the owner wants one clean, causal test of whether **training AND evaluating** a direction model strictly inside high-predicted-volatility sessions outperforms the frozen-model slice above (`0.555 / 0.567`), here is the tightest, zero-leakage specification:

- **Rows:** All 8 P2 decision times (`599, 629, 689, 719, 779, 809, 869, 899`; `4` on early closes; `~15,994` base rows `2016–2023`, skipping `B_ffill` at `m` or `m+1`).
- **Strictly causal gate (fitted ONLY inside each split's 6 training years — NEVER realized moves!):**
  - Inside each of the 28 purged CPCV splits (`tr`, `te`):
    1. Fit a lightweight **next-session-remainder volatility regressor/classifier** `G_vol` strictly on `tr` predicting `y_vol = 1(|S_flat - S_ent| / S_ent > rolling_60d_same_minute_median)` using the 12 pure volatility/activity inputs (`L1_rv60_bp`, `L1_atr_bp_daily`, `L4_vix_prev`, `L4_vix_pct252_prev`, `R_volratio`, `L3a_rvol_15m`, `L3a_rvol_1h`, `F_spy_act_15m`, `|F_spy_np_15m|`, `|F_spy_np_sess|`, `B_minutes_to_close`, `abs_gap_atr`) via `L2 LR (C=0.01)` + `LGBM (depth=2, min_child=150)`.
    2. Compute the **67th-percentile threshold `q67_tr`** strictly on `G_vol`'s inner out-of-fold predictions on `tr` (top tercile = `~33%` of sessions, `~5,300` rows total across 2016–23).
    3. Keep ONLY rows with `G_vol(x) >= q67_tr` in `tr` (for fitting the direction model) AND in `te` (for out-of-sample evaluation).
- **Label:** Exact C2 long/short net return to close (`$0.029/sh` cost) `> 0`.
- **Direction model:** Exact P2-patched feature set (25 lean inputs) + P2-patched model (`LR C=0.005` + `LGBM depth=2, min_child=max(80, int(0.04*n_tr_gated)), reg_lambda=25`, explicitly balanced return-magnitude weights, `class_weight=None`).
- **Mandatory random-subset control:** Draw `100` random `33%`-of-days subsets (matched by calendar year and minute-of-day) *without* the causal `G_vol` gate, fit the identical direction pipeline on those subsets, and compare pooled OOS AUC.
- **Falsification rule:** **KILLED** unless (i) gated OOS AUC `>= 0.60` (97.5% day-block CI lower bound `> 0.54`, `>= 6/8` years `> 0.53`, IS–OOS gap `<= 0.05`) AND (ii) beats the random-subset control by `>= +0.025` AUC.
- **Ledger count:** **`2`** trials (long + short gated heads; random-subset control is a null benchmark, not a chosen config).
- **Honest expected OOS AUC on the gated rows:** **`0.555–0.575`** (unlikely to reach `0.60`!). Why? Our saved-`C3` cross-check already showed `P2` on the top 25% causal `C3` predicted-vol rows sits at `0.555 / 0.567`; refitting specifically on the gated tercile can add at most `~+0.005 to +0.010` while losing 67% of training sample size (increasing variance). **Recommendation:** Do NOT expect `0.60` from this test — only run it if the owner wants formal closure on Point 3.

---

## Section C: Real Dealer Gamma on Disk (`batch4`) — Worth a Trial?

### 1. Coverage, Timing Convention & Licence Audit (Strictly `<= 2023-12-31`)

| Source (`D:\0dte\market_data\hf_gemini\batch4\`) | 2016–23 Coverage | Data Quality | Timing Convention & Causality Trap | Licence (`open_interest_sources.md`) |
|---|---|---|---|---|
| **`squeezemetrics_dix_gex.csv`** | **2,012 / 2,012** trading days (`0` NaNs) | Aggregate SPX `dix` & `gex` only; `gex < 0` on only **`12.7%`** of days (`0.8%` in 2017 vs `41.4%` in 2022) | **`not documented`**, and our descriptive check proves **`corr(dgex_t, ret_t) = +0.3977`**, **`corr(gex_t, ret_t) = +0.2271`** -> `gex_t` uses **day-`t` closing spot/gamma** and MUST be lagged to **`t - 1`**! | Free UI CSV download; proprietary ToS forbids scraping/compiling a database |
| **`spy_oi_by_strike_kaggle.parquet`** (`shankerabhigyan`) | **2,009 / 2,012** trading days (`14.6M` rows; only 3 missing days in 8 yrs) | Per-strike/expiry SPY `open_interest` (`77.8%` `> 0`) + `gamma` (`100%` finite, `90.4%` `> 0`) + `bid/ask/iv/delta` | **`not documented`** whether OI on date `D` is prior-open or post-close cleared -> MUST lag `open_interest` strictly to **`t - 1`** (and recompute intraday gamma at `S_m` or use `t - 1` EOD `gamma`) | **`CC0: Public Domain`** (Kaggle ToS permits internal personal non-commercial research) |

### 2. Verdict: Is a Real-GEX Rerun of `L5-G` Worth One Trial?
- **NO for reaching `AUC >= 0.60`.**
  - Even in Baltussen, Da, Lammers & Martens (JFE 2021) with clean exchange OI gamma, the last-30-minute momentum effect has a small slope (`~0.03–0.06` of rest-of-day return -> `R² ≈ 1%–2%` even in the short-gamma tercile), which translates to **`AUC ≈ 0.54–0.56`**, structurally far below the `R² ≈ 9.5%` required for `AUC = 0.60`.
  - Worse, SqueezeMetrics `gex < 0` occurs on only **0.8% of days in 2017** (2 days!) and **6.3% in 2021**, so a negative-GEX gated subset cannot even satisfy `6/8` calendar years!
  - **Where `spy_oi_by_strike_kaggle.parquet` (`CC0`) *is* useful if we ever do one more free check:** It contains **EOD `bid`, `ask`, `implied_volatility`, `delta`, `gamma`, and `open_interest`** for SPY `2016–2023`! Still, EOD quotes cannot price intraday 0DTE entries, and lagged daily GEX will not jump SPY direction from `0.55` to `0.60`.

---

## Section D: Paid Data — Candid Cost, Edge, Realism for `0.60`, and Free Pre-Checks

| Paid Dataset | Typical Cost | New Information Added | Is SPY `OOS AUC >= 0.60` Realistic? | Cheap / Free Sample Check First |
|---|---|---|---|---|
| **1. NYSE / ARCA Closing Auction Imbalance Feed (`MOC/LOC`, `15:50–15:59 ET`)** | `~$500–$2,500` historical (Databento / NYSE TAQ Imbalance / Polygon SIP); `~$100–$300/mo` live | **True forced institutional order-flow imbalance** published at `15:50 ET` (`$1B+` buy/sell-to-close imbalances that MUST execute at `16:00`) | **YES — ONLY SPY direction feed where `0.60–0.65+` AUC is empirically documented** (specifically on the `15:50 -> 16:00` 10-minute window; capacity/latency sensitive!) | Databento offers **`$125` free starter credit** (enough to pull 1–2 years of historical NYSE imbalance / XNAS NOII for a clean pre-registered sanity check!) |
| **2. Historical OPRA Intraday NBBO Quotes (SPY 1m/1s bid-ask)** | `~$1,000–$4,000+` for 2016–23 (Cboe DataShop / Databento OPRA / FirstRate) | Exact bid/ask midpoint, spread width, quote-signed order flow (Lee-Ready vs live NBBO), executable straddle/spread fills | **NO for SPY share direction** (only cleans up L3f slightly, ~`0.56–0.58`); **MAYBE (`0.58–0.62`) for intraday option-spread / vol-surface mispricing** — though P1's `0.497/0.525` warns ATM 0DTE straddles are already efficiently priced! | Databento `$125` free credit or Cboe DataShop single-month sample (`~$20–$50`) to test quote-signed flow vs trade-signed L3f |
| **3. Institutional Intraday GEX / Dealer Positioning (Cboe Open-Close Volume `LiveVol` / `SpotGamma`)** | `~$2,000–$8,000+/yr` historical (`Cboe Open-Close` customer vs firm vs market-maker volume) | **True signed customer vs market-maker opening/closing trades** (distinguishes dealer long-gamma vs short-gamma far better than Lee-Ready aggressor sign!) | **UNLIKELY to hit `0.60` unconditionally on SPY** (realistic ceiling **`0.56–0.59`** on close direction; better on multi-day/weekly regimes) | First test our **free on-disk Kaggle per-strike OI (`batch4`)** on 2016–23 (`$0`) before ever paying for Cboe Open-Close |

---

## Section E: Factual Note on Metric (Unweighted AUC vs Return-Weighted Measures)

*(Factual observation only — NOT a recommendation to change the owner's `AUC >= 0.60` bar, which is strictly the owner's decision.)*

Unweighted ROC-AUC counts a `+6 bp` coin-flip afternoon equally with a `+64 bp` institutional flow trend day. On our **already-saved** `2016–2023` OOS predictions, weighting each pair by realized return magnitude `|net|` (`roc_auc_score(y, p_oos, sample_weight=abs(net))`) gives:

| Saved Model | Unweighted OOS AUC | Return-Weighted OOS AUC | Delta | Bottom-Decile Net | Top-Decile Net | Top–Bottom Spread |
|---|---:|---:|---:|---:|---:|---:|
| **P2 Long** (`15,994` rows) | `0.5359` | **`0.5652`** | `+0.0293` | `-9.09 bp` | `+3.64 bp` | **`+12.73 bp`** |
| **P2 Short** (`15,994` rows) | `0.5481` | **`0.5753`** | `+0.0272` | `-5.54 bp` | `+7.27 bp` *(dec 8: `+7.52 bp`)* | **`+12.81 bp`** |
| **C2f Long** (`7,996` rows) | `0.5489` | **`0.5663`** | `+0.0174` | — | *(top10 win `60.1%`)* | — |
| **C2f Short** (`7,996` rows) | `0.5539` | **`0.5672`** | `+0.0133` | — | *(top10 win `54.3%`)* | — |

**Key factual nuance:** On `P2 Short`, the top decile has only a **`52.4%` win rate** (looks weak under unweighted AUC), yet averages **`+7.27 bp` net per trade** (positive payoff skewness: down moves are bigger when short options flow leads!). Even under return-weighted AUC, however, the signal sits at **`0.565–0.575`** — clearly real and positive after `$0.029/sh` costs, yet still below `0.60`.

---

## Section F: Ranked Recommendation (3 Actions Maximum)

1. **Rank #1 (Primary Recommendation): PAUSE free-data SPY AUC-chasing at `N = 428,617` — do NOT add more book strategies, do NOT rerun L5-G on free GEX, and do NOT expect causal vol-gating to hit `0.60`.**
   - Every free information source on SPY (`1,000` L1–L4/Wave1B columns, 72 book setups, 6 intraday strategies, cross-asset ETFs, CBOE vol curve, 5m SPY/QQQ/IWM/AAPL/TSLA options flow, daily flow, and synchronized 0DTE straddles) has now been tested cleanly without a single machinery defect.
   - The evidence is decisive: free SPY intraday direction caps around **`0.55–0.56` unweighted (`0.565–0.575` return-weighted)**, and 0DTE ATM straddle pricing already absorbs our `0.81` volatility layer.
2. **Rank #2 (Owner Strategic Decision — Two Clean Forks, Zero Wasted Trials):**
   - **Fork A (Keep SPY + Keep `0.60` bar -> Paid MOC Imbalance):** Run a **$0 out-of-pocket** free-credit check (`Databento $125 credit`) on **NYSE/ARCA Closing Auction Imbalance (`15:50 -> 16:00`)** — the only SPY directional dataset where `OOS AUC >= 0.60` is genuinely realistic.
   - **Fork B (Keep Free Data + Keep SPY -> Money Test on What Actually Exists):** Our `stage3_full` engine (`C1` / `C2` / `C2f`) is already 9/9 audited and verified (`verify_stage3_train2_v2.log`), and `C2f` / `P2` already show a **real `+12.8 bp` decile spread (`+3.6 / +7.3 bp` net in top decile, `7–8/8` years)**. Whether to run that pre-registered full money test at `0.55` (instead of waiting for `0.60`) is strictly the owner's decision.
3. **Rank #3 (Highest ROI Free-Data Improvement Outside SPY): Shift Free-Data Research Away from SPY to Less-Arbitraged Markets.**
   - SPY is the single hardest equity instrument in the world (`$30B+/day` institutional arbitrage). Your **same** validated methodology (options aggressor flow + clean purged CPCV + causal microstructure replay) faces dramatically wider inefficiencies in:
     - **Single-name equities already on disk** (`TSLA`, `AAPL`, `NVDA` 1m + 0–7 DTE options + 5m flow in `hf_gemini/`, where retail options flow is a much larger share of total float and dealer hedging moves price much harder than on SPY!), and
     - **Your live Crypto / Polymarket engines** (`ct-twaprev` M3/T3, `Deribit vs Polymarket`, `3-Pillar Perp CTA`), where structural mispricings are orders of magnitude larger than SPY's `~1–7 bp` edge.
