# Pre-registration: Cycle 10 / Z15 — Cash-Settled SPX OTM Credit Spreads Filtered by Multi-TA Trend, Volatility & GEX

Filed: **2026-12-01 10:20 AEST** (locked BEFORE running any Z15 code; approved by owner 10:18 AEST).
Zero sealed data touched (`b_2024_2026_sealed` SPX and `May–Oct 2026` SPY remain strictly sealed).

---

## 1. Data (All Already on `train2`, Zero Paid Pulls)
- **Stage 1 (Group A ONLY):** `~/mm/in/spx_0dte_lasthour/a_2016_2023/*.parquet` (`2016-01-08 .. 2023-12-29`, 1,356 SPXW expiry days; `14:55..16:04` NY, 5-pt strikes within `+-40` pts of last-hour range).
- **Stage 2 (SEALED — NOT read in Stage 1):** `~/mm/in/spx_0dte_lasthour/b_2024_2026_sealed/*.parquet` (`2024 – Jul 2026`). Opened **ONCE** only if Stage 1 clears the pre-set bar.
- **Official settlement:** `spx_close` in `~/mm/in/spx_0dte_lasthour/spx_0dte_lasthour_plan_v1.json`.
- **Causal features at `15:00` (`e = 900`) and `15:30` (`e = 930`) NY:**
  - `~/mm/conf_v1/confluence_v1_feats.parquet` + `~/mm/z15/confluence_v2_bookfeats.parquet` (`2017–2023`, closed bar `e-1`).
  - `~/mm/in/squeezemetrics_dix_gex.csv` (lagged 1 trading day — known before open).
  - `~/mm/in/VIX_History_to2023.csv` (prior close, lagged 1 trading day).
  - Published 2016–2023 FOMC calendar (Fed days skipped).

---

## 2. Structures & Execution (Defined Risk, Fits `\$5k` Account)
- **Decision times:** `15:00` NY (primary) and `15:30` NY (secondary).
- **Execution:** Fill at `15:01` (`15:31`), lookback up to 5 min (`quote(..., look=5)`), **full crossing (`f = 1.0`: sell short at bid, buy long wing at ask)** + **`\$1.30`/leg commission** (`\$2.60` for 2-leg credit spread, `\$5.20` for 4-leg IC). Mid (`f = 0.0`) printed as diagnostic only.
- **Exit:** Held to **`16:00` SPX cash settlement** (intrinsic value on official SPX close; zero exit crossing, zero exit commission).
- **Leak-free strike placement:**
  - `F` = `15:00` parity forward; `M` = `15:00` ATM straddle mid (expected remaining move).
  - Short strike distance `d = max(5.0, round(z * M / 5.0) * 5.0)`, capped so `d + W <= 35.0` pts from `F` (strictly inside the `+-40` pt download band on every day -> **zero range leak**).
  - `z in {0.5, 1.0}`, `W in {10, 20}` pts (`10`-pt spread max risk `< \$1,000`; `20`-pt `< \$2,000`).
  - Valid credit: `0.25 <= net_credit <= W - 0.50` pts (`0.50` min for IC).
- **Return metric:** Return on capital at risk (`net_pnl / (W - net_credit) * 100%`), plus `\$` per contract, win rate, and worst single day.

---

## 3. Four Fixed Strategy Families (Non-Fed Days)
1. **`BASE_UNFILTERED` (`2016–2023` & `2018–2023`):** Every non-Fed day: `PCS`, `CCS`, and `IC` across `(z in {0.5, 1.0}, W in {10, 20})`.
2. **`CONFLUENCE_TREND_SIDED` (`2017–2023`):** Deterministic multi-TA + trend + pattern composite at `15:00` (`15:30`):
   - `trend_sig = mean(T_agree, T_15m_stack, T_1h_stack, sign(T_D_body), sign(T_4h_body))`
   - `ta_sig = mean(sign(A_15m_macd), sign(A_1h_macd), sign(A_15m_bb), sign(A_5m_bb))`
   - `pat_sig = mean(M_15m_ma_align, M_5m_ma_align, sign(M_15m_ema_net), sign(N_15m_bull - N_15m_bear))`
   - `conf_score = (trend_sig + ta_sig + pat_sig) / 3.0`
   - Sell OTM `PCS` when `conf_score >= thr`, OTM `CCS` when `conf_score <= -thr`, else skip (`thr in {0.15, 0.30}`, no forced trades).
