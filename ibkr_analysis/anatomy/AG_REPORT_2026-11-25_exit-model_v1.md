# Dip-Buy Calls v2.0 — Intraday Exit Model Report

*Pre-registered: 25 Nov 2026 13:31 AEST (`PREREG_2026-11-25_antigravity-exit-model_v1.md`) | Completed: 25 Nov 2026 13:42 AEST (clock-read)*
*Files: `ag_exit_model_v1.py`, `ag_exit_trades_v1.csv` (85 trades, 0 dropped), `ag_exit_summary_v1.json`*

---

## 1. Verdict

**Keep the simple exits (A: 5 trading days; B & C: first close above the 5-day average)** — none of the three pre-registered exit model families beat the simple exits on real 2016–2025 close bids (and none passed the 300-run intraday placebo test, either at the daily close or in the separate every-15-minute estimate-only check).

---

## 2. Step 0 — Exact Reproduction & 2016–2025 Baseline to Beat

`optB_partBE_exit_model_v1.py` ran unchanged and matched every expected number to the digit:

| Row | Trades | Mean (base -> Part BE) | Winners (base -> Part BE) | Money a year at 10% (1st half ; 2nd half) |
|---|---:|---|---|---|
| Step 0 `A+B` (`2014–2025`, real) | 45 | +45.8% -> +50.3% | 67% -> 38% | +11.50 -> +4.69 (`14–19`) ; +17.75 -> +15.12 (`20–25`) |
| Step 0 `C` (`2014–2025`, real) | 55 | +10.1% -> +25.7% | 62% -> 49% | -10.65 -> -4.62 (`14–19`) ; +17.72 -> +22.66 (`20–25`) |
| **Line to beat: `A+B` (`2016–2025`, real)** | **39** (11 / 28) | **+51.4%** | **69.2%** | **+16.49 (`16–19`) ; +17.75 (`20–25`) ; +17.25 (all)** |

*(2016–2025 baselines by trigger: A `n=18`, win 72%, mean +45.9%, +2.06 / +11.11; B `n=21`, win 67%, mean +56.1%, +14.43 / +6.64; C `n=46`, win 65%, mean +17.7%, -9.14 / +17.72. All 522 holding days had 100% 1-minute bar coverage.)*

---

## 3. Results by Family (Leave-One-Year-Out 2016–2025, Primary = A+B, `n = 39`)

### Track 1 — Daily Close Decision Using Intraday Bars (REAL CLOSE BIDS — OFFICIAL VERDICT)

| Family (A+B, `n=39`) | Winners | Mean / Trade | Money/yr `16–19` / `20–25` / All | Days Held (early / late) | Largest Drop 10% | Ex-2-Best Money/yr | Placebo (300 runs) | Verdict |
|---|---:|---:|---|---|---:|---:|---:|---|
| **Baseline (simple exits)** | **69.2%** | **+51.4%** | **+16.49 / +17.75 / +17.25** | **3.72** | **21.1%** | **+10.94** | — | **KEEP** |
| **F1: Optimal stopping (ridge)** | 56.4% | +28.4% | -2.46 / +15.24 / +8.16 | 4.36 (33% / 59%) | 45.0% | +2.98 | 77.7% (233/300) | NOT CONFIRMED |
| **F2: Logistic "bounce over"** | 61.5% | +15.4% | +1.39 / +7.89 / +5.29 | 1.10 (90% / 3%) | 11.9% | +1.67 | 40.3% (121/300) | NOT CONFIRMED |
| **F3: Intraday override rules** | 59.0% | +46.6% | +12.81 / +16.95 / +15.29 | 3.77 (18% / 31%) | 27.7% | +9.00 | 52.0% (156/300) | NOT CONFIRMED |

*Single-trigger / C check (Track 1, money/yr `16–19` / `20–25`):*
- **A (`n=18`, base +2.06 / +11.11):** F1 +2.04 / +16.37 (win 78%); F2 -1.22 / +4.96; F3 -0.94 / +7.39.
- **B (`n=21`, base +14.43 / +6.64):** F1 -4.49 / -1.14 (win 38%); F2 +2.61 / +2.93; F3 +13.75 / +9.55.
- **C (`n=46`, base -9.14 / +17.72):** F1 -6.47 / +19.03; F2 -1.38 / +6.36; F3 -12.26 / +20.92.

### Track 2 — Every-15-Minute Intraday Check (`ESTIMATE ONLY` — Does NOT Count Toward Verdict)

