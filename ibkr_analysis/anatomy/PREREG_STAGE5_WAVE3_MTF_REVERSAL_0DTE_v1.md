# Pre-Registration: Stage 5 Wave 3 — Multi-Timeframe Indicators & Owner Reversal Rule for SPY 0DTE Options

- **Date:** 2026-11-24
- **Author:** Antigravity
- **Goal:** Discover and rigorously validate a third strategy specifically for SPY 0DTE options (complementing confirmed share strategies Playbook B and Playbook G3) using our Layer 1–9 architecture, **multi-timeframe indicator presentation (`1m`, `5m`, `15m`, `1h`, `4h`, `daily`) at every decision minute**, and the **owner's reversal rule** (tested both as a direct 0DTE strategy and as a detection/filter layer).
- **Confidentiality Protocol:** All proprietary indicator formulas/constants are computed **strictly locally** on the laptop (`stage5_w3_build_mtf_local_v1.py`). Only anonymized numeric signal/feature columns leave the laptop for `train2` OPRA NBBO replay.

---

## 1. Chronological Splits & Holdout Discipline

1. **Design / Discovery Set (`D1`):** `2016-01-08 .. 2021-12-31` (`789` real Databento OPRA NBBO expiry days, 6 years). ALL exploration, timeframe comparison, ablation, and parameter-plateau checks run **strictly on `D1`**.
2. **Primary Out-of-Sample Holdout (`OOS1` — Real OPRA NBBO):** `2022-01-01 .. 2023-12-31` (`415` real Databento OPRA NBBO expiry days: 2022 bear market + 2023 daily-0DTE regime). Touched **ONCE** per frozen Wave 3 finalist (max 3 finalists).
   - *Transparency note:* `2022-2023` was previously evaluated ONLY on Wave 1/2's fixed-clock `P0DTE-1200` and `P0DTE-1300` (both failed). Because Wave 1/2 post-mortem revealed FOMC-day losses, any Layer 5 FOMC gate is applied strictly as a pre-existing calendar rule across all `2016-2025` (zero tuning to `2022-2023`), AND every `OOS1` survivor MUST ALSO pass `OOS2`!
3. **Secondary Completely Untouched Forward Holdout (`OOS2` — 2024–2025):** `2024-01-02 .. 2025-12-31` (`hf_spy_options_2024.parquet` + `hf_spy_options_2025.parquet`, 100% untouched!). Because `hf_spy_options_2024/2025` are 1-minute trade bars rather than NBBO quotes, `OOS2` applies a **conservative OPRA-calibrated execution haircut** (empirical 75th-percentile round-trip spread + slippage measured on `2022-2023` OPRA NBBO + `$0.70/contract/leg` commission) plus stress haircuts.

---

## 2. Multi-Timeframe Causal Alignment (`1m`, `5m`, `15m`, `1h`, `4h`, `daily`)

At every 1-minute decision bar `m` (`570..955` ET), every indicator is computed **strictly on completed candles** ending `<= m` (zero look-ahead):
- `1m`: completed 1-min bar ending at `m`
- `5m`: last completed 5-min bar (`09:34, 09:39, ..., 15:59`)
- `15m`: last completed 15-min bar (`09:44, 09:59, ..., 15:59`)
- `1h`: last completed 60-min bar from `09:30` open (`10:29, 11:29, 12:29, 13:29, 14:29, 15:29, 15:59`)
- `4h`: last completed 240-min bar from `09:30` open (`13:29, 15:59` + prior sessions)
- `daily`: last completed prior trading day's daily bar (zero look-ahead into today's close!)

