# Stage 5 — Layer 1–9 0DTE Strategy Discovery Program (Pre-Registration v1)

**Author:** Antigravity  
**Date:** 24 Nov 2026  
**Owner Request:** *"find a third strategy for 0dte based on our layer 1 to 9 structure keep trying until close"* (to complement Playbook B dip-buy and G3 overnight).

---

## 1. Strict Data Isolation & Zero-Leakage Rules

- **Option quotes:** Real Databento OPRA 1-minute NBBO (`cbbo-1m`, `bid_px_00` / `ask_px_00`) on `train2:/home/replay/mm/in/opra_0dte/` (`1,204` SPY 0DTE expiry days, `2016-01-08 .. 2023-12-29`).
- **Strict Chronological Split:**
  - **Design / Discovery Set (`D1`):** `2016-01-01 .. 2021-12-31` (`789` expiry days, `6` full years: 2016, 2017, 2018 vol shock, 2019, 2020 COVID crash, 2021 melt-up).
  - **Sealed Out-of-Sample Holdout (`OOS`):** **`2022-01-01 .. 2023-12-31`** (`415` expiry days: 2022 bear market + 2023 daily-0DTE bull market). **ZERO 2022–2023 option files are read during Wave 1 / Wave 2 / Wave 3 discovery.** Only pre-registered finalists that pass ALL `2016–2021` gates are scored **ONCE** on `2022–2023`.
- **Strike Availability Causality Guard:** `opra_0dte` stores strikes within `±$2` of SPY's intraday range (`plan_pad2.json`). Every candidate MUST choose strikes strictly within **`[k0 - 2, k0 + 2]`** around `k0 = floor(S_m + 0.5)` at entry minute `m` (100% guaranteed present regardless of subsequent price movement — zero availability look-ahead!).
- **Real Execution & Costs (Zero Mid-Price Illusions):**
  - Decision at bar `m` close; entry filled at the OPRA NBBO quote stamped **`m + 2`** (`10:01` for `09:59` close, matching `playbook_K`): **sell at `bid_px_00`, buy at `ask_px_00`**.
  - Minute-by-minute L9 stops and profit targets checked causally at real NBBO on minute `s` and filled at the **next minute `s + 1`** real NBBO (1-minute conservative reaction lag).
  - Hard close at **`15:55` ET** (last valid quote in `15:50–15:55`; zero open short exposure into `16:00` pin/assignment). Deep ITM credit spreads capped at width `W` with `$0` exit commission on capped side (`playbook_K` Amendment 1); deep ITM single-leg short with missing exit ask uses conservative `intrinsic + $0.03`.
  - Commission: **`$0.70 / contract / leg`** (`$0.007 / share`) on every leg traded at entry and every leg closed at exit (OTM long wing with `bid == 0` at `15:55` expires for `$0` exit comm).

---

## 2. Five Distinct Layer 1–9 0DTE Families Tested in Wave 1 (`2016–2021` Design ONLY)

Every candidate maps explicitly to frozen Layers 1–9 (`mm/out/full/{base,L1,L2,L3a,L4}` + `l3f_orderflow_v1` + `$100k` L6 risk rails):

