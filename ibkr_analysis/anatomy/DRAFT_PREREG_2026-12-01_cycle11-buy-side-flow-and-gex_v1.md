# DRAFT Pre-registration: Cycle 11 — Buy-Side 0DTE/1DTE Using Untapped Non-Chart Signals (1s Order Flow + Repricing Lag + Intraday GEX + Compact Confluence)

Status: **DRAFT — contingent on Cycle 8 L4 results; awaiting owner approval to run.** (Prepared 2026-12-01 10:15 AEST.)
Zero code executed; sealed `May–Oct 2026` SPY half untouched.

---

## 1. Why This Line (Fixing Cycle 8's Overfit + Adding Untapped Non-Chart Inputs)
What is **already closed** (NOT repeated):
- Chart-only models (Cycles 0–3, 6, 9/9b): `0` to `+1%` lift vs `1%–2%` spread.
- 1-minute SPX option-quote direction signals (`PREREG_2026-11-27_spx-option-quote-signals_v1.md`: vol-gauge change, leak-free skew, 5m options-move-first, ATM spread): all `AUC 0.49–0.52`, closed.
- Single-leg passive mid limits / resting TP (Z13 + Cycle 7): closed.

What **IS genuinely new and already on disk** (zero paid pulls):
1. **Fixing Cycle 8's laptop overfit:** In `cycle8_laptop.log`, feeding **212 raw chart columns** into a neural net trained on only **78 days** (`Nov 2025 – Feb 2026`) caused severe overfitting (`chart -0.055`, `both -0.050` check corr), while **`flow` alone was positive (`+0.018 / +0.021 / +0.023`)**. Replacing 212 collinear columns with **12–16 orthogonal composite confluence scores** (trend agreement, EMA stack, multi-TF TA consensus, Nison/pattern net score, range/VWAP location) lets the transformer combine order flow + confluence without memorizing 78 days.
2. **Intraday SPY Dealer GEX (`train2 ~/mm/gex/oi/`, already paid `\$12.64` on 26 Nov):** In `PREREG_2026-11-26_spy-gex-intraday_v1.md`, `GEXN` (scale-free dealer gamma), `FLIP` (distance to gamma flip), and `PIN` (distance to max-gamma strike) already showed **real steady signal** on BOTH 60-minute direction (`AUC 0.549`, `5/6` read months `> 0.50`, independent of price trend) AND move size (`1.43x–1.54x` bigger moves when `GEX < 0`). Never fed into a real-quote 0DTE/1DTE buy-side model.
3. **1-second SPY vs 1-minute Option Repricing Lag & Microstructure Burst:**
   - Using `bbo-1s` SPY quotes (`equs-mini-*.bbo-1s.csv.zst`) alongside `cbbo-1m` option quotes (`claude_cache_spy0dte` + `claude_cache_spy1dte`), measure:
     - **Short-horizon order-flow burst** (last `5s / 15s / 60s` bid-ask size imbalance, microprice pressure, tick-direction persistence, spread widening — strictly winsorized for `> 20c` stub-quote spikes caught in our audit);
     - **Option repricing lag at `e:00`** (SPY's last `10s / 30s` move vs the option's last-minute delta-adjusted move: has the option quote lagged a sudden 1-second SPY burst?).

---

## 2. Data, Split & Strict Firewall
- **Universe:** SPY 0DTE (`claude_cache_spy0dte`) and SPY 1DTE (`claude_cache_spy1dte`), `2025-11-03 .. 2026-10-29` (`247` days with `1s` SPY BBO + intraday GEX OI).
- **Split (identical to Cycle 8):**
  - **Train:** `2025-11-03 .. 2026-02-28` (`78` days).
  - **Choose / Tune:** `2026-03-01 .. 2026-04-30` (`43` days) — model choice, horizon (`1m / 5m / 15m`), instrument (`0DTE` vs `1DTE`), and forecast bar chosen **ONLY** here.
  - **Sealed Confirm:** `2026-05-01 .. 2026-10-29` (`126` days) — **predicted only, NEVER scored** unless `Mar–Apr 2026` clears every bar below; read **ONCE** at most.