3. **`GEX_RICH_GATE` (`2017–2023`, zero ML):** Apply to `CONFLUENCE_TREND_SIDED (thr=0.15)` and `IC`: trade ONLY when prior-day `gex > 0` AND `M / (F * L_vol60)` is above its causal expanding median.
4. **`EXPANDING_MOVE_MODEL` (`2018–2023` strict expanding-year OOF):**
   - For each year `Y in 2018..2023`, fit depth-2 LightGBM (`num_leaves=4, min_data_in_leaf=30, lambda_l2=20, n_estimators=60, lr=0.05`) on years `< Y` predicting `y_move = |spx_close - F| / M` from 16 causal features (`prior_gex_z`, `prior_dix`, `prior_vix`, `M/F`, `M/(F*L_vol60)`, `L_rng_adr`, `L_adr_rank`, `L_vol60`, `L_eff`, `|L_gap|`, `|T_D_body|`, `|T_4h_body|`, `|conf_score|`, `C_D_nr7`, `C_D_wide`, `weekday`).
   - Trade `CONFLUENCE_TREND_SIDED (thr=0.15)` or `IC` ONLY when predicted `y_move <= q_bar` (causal expanding 50th / 65th / 80th percentile of train predictions).

---

## 4. Pre-Set Stage 1 PASS Bar (Earns ONE Sealed Read of Group B `2024–2026`)
At `15:00` NY, full crossing + commissions (`\$1.30`/leg):
1. Mean return on risk **`> +1.0%`** and **`n >= 100`** trades;
2. Positive in **both halves** (`2016–19 / 2020–23`, or `2018–20 / 2021–23` for expanding OOF) AND positive in **`>= 6/8` years** (`>= 5/6` for OOF);
3. Positive **without the 2 best days per year**;
4. One-sided 95% day-bootstrap lower bound **`> 0%`** (4,000 draws, seed 11);
5. Any filtered family must also beat `BASE_UNFILTERED` on mean return on risk AND Sharpe (mean/sd).

---

## 5. Results — Stage 1 (Group A `2016–2023` ONLY, 2026-12-01 10:22 AEST, `train2:~/mm/z15/ag_z15_spx_otm_spreads_v1.py`)

**Sealed Group B (`2024–2026`) NOT touched.** 1,241 valid non-skipped SPXW expiry days (`2016–2023`), full crossing (`f = 1.0`) + `\$1.30`/leg commission, held to `16:00` SPX official close.

### Primary `15:00` NY Summary (Full Crossing + Commissions)

