# Post-Run Review: Why the Learned Wick Test (LW) Failed, and What to Try Next (5 Dec 2026)

Scope: `lw_out/gates_real.json` finished cleanly (`CHAIN6_END`, `started=yes`, `code_sha = 6ba0d4a7...`) and both tests failed (`W-tree` `C = +0.000019, delta_rms = 0.0044u, p = 0.395`; `C-tree` `C = +0.000029, delta_rms = 0.0054u, p = 0.362`; `G(B2) = -0.0124u`; out-of-fold `R^2` is `-0.00002` to `+0.00003` across `B0`, `B1`, and `B2`). The follow-up wick-times-momentum interaction test (`PREREG_2026-12-05_wick-momentum-interaction_v1.md`, `wxgates_real_avg.json`, `wxgates_real_path.json`) also failed (`C(J, M) = +0.00009, p = 0.039`, placebo-adjusted `+0.00008, p = 0.07`; first-passage path `X2` `C = -0.000004`). All diagnostics below read only allowed dates up to `19 Nov 2025`; `2021`, `20 Nov 2025 - 2 Dec 2026`, `spy_bbo1s`, and `~/mm/gex/` remain untouched.

---

## 1. Descriptions: Do the stored inputs match what a chart reader sees?

### Hand-reconstructed 1-minute bar comparison (`feat_SPY.parquet` vs raw 1m OHLCV)
Six diverse SPY push moments were rebuilt by hand from the raw 1-minute bars (`W.load("SPY")`) across eras, clock times, and candle shapes:
- **`2019-03-20 14:10` (up-push upper-wick rejection, mid-15m):** Raw 1m bars (`14:06-14:10`) give `O = 282.46, H = 282.88, L = 282.25, C = 282.44` (`body = -2.0c, range = 63.0c, upper wick = 42.0c, lower wick = 19.0c, ATR5 = 31.1c`). Hand ratios `/ ATR5` = `(-0.064, 2.023, 1.349, 0.610)` vs stored `feat_SPY` `(-0.064, 2.023, 1.349, 0.610)`; `67%` of 1-minute volume sat inside the upper wick (`b2_in0_vup = 0.67`); forming 15m (`10/15` elapsed) stored `b2_f15_uw = 0.910`, forming 1h `b2_f60_uw = 0.534`, forming daily `b2_fd_uw = 0.213, b2_fd_lw = 0.891`.
- **`2018-12-26 09:50` (up-push hammer lower wick):** Raw 5m `O = 236.79, H = 237.19, L = 236.39, C = 236.97` (`uw = 22.0c, lw = 40.0c, ATR5 = 36.7c`). Hand `(+0.490, 2.179, 0.599, 1.089)` vs stored `(+0.490, 2.179, 0.599, 1.089)`; `46%` of 1m volume sat in the lower wick (`b2_in0_vdn = 0.46`).
- **`2024-09-27 10:30` (scheduled 15m + 1h close):** Raw 5m `O = 573.76, H = 574.22, L = 573.76, C = 573.85` (`uw = 37.0c = 0.835 ATR5, lw = 0.0c, b2_in0_vup = 1.00`). Hand and stored match to 3 decimals; forming `f15` and `f60` reset to `0.000` while the just-closed wicks moved to `b2_m15_0_uw = 0.566` and `b2_h1_0_uw = 0.291`.
- **`2019-01-31 12:10`, `2019-01-15 14:40`, and `2025-01-21 09:50`:** All 5m, 15m, 1h, forming, and daily ratios matched raw 1-minute hand calculations to `0.000`.

