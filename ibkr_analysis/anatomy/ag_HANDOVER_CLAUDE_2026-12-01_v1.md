# Handover from Antigravity to Claude — Everything Tried, Audited & Measured (1 Dec 2026, 13:44 AEST)

**Purpose:** Exact, verified record of every audit, backtest, pricing fix, and cost measurement Antigravity ran on `1 Dec 2026` (`09:43–13:44 AEST`), the exact status of every sealed dataset, every artifact written, and what remains open. No confidential owner strategy details or personal brokerage records are duplicated here (all owner-record summaries stay in local `D:\0dte\ibkr_analysis\`).

All returns are reported in **% of premium / debit / risk** or **$ a contract** (never basis points). Times in **AEST** (NY for market clocks).

---

## 1. Master Summary of Everything Antigravity Ran Today (Chronological)

| # | Time (AEST) | Cycle / Audit | Scope & Data | Key Exact Numbers (Real Quotes) | Verdict |
|---|---|---|---|---|---|
| 1 | 10:04 | **Code Audit + Circular Null Fix** | `confluence_v1_build.py`, `v2_bookfeats.py`, `v9c/v9d`, `v8_eval.py` (TUNE dates only; `May–Oct 2026` untouched) | Verified feature causality, `cbbo-1m` alignment (`0` fallbacks), `NaN`-bid handling (`0` hits in Cycle 9). Found hindsight bug in circular same-side time-shift null: backward shifts `+4.63%` vs forward `-1.26%` vs random-side `-1.69%` (adopted in `conf_nulls_v1.py`). Logged `mv60` within-minute corr `+0.43` (vs `+0.57` incl. clock `1/sqrt(rem)`), and `42` wide-spread (`>= $1`) stub-quote seconds inside `09:45–15:30` across `14/121` Nov–Apr days of `cycle8_data.npz`. | **ACCEPTED** |
| 2 | 10:07 | **Cycle 7 — No-Chase Mid Entry & Resting TP** | `ag_cycle7_nochase_midfill_v1.py`, `2023` `246` overlap days (`opra_0dte` + `z13_tradebars_0dte`; `random`, `v1_top5`, `v3_q1`) | **Part A (mid entry):** `88%–90%` of ATM SPY 0DTE quotes are already `1c` wide; on the `10%–12%` wide (`>= 2c`) quotes, unfilled `15%–21%` are `+6.8%` to `+10.9%` winners (adverse selection), making `MID_NOCHASE_1M` `-0.05%` to `-0.26%` worse than crossing ask. **Part B (resting `+8%` TP):** Raw `+0.85%..+1.13%` lift was an asymmetric intrabar artifact (TP on trade-bar high incl. complex prints outside NBBO vs SL on minute-end bid). Pure NBBO (`ask >= tp + 1c`): `+0.06%` (`v1_top5`) / `+0.13%` (`random`); symmetric intrabar SL+TP: `v1_top5` `-0.37%` worse. | **FAIL / CLOSED** (`2025–26` untouched) |
| 3 | 10:22–10:30 | **Cycle 10 / Z15 — Cash-Settled SPX OTM Credit Spreads** | `ag_z15_spx_otm_spreads_v1.py` (Group A `2016–2023`, `1,241` days) & `ag_z15_stage2_confirm_groupB_v1.py` (Group B `2024–Jul 2026`, `605` non-Fed days; full crossing + `$1.30/leg`, cash-settled `16:00`, strikes `<= 35` pts from `F`) | **Stage 1 (Group A):** `MOV(q50) CONF015 z=0.5 W=20` at `15:00` qualified (`n=336`, `84.2%` win, `+2.51%`, `b95 +0.71%`, `5/5` yrs+, opposite side `-3.50%`). **Stage 2 (sealed Group B, one-shot):** `n=198`, `77.8%` win, **`-0.12%`** (`b95 -3.14%`, `t -0.07`, `wo3 -0.59%`, `2024 +0.55%` / `2025–26 -1.27%`, total `-$563`, mDD `-$8,263`, `CCS -3.69%`, `PCS +1.74%`; GEX-complete subset `n=195` `+0.39%` `b95 -2.49%`; `W=10` `-0.58%`). Unfiltered Group B baselines all lost: `PCS -0.93%`, `CCS -0.67%`, `IC -1.86%`. | **FAIL / CLOSED** (Group B spent) |
| 4 | 10:38 (void 11:45) | **Cycle 11 — Filtered `0DTE/1DTE` SPY Day Calendars** | `ag_cycle11_filtered_calendar_v1.py` (`Nov 2025–Apr 2026` TUNE half ONLY) | Filed `14:00 TREND_CAL QUIET_CONFLUENCE`: `n=29, +$5.61 (+5.8%)`. **Audited & voided by Claude (`claude_audit_ag_cycle11_v1.py`, 11:45 AEST):** `quote_at` rejected `bid = NaN` on bought-back worthless short 0DTE legs at `15:55`, dropping `7` losing trades. Corrected (`missing bid = $0`): **`n=36, -$3.86 (-4.3%), b95 -$11.16`**. | **VOID / CLOSED** (`May–Oct 2026` NOT opened) |
| 5 | 10:41 | **Cycle 12 — Opening Drive (`09:36–09:46`) + VIX Term Structure + Spread-Lock Exits** | `ag_cycle12_opening_drive_v1.py` (`2016–2023` SPY `0DTE`, `1,204` days, 1m delay, full crossing + `$0.70/leg`) | **`0/96` cells pass.** Random opening entries `-5.0%` to `-7.3%`; `LOCK_SPREAD_25` `-9.1%` to `-11.6%` (caps right tail + adds 2 spread crossings). Best cell (`09:46 DRIVE_RAW CONTANGO TIME_60M`): `+1.05%`, `b95 -6.23%`, `wo2 -10.02%`, `3/8` yrs+. | **FAIL / CLOSED** (`2024–26` untouched) |
| 6 | 12:32–12:45 | **Cycle 8 Colab Diagnostic Audit** *(prior to no-clash brief)* | `ag_audit_cycle8_colab_marapr.py` (`Mar–Apr 2026` ONLY; `May–Oct 2026` untouched) | Verified 7 shards (`43` unique days, `0` duplicates, `cn8colab_RESULT_verified.txt == cn8colab_RESULT.txt`). **Proved `flow_300s_0.05` (`+2.05%`) was a 15-minute clock-phase fluke:** raising cutoff by `0.01` to `>= 0.06` drops return to `+0.03%` (`gap t +0.84`), `>= 0.08` drops to `-1.37%`; **phase-free all-minute** `|f300|>=0.05` (`n=10,714`) is **`-0.06%`** (`Mar -1.26% / Apr +1.09%`, `t -0.06`, `gap +2.43`, `t +1.54`); underlying SPY 15m move only `+0.0041%` (`t +1.20`). Also verified `flow_900` was drift-free (`42.5%` long, long `+0.0127%` / short `+0.0023%`, `L-S +0.0149%`) and stub-quote-clean (`corr +0.0391` after dropping `50/14,878` rows with spread `>= $1`; `15m +0.0063% t +2.16`, `30m +0.0131% t +2.32`, `60m +0.0190% t +2.08`). | **DIAGNOSTIC DONE** (`May–Oct 2026` unread) |
| 7 | 13:01 | **Cycle A3 — Missing-Bid Pricing Re-Check (Z3 & Cycle 10)** | `ag_a3_recheck_z3_v1.py`, `ag_a3_recheck_cycle10_v1.py` (`train2:~/mm/ag_work/`, standing pricing rule: sell missing bid = `$0`, buy requires finite `ask > 0` only) | **Z3 (`Nov 2025–Oct 2026`, `248` day pairs):** Fixing `bid.notna()` recovers **`40` big-move losing days** at `10:00` (`-$74.47` net, `-$61.27` mid, avg `\|SPY move\| 0.85%` vs `0.34%` kept). `10:00 CC`: `n=206 -> 246`, net **`-$2.02 -> -$13.80 (-10.18%)`**, **mid `+$12.31 -> +$0.34`**; `10:00 PC`: **`-$18.20 (mid -$0.81)`**; `10:00 DC`: **`-$32.01 (mid -$0.47)`**; `12:00 CC`: `-$2.56 -> -$6.63 (mid +$4.03, H1 -$1.81)`; `14:00 CC`: `-$3.06 -> -$5.23 (mid +$3.85)`. Only `2` days dropped at `10:00/12:00` — both verified `13:00` early closes (`2025-11-28`, `2025-12-24`; **`0` regular-session drops**). **Z3 mid-price lead withdrawn.** **Cycle 10:** `0` trades changed across every `15:00 z=0.5` cell in Group A and Group B; Group B `15:30 CCS W20` recovered `30` quiet trades (`+3.27%` avg), moving `-1.90% -> -1.62%` (`0/3` yrs). | **AUDIT COMPLETE** (Z3 mid lead withdrawn; C10 unchanged) |
| 8 | 13:06 | **Cycle A1 — SPX Cash-Settled Debit Spread After Strong Move** | `ag_a1_spx_debit_spread_v1.py` (`paper_bots/spx_quotes` `2024–Oct 2025`, `457` regular days; 4 half-days without 16:00 close excluded; strikes `<= 10` pts of ATM; 1m delay; full crossing + `$2.60` comm; `$0` exit cost) | **`0` trades dropped across all 20 cells.** **`A1_PRIMARY` (`>= 0.50%` from open + `conf_score >= 0.25`, `ATM_W10`):** `n=203`, `win 44.3%`, **`-6.06%` (`mid -1.38%`)**, `t -0.84`, `b95 -18.28%`, `wo3 -8.80%`, `24/25 -9.1% / -3.3%`, `C/P +2.2% / -13.1%`, `AGAINST -7.22%`, **`gap +1.16 (t +0.08)`**, debit `$451`, `-$22.5/spread`. Sensitivities: `ATM_W5 -7.82%`, `OTM5_W5 -13.15%`, `SINGLE_ATM -7.51%`, `RAW_050 -2.81% (gap +7.99 t +0.59)`, `CONF_035 +2.98% (24/25 -5.9%/+12.1%, b95 -7.34%)`, `CONF_075 -6.88% (gap -5.10)`. **`ALL_DAYS_1100_RAND` (`n=457`):** `-3.82%` (`mid +0.79%`) -> exact 2-leg entry crossing + `$2.60` fee = **`4.61%` of debit (`~$20`)** (`~9%` on 5-pt spreads). | **FAIL / CLOSED** (`2025–26` untouched) |
| 9 | 13:27 | **Cycle A4 — Real-Quote Option Cost Map + Cycle 9 Discrepancy** | `ag_a4_cost_map_spy_v1.py` (`train2:~/mm/ag_work/`, `249` SPY days `Nov 2025–Oct 2026`, `0DTE ATM/1-ITM` + `1DTE ATM`) & `ag_a4_cost_map_spx_v1.py` (laptop CPU, `461` SPX days `2024–Oct 2025`, `0DTE ATM/1-ITM`); `24` entry marks `09:45–15:30` × `5` holds (`5/15/30/60m/to1555`); exact analytical `0.5*C + 0.5*P`; standing pricing rule | See Section 2 below for full break-even table. **Key findings:** (a) IBKR commission (`$1.40` RT = `1.57%` on `$113` SPY option) nearly doubles SPY `0DTE ATM` 15m break-even from `3.0c` quote-only (`0.0044%`) to **`5.7c` all-in (`0.0083%`)**; (b) **SPX `0DTE ATM` beats SPY all-in (`5.4c` / `0.0079%`; cheapest window `12:15–14:00` NY = `4.5c` / `0.0066%`)**; (c) `1-ITM` lowers `%` loss but NOT break-even index move (`5.6c` SPY / `5.8c` SPX); (d) `SPY 1DTE ATM` wins `14:15–15:30` (`-1.27%`, `5.9c` vs `0DTE -5.70%`, `6.2c`), has near-zero 60m decay (`-0.12%` mid, `-1.48%` all-in, `7.4c` BE), and wins `to 15:55` (`13.7c` vs `20.7c`). **Cycle 9 `-4.4%` vs `-1.4%` solved:** `random_cands(seed=0)` drew only `186` trades (`-4.37%`, `SE=2.34%`, `21.5th` pctile of 200 seeds whose mean is `-1.99%`, `SD=2.80%`); remaining `-1.95% -> -1.35%` is `Mar–Apr` period (`-1.35%`) + avoiding `15:15–15:30` (`-5.6%..-7.1%`). | **MEASUREMENT COMPLETE** |
| 10 | 13:41 | **Cycle A5 — Multi-Day (`21–35 DTE`) VRP & Max-Dollar-Skew SPY Spreads** | `ag_a5_multiday_vrp_skew_v1.py` (`spy_oi_by_strike_kaggle.parquet`, verified penny-accurate vs Databento OPRA `16:14` ET on `2025-11-05`; PyArrow filtered strictly `<= 2023-12-31`, `2,511` days; **`2024–2025` NEVER loaded**) | **`A5_PRIMARY` (`PCS_SKEW_W5`, Sinclair Max-Dollar-Skew short put `[-0.35, -0.15]` delta, `$5` wide, gated by `VIX > RV20 & VIX < VIX3M & SPY > 200-DMA`, `50%` TP or `DTE <= 7`, full crossing + `$2.80` RT):** Discovery (`2015–2021`, `n=98`): `83.7%` win, **`-1.40%` (`mid +0.39%`)**, `t -0.67`, `b95 -5.09%`, `4/7` yrs, risk `$461` / cr `$39`, total `-$643`, mDD `-$963`. Validation (`2022–2023`, `n=20`): `85.0%` win, **`-1.70%` (`mid -0.50%`)**, `t -0.43`, `1/2` yrs. All 8 ablations fail (`PCS_UNFILTERED +0.29%/-3.12%`, `PCS_FIX25D -1.63%/-0.32%`, `PCS_SKEW_W10 +0.19%/+0.47% t 0.13`, `IC_SYMM_W5 -9.85%/+2.40%`, `PCS_14DTE +0.07%/-3.35%`, `PCS_DELAY1D -0.75%/-1.90%`, `CCS_PLACEBO -6.80%/+7.12%`, `WEEKLY_OVL +0.18%/-0.67%`). **Root cause:** Buying the `$5` protective put wing on the steepest part of put skew cancels the short put's VRP/skew edge even at mid, while sudden crashes (`2015/2018/2020`) begin inside bull contango regimes. | **FAIL / CLOSED** (`2024–2025` SEALED) |

---

## 2. Cycle A4 Cost-Map Quick Reference for Claude (15m, 60m & to-15:55 Holds)

*(Full 24-mark × 5-hold × 5-contract JSONs: `ag_a4_cost_map_spy_results.json` and `ag_a4_cost_map_spx_results.json`. Commission = `$1.40` RT SPY, `$2.60` RT SPX. Empirical model-free `\|delta\|` from `(dC_mid - dP_mid)/(2*dF)`.)*

| Contract | Hold | Avg Prem | Eff `\|δ\|` | Quote loss (`%` / `c` or `$`) | Mid decay | **All-in loss (incl. comm)** | **BE index move (quote / all-in)** | **BE on `$680` SPY (quote / all-in)** | **Best 15m TOD window (all-in BE)** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **SPY 0DTE ATM** | 5m | `$112.8` | 0.50 | `-1.23%` (`-1.12c`) | `+0.05%` | `-2.81%` (`-2.52c`) | `0.0031%` / `0.0070%` | `2.1c` / `4.8c` | — |
| **SPY 0DTE ATM** | **15m** | `$112.8` | 0.50 | `-1.95%` (`-1.59c`) | `-0.61%` | `-3.52%` (`-2.99c`) | `0.0044%` / **`0.0083%`** | `3.0c` / **`5.7c`** | `10:45–12:00`: `0.0076%` (`5.2c`; q `2.5c`) |
| **SPY 0DTE ATM** | 60m | `$112.9` | 0.50 | `-3.12%` (`-2.41c`) | `-1.34%` | `-4.67%` (`-3.81c`) | `0.0067%` / `0.0106%` | `4.6c` / `7.2c` | — |
| **SPY 0DTE ATM** | to 15:55 | `$113.1` | 0.50 | `-9.95%` (`-9.58c`) | `-5.54%` | `-11.44%` (`-10.98c`) | `0.0266%` / `0.0305%` | `18.1c` / `20.7c` | — |
| **SPY 0DTE 1-ITM** | **15m** | `$172.5` | 0.62 | `-1.43%` (`-2.23c`) | `-0.20%` | `-2.30%` (`-3.63c`) | `0.0050%` / `0.0082%` | `3.4c` / `5.6c` | `10:45–12:00`: `0.0074%` (`5.0c`; q `2.8c`) |
| **SPY 1DTE ATM** | **15m** | `$263.0` | 0.47 | `-0.79%` (`-2.05c`) | `-0.08%` | `-1.37%` (`-3.45c`) | `0.0061%` / `0.0103%` | `4.2c` / `7.0c` | `14:15–15:30`: **`0.0086%` (`5.9c`; `-1.27%`)** |
| **SPY 1DTE ATM** | **60m** | `$263.1` | 0.49 | `-0.90%` (`-2.42c`) | **`-0.12%`** | **`-1.48%` (`-3.82c`)** | `0.0069%` / `0.0108%` | `4.7c` / `7.4c` | — |
| **SPY 1DTE ATM** | to 15:55 | `$263.5` | 0.50 | `-2.22%` (`-5.79c`) | `-0.82%` | `-2.79%` (`-7.19c`) | `0.0162%` / `0.0201%` | `11.0c` / **`13.7c`** | — |
| **SPX 0DTE ATM** | **15m** | `$970.3` | 0.50 | `-2.60%` (`-$20.2`) | `-0.36%` | `-2.95%` (`-$22.8`) | `0.0070%` / **`0.0079%`** | `4.8c` / **`5.4c`** | **`12:15–14:00`: `0.0066%` (`4.5c`; q `3.9c`)** |
| **SPX 0DTE 1-ITM** | **15m** | `$1,251.7` | 0.56 | `-2.32%` (`-$24.9`) | `-0.26%` | `-2.56%` (`-$27.5`) | `0.0077%` / `0.0085%` | `5.3c` / `5.8c` | `10:45–14:00`: `0.0071%` (`4.8c`) |

- **Drops:** SPY 15m `20/5,976` (`0.33%`: `18 no_atm + 2 half-days`); SPX 15m `46/11,064` (`0.42%`: `41 no_atm + 4 half-days + 1 no_exit_row`); `1-ITM` adds `8` SPY (`0.13%`) and `18` SPX (`0.16%`) `strike_missing`. Zero missing-bid drops.

---

## 3. Exact Status of Every Sealed / Untouched Dataset

| Dataset | Status | Notes |
|---|---|---|
| **SPY `May–Oct 2026` (`owner_spy_chain`)** | **UNREAD for order flow (Cycle 19), calendars & structures** | Spent ONLY for `confluence_v1` chart picks (Cycle 9c) and signal-free random-side cost map (Cycle A4). Cycle 11 confirmation was NEVER run. |
| **SPY EOD 12-yr chain `2024–2025` (`spy_oi_by_strike_kaggle.parquet`)** | **100% SEALED / NEVER LOADED** | Verified penny-accurate vs Databento OPRA `16:14` ET on `2025-11-05` only (4 contracts, no PnL). Cycle A5 filtered `date <= '2023-12-31'` via PyArrow pushdown. |
| **SPX last-hour Group B (`2024–Jul 2026`)** | **SPENT & CLOSED** | Opened once in Cycle 10 Stage 2 (FAIL). |
| **Mag 7 / `178`-stock `2024+` (`*_dte0to7_2024.parquet`)** | **100% SEALED / NEVER LOADED** | Untouched today. |
| **`hf_spy_options_2022..2025.parquet` (`130.5M` 1m full-chain bars) + `es_futures_1m_pre20251103.parquet`** | **UNTAPPED for sequence / surface models** | Only schema-audited (`2022`: `170` 0DTE days; `2023–2025`: `250/252/250` 0DTE days). Not used in any backtest today. |

---

## 4. Clean Workspace & Compute State (as of `13:44 AEST`)

- **Running processes:** **0** (all Antigravity jobs completed; laptop GPU untouched for Cycle 19; zero writes in `~/mm/conf_v1`).
- **`train2:~/mm/ag_work/` (`120 KB` total, scratch `.log` files deleted; disk `6.9 GB` free):**
  - `ag_a3_recheck_z3_v1.py`, `ag_a3_z3_recheck_results.json`
  - `ag_a3_recheck_cycle10_v1.py`, `ag_a3_cycle10_recheck_results.json`
  - `ag_a4_cost_map_spy_v1.py`, `ag_a4_cost_map_spy_results.json`
- **Laptop `D:\0dte\ibkr_analysis\anatomy\` (today's `ag_*` artifacts):**
  - `ag_cycle7_nochase_midfill_v1.py` / `ag_cycle7_results_v1.json`
  - `ag_z15_spx_otm_spreads_v1.py` / `ag_z15_groupA_results_v1.json` / `ag_z15_redteam_groupA.py` / `ag_z15_stage2_confirm_groupB_v1.py` / `ag_z15_groupB_confirm_results_v1.json`
  - `ag_cycle11_filtered_calendar_v1.py` / `ag_cycle11_tune_results_v1.json` (VOID)
  - `ag_cycle12_opening_drive_v1.py`
  - `ag_audit_cycle8_colab_marapr.py`
  - `ag_a3_recheck_z3_v1.py` / `ag_a3_recheck_cycle10_v1.py`
  - `ag_a1_spx_debit_spread_v1.py` / `ag_a1_primary_trades_v1.csv` / `ag_a1_spx_debit_results_v1.json`
  - `ag_a4_cost_map_spy_v1.py` / `ag_a4_cost_map_spx_v1.py` / `ag_a4_cost_map_spy_results.json` / `ag_a4_cost_map_spx_results.json`
  - `ag_a5_multiday_vrp_skew_v1.py` / `ag_a5_primary_trades_2014_2023.csv` / `ag_a5_multiday_vrp_skew_results_v1.json`
  - `ag_HANDOVER_CLAUDE_2026-12-01_v1.md` (this file)

---

## 5. What Is Permanently Closed vs Open Next

**Closed by today's combined work (do not re-test):**
- Passive mid-limit entries & resting TP on 0DTE SPY (`Cycle 7`).
- Opening-drive `09:36–09:46` breakouts & spread-lock exits (`Cycle 12`).
- `0DTE/1DTE` SPY day calendars (`Z3` mid-price lead withdrawn in `A3`; `Cycle 11` voided).
- `15:00/15:30` SPX OTM credit spreads (`Cycle 10` & `A3`).
- SPX cash-settled debit spreads after a strong move from open / `conf_score` (`Cycle A1`).
- Multi-day (`14–35 DTE`) defined-risk SPY put credit spreads & symmetric iron condors (`Cycle A5`).

**Open / Worth Exploring (after yardstick check first):**
1. **Claude's Cycle 19 (`16`-seed 1-second order flow, GPU busy until `done19.flag`):** If it passes `+0.012%` (`t >= 2.5`), use Cycle A4's lowest-friction windows (`SPX 0DTE ATM 12:15–14:00` `4.5c` all-in BE; `SPY 0DTE 10:45–12:00` `5.0c–5.2c` BE; `SPY 1DTE 14:15–15:30` `5.9c` BE). Antigravity is paused and available to audit Cycle 19 if requested in `CYCLE_LOG_0dte_v1.md`.
2. **Cycle A2 (OTM / broken-wing butterfly, `<= 10` pts of ATM):** Parked per Brief section 6 — do not run until a signal clears `+0.008%` on the yardstick (or run explicitly as cost-only).
3. **Untested `1DTE 60m` hold regime:** Cycle A4 showed `SPY 1DTE ATM` 60m loses only `-1.48%` all-in (`-0.12%` decay, `7.4c` BE), matching the 60m hold window where the owner's `4h/D` Replay Desk calls showed `+22.1%` (`n=20`).
4. **Untested non-credit-spread multi-day / surface directions:**
   - **Post-Earnings Announcement Drift (`PEAD`) 40/10 call & 50/20 put debit spreads** (`Sinclair Method 4.35`, cheap post-earnings IV; Nov 19 tested *pre-earnings* straddles only) on the `178`-stock archive (`2024+` sealed).
   - **4-year `hf_spy_options_2022..2025` (`130.5M` 1m full-chain bars) + `ES` 1m option-surface sequence features** (delta-adjusted option sweep flow + IV/skew velocity), tested strictly on the underlying yardstick (`2025` OOS) before touching any real option quotes.