| Family / Config | `n` | Win % | Mean on risk | `b95` | `wo2/yr` | `H1 / H2` | Years + | Sharpe | `$/trade` | Total `\$` (1 lot) | Max DD `\$` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BASE PCS z=0.5 W=20` (`2016–23`) | `1,090` | `79.1%` | `-1.14%` | `-2.52%` | `-1.51%` | `-1.09 / -1.16` | `4/8` | `-0.041` | `-\$18.7` | `-\$20,401` | — |
| `BASE CCS z=0.5 W=20` (`2016–23`) | `1,018` | `77.7%` | `+0.76%` | `-0.65%` | `+0.28%` | `+0.73 / +0.77` | `5/8` | `+0.028` | `+\$12.8` | `+\$13,034` | — |
| `BASE IC z=0.5 W=20` (`2016–23`) | `972` | `64.5%` | `-0.48%` | `-2.66%` | `-1.49%` | `-0.86 / -0.36` | `4/8` | `-0.012` | `-\$6.0` | `-\$5,854` | — |
| `CONF(t=0.15) z=0.5 W=20` (`2017–23`) | `837` | `80.4%` | `+1.25%` | `-0.31%` | `+0.73%` | `+0.72 / +1.43` | `3/7` | `+0.046` | `+\$21.1` | `+\$17,633` | — |
| `GEXRICH CONF015 z=0.5 W=20` (`2017–23`) | `317` | `81.7%` | `+1.74%` | `-0.35%` | `+0.82%` | `+1.10 / +2.03` | `5/7` | `+0.078` | `+\$31.0` | — | — |
| **`MOV(q50) CONF015 z=0.5 W=20`** (`2019–23` OOF) | **`336`** | **`84.2%`** | **`+2.51%`** | **`+0.71%`** | **`+1.87%`** | **`+1.63 / +2.91`** | **`5/5`** | **`+0.129`** | **`+\$43.1`** | **`+\$14,497`** | **`-\$3,617`** |
| `MOV(q50) CONF015 z=0.5 W=10` (`2019–23` OOF) | `325` | `81.8%` | `+3.88%` | `+1.05%` | `+2.87%` | `+1.90 / +4.75` | `4/5` | `+0.129` | `+\$31.4` | `+\$10,198` | `-\$2,699` |
| `MOV(q65) CONF015 z=0.5 W=20` (`2019–23` OOF) | `454` | `83.3%` | `+2.48%` | `+0.86%` | `+1.95%` | `+2.18 / +2.61` | `4/5` | `+0.118` | `+\$41.7` | `+\$18,913` | `-\$2,928` |
| *Secondary `15:30`:* `MOV(q50) CONF015 z=0.5 W=20` | `312` | `82.4%` | `+2.15%` | `+0.78%` | `+1.52%` | `+1.62 / +2.33` | `4/5` | `+0.152` | `+\$37.0` | `+\$11,552` | `-\$2,621` |

*(Note: 2018 had only 45 prior training rows in 2017, below the `tr >= 80` floor, so expanding OOF ran on 5 years `2019–2023`.)*

### Red-Team Decomposition on Group A (`ag_z15_redteam_groupA.py`, `15:00`, `z=0.5`, `W=20`, `2019–2023` OOF)
- **Confluence side test (`MOV <= q50`):**
  - Sell **AWAY** from confluence (`MOV(q50) CONF015`): **`+2.51%`** (`n = 336`, `84.2%` win) — **`PCS +1.69% (n=225)`**, **`CCS +4.15% (n=111)`**; every year positive: `2019: +0.06%`, `2020: +3.89%`, `2021: +2.75%`, `2022: +8.36%`, `2023: +1.56%`.
  - Sell **INTO** confluence (`OPP-SIDE + MOV <= q50`): **`-3.50%`** (`n = 327`, `73.4%` win) — `PCS -7.57%`, `CCS -1.26%`; **0/5 years positive** (`2019: -0.09%`, `2020: -3.50%`, `2021: -5.18%`, `2022: -14.44%`, `2023: -1.32%`).
  - **Skipped high-risk half (`CONF015 + MOV > q50`):** **`+0.03%`** (`n = 376`, `75.5%` win, `2019–2021` all negative).
- **Mechanism:** Although `corr(pred_move, |close-F|/M)` is near zero linearly (`+0.003`), `MOV <= q50` cleanly separates calm / positive-GEX regimes (`mean M = 7.67` pts, `VIX = 17.8`, `GEX z = +0.65`) from chaotic / negative-GEX regimes (`mean M = 13.35` pts, `VIX = 24.6`, `GEX z = -0.34`). In calm / positive-GEX regimes, last-hour multi-TA trends persist cleanly (`+6.01` point gap between selling away from vs into confluence).

### Stage 1 Verdict
- **STAGE 1 QUALIFIER (NOT a final pass yet):** **`MOV(q50) CONF015 z=0.5 W=20` at `15:00` NY** clears every pre-set Stage 1 bar (`mean +2.51% > +1.0%`, `n = 336 >= 100`, `5/5` years positive, both halves positive, `wo2yr = +1.87% > 0`, `b95 = +0.71% > 0`, beats all unfiltered baselines on mean and Sharpe), with consistent support at `W = 10`, `q65`, and `15:30`.
- **Next step (requires owner go-ahead):** Freeze **`MOV(q50) CONF015 z=0.5 W=20` (and `W=10` diagnostic)** and run ONE clean confirmation read on sealed **Group B (`b_2024_2026_sealed`)** after verifying `2024–2026` VIX availability on `train2`.

---

## 6. Stage 2 Confirmation Addendum — FROZEN BEFORE OPENING GROUP B (Filed 2026-12-01 10:28 AEST; Owner: "All approved")

- **Single Primary Frozen Candidate:** **`MOV(q50) CONF015 z=0.5 W=20`** at **`15:00` NY** (fill `15:01`, `f = 1.0` full crossing + `\$1.30`/leg commission, held to `16:00` SPX official close).
- **Model Freeze (ZERO refit on Group B outcomes):**
  - Fit the exact 16-feature LightGBM (`num_leaves=4, min_data_in_leaf=30, lambda_l2=20, feature_fraction=0.8, bagging_fraction=0.8, lr=0.05, 60 trees, seed=7`) **ONCE on ALL Group A `2017–2023` non-Fed rows** (using `VIX_daily.csv` 1990–2026 so train & confirm share the exact same VIX series).
  - Freeze **`q50` = median of Group A training predictions**.
  - Apply frozen model + frozen `q50` to **Group B (`b_2024_2026_sealed`, `2024-01-02 .. 2026-07-09`, 625 files)** ONCE.
  - Published FOMC days skipped (`2024`: 31 Jan, 20 Mar, 1 May, 12 Jun, 31 Jul, 18 Sep, 7 Nov, 18 Dec; `2025`: 29 Jan, 19 Mar, 7 May, 18 Jun, 30 Jul, 17 Sep, 29 Oct, 10 Dec; `2026`: 28 Jan, 18 Mar, 29 Apr, 17 Jun).
  - SqueezeMetrics GEX covers through `2026-01-14`; after that `prev_gex_z` / `prev_dix` are `NaN` (native LightGBM missing-value branch). Both **full Group B (`2024-01-02 .. 2026-07-09`, PRIMARY)** and **GEX-complete Group B (`2024-01-02 .. 2026-01-14`, diagnostic)** are reported.
- **Diagnostics printed alongside (cannot override Primary verdict):** `W=10` sibling, expanding-year refit, `CONF015 ALL` (no move gate), `CONF015 + MOV > q50` (skipped days), `OPP-SIDE + MOV <= q50` (opposite-side control), `BASE PCS / CCS / IC`, `PCS` vs `CCS`, and year-by-year (`2024 / 2025 / 2026`).
- **Stage 2 PASS Bar (Primary Frozen `MOV(q50) CONF015 z=0.5 W=20`, Full Group B):** ALL must hold:
  1. Mean return on risk **`> 0%`** at full crossing + commissions;
  2. Positive in **both halves** (`2024` AND `2025–2026`);
  3. Positive **without the 3 best days** (`wo3 > 0%`);
  4. One-sided 95% day-bootstrap lower bound **`> 0%`** (4,000 draws, seed 11).

### Stage 2 Result (2026-12-01 10:30 AEST, `train2:~/mm/z15/ag_z15_stage2_confirm_groupB_v1.py` -> `ag_z15_groupB_confirm_results_v1.json`): **FAIL — CLOSED**

One-shot read on sealed Group B (`2024-01-02 .. 2026-07-09`, 605 valid non-Fed expiry days, 20 FOMC days skipped, 0 missing quotes/closes). Frozen model fit ONCE on Group A (`2017–2023`, `n = 1,073` days, frozen `q50 = 0.9012`, admitted `40.0%` of Group B days).

| Row (`15:00` NY, `z=0.5`, `W=20`, full crossing + `\$1.30`/leg) | `n` | Win % | Mean on risk | `b95` | `t` | `wo3` | `2024 / 2025–26` | `PCS / CCS` | Total `\$` | Max DD `\$` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`PRIMARY_FROZEN_FULL` (VERDICT)** | **`198`** | **`77.8%`** | **`-0.12%`** | **`-3.14%`** | **`-0.07`** | **`-0.59%`** | **`+0.55% / -1.27%`** | `+1.74% (130) / -3.69% (68)` | **`-\$563`** | **`-\$8,263`** |
| `DIAG_FROZEN_GEX_COMPLETE` (`..2026-01-14`) | `195` | `78.5%` | `+0.39%` | `-2.49%` | `+0.23` | `-0.08%` | `+0.55% / +0.11%` | `+1.77% (128) / -2.26% (67)` | `+\$1,234` | `-\$8,263` |
| `DIAG_EXPANDING_FULL` | `223` | `76.2%` | `-0.62%` | `-3.62%` | `-0.35` | `-1.04%` | `+0.55% / -2.12%` | `+1.25% (148) / -4.33% (75)` | `-\$2,052` | `-\$10,389` |
| `DIAG_SKIPPED_HIGH_RISK` (`MOV > q50`) | `311` | `74.9%` | `-1.44%` | `-4.75%` | `-0.70` | `-2.02%` | `+3.82% / -3.15%` | `-1.68% / -1.15%` | `-\$7,497` | `-\$21,250` |
| `DIAG_OPP_SIDE_LOW_RISK` (into confluence) | `197` | `76.1%` | `-1.58%` | `-4.63%` | `-0.88` | `-2.04%` | `-1.85% / -1.11%` | `-5.12% / +0.29%` | `-\$5,559` | `-\$7,230` |
| `DIAG_BASE_PCS` / `CCS` / `IC` | `605/603/603` | `76/76/61%` | `-0.93% / -0.67% / -1.86%` | `-3.1 / -2.8 / -5.1%` | — | — | — | — | `-\$8k / -\$7k / -\$16k` | `-\$26k / -\$13k / -\$28k` |
| *Sibling `W=10` `PRIMARY_FROZEN_FULL`* | `197` | `75.1%` | `-0.58%` | `-5.03%` | `-0.23` | `-1.31%` | `+0.05% / -1.66%` | `+2.37% (130) / -6.31% (67)` | `-\$1,221` | `-\$5,942` |

- **Verdict: FAIL (all 4 pass conditions missed; Group B is spent, line CLOSED with no re-tuning).**
- **Root cause:** The directional and risk-gate ranking *did* hold out-of-sample (Primary `-0.12%` / GEX-complete `+0.39%` beat skipped high-risk days `-1.44%`, opposite-side `-1.58%`, and all unfiltered baselines `-0.67%` to `-1.86%`), **but the lift (~`+1.3%` to `+1.5%`) is too small to clear real SPX entry spread + violent 2025–26 afternoon reversals** (bearish `CCS` flipped from `+4.15%` in 2019–23 to `-3.69%` in 2024–26, and 1-lot max DD `-\$8,263` / `-\$5,942` exceeds a `\$5k` account). Unfiltered last-hour cash-settled SPX OTM spreads also lost `-0.67%` to `-1.86%` across 2024–26.