| Family | L7 Instrument (Strictly `±$2` Guaranteed) | L1–L4 Signal / Regime Hypotheses | L5 Entry Times | L9 Management |
|---|---|---|---|---|
| **F1: Wingless Short Vol** | 2-leg ATM Short Straddle (`k0` C+P); 2-leg OTM Short Strangle (`k0±1`, `k0±2`) — **eliminates K1/K2's `$6–$7` wing drag & halves leg costs** | Unconditional; L1 Uptrend (`up_prev`); L1 Uptrend + Mid/Low VIX (`L4`); L1 Quiet Vol (`R_volratio < 1.0`); L2 Inside `[ORL, ORH]` | `10:00, 10:30, 11:30, 13:00, 14:00` | Hold to `15:55`; L9 Stop `1.5x / 2.0x` credit; PT `35% / 50%` credit |
| **F2: Directional Credit Spreads** | 2-leg `$2` ATM Credit Spread (`short k0 / long k0∓2`); 2-leg `$1` OTM Credit Spread (`short k0∓1 / long k0∓2`) — **combines VRP + directional edge with defined risk** | L1 Uptrend Bull Put; L1 Uptrend + L2 Above VWAP/ORL; L1 + L3f Flow-Aligned (`F_spy_np_sess` / `F_spy_np_15m`); Two-Sided Flow-Aligned (Bull Put / Bear Call); L4 Dip/Gap-Down Put Spread; L2 Support/Resistance Rejection | `10:00, 10:30, 11:30, 13:00, 14:00` | Hold to `15:55`; PT `50% / 75%`; Stop `1.5x / 2.0x` credit |
| **F3: Single-Leg Short Put / Call** | 1-leg Short Put (`k0`, `k0-1`, `k0-2`) or 1-leg Short Call (`k0`, `k0+1`) — **lowest possible option friction (`~$3–$4` RT vs `$13` on K1/K2)** | L1 Uptrend + L2 Above VWAP/ORL; L1 + L3f Positive Flow; Two-Sided L3f Flow-Aligned; L1 Uptrend + Mid/Low VIX | `10:00, 10:30, 11:30, 13:00, 14:00` | **Mandatory** L9 Stop `1.5x / 2.0x / 2.5x` credit (prevents naked tail blowup!) + optional PT `50% / 70%` |
| **F4: Directional Debit Spreads** | 2-leg `$2` Debit Spread (`long k0 / short k0±2` or `long k0∓1 / short k0±1`) — **sells OTM IV to offset theta** | L1 High-Vol Expansion (`R_volratio > 1.2`) + L2 ORB (`> ORH` / `< ORL`); L3f Strong Flow Surge (`\|F_spy_np_sess\| > 0.15`) + L1 Trend Alignment | `10:00, 10:30, 11:30, 13:00, 14:00` | Hold to `15:55`; PT `+50% / +80%`; Stop `-40% / -50%` |
| **F5: Selective Single-Leg Long** | 1-leg ATM Long Call / Put (`k0`) | L2 ORB + L1 Trend + L3f Flow Surge + L3a Volume Surge (`L3a_rvol_15m > 1.3`) | `10:30, 11:30, 13:00` | Hold to `15:55`; PT `+60% / +100%`; Stop `-40%` |

---

## 3. Strict Promotion & Holdout Pass Gates

To promote any candidate from `2016–2021` (`D1`) to a **single** out-of-sample check on `2022–2023` (`OOS`), it must pass ALL of the following on `D1` after real OPRA NBBO spreads and `$0.70/contract` commissions:
1. **`>= 40` trades** in `2016–2021`;
2. **Mean net P&L per trade `> 0`** with one-sided **95% day-block bootstrap lower bound `> 0`** (and positive return on max-risk / margin);
3. **Still `> 0`** after dropping the **2 best trades**;
4. **At least `5 / 6` years positive** in `2016–2021`;
5. **Survives 1-minute entry delay (`m + 3`) AND `+$0.01/leg` extra slippage** (`mean > 0`).

On the **sealed `2022–2023` holdout** (scored ONCE per pre-registered finalist):
- `>= 30` trades, after-cost mean `> 0`, 95% bootstrap lower bound `> 0`, positive ex-2-best, both `2022` and `2023` positive (or `>= 6/8` overall), survives `m + 3` & `+$0.01/leg` stress, and clean `$100k` Layer 6 risk-rail account curve!

---

## 4. Wave 1 & Wave 2 Results (`2016–2021` Design ONLY — `2022–2023` Untouched)