### Indicators Computed at EVERY Timeframe `tf ∈ {1m, 5m, 15m, 1h, 4h, daily}`
1. **Bollinger Bands `(20, 2)` (exact population SD `STDP`):** `boll_z = (close - ma20) / stdp20`, `above_ub`, `below_lb`
2. **RSI suite (exact TDX/moomoo running SMA `SMA(X, N, 1)`):** `RSI1(6)`, `RSI2(12)`, `RSI3(24)`, plus Connors `RSI(2)`
3. **Owner Oscillator & Reversal Signals (`rev_top`, `rev_bot`):** computed locally with exact owner specification (both with and without the supplementary oscillator filter, plus strict/standard RSI thresholds, plus fresh-trigger vs active-state flags)
4. **Trend & Momentum:** `EMA(5, 8, 20, 60)` trend state (`ema_up`, `ema_dn`), `ADX(14)` trend strength, `NATR(14)` volatility expansion/contraction
5. **Volume & Candle Structure:** Relative volume `RVOL(20)` (climax `>= 1.5`, dry-up `<= 0.7`), Nison reversal candles (`hammer`, `bullish_engulfing`, `shooting_star`, `bearish_engulfing`)
6. **Layer 1–5 Context:** `above_sma200_prev`, `L1_state` (`15m, 1h, 4h, daily`), intraday `VWAP` distance, Opening Range (`ORH`/`ORL`), prior day `PDH/PDL/PDC`, `VIX/VIX9D/VIX3M`, real-time 0DTE ATM straddle implied move vs trailing intraday realized vol (Layer 4), and **Layer 5 Macro Calendar (`FOMC_RATE`, `FOMC_MINUTES`, `CPI`, `NFP`)**.

---

## 3. Execution & Cost Model (Real OPRA NBBO, Non-Negotiable)

- **Entry:** Signal observed at bar `m` close -> fill at **`m + 1`** (`sell` at `bid_px_00`, `buy` at `ask_px_00`).
- **Strike causality guard:** Strikes restricted strictly to `[k0 - 2, k0 + 2]` around `k0 = floor(S_m + 0.5)` so zero availability look-ahead from `plan_pad2.json`.
- **Commission:** `$0.70/contract/leg` round-trip (`$1.40` for 1-leg, `$2.80` for 2-leg).
- **Causal L9 Exits:** Stop-loss and profit-target checked on quote at minute `s` (`s > m + 1`), filled at **`s + 1`** (`buy` at `ask_px_00`, `sell` at `bid_px_00`). Hard flat exit at `15:55` ET (`m = 955`). Max 1 active trade at a time per day (or max 1/day for clean daily independence).

---

## 4. Wave 3 Research Tracks (Run Strictly on `D1 = 2016-2021` First)

1. **Track A — Owner Reversal Rule as Direct 0DTE Strategy (Single-TF & MTF Confluence):**
   - Test every TF (`1m`, `5m`, `15m`, `1h`, `4h`, `daily`) individually AND MTF confluences (`15m+1h`, `15m+1h+4h`, `5m+15m`, `5m+15m+1h`, `15m + 5m BOLL re-entry`, `15m + higher-TF trend alignment`, `15m + RVOL climax`, `15m + reversal candle`).
   - Test BOTH **Long Directional** (`long ATM call/put` + `$1/$2 debit spreads`, holds `20m / 60m / EOD` + L9 stops/targets) AND **Short-Premium Reversal** (`sell ATM put on bullish bottom reversal`, `sell ATM call on bearish top reversal`, with L9 stop `2.0x` + profit target `50%` or `EOD` + L5 non-FOMC).
2. **Track B — Single-Indicator Multi-Timeframe Matrix (`1m, 5m, 15m, 1h, 4h, daily`):**
   - Present EVERY indicator (`RSI1(6)`, `RSI2(12)`, `RSI(2)`, `BOLL z`, `Owner Osc`, `EMA trend`, `RVOL`, `Candle Pattern`, `VWAP`) across ALL 6 timeframes at decision points (`10:00–14:30` event-driven and clock snapshots) across Long Call, Long Put, Short ATM Put, Short ATM Call, and Short ATM Straddle.
3. **Track C — Reversal Rule & MTF Indicators as Detection / Timing / Veto Engine for Layer 1–9 0DTE:**
   - Test Layer 5 (`non-FOMC`) + Layer 4 (IV-richness: `straddle_IV / RV` or `VIX / RV` or `min_credit`) + Layer 9 (`40%/50%/60%` profit target + `2.0x` stop) + MTF reversal detection (anti-top veto, pullback-in-uptrend entry, late-day `14:15–15:55` theta harvest, morning-shock vol-crush, and bear-regime `SPY < SMA200` overbought call selling).

---

## 5. Pass Gates (Strict, Pre-Registered)

A Wave 3 candidate may advance from `D1 (2016-2021)` to sealed `OOS1 (2022-2023)` ONLY if on `D1`:
1. `N >= 60` trades (`>= 10/yr` avg) and `<= 1` concurrent position;
2. Real OPRA NBBO Net Mean `> $0` AND 95% block-bootstrap lower bound `Lo95 > 0`;
3. Positive ex-2-best trades AND `>= 5/6` calendar years positive;
4. Survives `+1m` entry delay AND `+$0.01/leg` extra slippage (`Net Mean > $0`, `Lo95 > 0`);
5. Sits inside a **neighborhood/parameter plateau** (adjacent TF/threshold/time/exit settings also positive — no isolated spike!).

