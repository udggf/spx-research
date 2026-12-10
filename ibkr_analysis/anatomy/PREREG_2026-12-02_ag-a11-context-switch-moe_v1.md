# PREREG Cycle A11: Dynamic Cross-Timeframe Context-Attention Mixture-of-Experts (`ContextSwitch-MoE v1` on Modal A100)

**Status:** **COMMITTED TO GIT BEFORE FIRST RUN (2 Dec 2026; see the takeover note at the end for the real commit time; owner approved "Go" at 09:21 AEST + replay-note context additions at 09:25 AEST).**
**Compute & Privacy:** Pure market data ONLY (`train2` -> Modal A100 via `~/mm/modal_venv`; zero owner trade/replay files ever leave the laptop). Estimated Modal A100 spend: **`~US$0.60 – US$1.80`** (`20` compact sequence runs + `1` shuffled-outcome sanity run; hard cap **`US$3.50`**, within the owner's `US$8` limit).

---

## 1. Motivation, Nearest Earlier Tests & Why This Is Non-Circular
- **Owner's design principle (2 Dec 2026, 09:05 & 09:25 AEST):** Candlesticks, midline holds/losses, failed multi-push attempts, `1m/5m/15m/30m` overstretch, `4h/Daily` stretch, `Volume/VWAP`, `RSI`, `MACD`, `NEW0`, momentum speed, and 6-TF `up/down/side` slopes are **context, NOT rigid `if / and` gates**. Even a human misjudges which lens applies in a given tape; the network must act as a **dynamic context switch** learned from real market outcomes, defaulting to **`WAIT`** whenever edge does not clear costs.
- **Nearest earlier tests & how A11 fixes each failure mode:**
  1. `Cycle 3` (generic sequence Transformer on all 1m bars -> `AUC ~0.51`): predicted every minute's 15m return without a cost-hurdle `WAIT` action. **Fix:** A11 trains a **drift-removed, `7.0c`-hurdle utility + policy MoE** with an explicit **`WAIT = 0` abstain output** and 3 trade-management exit styles.
  2. `Rejected Way-of-Trading Pilot` (`REVIEW_INDEPENDENT_2026-12-01_pilot-methodology_v1.md`): circular because it copied hardcoded `if/else` rules. **Fix:** Zero `if/else` rule labels; trained directly on causal market outcomes.
  3. `Cycle A9` (`-5.13c`) & `Cycle A10` (`+6.89c` OOF / `+11.83c` & `+1.03%` `1DTE` forward, `t < 2.0`): static R/T gates flipped sign across eras (`R`: `+23.7c -> -1.8c`; `T`: `-0.5c -> +17.4c`), and neither included `Volume`, `VWAP`, `RSI`, `MACD`, `30m`, or `6-TF` `up/down/side` slopes found in the owner's 152 replay notes (`vol: 165`, `rsi: 165`, `new0: 165`, `boll: 164`, `ma: 30`, `macd: 29`, `"30m"`, `"momentum speed"`).
  4. `Cycle 31` (`187ccee`: `-1.57c` / `-0.82c` on `29` binary `if/and` events at `15m`): discrete binary `if/and` cells at `15m` did not carry over. **Fix:** Continuous multi-bar sequence attention + joint entry & multi-scale exit-style selection (`M1/M2/M3`) on `1DTE` options.

---

## 2. Architecture (`ContextSwitch-MoE v1` — Zero `if/else` Gates)

### A. Causal Multi-Timeframe Inputs at Every Minute `t` (`09:40 .. 15:40` NY, strictly `<= t`)
1. **`1m` Sequence Stream (`24 × 12` tensor, last 24 `1m` bars `[t-23 .. t]`):**
   Signed body/range, upper wick/range, lower wick/range, body/`med_body20`, **`log1p(vol / med_vol20)` (volume surge/dry-up)**, `1m` Bollinger pos, `5m` Bollinger pos, **`1m` RSI(6)**, **`1m` MACD histogram/`atr1`**, **`(close - session_VWAP) / (3 × atr1)`**, `(close - ma20_1m)/atr1`, `1m` range/`atr1` -> encoded by a **2-layer Causal Self-Attention encoder (`d = 64`, `4` heads, dropout `0.20`)**.
2. **`5m / 15m / 30m` Structure Stream (`8 × 10` tensor, 8 steps `[t-35m .. t]`):**
   `5m` body/range, upper wick, lower wick, **`5m` volume ratio**, `5m` Bollinger pos, `15m` Bollinger pos, **`30m` Bollinger pos**, **`5m` RSI(6)**, **`5m` MACD histogram**, `5m` momentum speed -> **Cross-Attended** against the `1m` stream.
3. **Macro, Indicator & Regime Context Vector (`48` continuous features):**
   - Multi-TF Bollinger (`15m`, **`30m`**, `1h`, `4h`, `Daily` + stretch counts);
   - **6-TF `up / down / sideways` midline slopes** (`1m`, `5m`, `15m`, `30m`, `1h`, `Daily EMA` stack);
   - **Multi-TF `RSI` (`15m`, `1h`, `Daily`), `MACD` histograms (`15m`, `1h`), and `NEW0` (`1h`, `4h`)**;
   - Candlestick patterns (`1m`, `15m`, `1h`), failed multi-push counts, `1m/5m` midline hold, **momentum speed (`3m` ROC & `3m-vs-10m` acceleration)**;
   - Forming `4h` & `Daily` push and tail ratios, `1h` flip, `dist_sup15`, `dist_res15` (including intraday `HOD/LOD` & yesterday `H/L`), `5m` bandwidth ratio, prior-close `VIX` level & 5d change, opening gap, and `time-of-day` `(sin, cos)`.

### B. 4 Specialist Experts + Dynamic Attention Router + Explicit `WAIT` Head
- **4 Specialist MLP Heads (`d = 64 -> 48 -> 6`), each scoring `2 sides ({Call, Put}) × 3 exit styles`:**
  - `M1 (Quick Target / Overstretch Harvest)` | `M2 (Midline-Hold + Multi-Push Break)` | `M3 (Multi-TF 5m/15m Runner)`.
- **Context-Attention Router `G(context)`:** Softmax weights `(g_1..g_4)` blending the 4 experts (`sum = 1`) against **`WAIT = 0`**.
- **Dual Huber-Utility + Soft-Policy Loss (`4` seeds/fold):** Drift-removed, `7.0c`-cost-hurdle reward $R(t, s, m) = \text{clip}(\text{move\_cents} - \bar{\mu}_{\text{train}}(s, m) - 7.0, -150, +250)$, early-stopped and threshold-calibrated strictly on each fold's chronological inner validation window (`0` trades on uncertain days; max 2/day, 1 open at a time).

---

## 3. Expanding Walk-Forward Folds, Expected `t`, and Pre-Registered Pass Bars

| Fold | Train Window | Inner Val (Early Stop & `thr_val`) | Out-of-Sample Test Window | Scored On |
|---|---|---|---|---|
| **Fold 1** | `2018-12 .. 2021-06` | `2021-07 .. 2021-12` | **`2022-01 .. 2022-12`** (`~251`d) | SPY `+1m` yardstick |
| **Fold 2** | `2018-12 .. 2022-06` | `2022-07 .. 2022-12` | **`2023-01 .. 2023-12`** (`~250`d) | SPY `+1m` yardstick |
| **Fold 3** | `2018-12 .. 2023-06` | `2023-07 .. 2023-12` | **`2024-01 .. 2024-10`** (`~210`d) | SPY `+1m` yardstick |
| **Fold 4** | `2018-12 .. 2024-04` | `2024-05 .. 2024-10` | **`2024-11 .. 2025-10`** (`~250`d) | SPY `+1m` yardstick |
| **Fold 5 (Block C)** | `2018-12 .. 2025-04` | `2025-05 .. 2025-10` | **`2025-11 .. 2026-04`** (`~123`d) | SPY + **`SPY 1DTE ATM` (Primary)** & `0DTE` real OPRA quotes (`$1.40` comm, `missing bid = $0`) |

- **`May–Oct 2026` (`2026-05-01 .. 2026-10-30`):** **NOT LOADED OR UPLOADED TO MODAL.**
- **Expected `t`:** `2.6–3.2` on Folds 1–4 (`~961`d) at `+12c`; `2.0–2.5` on Fold 5 (`123`d) `1DTE` at `+4.5%`.
- **PASS BARS (all 4 required to earn one read of `May–Oct 2026` + forward paper):**
  1. **Shuffled-Outcome Sanity Run (Fold 4):** `|mean| < 2.0c` or `|t| < 1.5`.
  2. **Walk-Forward SPY Persistence (Folds 1–4 pooled, `2022 .. Oct 2025`):** Mean **`>= +12.0c`** (`t >= 3.0`, `>= 3/4` folds `> 0`, w/o best 5 `> 0`, `>= 95%` vs `500` random draws).
  3. **Zero Long-Drift Illusion:** Drift-removed walk-forward mean **`> +6.0c`** (`t >= 2.2`).
  4. **Real Option Quotes (Fold 5 `Nov 2025 – Apr 2026`, `SPY 1DTE ATM` primary, `$1.40` comm):** Mean net **`> 0%`** (`t >= 2.0`, w/o best 3 `> 0`).

---

## 4. Takeover note (2 Dec 2026, 09:41 AEST, Claude; owner: "Antigravity usage went out, carry on")
- **State found:** this file and the three scripts were written but NOT committed (the "09:32" in the first draft of the status line was not true). Nothing had been uploaded to train2 and nothing had run. This commit is the first one, made before any run.
- **Review before the first run (all three scripts read in full):** no look-ahead found.
  - Every higher-timeframe input uses completed bars only (shifted by one), or the forming bar built from minutes up to the decision minute.
  - Entry is the close of the minute after the decision; every exit is decided on one minute and filled at the next minute's close.
  - Every label ends the same day (15:55), so the train / validation / test windows cannot overlap through a label.
  - Context inputs are standardised on the training window only; the threshold is chosen on the inner validation window only.
- **One code change before the first run:** in the scorer, bar 1 now also passes when the shuffled model takes zero trades (before, zero trades would have failed bar 1 by a default value, which is not what the bar says).
- **Things this test cannot show (written before the result):**
  - 2022 to April 2026 were already used by cycles A8, A9, A10 and 31, and A11's inputs were chosen after A10's results on them. A pass on these folds is weaker evidence than its t-value suggests; the one read of May-Oct 2026 is the real test.
  - The inputs are price, volume and indicators only: the same information family that reached 0.51-0.55 in cycles 3 and 8-22. There is no option-chain state.
  - Before 2022 the training rows are every second minute (script: `is_full_1m`); all test windows use every minute.
- **Owner's rule "no money test under out-of-sample AUC 0.60":** A11 has no AUC gate; its four bars in cents stand in for it, as the owner approved with "Go". Flagged here so it is not lost.
