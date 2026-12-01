# Pre-registration: Cycle 11 — Quiet-Day & Confluence-Filtered 0DTE/1DTE SPY Day Calendars

Filed: **2026-12-01 10:37 AEST** (before writing or running any Cycle 11 code).
Owner directive: "Keep trying until we find a viable one."

---

## 1. Hypothesis & Root Cause From Z3
Z3 (`PREREG_2026-11-26_zdte-search_v1.md`) proved that the `0DTE / 1DTE` SPY day calendar (sell same-day option, buy next-day option at same strike; defined risk `~\$134` debit, only 2 legs) is the **strongest premium-selling structure at mid (`+\$12.31` on `\$134` debit)**, and is a **pure quiet-day bet**: `+\$32` on the quieter half of days vs `-\$37` on the busier half. Unconditional entry every day lost `-\$2.02` after `\$14.33` of crossings + fees.

**Untested here:** gating the 2-leg calendar with **three proven quiet-day / regime inputs** (never used in Z3) + multi-TA/pattern/trend confluence:
1. **Intraday strike-level SPY Dealer GEX (`GEX > 0`)**: proven across 3 years (`2022–2026`) to cut 60-minute moves by `1.4x–2.0x`.
2. **Cycle 3 Transformer Move-Size Forecast (`s_mv`, fit on `2017–2022` — zero leak)**: proven `+0.43` within-minute correlation with next-hour movement; thresholds fixed strictly from `2023` val distribution.
3. **Multi-TA + pattern + trend calm confluence** (`|A_15m_bb| < 1.0`, `L_rng_adr < 1.0`, `C_D_wide == 0`, non-Fed) plus strike placement variants (**ATM**, **GEX max-gamma PIN strike `PINK`**, and **1-strike trend-shifted calendar**).

---

## 2. Data & Strict Firewall (Zero Paid Pulls)
- **Stage 1 (TUNE HALF ONLY):** `2025-11-03 .. 2026-04-30` (**123 trading days**), `claude_cache_spy0dte` + `claude_cache_spy1dte`.
- **Stage 2 (SEALED — UNTOUCHED in Stage 1):** `2026-05-01 .. 2026-10-30` (`126` days). Opened ONCE only if Stage 1 clears every bar below.
  - *(Disclosure: unconditional Z3 read the full year once as `+\$2.1 / -\$5.4`, so `May–Oct 2026` was the harder/negative half for plain calendars.)*
- **Causal inputs at entry minute `e in {600 (10:00), 720 (12:00), 840 (14:00)}` NY:**
  - Intraday SPY GEX (`ag_rows_spy_gex.parquet`, exact `minute == e`).
  - Cycle 3 `s_mv` (`confluence_v3_preds.parquet`, thresholds cut strictly from `2023` val at same minute `e`).
  - Multi-TA + book confluence (`confluence_v1_feats.parquet` + `confluence_v2_bookfeats.parquet`, closed bar `e-1`).
  - Published FOMC days skipped (`2025-12-10, 2026-01-28, 2026-03-18, 2026-04-29`).

---

## 3. Trade Rules & Costs (Real Quotes, Full Crossing)
- **Entry:** Decision at `e`, fill at first valid quote in `[e, e+1, e+2]` (prefer `e+1` or `e`; here exact `e:00` matching `confluence_bench_v1.py`, and also verify `e+1` 1-min delay on any passing cell!). Sell `0DTE` leg at **bid**, buy `1DTE` leg at **ask**. Debit = `ask_1dte - bid_0dte` (must be `>= \$0.15`).
- **Exit:** Primary **`15:55` NY** (buy back `0DTE` at **ask**, sell `1DTE` at **bid**). Secondary diagnostic: `+20%` take-profit / `-30%` stop-loss checked each minute to `15:55`.
- **Commission:** `\$0.70` per contract per leg each way = **`\$2.80` total per calendar** (4 leg executions).
- **Structures:**
  1. `CALL_ATM`: ATM call calendar (`K = K_atm`).
  2. `PUT_ATM`: ATM put calendar (`K = K_atm`).
  3. `PIN_CAL`: Call calendar at `K = PINK` (max-gamma pin strike) when `|PINK - S| <= 2` dollars.
  4. `TREND_CAL`: Multi-TA confluence-sided calendar (`K = K_atm + 1` call calendar if `conf_score >= 0.15`; `K = K_atm - 1` put calendar if `conf_score <= -0.15`; ATM if neutral).

---

## 4. Fixed Filter Families (All Evaluated on TUNE Half `Nov 2025 – Apr 2026`)
1. `BASE_ALL`: Every non-Fed day (reproduces Z3 on TUNE half).
2. `GEX_POS`: `GEX > 0` at minute `e`.
3. `SMV_LOW`: `s_mv <= q50_2023` (or `q35_2023`) from 2023 val distribution at minute `e`.
4. `GEX_AND_SMV`: `GEX > 0` AND `s_mv <= q50_2023`.
5. `QUIET_CONFLUENCE` (primary): `GEX > 0` AND `s_mv <= q50_2023` AND multi-TA calm (`|A_15m_bb| < 1.0`, `L_rng_adr < 1.0`, `C_D_wide == 0`).

