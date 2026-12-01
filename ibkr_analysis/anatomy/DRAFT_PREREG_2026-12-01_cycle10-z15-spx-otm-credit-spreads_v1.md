# DRAFT Pre-registration: Cycle 10 / Z15 — Cash-Settled SPX OTM Credit Spreads Filtered by Multi-TA Trend, Volatility & GEX

Status: **DRAFT — awaiting owner approval to run.** (Prepared 2026-12-01 10:15 AEST.)
Zero code executed; sealed `2024–2026` SPX file and sealed `May–Oct 2026` SPY file untouched.

---

## 1. Why This Line (Combining the Two Proven Edges)
Cycles 0–7 & 9 established that buying 0DTE/1DTE from chart inputs fights a **`6%–9%` variance premium** plus two spread crossings, while selling 4-leg ATM butterflies loses `5%–10%` of risk to 4-leg spreads.

Two real edges *have* held up across multiple years of data, and **have never been combined**:
1. **Cash-settled OTM credit spreads cut crossing cost by ~75% vs ATM iron butterflies** (2 legs instead of 4, entry crossing only, zero exit crossing and zero exit commission at SPX `16:00` official cash settlement). In Z14 (SPY stand-in), removing the exit crossing flipped OTM spreads from **`0/46` positive to `44/54` positive** (`18/18` at `14:00` NY, `+2.6%` to `+8.6%` of risk).
2. **Tail-move risk IS forecastable:**
   - Fed decision days accounted for disproportionate losses in `ZDTE_SPX_LASTHOUR_v1` (`-$90` to `-$143` vs `-$22` to `-$41` on non-Fed days).
   - Prior-day positive dealer GEX dampens 60-minute moves by `1.4x–2.0x`.
   - Intraday realized volatility / straddle richness and Cycle 3's move-size features carry genuine `+0.43` within-minute correlation with next-hour movement.
   - Multi-TA + pattern + trend confluence lets us sell **only the 2-leg side away from the trend** (OTM put credit spread in an uptrend, OTM call credit spread in a downtrend) rather than blind 4-leg symmetry.

**What was already tested and is NOT repeated:** ATM short iron butterflies (`SF10/20/30` in `ZDTE_SPX_LASTHOUR_v1` — all failed on 2016–23).

---