### Three genuine chart-reader blind spots found in the descriptions
1. **Overhead/underfoot level blindness on breakouts and missing intraday swing highs/lows:** `LV` (`lw_features_train2_v1.py:166`) tracks only six static levels (`PDH, PDL, PDC, Open, ORH, ORL`). Once SPY breaks `PDH` and `ORH`, **`b0_lup0` (and every `b2_*_hup/lup` wick-to-level feature) is `NaN` on `40.8%` of SPY up-pushes** (`b0_ldn0` is `NaN` on `33.3%` of down-pushes). Worse, `b0_dayhi` uses the session high *including* bar `t`, which overwrites earlier intraday peaks whenever bar `t` pierces them: **`1,723` of `27,070` SPY pushes (`6.4%`)** swept a `>20`-minute-old intraday high/low and closed back inside it (including `2019-03-20 14:10`, `2019-01-31 12:10`, and `2025-01-21 09:50` above!), yet `feat_SPY` could not see that prior resistance at all. Multi-day (`5d/20d`) swing highs and lows are also absent.
2. **Split representation of active 15m and 1h candles at `:00/:15/:30/:45`:** On `31.9%` of rows (15m ends) and `7.1%` of rows (1h ends), `b2_f15_*` and `b2_f60_*` jump to `0.000` while the candle shifts to `b2_m15_0_*` / `b2_h1_0_*`, forcing depth-6 trees (`feature_fraction = 0.5`) to learn two separate branches for the same candle.
3. **All-bar chop dilution (`73%` non-push training rows) and odd-mirroring blindness to symmetric dojis:** Training on `1.48M` unselected 5m bars (`min_data_in_leaf = 2,000`) diluted push setups, and `f(x) = [pred(x) - pred(mirror(x))] / 2` forces any symmetric spinning top / high-wave doji (`uw approx lw`) to score `0`.

**Did these description gaps cause LW to fail? No (`Probe 1`, run in `ag_audit_tmp/probes_fast_v1.py`):** Rebuilding the trees on **push moments only** (`213,466` rows, `min_data_in_leaf = 500`) with prior intraday HOD/LOD (`>15m` old), 20-day swing highs/lows, explicit wick-sweep columns, and unified continuous 15m/1h candles yielded `C = +0.000224` (`delta_rms = 0.015u` $\approx$ `0.9` SPY cents, `p = 0.161`, `R^2 = +0.00004`) for `C-tree+` and `C = +0.000225` (`p = 0.107`) for `W-tree+`. Even with every chart-reader fix in place, directional wick edge is under 1 cent of SPY.

---

## 2. Momentum: Is momentum measured well enough to read a wick against it?

- **The trees CAN learn wick-times-momentum interactions when one exists (`wxgates_planted_x.json`):** In the combined rehearsal (`0.15u` reversal when 15m RSI is stretched toward a `>= 0.45 ATR5` 5m wick, `0.15u` continuation when unstretched — zero marginal wick effect), LightGBM detected the interaction cleanly (`C(J, M) = +0.00102, p = 0.00005`, positive in `E1`, `E2`, and `R7`). On real outcomes (`wxgates_real_avg.json`), that exact contrast scored `C(J, M) = +0.00009 (p = 0.039)`, placebo-adjusted `+0.00008 (p = 0.070)`, and `C(J, R) = +0.00002 (p = 0.420)`.
- **What `oof_real_folds_B0/B1/B2.json` reveals about single-symbol momentum:** Across `B0`, `B1`, and `B2` (`90` fold-seed fits), **`88` of `90` fits early-stopped immediately and hit the `100`-tree floor** (`score_SD = 0.0045u` to `0.0110u` $\approx$ `0.3` to `0.7` SPY cents; `corr(ps, py) = +0.0025` to `+0.0071`).
- **Real limitations in `B0` momentum:**
  1. **Morning gap shock in regular-hours indicators:** `10.8%` of SPY push moments occur at `09:50-10:15`, where median overnight `|gap|` is `2.61 ATR5`. Without pre-market bars (`04:00-09:30`), regular-hours `5m EMA20/60` and `Bollinger z` treat flat pre-market consolidation as a fresh intraday spike (e.g. `2018-12-26 09:50` had `b0_e5_20 = +6.77 ATR5` while `15m RSI` was `55.8`).
  2. **Fold 1 daily-EMA missingness:** `b0_ed_250` and `b0_stackd` are `100%` `NaN` in Fold 1 for the 7 stocks (`15.7%` overall).
  3. **No cross-symbol momentum / breadth at timestamp `m`:** Each row sees only one ticker in isolation, never whether `QQQ`, `SMH`, or mega-caps (`NVDA, AAPL, MSFT`) confirm or diverge from `SPY`'s push at that minute.
  Even so, on the `89.2%` of pushes after `10:15`, single-symbol stretch (`RSI 5m/15m/1h`, `z 5m/15m/1h`, `EMA 8/20/60/120/250`, slopes, stack order, 6-bar runs, VWAP) is well-scaled — it simply does not predict SPY's next 15 minutes once the bar has closed.

