# Efficiency Proposal: Faster, Cheaper Knowledge Transfer

**Date:** 28 Nov 2026 AEST | **Backing script:** [ag_kt_learn_curve_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_kt_learn_curve_v1.py). Design only — nothing built.

## 1. Diagnosis: Are Labels or Inputs the Bottleneck?

**Both — but INPUTS + SCREEN CONSISTENCY are the immediate bottleneck, not raw label volume.**

- **Learning curve on existing 120 calls (62 summary inputs, `L2=1.0`):**
  - **3-class (Buy / Hold / Sell):** `n=30: 50.4%` → `n=60: 53.5%` → `n=90: 56.3%` → `n=120: 55.8%`. Curve plateaus at **`62.3%`** (`1/sqrt(n)` asymptote; log-linear needs **`~8,700` labels** to reach `75%`!). Worse, it predicts **`0/22` Holds**.
  - **2-class (Buy vs Sell, `n=98`, `L2=0.2`):** `30: 61.8%` → `50: 63.5%` → `75: 67.0%` → `98: 70.4%`. Still rising (`~210–280` labels to hit `75%`; asymptote `77–79%`).
- **Proof the 62-number representation is blind:**
  - Non-linear models on the same 62 numbers **do not beat linear** (RBF kernel ridge `55.8%`, k-NN `54.2%`, PCA `49–50%`).
  - **Nearest-neighbor shock:** The closest 25% pairs of moments in 62-number space get the **same owner call only `23.3%` of the time** (below `38.1%` chance!). Two moments that look identical in 62 single-bar numbers look *completely different* on his chart (e.g., "range-bound since 10:15", multi-candle confirmation, breakout/retest).
  - Adding 25 hand-crafted multi-candle sequence/VWAP/level features nudges 3-class LOO from `55.8% → 57.5%` (`+1.7%`), confirming simple hand-engineered summaries help only slightly.
- **Hidden data-hygiene bug found:** Mixing `m000–068` (no `4h/D` on screen) with `m069–119` (`4h/D` on screen) crushed the fit! Training **only on the `51` late calls** jumps 3-class LOO straight to **`62.7%`** (`+15.6%` over `47.1%` without `4h/D`). **Stop pooling pre-`4h/D` calls with full-screen calls.**
- **Cheap zero-owner-time test on existing `120 + 30 + 30` (before asking him for 1 new click):**
  - Use `m069–119` (`51`) + `R1` (`30` graded) + `R2` once graded (`30`) = **`111` consistent full-screen moments** (strictly never touch `X01–X30` blind test!).
  - Test 3 candidate input upgrades via 5-fold CV on clean SPY: (a) **2-stage split** (`Stage 1: Trade vs Hold` using chop/range/TF-conflict features; `Stage 2: Buy vs Sell` on directional features — fixes the `0/22` Hold collapse), (b) **30-candle normalized OHLC sequence** (1D CNN / Ridge on downsampled candle shapes + Bollinger/NEW0 curves across 6 TFs), (c) **frozen pretrained vision encoder** (e.g., CLIP/DINOv2 embeddings of rendered 6-TF chart PNGs + linear probe — *UNVERIFIED locally; requires future check if offline weights exist, zero installs today*). If (b) or (c) beats the 62-feature baseline by `>= +5%` CV, the input upgrade is proven before spending another minute of owner time.

---

## 2. Ranked Comparison of Knowledge-Transfer Methods

Empirical test on our 120 calls: **pure margin-based active learning gave `+0.0%` over random at `n=50..90`** (`+1.1%` at `n=35`) because uncertainty sampling in a misspecified 62-number space queries label noise (a known failure mode in Settles 2009). Methods below are ranked by **useful bits per owner minute** given his profile (`30–120s` per call, hates grids, likes grading, short notes).

| Rank | Method (Primary Source) | Owner Time / Item | Est. Min / Useful Bit | What It Reveals | What It Misses |
|---|---|---|---|---|---|
| **1** | **Targeted Counterfactual Edits (2-button)** — edit 1 chart feature on a past call & ask *"Still buy?"* (Kaushik, Hovy & Lipton 2020, ICLR) | **12–20s** (2 buttons: Still Yes / Flipped) | **~0.25–0.4 min/bit** *(highest)* | **Exact causal visual features** the 62 numbers miss (wick, range, 4h candle, NEW0 cross); directly separates real rules from correlated noise. | Only probes edits we think to generate; needs synthetic-chart sanity check so edited candles stay realistic. |
| **2** | **Contrast Pairs (2-button)** — two near-identical real charts differing on 1 TF/shape: *"Which is the cleaner Buy?"* (Christiano et al. 2017, NeurIPS) | **15–25s** (Left / Right / Neither) | **~0.3–0.5 min/bit** | **Relative feature weights & setup quality** using 100% real charts; removes calibration drift ("how strict am I today?"). | Does not directly set the **Trade vs Hold** threshold unless paired with a "Neither" button. |
| **3** | **2-Button Grade-Only Teach-Back + Uncertainty (DAgger-style)** — bot shows its call, top 2 reasons & confidence; owner clicks **Agree / Flip** (Ross, Gordon & Bagnell 2011, AISTATS) | **20–35s** (measured R1 median: `32s`) | **~0.5–0.8 min/bit** | Fixes **distribution shift** (queries states where the *bot* actually triggers live, not random timestamps); matches his grading preference. | Without a short tag on flips, shows *where* the bot is wrong but not *which visual cue* broke it. |
| **4** | **Concurrent Think-Aloud Voice Capture** — speak while grading 10–15 high-disagreement charts, local Whisper transcript (Ericsson & Simon 1993, MIT Press) | **45–90s** (speaking is 3–4× faster than typing) | **~0.7–1.2 min/bit** | **Tacit visual cues & sequencing** ("check D, see range since 10:15, wait for confirmation candle") before post-hoc rationalization sets in. | Unstructured text still must be turned into code/features; small `n` per session due to vocal fatigue. |
| **5** | **Critical Decision Method (CDM) Structured Debrief** — 15-min probe on his 5 biggest model-vs-owner disagreements (Klein, Calderwood & MacGregor 1989, *IEEE TSMC*) | **2–3 min/case** (5 cases = 15 min) | **~1.5–2.5 min/bit** | **Rare edge cases, regime switches, & Hold rules** that never show up in brief typed notes. | Very low volume (`5` cases/session); retrospective memory bias if done on old trades instead of fresh charts. |
| **6** | **Pool-Based Active Learning (Uncertainty Sampling)** on current 62 inputs (Settles 2009, UW-Madison TR 1648) | **45–90s** (full produce call) | **~2.0–4.0 min/bit** *(weak today)* | Helpful *only after* inputs are fixed (or for 2-class Buy/Sell boundary refinement). | **Empirically `+0.0%` gain today** on 62 inputs (`n=50–90`); queries ambiguous noise/unmodeled patterns. |
| **7** | **Mining His 562 Real Trades (Local Only)** — entries/exits as implicit labels | **0 min** (already done) | **0 min**, *but noisy* | Real live trade times & contract choices; useful as **negative-sampling / PU-learning** ("positive" = traded, "unlabeled" = non-traded minutes on active days). | **Severe selection bias** (only present when watching; live scalp style ≠ `60m` desk style; Part A proved real-trade direction was coin-flip and exit skill was unverified). |