## 2. Data & Strict Firewall (Zero Paid Pulls)
All data is already on `train2`:
- **Stage 1 — Group A (Find / Tune, `train2`):** `~/mm/in/spx_0dte_lasthour/a_2016_2023/*.parquet` (**1,356 SPXW expiry days**, `2016-01-08 .. 2023-12-29`, 1-minute OPRA CBBO `14:55..16:04` NY, every 5-point strike within `+-40` points of the last hour's range).
- **Stage 2 — Group B (SEALED Confirmation, `train2`):** `~/mm/in/spx_0dte_lasthour/b_2024_2026_sealed/*.parquet` (`2024 – Jul 2026`). **STRICTLY UNTOUCHED** until a single frozen rule passes Stage 1. Read **ONCE** at most.
- **Official cash settlement:** `optB_out_v1/spx/GSPC.json` / `spx_0dte_lasthour_plan_v1.json` (`spx_close`, verified median error `0.48` points vs `16:00` parity).
- **Features at `15:00` NY (strictly causal, bar `14:59` closed):**
  - Multi-TA + trend + pattern + book inputs (`confluence_v1_feats.parquet` + `confluence_v2_bookfeats.parquet` at `e = 900` / `930`, covering `2017–2026`).
  - Prior-day SqueezeMetrics GEX (`~/mm/in/squeezemetrics_dix_gex.csv`, lagged 1 day — known before open).
  - Causal `15:00` SPX ATM straddle `M` (from `15:00:00` quote) vs trailing 60m SPY realized vol (`IV / RV` richness).
  - Published FOMC calendar (skip Fed decision days; known in advance).
- **Range-leak protection (lesson from 27 Nov audit):** Every short strike + long wing is capped strictly within **`<= 35` points of `15:00` forward `F`**, which is guaranteed inside the downloaded `+-40` point band on every day regardless of what happens after `15:00`.

---

## 3. Structures & Trade Rules (Defined Risk — Fits a `\$5k` Account)
- **Decision time:** `15:00` NY (primary); `15:30` NY (secondary diagnostic).
- **Execution:** Fill at `15:01` quote (`15:31` for secondary), **full crossing (`f = 1.0`)**: sell short strike at **bid**, buy long wing at **ask**; commission **`\$1.30` per leg** (`\$2.60` for a 2-leg credit spread, `\$5.20` for a 4-leg condor).
- **Exit:** Held to **`16:00` SPX cash settlement** (intrinsic value from official SPX close; zero exit crossing, zero exit commission).
- **Strike placement:**
  - `M` = `15:00` ATM SPX straddle mid price (expected remaining move, typically `8–12` points).
  - Short strike at `F - z * M` (put credit spread `PCS`) or `F + z * M` (call credit spread `CCS`), rounded to nearest 5-point strike, with `z in {0.5, 1.0}` (minimum 5 points OTM).
  - Wing width `W in {10, 20}` points (`10`-point spread max risk ~`\$750–\$900`, easily fits a `\$5k` account at 1 contract; `20`-point spread max risk ~`\$1,600–\$1,850`).
  - Credit sanity filter: `0.25 <= credit <= W - 0.50` points (else skipped and counted).
- **Metric:** Return on capital at risk (`net_pnl / (W * 100 - net_credit * 100)` in `%`), plus dollars per contract and worst single day (`-100%` max loss).

---

## 4. Candidate Books (Fixed Grid — No Single-Indicator Rules)
All learned thresholds / filters on Group A use **strict expanding-year out-of-fold (`2018–2023` OOF, fit only on prior years)** so nothing peeks ahead:
1. **`BASE_UNFILTERED` (control):** Every non-Fed expiry day: `PCS`, `CCS`, and `IC` (both sides) at `(z in {0.5, 1.0}, W in {10, 20})` — measures raw cash-settled SPX OTM edge across 8 years.
2. **`CONFLUENCE_TREND_SIDED` (2-leg, multi-TA + pattern + trend):**
   - Composite directional score from the confluence blocks at `15:00` (trend block: daily/4h body, 15m/1h EMA stack & slope; TA block: 15m/1h BB/RSI/MACD; pattern block: 5m/15m Nison/EMA hold-vs-break).
   - Sell OTM `PCS` when confluence clearly bullish, OTM `CCS` when clearly bearish; **no trade when neutral/conflicted** (no forced trades).
3. **`CONFLUENCE_PLUS_MOVE_GATE` (primary hypothesis — combines both proven edges):**
   - Takes `CONFLUENCE_TREND_SIDED` (and `IC` for comparison), and trades **ONLY when the causal move-risk model says tail-move risk is low relative to the credit collected**:
     - Non-Fed day;
     - Expanding-year model (depth-2 regularized GBDT / Ridge trained strictly on prior years) predicting `|SPX_close - F_1500| / M` from: prior-day GEX, `M / RV_60m`, day range / ADR, last-hour vol, VIX, and confluence trend/pattern agreement;
     - Enter only when forecast move / straddle ratio clears a fixed bar (skip the top-risk days where full-width losses cluster).

---

## 5. Pre-Set Pass Bar (Fixed Before Running)
- **Stage 1 PASS (Group A `2016–2023` OOF — earns ONE read of sealed Group B `2024–2026`):** ALL must hold for the single chosen primary config (`15:00` entry, full crossing + commissions):
  1. Mean return on risk **`> +1.0%` per trade** (and `>= 100` trades over OOF years);
  2. Positive in **both halves** (`2016–19` and `2020–23`, or `2018–20` and `2021–23` for expanding OOF) AND positive in **`>= 6 of 8` years** (or `>= 5 of 6` OOF years);
  3. Positive **without the 2 best days per year**;
  4. One-sided 95% day-bootstrap lower bound **`> 0%`** (4,000 draws);
  5. **Beats `BASE_UNFILTERED`** on mean return on risk AND Sharpe/worst-drawdown (proving the confluence + move filter genuinely adds value, not just blind selling).
- **Stage 2 PASS (Sealed Group B `2024–2026`, read ONCE only if Stage 1 passes):**
  - Mean return on risk **`> 0%`** at full crossing + commissions;
  - Positive in **both halves** of Group B (`2024` and `2025–26`);
  - Positive without the 3 best days;
  - One-sided 95% day-bootstrap lower bound **`> 0%`** (or day-clustered `t >= 2.0`).
- **If Stage 1 fails:** Group B stays **sealed** and Cycle 10 / Z15 is closed with full root-cause analysis.

---

## 6. Compute & Timeline
- Runs detached on **`train2`** (`~/mm/z15/`), ~2–5 minutes CPU time.
- **Target arithmetic check (`\$5k -> \$50k/yr`):** Reported alongside results (trades/year, max drawdown on `\$5k`, compound return at 1-contract / 20%-risk sizing).
