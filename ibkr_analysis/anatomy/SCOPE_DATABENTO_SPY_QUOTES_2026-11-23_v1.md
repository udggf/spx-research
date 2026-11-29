# Databento Scoping & SPY Quote Modelling Architecture (v1)

**Author:** Antigravity  
**Date:** 23 Nov 2026  
**Scope:** Design + zero-spend cost-estimation tooling for Databento SPY equity quotes, closing-auction imbalances, and targeted OPRA options NBBO (`<= 2023-12-31` ONLY). **Zero** paid spend executed, **zero** runs on real 2016–23 outcomes, **zero** reads of 2024–25 lockbox or Massive holdout, **zero** edits to Claude's files.

---

## 1. Verified Databento Dataset Matrix (Live Docs Checked 23 Nov 2026)

Databento bills historical data purely **usage-based (`$/GB` of uncompressed DBN binary)** with **no monthly fee** for historical pulls, and grants **`$125` in free starter credits** per new account/team (valid 6 months, applicable to any historical dataset). Exact dollar costs are checked for **`$0.00`** via `client.metadata.get_cost(...)` before downloading a single byte.

| Track | Databento Dataset | Schema(s) | Verified Start Date | Usable Dev Window (`<= 2023-12-31`) | Why It Matters for SPY | Cost-Control Strategy |
|---|---|---|---|---|---|---|
| **Q1a** | `ARCX.PILLAR` (NYSE Arca — **SPY's primary listing venue**) | `imbalance` | `2018-05-01` | `2018-05-01 .. 2023-12-31` (~1,425 days) | **SPY's own Closing Auction Imbalance**, published every 1s starting **`15:00 ET`** (freeze `15:59 ET`, match `16:00 ET`). | Single symbol (`SPY`), ~1 hour/day -> tiny footprint (estimated a few dollars). |
| **Q1b** | `XNYS.PILLAR` (NYSE Integrated) | `imbalance` | `2018-05-01` | `2018-05-01 .. 2023-12-31` (~1,425 days) | Closing MOC/LOC imbalances for **major NYSE S&P 500 constituents**, published every 1s from **`15:50 ET`** to `16:00 ET` (D-orders to `15:59:50`). | Pull stable pre-2018 large-cap NYSE basket (`25` stocks, `10` min/day) -> tiny footprint. |
| **Q1c** | `XNAS.ITCH` (Nasdaq TotalView) | `imbalance` (NOII) | `2018-05-01` | `2018-05-01 .. 2023-12-31` (~1,425 days) | Closing NOII imbalances for **mega-cap Nasdaq S&P 500 constituents** (`AAPL, MSFT, NVDA, AMZN, META, GOOGL, TSLA...`), `15:50` (10s) -> `15:55` (1s + Near/Far indicative clearing prices). | Pull stable pre-2018 large-cap Nasdaq basket (`20` stocks, `10` min/day) -> tiny footprint. |
| **Q2a** | `ARCX.PILLAR` | `bbo-1m` | `2018-05-01` | `2018-05-01 .. 2023-12-31` | 1-minute top-of-book SPY quotes (`bid_px_00, ask_px_00, bid_sz_00, ask_sz_00`). | Single symbol, 390 rows/day -> ~555k rows total (~50 MB -> very cheap). |
| **Q2b** | `ARCX.PILLAR` | `bbo-1s` | `2018-05-01` | `2018-05-01 .. 2023-12-31` | 1-second SPY quotes for **exact `15:50:05` / `15:55:05` executable bid/ask fills** & 1s order-book imbalance / OFI around the close. | Estimate full-day vs close-window-only cost first (`get_cost`). |
| **Q2c** | `ARCX.PILLAR` | `tbbo` | `2018-05-01` | `2018-05-01 .. 2023-12-31` | Every SPY trade stamped with exact prevailing BBO -> **zero-error quote-signed equity order flow**, effective spread, toxic trade flow. | Estimate exact GB & `$` via `get_cost` before pulling (can be several GB across 5.7 yrs). |
| **Q3** | `OPRA.PILLAR` (Consolidated Options NBBO) | `cbbo-1m` (and `definition`) | **`2013-04-01`** | **Full `2016-01-01 .. 2023-12-31`** (8 full years!) | True 1-minute **consolidated option NBBO (`bid/ask/size`)** for SPY options — solves P1's trade-only spread & staleness blind spot. | **NEVER pull `SPY.OPT` parent blindly** (hundreds of GB!). Query ONLY targeted ATM/near-ATM 0DTE raw OCC symbols (~1,000x smaller!). |

*(Note: `EQUS.MINI` only starts `2025-02-01` — useless for our `<= 2023-12-31` dev set. `OPRA.PILLAR` `tcbbo` only starts `2023-03-28` — only 9 months inside `<= 2023-12-31`, useful only as a 2023 calibration check, not multi-year CPCV.)*

---

## 2. SPY Quote Modelling Architecture (3 Staged, Pre-Registerable Tracks)

### Stage 1 (Highest Probability of `OOS AUC >= 0.60` on SPY): Model **M-Q1** — Closing Auction Imbalance + Quote Pressure (`15:50:02 -> 16:00` & `15:55:02 -> 16:00`)

- **Economic Mechanism:** At **`15:50:00 ET`**, NYSE and Nasdaq lock standard MOC/LOC orders and broadcast the exact dollar imbalance that index funds, ETFs, and pension rebalancers **must** clear at `16:00:00 ET`. NYSE Arca broadcasts SPY's own closing imbalance continuously from `15:00 ET`. Unlike intraday OHLCV patterns (which are voluntary and arbitraged to `~0.50–0.52`), closing imbalances represent **disclosed, mandatory liquidity demand** over the final 10 minutes.
- **Exact Causality & Conservative Execution (Zero HFT Assumption):**
  - **Decision time `T_dec`:** **`15:50:02 ET`** (2 full seconds after the `15:50:00` publication — easily executable via standard retail/IBKR API without co-location). Second pre-registered checkpoint at **`15:55:02 ET`** (captures Nasdaq's Near/Far Indicative Clearing Prices unlocked at `15:55:00`).
  - **Entry fill:** Executable SPY **`ask_px_00`** (for long) or **`bid_px_00`** (for short) at **`T_dec + 3s`** (`15:50:05 ET` / `15:55:05 ET`) from `ARCX.PILLAR` `bbo-1s` (real quoted spread paid, NOT midpoint!).
  - **Exit fill:** Official `16:00:00` SPY closing auction print (MOC exit, `$0.009/sh` commission) — with a mandatory **non-auction stress exit** at `15:59:55 ET` executable `bid_px_00` / `ask_px_00` (if the user avoids MOC execution).
  - **Label (2 heads):** `y_long = 1((exit_px - ask_entry - 0.009) > 0)`, `y_short = 1((bid_entry - exit_px - 0.009) > 0)`.
- **Exact 18 Causal Quote & Imbalance Inputs (All Strictly `<= T_dec`):**
  1. **SPY Primary-Venue Arca Imbalance (3):**
     - `IMB_spy_usd`: signed dollar imbalance `side_sign * total_imbalance_qty * ref_price` at `T_dec`
     - `IMB_spy_ratio`: `side_sign * total_imbalance_qty / (paired_qty + total_imbalance_qty)`
     - `IMB_spy_chg_10m`: change in `IMB_spy_usd` from `15:40:00` to `T_dec` (Arca publishes from `15:00`)
  2. **S&P 500 Constituent Basket Imbalance (5 — `25` NYSE + `20` Nasdaq pre-2018 mega-caps):**
     - `IMB_xnys_net_usd`: sum of signed dollar imbalances across the 25 NYSE mega-caps
     - `IMB_xnas_net_usd`: sum of signed dollar imbalances across the 20 Nasdaq mega-caps
     - `IMB_basket_net_usd`: `IMB_xnys_net_usd + IMB_xnas_net_usd` (total S&P 500 closing wave in `$`)
     - `IMB_basket_breadth`: `(count(buy_imb) - count(sell_imb)) / count(active_imb)` (separates broad index rebalance from 1-stock noise)
     - `IMB_paired_rvol`: total basket `paired_qty * ref_price` / trailing 20-day median (flags month-end / quarter-end / OpEx rebalance size!)
     - *(At `15:55:02` checkpoint, add `IMB_xnas_clearing_edge_bp`: dollar-weighted `(cont_book_clr_price - ref_price) / ref_price * 1e4`.)*
  3. **Live SPY Quote Microstructure at `T_dec` (6 — from `ARCX.PILLAR` `bbo-1s` / `tbbo`):**
     - `Q_spread_bp`: `(ask_px_00 - bid_px_00) / mid * 1e4` at `T_dec`
     - `Q_obi_now`: `(bid_sz_00 - ask_sz_00) / (bid_sz_00 + ask_sz_00)` (1-second top-of-book imbalance)
     - `Q_microprice_edge_bp`: `(microprice - mid) / mid * 1e4` where `microprice = (bid_px * ask_sz + ask_px * bid_sz) / (bid_sz + ask_sz)`
     - `Q_ofi_5m`: 5-minute Cont-Kukanov-Stoikov Order Flow Imbalance (`15:45:00 .. T_dec`), normalized by 5-min total top-of-book size
     - `Q_pre_ret_5m`: SPY mid-price return `15:45:00 -> T_dec` / `(L1_atr_bp_daily * sqrt(5/390))` (measures pre-15:50 front-running!)
     - `Q_pre_ret_2m`: SPY mid-price return `15:48:00 -> T_dec` / `(L1_atr_bp_daily * sqrt(2/390))`
  4. **Session Context & Options Flow (4 — already on disk, zero extra cost):**
     - `r_rod_1550`: rest-of-day return from prior close to `T_dec` / `daily_ATR`
     - `F_spy_np_sess`: session SPY options net aggressor premium (`l3f_orderflow_v1`, strictly completed buckets `<= 15:50`)
     - `L1_rv60_bp`: 60-minute realized volatility at `15:49`
     - `L4_tdom`: trading day of month (month-end institutional rebalance flag)
- **Validation (`2018-05-01 .. 2023-12-31`):**
  - 6 calendar-year blocks (`2018` [8 mo], `2019`, `2020`, `2021`, `2022`, `2023`) -> **Purged CPCV `N = 6, k = 2` (`15` splits, `5` complete OOS paths)**, 1-session embargo, exact A1–A4 fixed model (`LR C=0.01 + LGBM depth=2, min_child=max(50, 0.04*n_tr), reg_lambda=25`, raked year+class balance, robust IQR clipping `[-4, 4]`).
  - **2024–25 lockbox remains 100% sealed and untouched** (never queried from Databento until M-Q1 passes 2018–23!).
- **Honest Expected OOS AUC:** **`0.59–0.66`** (especially on days with large dollar imbalance `|IMB_basket_net_usd| > median`, where auction clearing pressure dominates 10-minute noise).
- **Kill Tests:** (1) Delay entry to **`15:50:30` (30s lag)** — tests whether retail latency kills the edge; (2) Must survive both `16:00` MOC exit AND `15:59:55` quote-bid/ask exit after real spreads + fees; (3) `>= 5/6` years `> 0.53`, 97.5% CI lower bound `> 0.55`.

---

### Stage 2 (Quote-Based Microstructure & Real-Spread Calibration): Model **M-Q2** — SPY Equity Quotes (`ARCX.PILLAR` `bbo-1m` + `tbbo`)

- **Goal:** Upgrade our SPY minute engine from OHLCV-only + assumed `$0.01/sh` slippage to **real quote-based features & real spread modelling**:
  1. **Quote-Derived Features (computed causally at every bar `m` from `bbo-1m` & `tbbo`):**
     - `Q_spread_bp_1m` & `Q_spread_ratio_20d` (real liquidity stress vs 20d TOD median)
     - `Q_obi_1m` & `Q_obi_15m_mean` (persistent top-of-book depth skew)
     - `Q_microprice_edge_bp`
     - `Q_ofi_15m`, `Q_ofi_60m`, `Q_ofi_sess` (Cont-Kukanov-Stoikov quote-update OFI)
     - `Q_signed_vol_15m`, `Q_signed_vol_60m`, `Q_signed_vol_sess` (exact `tbbo` trade-at-ask minus trade-at-bid equity volume ratio — the **equity twin** of our proven options `F_spy_nf`!)
     - `Q_eff_spread_ratio_15m` (effective spread / quoted spread — measures toxic sweep urgency)
  2. **Quote-Verified Execution Slippage Model:** Empirical distribution of SPY quoted half-spread by time-of-day and VIX regime (`2018–2023`), replacing the flat `$0.01/sh` assumption in `MinuteReplayEngine`.
- **Candid Expected Impact:** Real equity `tbbo` signed order flow + OFI is genuinely new information (different from options flow!), though SPY equity OFI decays faster than options dealer-hedging flow; expect **`+0.005 to +0.015`** on `C2f`/`P2` horizons and stronger value on **short-horizon (`5m–15m`)** and **M-Q1 (`15:50->16:00`)** models.

---

### Stage 3 (Only After Stage 1 & 2 Budget Check): Model **M-Q3** — Targeted OPRA NBBO (`OPRA.PILLAR` `cbbo-1m`, `2016–2023`)

- **Goal:** Pull `OPRA.PILLAR` `cbbo-1m` **ONLY** for exact targeted ATM / ±2-strike 0DTE contracts (NOT full `SPY.OPT` parent!), giving real 1-minute option bid/ask/size across `2016–2023` for:
  - Quote-verified P1 straddle / vertical spread pricing (exact bid/ask entry without trade-bar bias),
  - Live intraday **option quote-size imbalance** and **put-call skew slope** (`IV(K-2) - IV(K+2)`).
- **Important Prior:** Since P1 already showed `0.497 / 0.525` on 0DTE ATM straddles (because `IM_m` already prices our `0.81` vol layer), **prioritize M-Q1 (Closing Auction Imbalance) and M-Q2 (SPY Equity Quotes) FIRST** before spending any credit on OPRA options quotes!

---

## 3. Exact Step-by-Step Budget & Seal Protocol (Zero Spend Until Approved)

1. **Step 1 (`$0.00` — Zero Spend):** Owner creates a Databento account (receives **`$125` free starter credit** automatically) and provides `DATABENTO_API_KEY` in the environment.
2. **Step 2 (`$0.00` — Free Metadata Cost Check):** Run:
   ```bash
   python anatomy/databento_spy_quote_scope_v1.py --estimate-only
   ```
   This calls ONLY free `client.metadata.*` endpoints (`get_dataset_range`, `list_unit_prices`, `get_cost`) across all 7 candidate pulls (`Q1a, Q1b, Q1c, Q2a, Q2b, Q2c, Q3a`) strictly capped at `end="2024-01-01T00:00:00Z"` (`<= 2023-12-31 ET`). Prints exact MB/GB and exact `$` cost to the cent.
3. **Step 3 (Owner + Claude Review):** Owner picks which pulls fit comfortably inside the **`$125` free credit** (expected: **Q1a + Q1b + Q1c + Q2a + Q2b-close** will total roughly **`$15–$60`**, leaving plenty of free credit unused!).
4. **Step 4 (Pre-Register Before Touching Outcomes):** Write `PREREG_STAGE5_MQ1_spy-auction-quotes_v1.md` (cross-audited by Claude) BEFORE running a single fit on real `2018–2023` outcomes!
5. **Hard Seal Guarantee:** `databento_spy_quote_scope_v1.py` enforces `HARD_END_UTC = "2024-01-01T00:00:00Z"` (and asserts every downloaded record has NY date `<= 2023-12-31`). The `2024–25` lockbox and `2025-11-03+` Massive holdout are **never** requested or read.