- **Wave 1 (`57` candidates across F1–F5):**
  - F4 (Debit spreads) & F5 (Long options): all failed (`-$4` to `-$17/trade`).
  - F2 (2-leg Credit Spreads): all negative after costs (`-$1.15` to `-$6.06`) despite positive mids (`+$2` to `+$5`) — `$2` wings bleed half the VRP and double friction.
  - F1 (Wingless Straddle / Strangle): positive mids (`+$7` to `+$13`), near zero after `$8–$12` 2-leg spread+comm.
  - **F3 (1-leg Short ATM Put with L9 `2x` Stop-Loss):** **1 clean PASS (`F3_sp0_upVwapFlow_1300_sl2`: `312` trades, `+$6.85`, `+5.65%`, `Lo95 = +2.69%`, `5/6` yrs).**
- **Wave 2 & Wave 2b Plateau & Ablation (`2016–2021` ONLY):**
  - Broad 5-window time plateau (`11:30–13:30` ALL PASS!) and stop plateau (`1.5x–3.0x` ALL `Lo95 > 0`).
  - Layer ablation proved **`L1 (SPY > SMA200) + L2 (close > VWAP)` WITHOUT `L3f` is cleaner and stronger** (zero external flow dependency!):
    - **`12:00` (`m=719`):** `401` trades, `67.8%` win, **`+$10.13/contract`** (`Mid=+$13.68`, `Cost=$3.55`), `Ret=+7.68%`, `Lo95=+4.73%`, `Worst=-$180.4`, `5/6` yrs; survives `+1m` delay & `+$0.01/leg` (`+$7.59`, `Lo95=+2.76%`) and even `+$0.02/leg` (`+$5.76`, `Lo95=+1.20%`).
    - **`13:00` (`m=779`):** `399` trades, `65.4%` win, **`+$7.50/contract`** (`Mid=+$11.10`, `Cost=$3.60`), `Ret=+5.75%`, `Lo95=+3.11%`, `Worst=-$160.4`, **`6/6` yrs positive**; survives `+1m` delay (`+$7.93`) and `+$0.01/leg` (`+$5.48`, `Lo95=+1.34%`).
  - Mirror bear-call check (`close < VWAP` -> short ATM call): failed (`Lo95 < 0`).

---

## 5. Frozen Finalist Pre-Registered for ONE Sealed Holdout Test (`2022–2023` Real OPRA NBBO)

**Written BEFORE any `2022–2023` option file is opened.**

- **Primary Finalist (`P0DTE-1200`):** `L1 (up_prev == True)` + `L2 (B_close > B_vwap_hlc3 at 12:00 ET, m=719)` -> sell 1-leg 0DTE ATM Put (`K = floor(S_1200 + 0.5)`) at `12:01` real OPRA `bid_px_00` (`>= $0.05`); L9 causal stop at `ask_px_00 >= 2.0 * credit` filled at `s + 1` real OPRA `ask_px_00`; hard exit at `15:55 ET`; `$0.70/contract/leg` commission.
- **Secondary Companion (`P0DTE-1300`):** Identical rule at `13:00 ET` (`m=779`, `13:01` entry).
- **L6 Account Replay (`$100k` rails):** Fixed `1.0%` stop-risk sizing per trade (`contracts = max(1, min(10, floor(0.01 * eq / (100 * entry_credit))))`), `2%` daily loss stop, `15%` DD half-size.
- **Holdout Verdict Rule (`2022–2023` scored ONCE):** **CONFIRMED** only if `n >= 30`, after-cost mean `> 0` with one-sided 95% bootstrap lower bound `> 0`, positive ex-2-best, both `2022` and `2023` positive (or `>= 6/8` overall with positive `2022–2023`), AND mean `> 0` under `+1m` delay + `+$0.01/leg` stress. Otherwise **FAIL** (and we iterate cleanly or stop honestly).



---

## 6. Sealed `2022-2023` Holdout Verdict (Executed 2026-11-24 — HONEST FAIL)

