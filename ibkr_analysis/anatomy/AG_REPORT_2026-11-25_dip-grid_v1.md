# Dip-Buy Calls v2.0 — Full-Grid Test Report

*Pre-registered: 25 Nov 2026 13:08 AEST (`PREREG_2026-11-25_antigravity-dip-grid_v1.md`) | Completed: 25 Nov 2026 13:15 AEST*
*Files: `ag_dip_grid_v1.py`, `ag_dip_grid_results_v1.csv` (all 96,480 combinations, none dropped)*

---

## 1. Verdict (one line per trigger)

- **Trigger A (Fear):** **Keep v2.0** — the grid has some real fold-to-fold signal (rank correlation `+0.27`), and 105 settings beat v2.0 both ways, but **none** sit on a stable plateau (best neighbour score was 60%, below the 70% bar).
- **Trigger B (Deep):** **Keep v2.0** — **the grid cannot choose settings for this trigger** (fold-to-fold rank correlation is `+0.14`, below the `0.20` bar), so no winner is named.
- **Trigger C (Ordinary):** **Keep v2.0** — **the grid cannot choose settings for this trigger** (fold-to-fold rank correlation is `-0.32`, negative, and **0** settings beat v2.0 both ways).

---

## 2. Step 0 — Baseline Reproduction (exact match on every line)

| Line (real SPY quotes 2014–2025; shares 1994–2026) | Our Trades | Exp. Trades | Our Winners | Exp. Winners | Our Mean / Trade | Exp. Mean / Trade |
|---|---|---|---|---|---|---|
| A: `1.05x >= 30d`, 5 days | 20 (1 dropped) | 20 | 75% | 75% | +50.9% | +50.9% |
| B: `1.02x >= 7d`, normal exit | 33 (1 dropped) | 33 | 61% | 61% | +38.5% | +38.5% |
| B money a year at 10% (`2014–19` / `2020–25`) | 17 / 16 | — | 65% / 56% | — | +8.89% / +7.93% | +8.89% / +7.93% |
| v1.2 all: `1.00x >= 7d`, normal exit | 82 (2 dropped) | 82 | 66% | 66% | +19.4% (`-1.4%` / `+39.3%`) | +19.4% (`-1.4%` / `+39.3%`) |
| v1.2 SPY shares (`1994–2026`) | 215 | 215 | 79% | 79% | +0.70% | +0.70% |

---

## 3. Grid Counts, Rule Pass Counts, and Fold-to-Fold Signal

Total tested: **96,480 combinations** (`14,400` Fear A + `77,760` Deep B + `4,320` Ordinary C).
Folds: Fear A = `2014–2021` (8 yrs) vs `2022–2025` (4 yrs), min 6 trades each; Deep B & Ordinary C = `2014–2019` (6 yrs) vs `2020–2025` (6 yrs), min 8 trades each.

| Check | Trigger A (Fear) | Trigger B (Deep) | Trigger C (Ordinary) |
|---|---|---|---|
| Combinations tested | 14,400 | 77,760 | 4,320 |
| Enough trades in both folds | 11,289 | 68,550 | 4,320 |
| Rule 1–2: top 10% & beats v2.0 (`F1->F2` / `F2->F1` / **both**) | 113 / 108 / **105** | 1,780 / 702 / **702** | 0 / 228 / **0** |
| Rule 3: 1994–2013 shares (mean > 0, winners >= 60%), of Rule 1–2 | **105** (9,000 overall) | **561** (60,048 overall) | **0** (3,840 overall) |
| Rule 4: plateau (>= 70% of 1-step neighbours beat v2.0 both ways), of Rules 1–3 | **0** | **162** | **0** |
| Rule 5: fold-to-fold rank correlation (`>= min trades` / all `>= 1` trade) | **+0.27** (`+0.26`) — **PASS** | **+0.14** (`+0.12`) — **FAIL** | **-0.32** (`-0.32`) — **FAIL** |
| Rule 6: v2.1 candidate named | **None (keep v2.0)** | **None (keep v2.0)** | **None (keep v2.0)** |

