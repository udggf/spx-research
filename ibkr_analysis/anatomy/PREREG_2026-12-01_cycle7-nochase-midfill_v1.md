# Pre-registration: Cycle 7 — No-Chase Mid-Limit Entries & Passive Take-Profit Exits on Real Trade Prints

Filed: **2026-12-01 10:05 AEST** (before writing or running any Cycle 7 code).
Owner directive (1 Dec 2026): "Running cycle8 on colab now all approved."

---

## 1. Question & Motivation
Z13 (`PREREG_2026-11-26_zdte-search_v1.md`) proved that **chasing** after an unfilled mid limit ("post at mid, cross after 1/3/5 min") loses `-0.4c` to `-2.6c` per leg on SPY 0DTE ATM options because the 5–15% of unfilled orders are the exact minutes price runs away.

Z13 left **two single-leg passive execution questions open** for Cycle 7:
1. **Part A — No-chase passive entry at mid:** If we post a BUY limit at mid `M` at minute `e`, wait `W = 1` minute (secondary `W = 2`), and **CANCEL (never chase)** if unfilled, does saving ~`0.5%–1.0%` of entry spread outweigh the adverse selection of missing the fast winners?
2. **Part B — Resting passive take-profit exit:** If we cross the ask on entry (zero missed winners) and rest a SELL limit at the `+8%` take-profit price while holding, does intra-minute fill capture + saving the exit half-spread meaningfully lift the `+8% / -11% / 15m` exit?

---