Run script: `stage5_0dte_L1L9_holdout_v1.py` on `train2` (`1,204` OPRA NBBO expiry days `2016-01-08 .. 2023-12-29`). Zero fallback fills (`fb=0`).

| Finalist | Split | N | Win | Stop% | Net Mean | Lo95 ($) | Mid Mean | Cost | RetW1 | RetW1 Lo95 | Worst | Yrs+ | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`P0DTE-1200` (Primary)** | D1 `2016-2021` | 401 | 67.8% | 24.9% | `+$10.13` | `+$5.76` | `+$13.68` | `$3.55` | `+7.68%` | `+4.74%` | `-$180.4` | 5/6 | PASS |
| **`P0DTE-1200` (Primary)** | **OOS `2022-2023`** | **138** | **57.2%** | **37.0%** | **`-$0.76`** | **`-$14.43`** | **`+$2.80`** | **`$3.55`** | **`+1.72%`** | **`-4.88%`** | **`-$415.4`** | **1/2** | **FAIL** |
| **`P0DTE-1200` (Primary)** | ALL `2016-2023` | 539 | 65.1% | 28.0% | `+$7.34` | `+$2.56` | `+$10.89` | `$3.55` | `+6.15%` | `+3.41%` | `-$415.4` | 6/8 | — |
| **`P0DTE-1300` (Companion)** | D1 `2016-2021` | 399 | 65.4% | 25.1% | `+$7.50` | `+$3.50` | `+$11.10` | `$3.60` | `+5.75%` | `+3.04%` | `-$160.4` | 5/6 | PASS |
| **`P0DTE-1300` (Companion)** | **OOS `2022-2023`** | **143** | **58.7%** | **38.5%** | **`-$2.09`** | **`-$12.67`** | **`+$1.22`** | **`$3.30`** | **`+0.07%`** | **`-6.29%`** | **`-$201.4`** | **1/2** | **FAIL** |
| **`P0DTE-1300` (Companion)** | ALL `2016-2023` | 542 | 63.7% | 28.6% | `+$4.97` | `+$0.97` | `+$8.49` | `$3.52` | `+4.25%` | `+1.62%` | `-$201.4` | 6/8 | — |

### Forensic Post-Mortem of Why `P0DTE-1200` / `P0DTE-1300` Failed OOS
1. **Missing Layer 5 (Macro/Event Gate):** The 3 worst OOS losses in `P0DTE-1200` (`2022-12-14` `-$415.4`, `2023-03-22` `-$270.4`, `2023-06-14` `-$181.4`) and top losses in `P0DTE-1300` (`2023-05-03` `-$201.4`, `2023-06-14` `-$165.4`, `2023-09-20` `-$144.4`) were ALL scheduled **14:00 ET FOMC rate decision Wednesdays** while holding naked intraday short gamma from `12:00`/`13:00`! In 2023, Wednesdays averaged `-$36.35` (`P0DTE-1200`) and `-$43.28` (`P0DTE-1300`).
2. **Blind Fixed-Clock Selling without Layer 4 (Vol Richness) or Multi-Timeframe Timing:** Stop rate jumped from `24.9%` (`2016-2021`) to `37.0%–38.5%` (`2022-2023`) while mid-price edge compressed from `+$13.68` to `+$5.21` (2023) as daily 0DTE crowding lowered IV and blind `12:00`/`13:00` entries sold puts into midday tops and held through `15:55` without profit-taking.

**Verdict:** Both `P0DTE-1200` and `P0DTE-1300` are **REJECTED**. Proceeding to **Wave 3** (`PREREG_STAGE5_WAVE3_MTF_REVERSAL_0DTE_v1.md`) with genuinely distinct multi-timeframe (`1m, 5m, 15m, 1h, 4h, daily`) indicators, the owner's reversal rule (both as direct strategy and as detection/filter), Layer 5 FOMC calendar gating, Layer 4 IV-richness gating, and Layer 9 profit-taking + stop management.