*Note on PU-learning for Method 7:* You can extract a **Trade-vs-Sit-Out** prior strictly on active trading days (comparing entry minutes vs non-entry minutes within ±30 min), but because his live scalps and desk `60m` reads already disagree, real trades should be treated as a **secondary check**, not primary labels for a `60m` bot.

---

## 3. Honest Sample Size `N` to Judge Any Copy on Real Options

Using the real empirical spread from `owner_calls_priced_v1.csv` (`sd = 57.1%` on late calls, `51.3%` overall, `70.1%` on `h=60m`; strong right-skew `+2.47`):

| True Net Option Edge (`mu`) | `N` (80% power, 1-sided, `sd=57%`) | `N` (80% power, 2-sided, `sd=57%`) | Empirical Bootstrap `N` (1-sided) |
|---|---|---|---|
| **+5% / trade** | `807` trades | `1,024` trades | `~807` |
| **+8% / trade** | `315` trades | `400` trades | `~283` |
| **+10% / trade** | `202` trades | `256` trades | `~181` |
| **+12% / trade** *(late point est.)* | **`140` trades** | **`178` trades** | **`~126`** |
| **+15% / trade** | `90` trades | `114` trades | `~81` |
| **+20% / trade** | `51` trades | `64` trades | `~45` |

- **Crucial SNR finding:** On the *exact same* priced late trades (`n=36`), **underlying SPY return has `1.74×` higher signal-to-noise** than 0DTE option return (`mean/sd = +0.368` vs `+0.212`; `4.2×` higher across all `n=74`) — meaning **3×–18× fewer trades** are needed on SPY to verify directional skill!
- **Therefore, never judge a new copy on `n=20–40` real options.** Gate in two stages: (1) **Copy fidelity & SPY directional edge** first (fast, low variance), then (2) **Real-option P&L gate** only once a rule fires **`>= 150` out-of-sample option trades** across independent days (day-clustered test).

---

## 4. Concrete Next Step (<= 25 Min Owner Time) & Pre-Registered Pass Rule

1. **Zero-owner-time prep first (computer only, clean SPY, never touch blind test `X01–X30`):**
   - Refit on **full-screen moments only** (`m069–119` + graded `R1` + `R2` once finished; drop `m000–068` from 4h/D training) with a **2-stage model** (`Stage 1: Trade vs Hold`; `Stage 2: Buy vs Sell`) and test 30-candle sequence features vs 62-number baseline via 5-fold CV.
2. **One 20–25 min owner session (strictly outside blind test):**
   - **Block A (10 min, 30 items × ~20s):** **Real-chart Contrast Pairs** drawn from historical SPY moments where two charts match closely on the 62 summary numbers (`top-25%` feature similarity) yet differ on **one visual structure** (e.g., 15m range-bound vs clean trend, 1h wick rejection, or 4h candle color). Owner taps **Left / Right / Neither** (2–3 buttons, zero typing) + optional voice think-aloud on 10 pairs.
   - **Block B (10–15 min, 30 items × ~20s):** **2-Button Counterfactual Edits** on 10 of his own `m069–119` confident Buy/Sell calls (3 single-feature edits each: e.g., flip `D/4h` candle, flatten `15m` into range, remove confirmation wick). Owner taps **Still Trade / Flip to Hold**.
3. **Pre-registered Pass Rule (before touching any new blind test or live options):**
   - **Feature-discovery pass:** At least **2 edited/contrasted visual features** flip his decision on **`>= 60%`** of probes (binomial `p < 0.05` vs 25% noise) and are coded cleanly without look-ahead.
   - **Copy-model upgrade pass:** Adding those features + 2-stage Trade/Hold split raises full-screen 3-class CV agreement from **`62.7%` to `>= 72%`** (and Hold recall from **`0%` to `>= 45%`**) on `m069–119 + R1/R2`, with **zero** peeks at any held-out blind set.
   - **Stop/Ask Gate:** Do **not** show the owner any blind-test moment (`X01–X30`), do **not** buy data, and do **not** risk real money until a frozen copy passes `>= 150` out-of-sample option trades on historical OPRA quotes (day-clustered `p < 0.05` after spreads & commissions).