## 2. Data (Zero Clean 2025–26 Data Spent)
- **Period:** SPY 0DTE, **246 trading days of 2023** (`2023-01-03` to `2023-12-29`), split into H1 (`Jan–Jun 2023`) and H2 (`Jul–Dec 2023`).
- **Quotes:** `rev0_mm/in/opra_0dte/<date>.parquet` (1-minute OPRA BBO snapshots stamped at exact `HH:MM:00` NY).
- **Real trade prints:** `optB_out_v1/zdte_v1/z13_tradebars_0dte.parquet` (1-minute option trade OHLC bars covering `[m:00..m:59]`, verified by Z13's alignment diagnostic).
- **Disclosure:** `confluence_v1` and `confluence_v3` used 2023 for early-stopping validation (slightly seen for direction, never seen for passive execution). We include an **unconditional random book** on the same 246 days as a pure zero-overfit execution benchmark.
- **Sealed data untouched:** `2025-11-03 .. 2026-04-30` is NOT touched in this run (only opened if 2023 passes); **`2026-05-01 .. 2026-10-30` remains completely sealed.**

---

## 3. Signal Books & Rules (Fixed Before Running)
All books use the owner's 1 Dec rules: **no trade cap, no stop-after-loss, one position at a time**, ATM strike chosen causally at minute `e` (`e` in `09:45..15:30` NY) by minimum `|call_mid - put_mid|` with `ask > 0`.

**Three signal books:**
1. **`random`:** 1–2 random times per day (seed 0, same generator as `confluence_bench_v1.random_cands`, extended to 8 random signals/day so trade count matches `v1 top 5%` at ~`1,000+` trades).
2. **`v1_top5`:** `confluence_v1_preds.parquet` (`full`), top 5% of 2023 per side, higher excess side chosen.
3. **`v3_q1`:** `confluence_v3_preds.parquet` (`s_cq`, `s_pq`), absolute bar `max(s_cq, s_pq) >= +1.0`.

**Entry policies (Part A):**
- **`CROSS_ALL` (baseline):** Buy at `ask` at minute `e:00`.
- **`MID_NOCHASE_1M` (primary, `W = 1`):**
  - Limit price `M = ceil(round((bid + ask) / 2 * 100, 6)) / 100` at minute `e:00`. (If `ask - bid <= 0.015`, i.e., 1-cent market, `M = ask` and fills immediately at `e:00`.)
  - **Strict fill proxy (primary):** for `spread >= 2c`, filled at `M` iff a real trade printed **strictly through** `M` (`low <= M - 0.01`) in minute `e` (`[e:00..e:59]`).
  - **Loose fill proxy (diagnostic upper bound only):** `low <= M`.
  - If unfilled, **cancel and skip** (no chase; `busy` unchanged).
  - First exit check starts strictly AFTER the fill minute (`m >= e + 2`, or `m >= e + 1` for immediate 1-cent-spread fills), closing by `e + 15` (same clock horizon as `CROSS_ALL`).
- **`MID_NOCHASE_2M` (secondary, `W = 2`):** same with 2-minute window (`[e, e+1]`), first exit check `m >= e + 3`.
- **Adverse-selection decomposition (diagnostic):** For every `MID_NOCHASE` book, also report the return of the **exact filled subset priced at the entry `ask`** vs the **unfilled (missed) subset priced at the entry `ask`**, cleanly separating spread saved (`ask - M`) from adverse selection (`filled_at_ask - cross_all`).

**Exit policies (Part A & Part B):**
- **`plain_15m` (primary for Part A):** hold to `e + 15` (or `15:55`), exit at bid (`NaN` bid = `\$0`).
- **`quick_8_11_15m` (primary for Part B):** `+8%` take-profit, `-11%` stop-loss, `15m` time exit.
  - **Baseline (`BID_TP`):** checked at end-of-minute bid (`bid / entry_px - 1 >= +0.08` or `<= -0.11`).
  - **Resting TP (`PASSIVE_TP`, strict fill):** while holding, a SELL limit rests at `tp_px = floor(round(entry_px * 1.08 * 100, 6)) / 100`. In each minute `m` (`[m:00..m:59]` before end-of-minute quote `m+1:00`), if end-of-minute `bid / entry_px - 1 <= -0.11`, **conservatively trigger SL first** (no optimistic intra-minute ordering); otherwise if trade bar `high >= tp_px + 0.01` (strict trade-through), fill exit at `tp_px`. (Also report loose proxy `high >= tp_px` as diagnostic.)

---

## 4. Controls & Pre-Set Pass Bar (Fixed Before Running)
Every cell reports: trade count `n`, fill rate `%`, mean return `%`, mean without best 3 (`wo3`), H1 (`Jan–Jun`) / H2 (`Jul–Dec`), calls vs puts, day-clustered `t`, and adverse-selection gap (`filled_at_ask` vs `missed_at_ask`).

- **Part A PASS (No-chase mid entry worth testing on Nov 2025 – Apr 2026):** ALL must hold on `MID_NOCHASE_1M` (strict fill) with `plain_15m`:
  1. Beats `CROSS_ALL` by **`>= +0.5%`** per trade on BOTH `v1_top5` AND `random`;
  2. Beats `CROSS_ALL` in **both halves of 2023** (`H1` and `H2`) on both books;
  3. Fill rate **`>= 50%`** on both books;
  4. On `v1_top5`, mean return at mid `> 0%` and `wo3 > 0%`.
- **Part B PASS (Resting passive TP worth adopting):** ALL must hold on `PASSIVE_TP` (strict fill) with `quick_8_11_15m`:
  1. Beats `BID_TP` by **`>= +0.5%`** per trade on BOTH `v1_top5` AND `random`;
  2. Positive lift in **both halves of 2023** (`H1` and `H2`) on both books.

**Look count:** 1 pre-registered execution study on 2023 (0 looks on 2025–26 SPY).

---

## 5. Results (2026-12-01 10:07 AEST, `ag_cycle7_nochase_midfill_v1.py` -> `ag_cycle7_results_v1.json`)

**Period:** 246 overlap days of 2023 (`2023-01-03 .. 2023-12-29`). **Zero 2025–26 data touched.**

### Part A — No-Chase Mid-Limit Entry (`plain_15m`): **FAIL (CLOSED)**

| Book | `CROSS_ALL` | `MID_NOCHASE_1M` (strict) | Diff vs cross | Fill rate (all / wide >=2c) | Wide filled at ask -> mid | **Wide MISSED at ask** |
|---|---:|---:|---:|---:|---:|---:|
| `random` | `-2.21%` (`n=1,492`) | **`-2.38%`** (`n=1,467`) | **`-0.17%`** | `98.0% / 80.5%` (`154` wide) | `+2.24% -> +3.24%` | **`+9.96%`** |
| `v1_top5` | `-0.81%` (`n=1,552`) | **`-1.07%`** (`n=1,539`) | **`-0.26%`** | `97.7% / 78.8%` (`170` wide) | `-5.36% -> -4.35%` | **`+10.91%`** |
| `v3_q1` | `-2.33%` (`n=3,971`) | **`-2.38%`** (`n=3,968`) | **`-0.05%`** | `98.2% / 85.0%` (`486` wide) | `-5.57% -> -4.67%` | **`+6.80%`** |

- **Why Part A failed decisively:**
  1. **88%–90% of ATM SPY 0DTE quotes are already 1 cent wide** — there is no midpoint inside the spread.
  2. On the **10%–12% that are `>= 2c` wide**, saving `~1c` (`+1.0%`) on filled trades is completely overwhelmed by **adverse selection**: the `15%–21%` of wide entries that do NOT fill are the fast winners (**`+6.8%` to `+10.9%`**!), while filled wide directional picks (`v1_top5`, `v3_q1`) lose `-4.4%` to `-4.7%` even at mid.
  3. Loose fill proxy (`low <= M`) and `W = 2m` also fail (`-0.26%` to `+0.06%` vs cross).

### Part B — Resting Passive Take-Profit (`+8% / -11% / 15m`): **FAIL AFTER SELF-AUDIT (CLOSED)**

| Book | `BID_TP` (baseline) | Raw `PASSIVE_TP` (asymmetric intrabar) | **Self-Audit: Pure NBBO (`ask >= tp+1c`)** | **Self-Audit: Symmetric Intrabar (`SL` checked on `low` too)** |
|---|---:|---:|---:|---:|
| `random` | `-2.12%` (`H1 -2.28 / H2 -1.96`) | `-0.99%` (`+1.13%`) | **`-1.99%`** (**`+0.13%`**) | **`-1.59%`** (`+0.53%`) |
| `v1_top5` | `-0.91%` (`H1 -1.02 / H2 -0.82`) | `-0.06%` (`+0.85%`) | **`-0.85%`** (**`+0.06%`**) | **`-1.28%`** (**`-0.37%` WORSE**) |
| `v3_q1` | `-1.66%` (`H1 -1.74 / H2 -1.59`) | `-0.62%` (`+1.04%`) | — | — |

- **Self-audit catch:** The apparent `+0.85%` to `+1.13%` lift in the raw Part B table was an **asymmetric intrabar artifact** (allowing `TP` to fire on intra-minute trade-bar highs — which include complex multi-leg prints outside NBBO — while checking `SL` only at end-of-minute bid).
- Under **pure NBBO** (`ask >= tp_px + 1c`, zero stray complex prints), resting TP adds only **`+0.06%` to `+0.13%`** (far below the `+0.50%` bar). Under **symmetric intrabar checking** (`low <= sl_px` checked before `high >= tp_px + 1c`), `v1_top5` gets **`-0.37%` worse**.

### Verdict
- **Part A: FAIL. Part B: FAIL.** Nov 2025 – Apr 2026 and May – Oct 2026 are **NOT spent**.
- **Single-leg passive mid/resting limit orders on ATM SPY 0DTE are CLOSED for good** (both chasing [Z13] and no-chase [Cycle 7]). Execution tuning does not rescue a direction model whose lift is `0–1%`.

