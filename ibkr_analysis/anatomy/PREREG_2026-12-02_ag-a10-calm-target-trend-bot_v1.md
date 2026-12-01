# PREREG Cycle A10: Calm-Replay Top-Down Thesis, Midline-Hold & Cross-TF Overstretch Bot (`Calm-TT-Bot v1`)

Filed **2 Dec 2026 08:45 AEST** (clock-read) and **committed to git BEFORE any Cycle A10 code runs**.
Incorporates the owner's full trade-entry and trade-management mechanics given before execution:
1. **Calm Non-Emotional Replays ONLY (`0` `moomoo`, `0` `IBKR`, `0` future outcome weights):** Trained strictly on `< 2025-11-01` calm Replay / Playback (`excluded != true`, `watched >= 15`) / SPX (`s000–s044`) / Teachback decisions (`155` calm acts + `218` explicit skips/holds + background session `Wait` bars).
2. **Top-Down Fractal Thesis -> Lower-TF Confirmation (`WAIT` until lower TF supports it):**
   - **Macro Reversal (`Daily / 4h -> 1h / 15m -> 1m`):** Oversold/overbought `Daily` or `4h` pattern sets the initial thesis -> check if reversal candlestick/midline sign appears on `15m` or `1h` -> check if `1m` supports it right now while `5m` is not overstretched in trade direction; otherwise **`WAIT`**.
   - **Intraday Reversal / Continuation (`15m -> 5m -> 1m`):** `15m` reversal candlestick/stretch or midline hold sets the thesis -> enter **only** if `1m` candlestick/midline supports it and `5m` is not overstretched; otherwise **`WAIT`**.
3. **Owner's Exact Candlestick + Midline-Hold + Multi-Attempt Failure + `1m/5m/15m` Overstretch Exit Engine:**
   - **Hold when midline holds:** Do NOT cut on routine `1m` noise when `5m`/entry swing structure holds.
   - **Multi-Attempt Push Failure + Midline Loss (`MULTI_PUSH_MID_LOST`):** If price makes **`>= 2` failed attempts to push further** (repeated peaks/troughs or rejection wicks failing to extend) **and then loses the `1m` + `5m` midline**, exit (`+1m`).
   - **Cross-TF Overstretch (`1m` vs `5m` vs `15m`):**
     - If `1m` keeps going and `5m` stretches (`>= 0.95`), check `15m`: if **`15m` is NOT overstretched (`< 0.85`)**, let `1m` keep riding until `5m` structure/EMA5 breaks; if **BOTH `5m` (`>= 0.95`) AND `15m` (`>= 0.85`) are overstretched**, harvest profit on the first `1m` stall/rejection candle (`OVERSTRETCH_5M15M_TP`).
   - **Target `T_dist` & Hard Thesis Break (`S_break`):** At `T_dist`, take profit unless `1m + 5m + 15m` trend keeps expanding (`5m/15m` higher-low trail); hard exit if `15`-bar (`3 × 5m`) swing structure breaks (`2` closes).

---

## 1. Nearest Earlier Tests & Expected `t`
- **Nearest earlier tests:** `Cycle A9` (`e57177d`: rigid `10`-gate `AND` chain had `9.3%` calm recall; `1m`-20MA stop whipped out `62%` of trades at `8–9m`), `Cycle A8` (mixed emotional `moomoo` clicks + outcome weights + `5m` grid), `TP2` (`0.480` forward Side AUC).
- **Splits & primary contract:**
  - **3-Fold Chronological OOF on `< 2025-11-01` (`2018-12-03 .. 2025-10-31`, `1,734` days):** Index yardstick + calm copy fidelity + threshold calibration (`uncertain < thr -> WAIT`; 0 trades on uncertain days).
  - **Pure Forward Block C (`2025-11-03 .. 2026-04-30`, `123` days + `160` unseen forward calm events):** Scored once with frozen `< 2025-11-01` model on (1) Forward Calm Copy vs. two 1-line baselines, and (2) **`SPY 1DTE ATM` (Primary)** & `SPY 0DTE ATM` real OPRA quotes (`ask` in `+1m`, `bid` out `+1m`, `missing bid = $0`, `$1.40` comm).
  - **`May–Oct 2026` (`>= 2026-05-01`):** **NOT LOADED OR OPENED** unless all three bars below pass.
- **Expected `t` (written first):** `t ≈ 2.7` on `1,734` OOF days at a true `+12c` lean; `t ≈ 2.1` on `123` Forward Block C days at a true `+4%` net `1DTE` option edge.
- **Bars (all 3 required to open `May–Oct 2026`):**
  1. **Forward Calm Copy (`2025-11 .. 2026-04`):** Side AUC `>= 0.60`, beating both 1-line baselines, AND Timing AUC `> 0.55`.
  2. **Pre-Nov-2025 OOF (`1,734` days):** SPY mean `>= +10.0 cents` (`t >= 2.5`, w/o best 5 `> 0`).
  3. **Forward Block C `SPY 1DTE ATM`:** Net option return `> 0%` after `$1.40` comm (`t >= 2.0`, w/o best 3 `> 0`).