To **SURVIVE `OOS1 (2022-2023)`** (and earn promotion to `OOS2 (2024-2025)`):
1. `N >= 30` trades in `2022-2023`;
2. Real OPRA NBBO Net Mean `> $0` AND `Lo95 > 0` (or `> $0` with positive ex-2-best and `>= 6/8` overall years positive + `2023` positive + survives `+1m` delay & `+$0.01/leg` stress);
3. Passes `OOS2 (2024-2025)` with conservative OPRA-calibrated spread haircut (`Net Mean > $0`, `Lo95 > 0`).


---

## 6. Frozen Wave 3 Finalists (Pre-Registered BEFORE Opening Sealed `OOS1 2022-2023`)

After completing Wave 3 (`1,301` candidates across Tracks A/B/C strictly on `D1 = 2016-01-08 .. 2021-12-31`) and Wave 3b plateau/ablation/execution-stress audits (strictly on `D1`), **three genuinely distinct Layer 1–9 finalists** are frozen for a **single** sealed `OOS1 (2022-2023)` real OPRA NBBO test (and, if passing `OOS1`, a subsequent untouched `OOS2 (2024-2025)` check):

1. **`W3-F1` (`13:00` All-Regime Delta-Neutral Layer 4 IV-Rich Short ATM Straddle):**
   - **L1–L3:** All regimes (no `SMA200` filter; delta-neutral).
   - **L4:** Real-time ATM straddle implied remaining move exceeds trailing intraday realized vol (`straddle_imp_pct / exp_rem_RV > 1.00`), min combined credit `>= $40`.
   - **L5:** Non-FOMC rate-decision days.
   - **L7/L8:** Sell 0DTE ATM Call `k0` + ATM Put `k0` at `13:01` (`m_sig = 779`).
   - **L9:** Causal `1.75x` stop-loss + `50%` credit take-profit (`s -> s+1`), hard `15:55` ET close.
   - *D1 (`2016-2021`):* `N=158`, `Win=70.9%`, `Mean=+$19.58` (`Lo95=+$9.43`, `Mid=+$29.22`), `Ret=+9.72%`, `5/6` yrs positive, passes `delay_1m`, `slip_1c`, `d1m_s1c`, `slag2_s1c`.

2. **`W3-F2` (`14:45` Post-FOMC All-Regime Layer 4 IV-Rich Power-Hour Short ATM Put):**
   - **L1–L3:** All regimes (no `SMA200` filter).
   - **L4:** Real-time `straddle_imp_pct / exp_rem_RV > 1.25`, min credit `>= $20`.
   - **L5:** Non-FOMC rate-decision days (plus entry strictly after `14:00` FOMC & `14:30` presser).
   - **L7/L8:** Sell 0DTE ATM Put `k0` at `14:46` (`m_sig = 884`).
   - **L9:** Causal `2.5x` stop-loss + `50%` credit take-profit (`s -> s+1`), hard `15:55` ET close.
   - *D1 (`2016-2021`):* `N=196`, `Win=73.5%` (`Stop=7%`), `Mean=+$10.21` (`Lo95=+$4.06`, `Mid=+$14.81`), `6/6` yrs positive (even under `slip_2c`!), sits in a broad `14:15 / 14:30 / 14:45` plateau.

3. **`W3-F3` (`14:30` Full Layer 1–9 + Owner MTF Anti-Top Short ATM Put):**
   - **L1:** `close[t-1] > SMA200[t-1]`.
   - **L2/L3 (Owner MTF Reversal Detector):** Anti-top veto on BOTH `15m` and `1h` completed candles (`osc_15m < 80` and `osc_1h < 80`).
   - **L4:** Real-time `straddle_imp_pct / exp_rem_RV > 1.15`, min credit `>= $20`.
   - **L5:** Non-FOMC rate-decision days.
   - **L7/L8:** Sell 0DTE ATM Put `k0` at `14:31` (`m_sig = 869`).
   - **L9:** Causal `2.5x` stop-loss + `50%` credit take-profit (`s -> s+1`), hard `15:55` ET close.
   - *D1 (`2016-2021`):* `N=67`, `Win=80.6%` (`Stop=6%`, `TP=70%`), `Mean=+$11.23` (`Lo95=+$4.09`, `Mid=+$15.33`), `6/6` yrs positive, `Worst=-$160.4`, balanced `9..14` trades every year.


