# Stage 5 Final Report: Systematic Layer 1–9 SPY 0DTE Strategy Search (Waves 1–4)

- **Date:** 2026-11-24
- **Author:** Antigravity
- **Objective:** Find and rigorously validate a **third trading strategy specifically for SPY 0DTE options** built on our frozen Layer 1–9 architecture (incorporating multi-timeframe `1m, 5m, 15m, 1h, 4h, daily` indicator alignment and the owner's reversal rule), to complement the two confirmed SPY share strategies (**Playbook B** dip-buy and **Playbook G3** overnight).
- **Confidentiality:** All proprietary indicator formulas/constants remained strictly local (`stage5_w3_build_mtf_local_v1.py`); only anonymized numeric features left the laptop.
- **Data & Execution Realism:**
  - `D1` (Design): `2016-01-08 .. 2021-12-31` (`789` expiry days, **real Databento OPRA 1-minute NBBO `bid_px_00`/`ask_px_00`**)
  - `OOS1` (Primary Sealed Holdout): `2022-01-01 .. 2023-12-31` (`415` expiry days, **real Databento OPRA NBBO**)
  - `OOS2` (Untouched Forward Holdout): `2024-01-02 .. 2025-12-31` (`494` expiry days, `hf_spy_options_2024/2025` with conservative OPRA-calibrated spread costs + `$0.70/contract/leg` comm)
  - Strict causality throughout: signal at minute `m` -> fill at `m + 1`; L9 stop/TP checked at `s` -> filled at `s + 1`; strikes restricted to `[k0 - 2, k0 + 2]` around entry spot; hard flat exit at `15:55` ET.

---

## 1. Executive Verdict

**Honest Outcome: NO SPY 0DTE standalone intraday strategy earned promotion to live capital across all 10 years (`2016–2025`).**

Across **4 disciplined waves (~2,050 Layer 1–9 0DTE candidates)** and **8 pre-registered frozen finalists**, **two** distinct mechanisms passed BOTH `D1 (2016–2021)` AND the sealed real-OPRA `OOS1 (2022–2023)` holdout (`W3-F2` with `8/8` years positive `2016–2023`, and `W4-B3` with `7/8` years positive `2016–2023`) — **yet BOTH failed or thinned below live-tradable stress gates on the untouched `OOS2 (2024–2025)` daily-0DTE crowding regime.**

| Wave | Frozen Finalist | Mechanism (Layers) | D1 `2016–2021` (OPRA NBBO) | OOS1 `2022–2023` (OPRA NBBO) | OOS2 `2024–2025` (OPRA-Calibrated) | Final Verdict |
|---|---|---|---|---|---|---|
| W1–2 | `P0DTE-1200` | `L1>SMA200 + L2>VWAP` -> `12:00` Short ATM Put (`S2.0 EOD`) | `N=401`, `+$10.13`, `5/6` yrs | `N=138`, **`-$0.76`** (`1/2` yrs) | — | **REJECT (Failed OOS1: FOMC + IV compression)** |
| W1–2 | `P0DTE-1300` | `L1>SMA200 + L2>VWAP` -> `13:00` Short ATM Put (`S2.0 EOD`) | `N=399`, `+$7.50`, `5/6` yrs | `N=143`, **`-$2.09`** (`1/2` yrs) | — | **REJECT (Failed OOS1)** |
| W3 | `W3-F1` | `L4 IV>1.00 + L5 non-FOMC` -> `13:00` Short ATM Straddle (`S1.75 TP50`) | `N=156`, `+$19.66`, `5/6` yrs | `N=32`, `+$2.42` (`Ex2=-$9.33`, fails `slip_1c`) | — | **REJECT (Failed OOS1)** |
| W3 | **`W3-F2`** | **`L4 IV>1.25 + L5 non-FOMC` -> `14:45` Short ATM Put (`S2.5 TP50`)** | `N=196`, `+$10.21`, `6/6` yrs | **`N=40`, `+$15.52` (`2/2` yrs, `8/8` yrs `2016–23`!)** | `N=56`, **`-$3.59`** (`Mid=+$0.89`, `Stop=20%`) | **REJECT (Failed OOS2: bull VRP crushed + month-end MOC)** |
| W3 | `W3-F3` | `L1 + L4 IV>1.15 + Owner 15m/1h Anti-Top` -> `14:30` Short Put | `N=67`, `+$11.23`, `6/6` yrs | `N=17`, **`-$6.87`** (`2023:-$22.15`) | — | **REJECT (Failed OOS1)** |
| W4 | `W4-B1` | Zarattini 15m Noise Breakout (Both) + `L4 IV<0.95` -> Long Opt (`S50 TP200`) | `N=342`, `+$8.66`, `5/6` yrs | `N=216`, `+$1.51` (`Ex2=-$1.62`, fails `delay_1m`) | — | **REJECT (Failed OOS1)** |
| W4 | **`W4-B3`** | **ORB UP + MTF `15m/1h` EMA + VWAP + `RVOL>=1.2` + `L4 IV<0.85` -> Long Call (`S50 TP200`)** | `N=218`, `+$9.03`, `5/6` yrs | **`N=128`, `+$4.86` (`2/2` yrs, passes ALL 4 stresses!)** | `N=167`, `+$1.48` sym / `+$0.74` cons (**`Ex2=-$4.59`**, `p75=-$2.40`) | **WATCHLIST ONLY (Not promoted: OOS2 relies on `2025-04-09`)** |
| W4 | `W4-A1` | `VIX>=18 + L4 IV>1.10 + L5 non-FOMC` -> `14:15` Short Put (`S2.5 TP50`) | `N=112`, `+$22.94`, `5/5` yrs | `N=37`, **`-$1.13`** (`2022:-$4.21`) | — | **REJECT (Failed OOS1)** |

---

## 2. Direct Findings on Multi-Timeframe Indicators (`1m..daily`) & Owner Reversal Rule

Every technical indicator (`BOLL(20,2)` population SD, `RSI1(6)/RSI2(12)/RSI3(24)`, `RSI(2)`, owner oscillator/reversal rule, `EMA(5,8,20,60)`, `ADX`, `NATR`, `RVOL`, Nison reversal candles, and `structure_trend`) was computed strictly causally across **all 6 timeframes (`1m`, `5m`, `15m`, `1h`, `4h`, `daily`)** at every 1-minute decision point and evaluated on `D1 (2016–2021)` real OPRA NBBO quotes:

1. **Owner Reversal Rule as a Standalone 0DTE Strategy (`Track A`, `234` variants -> `0` passed `D1`):**
   - **Your supplementary bottom oscillator adds genuine alpha on `15m`:** Comparing exact full rule vs `BOLL + RSI1(6)` alone on `15m`:
     - `LONG_60m` (buy ATM Call): jumps from `-$8.46` (without osc) to **`+$2.28`** (with osc, `+$10.74/contract` lift!).
     - `SHORT_L9_TP50` (sell ATM Put on bottom reversal instead of buying Call): jumps from `-$5.11` to **`+$7.08`** (`N=82`, `Win=68.3%`, `5/6` yrs positive — `+$12.19/contract` lift!).
   - **However, standalone 0DTE reversal still fails post-cost statistical gates:** Even the best cell (`15m` full bottom -> Short ATM Put `TP50`) had `Lo95 = -$6.27`, and `1m`, `5m`, `1h`, `4h` standalone signals were all negative after real OPRA NBBO costs (`-$1.02` to `-$26.63`).
   - **Top-fade reversals (`REV_TOP`, buying puts or selling calls) lost on every single timeframe** (`-$3.15` to `-$13.93/contract`).
   - **Scenario 3 confirmed quantitatively:** Multi-timeframe filtering (`15m + 1h` / `15m + 4h` / `5m` re-entry / `RVOL` climax / hammer-engulfing) reduced whipsaw losses vs blind `15m` calls, and expressing bottom reversals as **short puts** outperformed **long calls** because sideways chops decay long calls via theta while paying short puts.
2. **Owner Reversal Rule as a Detection / Veto Layer (`Track C`):**
   - Using the `15m/1h` top detector as an **anti-top veto** (refusing to sell puts when `15m` or `1h` is overbought) doubled `D1` `14:15` IV-rich short-put expectancy (`+$13.14 -> +$25.50/contract`), and produced `6/6` positive years (`80.6%` win) in `W3-F3` (`14:30`). However, `W3-F3` still failed `2022–2023` (`N=17`, `-$6.87`) once quiet-day 0DTE VRP compressed.
3. **Single-Indicator MTF Sweep (`Track B`, `234` variants across `1m..1d` -> `0` passed `D1`):**
   - No single indicator (`RSI1(6)`, `RSI2(12)`, `RSI(2)`, `BOLL z`, `osc`, `RVOL`, `candle patterns`) on any individual timeframe (`1m, 5m, 15m, 1h, 4h, daily`) passed `D1` standalone after real OPRA NBBO costs.
   - Multi-timeframe confluence DID matter for **breakout long gamma** (`W4-B3`: `15m + 1h` EMA + `5m RVOL` + `ORH` + `L4` cheap IV), which was the ONLY long-option structure to pass both `D1` (`+$9.03`) and `OOS1` (`+$4.86`).

---

## 3. Why SPY 0DTE Intraday Alpha Is Structurally Brutal in `2024–2025`

1. **The Friction Floor (`$3.50–$4.50` per 1-leg contract; `$6–$13` for 2–4 legs):**
   - Every 2-leg credit spread (`$6.11` cost) and 4-leg iron butterfly (`$13.07` cost) was wiped out on `D1` before even reaching `OOS1`.
   - Even for 1-leg ATM options (`$3.55–$4.48` round-trip NBBO spread + `$1.40` comm), when quiet-day 0DTE options trade at `$0.40–$0.70`, execution friction consumes **6%–10% of the entire option price every single trade**.
2. **Post-2023 Daily-0DTE Yield-Selling Crowding:**
   - Look at `W3-F2`'s bull-market (`SPY > SMA200`) mid-price edge over time: `+$8.56` (`2016–2023`) -> **`+$0.89` (`2024–2025`)**. Institutional/ETF daily-0DTE option selling (`XDTE/QDTE/JEPI`, daily expiries launched May 2022) has compressed quiet-day 0DTE VRP below retail NBBO spread costs.
   - Conversely, when we flipped to the mirror trade (**buying cheap 0DTE calls on MTF breakouts**, `W4-B3`), mid-price edge was positive across all 10 years (`+$12.71` in `D1`, `+$8.23` in `OOS1`, `+$5.05` in `OOS2`), **but** after `$3.57` NBBO costs, `2024–2025` thinned to `+$1.48/contract` (`Ex-2 = -$4.59`, reliant on the single `+9.5%` tariff-pause day `2025-04-09`).
3. **Bear/Crisis Regime Exception (Worth Remembering):**
   - Both `W3-F2` (`+$39.70/contract`, `82%` win, `N=48` in `2016–2023`; `+$92.52` in `2024–2025`) and `W4-B3` (`+$38.58/contract`, `N=13` in `2024–2025`) generated their strongest edge when **`SPY < SMA(200)` (high-volatility bear/crisis regimes)** — exactly when Playbook B and Playbook G3 sit in cash! However, bear-regime 0DTE signals fire only `5–15` times per crisis year, too infrequent to validate statistically on `2024–2025` alone.

---

## 4. Recommended Next Paths for a Genuine Third Strategy

Rather than forcing a fragile intraday SPY 0DTE strategy over an `8%` friction wall:
1. **Move out to `3–14 DTE` (Weekly SPY Options) using the exact same Layer 1–9 + MTF framework:** Option premiums are `3x–5x` larger (`$3.00–$6.00` vs `$0.50–$0.90`) while NBBO spreads remain `$0.02–$0.04` — slashing round-trip friction from `~8%` down to `< 1.5%` of premium, and giving your `1h / 4h / daily` multi-timeframe reversal rule time to play out without 60-minute 0DTE theta destruction!
2. **Test `W4-B3` (Watchlist Candidate) on real `2024–2025` Databento NBBO quotes with passive/midpoint limit-order simulation:** Because `W4-B3` was positive in `9/10` calendar years (`2016–2025`) at `OPRA_mean` (`Mid=+$5.05` in `2024–2025`), cutting round-trip execution cost by `$1.50` via midpoint fills (or trading SPX/XSP European cash-settled options with tighter institutional tick structure) is the single highest-leverage test if you specifically want a 0DTE live sleeve.
3. **Build a Dedicated Bear-Regime (`SPY < SMA200`) / All-Weather Non-0DTE Third Strategy** (shares, T-bills/TLT, VIX/SVIX/UVIX, or weekly options) that actively deploys capital during the `~20%` of years when Playbook B and G3 sit in cash.

---

## 5. Artifacts & Code Ledger (Zero Edits to Claude's Files)

- Pre-registration W1–2: `D:\0dte\ibkr_analysis\anatomy\PREREG_STAGE5_0DTE_L1L9_SEARCH_v1.md`
- Pre-registration W3–4: `D:\0dte\ibkr_analysis\anatomy\PREREG_STAGE5_WAVE3_MTF_REVERSAL_0DTE_v1.md`
- Local MTF (`1m..1d`) + Owner Reversal Builder (LOCAL ONLY): `D:\0dte\ibkr_analysis\anatomy\stage5_w3_build_mtf_local_v1.py`
- Wave 1–4 Scripts: `stage5_0dte_L1L9_wave1_v1.py`, `stage5_0dte_L1L9_holdout_v1.py`, `stage5_w3_mtf_0dte_search_v1.py`, `stage5_w3b_plateau_stress_d1_v1.py`, `stage5_w3_oos1_holdout_v1.py`, `stage5_w3_oos2_2024_2025_v1.py`, `stage5_w4_breakout_and_highvix_d1_v1.py`, `stage5_w4_oos1_holdout_v1.py`, `stage5_w4_oos2_2024_2025_v1.py`
- Output blotters & JSONs: `D:\0dte\ibkr_analysis\anatomy\stage5_w3_out_v1\`, `D:\0dte\ibkr_analysis\anatomy\stage5_w4_out_v1\`, and `train2:/home/replay/mm/out/stage5_*`