---

## 3. Labels: Is `t+1` to `t+16` signed SPY move the right target?

1. **Starting minute (`t` vs `t+1`):** Nothing is lost between `t` and `t+1`: on the `2,269` SPY pushes with an against-wick `>= 0.6 ATR5`, mean signed move from `close_t` to `close_{t+1}` is `-0.0001u` (vs `-0.0025u` on other pushes). As `PX` (`PREREG` section 14) showed (`-0.48u` from the 5m bar's open vs `+0.02u` after its close), **the reversal happens inside bar `t` while the wick is forming**, before `close_t` prints.
2. **Horizon (`H = 1m..60m` from `t+1`):** Big against-wicks (`>= 0.6 ATR5`) show a tiny `-0.046u` (`~ -0.7c`) dip at `H = 1m` and `-0.048u` (`~ -1.3c`) at `H = 3m`, fading to `-0.014u` at `H = 10m` and flipping slightly positive at `H = 15m` (`+0.012u`), `30m` (`+0.022u`), and `60m` (`+0.018u`). Training enriched `Probe 1` at `H = 5m` gave `C = +0.00029 (p = 0.052, rms = 0.017u` $\approx$ `0.6c` of SPY) — ten times too small to trade options.
3. **Path and post-entry exits:** `WX`'s `+-0.5u15` first-touch label (`X2`) got `C = -0.000004`. In `Probe 3`, flagging N6 entries whose first post-entry 5m bar (`tm+1..tm+5`) stalled (`mv5 <= 0`) with an against-wick (`>= 0.25u15`, `168/907` trades) had worse full-trade P&L (`-31.5c` vs `+18.2c`) *only* because of the `tm -> tm+5` drop already suffered; from `tm+6` to `tm+16`, flagged trades actually rebounded **`+0.166u` vs `+0.071u`**, so exiting at `tm+6` sells the dip.
4. **The SPY-vs-0DTE-option payoff gap (measured on N6's `907` gate trades):**
   - `sy15` explains only **`29.7%`** (`r = 0.545`) of N6 after-cost option return variance (`SD = 201.8c`).
   - **Stalls bleed options even when `sy15 = 0`:** On flat SPY outcomes (`sy15` in `[-0.25u, +0.25u]`, `201` trades, mean `sy15 = -0.01u`), LW's label is `0.00`, whereas N6's option loses **`-10.4c` mean / `-22.6c` median (`36.3%` win rate)** due to theta, IV decay, and the `9c` round-trip spread. Across all stalls (`|sy15| <= 0.4u`, `310` trades = `34.2%`), N6 averages **`-4.4c` (`-21.0c` median)** vs **`+16.0c` (`+26.0c` median)** when `|sy15| > 0.4u`.
   - **Wicks predict volatility (`|y15|`), NOT direction — and `B0` already holds all of that volatility signal (`Probe 2A` & `2B`):** Push-aligned trees trained on `|y15|` (`Probe 2A`) achieve **`R^2 = 17.38%`** (`125-341` trees per fold, `G15 = -0.419u`), yet `B0P` alone gets **`17.38%`** while `B2P` gets **`17.18%`**, and on N6's push-matched trades `B0P`'s `|y15|` forecast (`skip15 = -8.1c` vs `keep85 = +10.3c`) outperforms `B2P` (`-3.4c` vs `+9.4c`). Training on an option-calibrated asymmetric proxy `opt15` (`Probe 2B`, stalls penalized `-0.20u`) likewise gave `R^2 = -0.00006` and inverted on N6 (`skip15 = +21.9c`).

---

## 4. Verdict: Why did LW fail, and how sure are we?

- **Primary cause (~90% confidence): Post-close directional wick information is absent from 1-minute OHLCV bars at any scale relevant to 9-cent SPY option costs.** Across `WM` (9 hardcoded multi-timeframe tests), `PX` (`1m` and `5m` re-entry breakouts), `LW` (`337` features), `WX` (wick-times-momentum interaction), and `Probe 1` (push-only training + HOD/20d swing sweeps + unified 15m/1h candles at `H = 5m` and `15m`), every post-close directional wick effect is `< 0.02u` (`< 1.2` SPY cents $\approx$ `0.5` option cents). By the time a 5m candle closes, the intra-bar rejection that created the wick is already over.
- **Secondary finding (~85% confidence): Symmetric `y15` misprices 0DTE option stalls (`-21c` median loss), and candle geometry strongly predicts move magnitude (`|y15|`, `R^2 = 17.4%`) — however, `B0` volatility features (`v`, `ATR` ratios, `bwr`) already capture `100%` of that move-size forecast without wicks.**

---

## 5. Accounting of exploratory checks on real outcomes (`<= 19 Nov 2025`)

Exactly **three** new ideas were tested on real outcomes (`<= 19 Nov 2025`) in `ag_audit_tmp/probes_fast_v1.py` for this diagnosis:
1. `Probe 1`: Push-only LightGBM + intraday HOD/LOD & 20d swing sweeps + unified 15m/1h candles on directional `y15` and `y5` (null: `p = 0.16` and `0.052`, `< 1` SPY cent).
2. `Probe 2` (`2A` & `2B`): Push-aligned move magnitude `|y15|` (`R^2 = 17.4%` in `B0`, no gain from `B2`) and option-calibrated asymmetric `opt15` (`R^2 ~ 0`, failed on N6).
3. `Probe 3`: Post-entry `+5m` stall + against-wick early-exit check on N6 (`m+6 -> m+16` rebounded `+0.166u`, rejecting early exit).

None of the three produced an OHLCV wick lead, confirming that single-symbol regular-hours OHLCV candle engineering is exhausted. The three ranked proposals below bring genuinely new information not yet tested in `CYCLE_LOG_0dte_v1.md`, `WM`, `PX`, `LW`, or `WX`.

---

## 6. Three ranked ideas to try next (no repeats of closed lines)

### Idea 1 (Rank 1 — Top Idea): 1-Second BBO Quote-Absorption Inside Forming Level Touches (Before Bar Close)
- **Why it answers the failure above:** `PX` and `LW` proved that waiting for a 1m/5m candle to close enters *after* the `0.3u-0.5u` wick rejection has already happened. Generic 600s order-flow transformers (`Cycles 8, 14, 17, 19, 22`) and unconditional 15m trade flow (`Cycle 27`) averaged across all minutes rather than conditioning on *price testing a prior intraday (`>15m` old HOD/LOD) or daily (`PDH/PDL/ORH/ORL`) level*. A real rejection happens **at the peak second** when best-ask size keeps reloading (iceberg absorption) while best-bid depth pulls — `20` to `45` SPY cents before the 5m bar closes.
- **What changes:**
  - **Rows:** Event-driven moments (after `09:45`, spaced `>= 5m`) when 1-second SPY midprice touches or pierces `max(PDH, ORH, prior_HOD_15m)` or `min(PDL, ORL, prior_LOD_15m)` (requires owner's permission to open `spy_bbo1s` or record live 1s quotes forward).
  - **Inputs:** `B0` stretch at the prior minute (`RSI 5m/15m`, `v`, run) plus 1-second BBO features over `[t_touch - 5s, t_touch + 5s]`: ask/bid size log-ratio, quote-refill rate at the extreme price, microprice-minus-mid shift, and BBO spread change.
  - **Label:** Signed 10-minute move from realistic 1-second execution (`t_touch + 2s` ask/bid mid, normalized by `u10`).
- **First test, pass rule & MDE:**
  - Split `spy_bbo1s` chronologically (`60%` dev with 5 purged folds, `40%` sealed confirm untouched until one read; or confirm on live forward 1s capture from Dec 2026 onward). Compare **Arm Q** (`B0 + 1s BBO`) vs **Arm P** (`B0` price-only at the exact same touch second) via `C(Q, P)` and 5-session block bootstrap (`20,000` draws).
  - **Pass rule:** `G(Q) <= -0.25u` (`>= 15` SPY cents $\approx$ `+14c` gross / `+5c` net option edge after `9c` cost), `C(Q, P) >= +0.0016` (`Delta_rms >= 0.040u`, `p < 0.01`), positive in both dev halves, day-shuffled BBO placebo `p > 0.05`, then one frozen confirm read.
  - **Smallest detectable effect (80% power):** `Delta_rms >= 0.035u` (`~2.1` SPY cents RMS; `~6` SPY cents on active absorption touches) for information; `0.25u` (`15` SPY cents) for standalone option trading.

### Idea 2 (Rank 2): Same-Minute Cross-Sectional Constituent-vs-SPY Divergence at Push Moments (Existing `moomoo` 1m Bars)
- **Why it answers the failure above:** `LW` stacked 15 symbols vertically with single-symbol columns, so the model never saw whether `NVDA, AAPL, MSFT, AMZN, META, GOOGL, TSLA`, `QQQ`, `SMH`, `XLF`, and `TLT` were **confirming or diverging from `SPY` at the exact same 5m close** (`Cycle 34` tested only end-of-day F1 breadth; `Cycle 37` tested overnight Nikkei/macro). An index push where mega-caps and `SMH/QQQ` print negative bodies / upper wicks at the same minute is true cross-market information, not single-chart shape.
- **What changes:**
  - **Rows & Label:** `SPY`'s `27,070` push moments (`<= 19 Nov 2025` as a screen/lead only), target `y15` (and Gate 2 on N6).
  - **Inputs:** `SPY`'s `B0` baseline plus `16` same-minute cross-sectional columns (`X_cross`): fraction of the 7 mega-caps making a 6-bar high/low with `SPY`, equal-weighted mega-cap 5m body/ATR minus `SPY` body/ATR, mega-cap against-wick mean minus `SPY` against-wick, `QQQ - SPY` and `SMH - SPY` 5m/15m return & RSI divergence, and `TLT` 5m/15m return.
- **First test, pass rule & MDE:**
  - Screen `Arm X` (`SPY B0 + X_cross`) vs `Arm B0` (`SPY B0` alone) with 6 purged folds: require `G(X) <= -0.10u`, `C(X, B0) >= +0.0009` (`Delta_rms >= 0.030u`, `p < 0.01`), `C > 0` in `E1` and `E2`, and day-shuffled `X_cross` placebo `p > 0.05` (screen MDE: `0.033u` = `2.0` SPY cents RMS).
  - **Unseen confirmation:** Because `<= 19 Nov 2025` is used data, freeze `Arm X` and confirm once on **new forward sessions from 5 Dec 2026 onward** (or reserved `20 Nov 2025 - 2 Dec 2026` if released by the owner; ~`4,600` push moments gives forward 80%-power MDE `Delta_rms >= 0.050u` $\approx$ `3.0` SPY cents RMS).

### Idea 3 (Rank 3): Realized Move-Size Forecast (`B0`) vs Live ATM 0DTE Option Implied Break-Even Filter on N6
- **Why it answers the failure above:** `Probe 2A` showed `B0` predicts 15-minute move magnitude `|y15|` strongly (`R^2 = 17.38%`), and our N6 label audit showed N6 loses `-21.0c` median on stalls (`|sy15| <= 0.4u`). Buying unconditional straddles failed (`Cycle 4`, `18c` two-leg spread + high IV), and directional IV failed (`Cycle 44`), whereas **comparing `B0`'s dollar move forecast `E[|Delta S_15|]` to the live single-leg ATM option's 15-minute theta-plus-spread break-even** `(theta_15m + 0.09) / delta` tests whether the option is cheap or expensive for N6's already-chosen direction (beyond bar-only `S1` volatility).
- **What changes:**
  - **Rows & Inputs:** Keep N6's frozen entries unchanged. Score each N6 entry by the parameter-free ratio `EdgeRatio = (sv_b0 * u15) / BreakevenMove_15m` using `n6_option_reprice` historical option quotes (`<= 19 Nov 2025`, lead only) and live forward option quotes.
- **First test, pass rule & MDE:**
  - Screen on the `907` N6 gate trades: skipping the lowest `20%` of `EdgeRatio` within each fold must yield `skipped_mean < 0`, `p < 0.05` on 5-session blocks, and higher value per opportunity than both unfiltered N6 and skipping the lowest `20%` of `b0_v` alone (`80%`-power screen MDE: `42` option cents between skipped 20% and kept 80%).
  - **Unseen confirmation:** Shadow-log `EdgeRatio` in N6's forward recorder on new sessions from Dec 2026 onward (zero live skips until confirmed); evaluate once after `40` shadow skips (`80%`-power forward MDE: `~38` option cents).