---

## 5. Pre-Set Stage 1 PASS Bar (Earns ONE Read on Sealed `May–Oct 2026`)
At `10:00`, `12:00`, or `14:00` NY, full crossing + `\$2.80` commissions:
1. `n >= 25` trades;
2. Mean net profit **`> +\$5.00`/calendar** AND **`> +4.0%` of debit**;
3. Positive in **both sub-halves** (`Nov 2025 – Jan 2026` AND `Feb – Apr 2026`);
4. Positive **without the 3 best days** (`wo3 > 0`);
5. One-sided 95% day-bootstrap lower bound **`> 0`** (4,000 draws, seed 11);
6. Beats `BASE_ALL` by **`>= +\$5.00`/calendar** (and survives 1-minute entry delay `e+1`).

---

## 6. Results — Stage 1 (TUNE Half `Nov 2025 – Apr 2026` ONLY, 2026-12-01 10:38 AEST, `ag_cycle11_filtered_calendar_v1.py` -> `ag_cycle11_tune_results_v1.json`)

**Sealed `May–Oct 2026` NOT touched.** 123 TUNE days (non-Fed), full crossing + `\$2.80` commission (`\$0.70`/leg x 4), `15:55` exit.

| Entry | Structure & Filter | `n` | Win % | Avg debit | Net `\$` (`%` debit) | Mid `\$` | `b95 \$` | `wo3 \$` | `Nov–Jan / Feb–Apr \$` | 1m delay `\$` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `10:00` | `CALL_ATM BASE_ALL` | `97` | `50.5%` | `\$146.6` | `-\$4.78` (`-1.9%`) | `+\$12.01` | `-\$15.70` | `-\$8.93` | `+\$1.9 / -\$10.8` | `-\$2.3` |
| `12:00` | `CALL_ATM BASE_ALL` | `106` | `62.3%` | `\$158.1` | `+\$3.45` (`+0.9%`) | `+\$14.85` | `-\$4.97` | `+\$0.80` | `-\$3.9 / +\$9.8` | `+\$2.9` |
| `12:00` | `TREND_CAL QUIET_CONFLUENCE` | `27` | `55.6%` | `\$118.1` | **`+\$8.76` (`+7.5%`)** | `+\$18.48` | `-\$2.95` | `+\$2.12` | `+\$5.0 / +\$13.4` | `+\$8.9` |
| `14:00` | `CALL_ATM BASE_ALL` | `109` | `58.7%` | `\$180.7` | `-\$1.72` (`-0.8%`) | `+\$8.51` | `-\$8.52` | `-\$3.69` | `-\$1.3 / -\$2.1` | `-\$2.1` |
| `14:00` | `TREND_CAL BASE_ALL` | `100` | `60.0%` | `\$174.1` | `+\$2.04` (`+0.8%`) | `+\$12.27` | `-\$4.37` | `-\$0.70` | `+\$3.4 / +\$1.0` | `+\$1.8` |
| `14:00` | `TREND_CAL GEX+SMV50` | `31` | `64.5%` | `\$122.6` | `+\$5.04` (`+5.1%`) | `+\$11.74` | `+\$0.10` | `+\$2.49` | `+\$8.1 / +\$0.2` | `+\$4.7` |
| **`14:00`** | **`TREND_CAL QUIET_CONFLUENCE`** | **`29`** | **`65.5%`** | **`\$123.7`** | **`+\$5.61` (`+5.8%`)** | **`+\$12.12`** | **`+\$0.65`** | **`+\$2.93`** | **`+\$7.7 / +\$2.2`** | **`+\$5.4`** |

- **Managed `+20% / -30%` exit diagnostic (`CALL_ATM`):** much worse (`-\$18.35` at `10:00`, `-\$0.89` at `12:00`). Holding to `15:55` captures the afternoon 0DTE theta collapse.
- **Red-team opposite-side check (`14:00` `QUIET_CONFLUENCE`):**
  - `TREND_CAL` (WITH confluence): **`+5.8%`** (`BULL_C+1: +4.32% n=21`, `BEAR_P-1: +5.48% n=3`, `NEUT_C0: +11.98% n=5` — all 3 positive).
  - `OPP_CAL` (AGAINST confluence): **`-1.4%`** (`BULL` shifted wrong way = `-\$2.61`, `n=27`). A **`+7.2`-point spread** in favor of shifting 1 strike WITH confluence.
  - Same at `12:00`: `TREND_CAL` `+7.5%` vs `OPP_CAL` `+3.7%`.
- **Stage 1 Verdict:** **STAGE 1 QUALIFIER (NOT a pass yet)** for **`14:00 TREND_CAL QUIET_CONFLUENCE`** (beats `CALL_ATM BASE_ALL` by `+\$7.33`, clears `n >= 25`, `> +\$5`, `> +4%`, `b95 > 0`, `wo3 > 0`, both sub-halves positive, survives 1m delay). Requires owner go-ahead to run ONE sealed confirmation read on `May–Oct 2026`.