---

## 3. Model Architecture & Ablations (Colab L4 + `train2`)
Every design obeys the owner's 1 Dec rules: **multi-TA + trend + pattern confirmation included**, **no forced trades** (fixed absolute forecast bar), **no per-day trade cap**, **one position at a time**, **transformer sequence model** for the 1-second flow window.

- **Data hygiene fix (from 1 Dec audit):** Filter/winsorize `equs-mini` 1-second stub quotes where `spread > 20c` or `|1s jump| > \$2` before computing `mid` and rolling 300s `sig`.
- **4 clean ablations (same train/check split):**
  1. `FLOW_CLEAN`: 1-second order-flow transformer (winning window/hyperparams from Cycle 8 L4) with stub-quote cleaning.
  2. `GEX_CONF_COMPACT`: 4 intraday GEX inputs (`GEXN`, `FLIP`, `PIN`, `GEX_sign * move`) + **14 compact composite confluence inputs** (trend agreement, daily/4h/15m/1h trend, multi-TA consensus, Nison/EMA net confirmation, VWAP/range location, option straddle richness) — regularized small model so 78 days cannot overfit.
  3. `LAG_FLOW`: `FLOW_CLEAN` + option repricing lag features at `e:00`.
  4. `FULL_BLEND` (primary hypothesis): `FLOW_CLEAN` + `GEX_CONF_COMPACT` + `LAG_FLOW`.
- **Targets & Execution:**
  - Train on standardized SPY forward returns (`1m / 5m / 15m`) AND real-quote ATM option return proxy (`0DTE` and `1DTE`).
  - Real-quote scoring via `confluence_bench_v1.py` (buy at ask at `e:00`, sell at bid at `e + 15m` — and test `5m` exit too if `1m/5m` flow carries short-lived edge!).
  - **Fixed unbiased controls** (from our `confluence_v8_eval.py` audit patch):
    - **Day-clustered `t`**;
    - **Random-side shifted null** (primary unbiased null, 300 draws);
    - **Forward-only same-side shift null** (no backward hindsight into prior move, 300 draws);
    - **Without best 3 trades (`wo3`)**, **calls vs puts**, and **both quarters** (`May–Jul` vs `Aug–Oct` on Confirm).

---

## 4. Pre-Set Pass Bar (Fixed Before Running)
- **Choose-stage gate (`Mar–Apr 2026`, `43` days) — must clear ALL to earn ONE read of sealed `May–Oct 2026`:**
  1. At least `60` trades (no cap, absolute forecast bar);
  2. Mean return at bid **`> +1.0%`** per trade AND **`wo3 > 0%`**;
  3. Positive in both `Mar` and `Apr`;
  4. Random-side null **`p <= 0.05`** AND forward-only null **`p <= 0.05`**;
  5. `FULL_BLEND` or `FLOW_CLEAN` beats compact confluence alone (proving the non-chart data adds real edge).
- **Confirm-stage PASS (Sealed `May–Oct 2026`, read ONCE):**
  1. Mean return at bid **`> 0%`** and **`wo3 > 0%`**;
  2. Positive in **both quarters** (`May–Jul` and `Aug–Oct`) and **both sides** (`calls > 0%` or single-side explicitly pre-selected on Mar–Apr);
  3. **Day-clustered `t >= 2.0`**;
  4. **Random-side null `p <= 0.05`** AND **forward-only null `p <= 0.05`**.

---

## 5. Trigger
- **Do NOT start Cycle 11 until Cycle 8 L4 results are scored** with the fixed `confluence_v8_eval.py`. Cycle 8 tells us whether 1-second flow carries genuine signal on L4 (`L = 600s`, `D = 128`), and which horizon (`1m / 5m / 15m`) works best, before spending time packing Cycle 11.