**Why each trigger stayed on v2.0:**
- **Trigger A:** Baseline v2.0 (`+7.09%` / `+9.09%` a year) already sits in the top 10% of both folds (`+6.93%` / `+8.76%` cutoffs). The best of the 105 combinations that beat it both ways (`RSI < 45, VIX >= 30, 1.03x, >= 14d, 10d hold, 1.5x partial`, `n=19`) only had 6 of 10 neighbours (60%) beat v2.0 on both folds — a narrow spike, not a plateau.
- **Trigger B:** Across all 68,550 eligible combinations, 2014–2019 ranks barely predicted 2020–2025 ranks (`+0.14 < 0.20`), so the grid cannot reliably pick settings. As a bug check, we hand-checked all 25 trades of the highest-scoring Rule 1–4 survivor (`RSI < 35, BB 2.5, Fall -1.5, v1.2, 1.03x, >= 21d, 10d hold`, mean `+172.7%`, winners `64%`) directly from the raw quote file: every quote is real (no bug), but the mean is skewed by a few tiny-premium 2017–2021 lottery rallies (`+1,496%`, `+753%`, `+680%`; median trade only `+20.0%`, with three straight losses in 2022–2024). Rule 5 did its job.
- **Trigger C:** What ranked near the top in 2014–2019 ranked near the bottom in 2020–2025 (`-0.32` correlation), and no top-10% setting from 2014–2019 beat v2.0's `+19.32%` a year in 2020–2025.

---

## 4. Baseline Summary (no v2.1 candidates passed)

Each trigger tested on its own on real SPY call quotes (`2014–2025`, 12 years). Money a year is at 10% sizing; current v2.0 sizes (`A 15% / B 10% / C 5%`) are unchanged.

| Trigger (v2.0 Baseline) | Trades / yr (`n`, dropped) | Winners | Mean / Trade | Money a Year at 10% (Fold 1 / Fold 2) | Largest Drop at 10% | 1994–2013 Shares (`n`, win, mean) | Realised \$5k at Current v2.0 Size (end / drop) |
|---|---|---|---|---|---|---|---|
| **A. Fear** (`RSI<35, VIX>=30, 1.05x >=30d, 5d`) | 1.7/yr (`20`, drop 1) | 75% | +50.9% | +7.09% / +9.09% | 8.1% | `54`, 61%, +1.63% | At 15%: \$19,098 / 12.2% |
| **B. Deep** (`v1.2, BB 2 or Fall -1.5, VIX<30, 1.02x >=7d, X0`) | 2.8/yr (`33`, drop 1) | 61% | +38.5% | +8.89% / +7.93% | 39.3% | `44`, 75%, +0.92% | At 10%: \$13,718 / 39.3% |
| **C. Ordinary** (`v1.2 not deep, VIX<30, 1.00x >=7d, X0`) | 4.6/yr (`55`, drop 2) | 64% | +14.4% | -8.31% / +19.32% | 42.6% | `95`, 80%, +0.70% | At 5%: \$7,188 / 23.5% |

*(Because no v2.1 candidate passed Rules 1–5, no candidate sizing table is shown.)*

---

## 5. What Could Not Be Checked and Why

- **Real option quotes before 2014 and in 2026:** Local option quotes cover `2014-01-02` to `2025-12-23` only. Older years (`1994–2013`) were checked on SPY shares only (Rule 3), so option pricing and partial exits could not be tested on 1994–2013 or 2026.
- **Intraday fills and live slippage:** Quotes are end-of-day only. Intraday hits of the 1.5x / 2.0x partial-exit levels, wide spreads on panic closes, and actual broker fill quality could not be measured.
- **Joint three-trigger interaction:** Each trigger was searched on its own as specified; Trigger C held the "not deep" boundary fixed at v2.0's depth rule (`BB(20, 2) | Fall -1.5 sd`) and `VIX < 30`.
- **Missing quotes:** Trades without a valid entry or exit quote (or strike outside `max($2, 0.6% of spot)` or `ask < $0.05`) were dropped and counted (`1–2` trades on the baselines; up to `161` on far-OTM grid corners where cheap calls had `ask < $0.05`). Two dates in the raw parquet (`2014-02-18`, `2020-06-22`) had exact duplicate rows (`6,375` duplicates removed; identical bid/ask).

*Note: All figures are historical research diagnostics only — not proven future results and not financial advice. Any future rule change should be tested in forward paper trading first.*