---

## 7. Sealed `OOS1 (2022-2023)` & `OOS2 (2024-2025)` Verdicts (Executed 2026-11-24)

| Finalist | D1 `2016-2021` (OPRA) | OOS1 `2022-2023` (OPRA) | OOS2 `2024-2025` (Trade-Bar OPRA-Mean `$4.48`) | Verdict |
|---|---|---|---|---|
| **`W3-F1` (`13:00` IV>1.00 Straddle)** | `N=156`, `+$19.66` (`Lo95=+$9.37`, `5/6` yrs) | `N=32`, `+$2.42` (`Ex2=-$9.33`, `2022:-$25.63`, `1/2` yrs, fails `slip_1c`) | Not promoted | **REJECT (Failed OOS1)** |
| **`W3-F2` (`14:45` IV>1.25 Put)** | `N=196`, `+$10.21` (`Lo95=+$3.62`, `6/6` yrs) | **`N=40`, `+$15.52` (`2/2` yrs: `2022:+$31.49`, `2023:+$2.46`) — PASS OOS1 (`8/8` yrs `2016-2023`!)** | **`N=56`, `-$3.59` (`Mid=+$0.89`, `Stop=20%`, `2024:-$1.75`, `2025:-$7.16`) — FAIL OOS2** | **REJECT (Failed OOS2 — bull VRP compressed + month-end MOC blows)** |
| **`W3-F3` (`14:30` L1+IV>1.15+AntiTop)** | `N=67`, `+$11.23` (`Lo95=+$4.13`, `6/6` yrs) | `N=17`, `-$6.87` (`2023:-$22.15`, `1/2` yrs) | Not promoted | **REJECT (Failed OOS1)** |

### Key Structural Finding from Wave 3
- `W3-F2` earned **`+$38.13/contract` (`82.2%` win, `N=45`)** on bear/crisis days (`SPY < SMA200`, `2016-2023`) and `+$92.52` (`N=1`) in `2024-2025`, but only `+$4.74` (`2016-2023`) decaying to `-$5.33` (`2024-2025`, `Mid=+$0.89`) on low-VIX bull days as daily-0DTE yield selling crushed quiet-day VRP below NBBO costs.
- Proceeding to **Wave 4** (`stage5_w4_breakout_and_highvix_d1_v1.py`) strictly on `D1 (2016-2021)` to test the two remaining distinct structural hypotheses:
  1. **Wave 4A (High-VIX / Fear-Regime 0DTE VRP):** Selling 0DTE premium ONLY when `VIX_prev >= 20/22/25` or `SPY < SMA200` (where friction `< 2.5%` of credit and yield sellers step aside).
  2. **Wave 4B (Cheap-IV + MTF Momentum Breakout Long 0DTE Gamma):** Buying 0DTE ATM calls/puts or debit spreads when 0DTE IV is CHEAP (`IV_ratio < 0.85/0.95`) AND price breaks out (`ORH/ORL`, Zarattini Noise Breakout, Bollinger Band Continuation, MTF `1m/5m/15m/1h/4h` trend + `RVOL` surge + `NATR` rising).


---

## 8. Frozen Wave 4 Finalists (Pre-Registered BEFORE Opening Sealed `OOS1 2022-2023` & `OOS2 2024-2025`)

Three genuinely distinct Wave 4 finalists (covering BOTH defined-risk Long 0DTE Gamma breakouts AND High-VIX fear-regime 0DTE VRP) are frozen from `D1 (2016-2021)`:

1. **`W4-B1` (Defined-Risk Long 0DTE Gamma — Zarattini 15m Noise Breakout + Cheap IV `< 0.95`):**
   - Causal 14-day Zarattini noise bounds checked every 15m (`10:00..15:00`), first break up -> Buy 0DTE ATM Call (`k0`), first break down -> Buy 0DTE ATM Put (`k0`), gated by Layer 4 cheap IV (`straddle_imp_pct / exp_rem_RV < 0.95`).
   - Layer 9: Causal `50%` stop-loss + `2.0x` take-profit (`s -> s+1`), hard `15:55` ET close. Max 1 trade/day.
   - *D1 (`2016-2021`):* `N=342`, `Win=40.6%`, `Mean=+$8.66` (`Lo95=+$2.39`), `5/6` yrs positive, passes `delay_1m` (`+$7.18`) and `slip_1c` (`+$7.68`).