*Per your 13:29 AEST request, we also checked every 15 minutes (`09:45–16:00 ET`, 13,463 checkpoints), pricing intraday sales via Black-Scholes using prior-close real-quote IV (real close bid at 16:00). Calibration on 520 real closes showed median abs error \$0.18 (7.3% of paid), mean abs error \$0.33 (13.6% of paid), and a **+3.3% upward bias** because real IV drops during dip rebounds.*

| Family (`ESTIMATE ONLY`, A+B `n=39`) | Winners | Mean / Trade | Money/yr `16–19` / `20–25` / All | Days Held (intraday %) | Drop 10% | Ex-2-Best | Placebo (300) | Reading |
|---|---:|---:|---|---|---:|---:|---:|---|
| **Baseline (real close bids)** | **69.2%** | **+51.4%** | **+16.49 / +17.75 / +17.25** | **3.72 (0%)** | **21.1%** | **+10.94** | — | Reference |
| **15m-F1: Optimal stopping** | 53.8% | +12.8% | -8.34 / +10.35 / +2.87 | 4.18 (80%) | 45.8% | -1.81 | 4.3% (13/300) | Worse both halves |
| **15m-F2: Logistic classifier** | 41.0% | +60.8% | +6.02 / +18.30 / +13.39 | 6.46 (18%) | 46.0% | -0.86 | 98.3% (295/300) | Worse overall & 16–19; win -28pp |
| **15m-F3: Intraday +75% & fade** | 74.4% | +59.0% | +18.77 / +22.40 / +20.95 | 2.59 (56%) | 10.4% | +16.71 | **16.0%** (48/300) | **Fails placebo** (med +23.59) |

*(15m Trigger C `n=46`, base -9.14 / +17.72: 15m-F1 -5.95 / +9.77; 15m-F2 -8.35 / +23.81; 15m-F3 -9.14 / +18.09.)*

---

## 4. What the Models Actually Learned (in Plain Words)

- **Optimal stopping (`EOD-F1`, `15m-F1`):** Mostly learned **hold longer** (sold later on 59% of EOD trades, days `3.7 -> 4.4`, hurting deep dips B badly: winners `67% -> 38%`, money/yr `+9.76 -> -2.48`). Top 3 inputs (EOD): current call profit (`+0.096`), close vs VWAP (`-0.014`), close position in range (`+0.010`). Current profit overwhelmed the intraday inputs 7-to-1.
- **Logistic classifier (`EOD-F2` vs `15m-F2`):** At the close (`EOD-F2`), it learned **"sell at once"** — exiting on day 1 in 90% of trades (`days 3.7 -> 1.1`), cutting winners short (top 3 inputs: relative intraday range `+0.309`, first-hour return `-0.151`, current profit `-0.148`). Every 15 minutes (`15m-F2`), it flipped to **"hold longer"** (`days 3.7 -> 6.5`, 82% later, winners `69% -> 41%`, ex-2-best `-0.86%`).
- **Rule lists (`EOD-F3`, `15m-F3`):**
  - At the close (`EOD-F3`), training picked "sell early if profitable & closed in bottom 35% of range (`q_fade=0.35`), else hold past baseline if closed in top 20% above VWAP (`q_strong=0.80`)" in 8 of 10 folds. On real bids it slightly lagged the baseline in both halves and landed dead-centre of shuffled placebos (`52%`).
  - Every 15 minutes (`15m-F3`), training picked "sell intraday once estimated call reaches `+75%` and dips `0.1%` from the high" in 9 of 10 folds. **Why it failed the placebo (`16%`, placebo median `+23.59%`):** the 15-minute fade check added zero skill (random shuffled timing beat it 84% of the time); the apparent `+20.95%` came purely from taking profit at `+75%` on an **estimated** Black-Scholes price that ignores intraday IV crush (`+3.3%` upward bias on real closes) and real intraday bid-ask spreads.

---

## 5. What Could Not Be Checked and Why

- **Real intraday option quotes:** Local option data has end-of-day bids/asks only (`2014–2025`). Whether a real broker limit order at `+75%` intraday (as hinted by `15m-F3`) would actually fill once live bid-ask spreads and intraday IV crush are included cannot be tested without real intraday option quotes or live paper-trading fills.
- **Years before 2016 and 2026:** 1-minute SPY bars start `2016-01-04`, and option quotes end `2025-12-23`, leaving 39 A+B trades (`11` in 2016–2019, `28` in 2020–2025) — too small a sample to reliably fit complex multi-feature exit models without overfitting.
- **Live execution friction:** Closing auction slippage, wider spreads on panic days, and partial fills are not in the historical EOD quotes.

*Historical research diagnostics only — not proven future performance and not trading advice. Keep the simple v2.0 exits; if you ever want to test an intraday profit-taking limit order (e.g. +50% to +75%), it must be tested with real intraday quotes or forward paper trading first.*