2. **`W4-B3` (Defined-Risk Long 0DTE Call — ORH Breakout + MTF `15m/1h` EMA + VWAP + `RVOL >= 1.2` + Cheap IV `< 0.85`):**
   - First minute (`10:00..15:00`) where `close > ORH + 5bp`, `ema_tr_15m > 0`, `ema_tr_1h >= 0`, `close > VWAP`, `rvol_5m >= 1.2`, and `IV_ratio < 0.85` -> Buy 0DTE ATM Call (`k0`).
   - Layer 9: Causal `50%` stop-loss + `2.0x` take-profit (`s -> s+1`), hard `15:55` ET close.
   - *D1 (`2016-2021`):* `N=218`, `Win=42.7%`, `Mean=+$9.03` (`Lo95=+$3.80`), `5/6` yrs positive, `Worst=-$119.4`.

3. **`W4-A1` (High-VIX Fear-Regime `14:15` Short ATM Put — `VIX_prev >= 18` + `IV_ratio > 1.10`, Non-FOMC):**
   - Non-FOMC days (`L5`), `VIX_prev >= 18.0`, at `14:15` (`m_sig=854` -> `14:16` entry), if `IV_ratio > 1.10` -> Sell 0DTE ATM Put (`k0`, min credit `$20`).
   - Layer 9: Causal `2.5x` stop-loss + `50%` take-profit (`s -> s+1`), hard `15:55` ET close.
   - *D1 (`2016-2021`):* `N=112`, `Win=77.7%`, `Mean=+$22.94` (`Lo95=+$9.49`), `5/5` active yrs positive, passes **6/6** stress scenarios (`slip_2c +$15.79`, `Lo95=+$4.61`).


---

## 9. Wave 4 Sealed `OOS1 (2022-2023)` & `OOS2 (2024-2025)` Verdicts (Executed 2026-11-24)

| Finalist | D1 `2016-2021` (OPRA) | OOS1 `2022-2023` (OPRA) | OOS2 `2024-2025` (Trade-Bar OPRA-Mean `$3.57`) | Verdict |
|---|---|---|---|---|
| **`W4-B1` (Zarattini 15m Both `IV<0.95` Long)** | `N=342`, `+$8.66` (`5/6` yrs) | `N=216`, `+$1.51` (`Ex2=-$1.62`, fails `delay_1m -$1.62`) | Not promoted | **REJECT (Failed OOS1)** |
| **`W4-B3` (ORB UP + MTF 15m/1h + VWAP + RVOL + `IV<0.85` Long Call)** | `N=218`, `+$9.03` (`Lo95=+$3.33`, `5/6` yrs) | **`N=128`, `+$4.86` (`2/2` yrs: `2022:+$5.91`, `2023:+$4.29`, survives ALL 4 stresses) — PASS OOS1 (`7/8` yrs `2016-2023`!)** | `N=167`, `+$0.74` conservative / `+$1.48` symmetric (`2024:+$0.36`, `2025:+$2.32`), **BUT `Ex2=-$4.59` (driven by single trade `2025-04-09 +$819`) & `OPRA_p75=-$2.40`** | **WATCHLIST ONLY — NOT PROMOTED (Failed OOS2 Ex-2 & Stress)** |
| **`W4-A1` (`14:15` `VIX>=18` + `IV>1.10` Short Put)** | `N=112`, `+$22.94` (`5/5` yrs) | `N=37`, `-$1.13` (`2022:-$4.21`, `2023:+$7.20`) | Not promoted | **REJECT (Failed OOS1)** |

**Final Stage 5 Conclusion:** Across **4 waves (`2,050+` Layer 1–9 0DTE candidates)** and **8 frozen finalists** evaluated on real Databento OPRA NBBO (`2016–2023`) plus untouched `2024–2025` forward data, **zero SPY 0DTE standalone intraday strategies passed all three eras (`D1`, `OOS1`, `OOS2`) with robust post-cost, ex-2-best edge**. See full report: `REPORT_ANTIGRAVITY_2026-11-24_stage5-0dte-L1L9-search_v1.md`.
