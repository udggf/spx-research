# PREREG: three-arm interaction test for the 5-minute crypto market (9 Dec 2026, 08:59 AEST, Claude) - before any number

**Owner, 9 Dec:** "Sure" (run the full three-arm test after step 1). Design from SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md (N6) as adapted by
the independent review of 9 Dec; step 1 (PREREG_2026-12-09_crypto-5m-interaction-step1-depth-and-headstart_v1.md) fixed M3's candle inputs as the
C block. Code `crypto_5m_three_arm_v1.py` is checked by an independent reviewer BEFORE it runs.

**Question:** do combinations of candle shape and momentum add anything beyond an additive model that already has the head start, and does that
addition survive the real ask?

## Inputs (continuous only; no votes, counts or flags except the session and 15-minute-open modulators; last second used t0-6)
- **M (momentum / stretch, signed):** hs_z (head start over 1-s volatility), s_r30, s_slope60, z5, z15 (5- and 15-minute returns over volatility),
  s_pos300, m60_pos centred (place in the 60-minute range - 0.5), s_prevw, sx_hs_z (other coin's head start).
- **C (candle geometry, signed):** m1_body, m1 wick balance (lower - upper wick), m1 wick balance over the last 3 one-minute candles
  (max lower - max upper), c30_0_body, c30_0_wbal, c10_0_body, c10_0_wbal, m5_body, m5 wick balance.
- **S (modulators, unsigned):** u_rv1, u_rvratio, u_vol60, u_vol10, m1_stall, m1_vol_rel, session (UTC hours 0-5 / 6-11 / 12-17 / 18-23, one-hot),
  15-minute-open flag. S never enters the additive arm on its own.
- Mirror training everywhere: signed inputs flipped, unsigned kept, label flipped; knots and scalers from the mirrored fit data.

## Arms
- **Arm 0 (additive control):** logistic ridge on each C and M input with 3 hinge knots (fit 20 / 50 / 80% quantiles): x and (x - k)+ for each knot.
  Penalty C in {0.01, 0.1, 1} chosen by 2025 quarter folds (one day removed each side).
- **Arm A (mapped surfaces):** Arm 0's columns + 4 x 4 hinge-basis tensors for 12 fixed pairs + for each pair (|c| x m, c x |m|) times each S column.
  Pairs: {m1_body, m1 wick balance, c30_0_wbal} x {hs_z, s_pos300}; {c30_0_body, m5_body, m1 wick balance 3} x {s_slope60}; hs_z x sx_hs_z;
  hs_z x s_prevw; m1_body x z15. Two penalties: C in {0.01, 0.1, 1} x interaction-column scale in {0.3, 1} (smaller scale = heavier penalty), chosen by
  the same quarter folds.
- **Arm B (randomized trees):** LightGBM extra_trees, depth 4, 15 leaves, learning rate 0.03, columns 0.8, reg_lambda 10, min_child_samples 2000,
  up to 3,000 trees, 10 bags of 70% of fit days (early stopping 100 on that bag's other 30% of days); prediction = mean of bags. On C + M + S.
- **Arm B0 (its matched control):** the same at depth 1 (2 leaves) = additive stumps.

## Data
- Fit BTC + ETH 2025. Check Mar - Oct 2026 BTC + ETH (already read in aggregate by six earlier models tonight; stated).
- Forward (stage 2): all four coins, every window from the freeze (time written in the RESULT) for 14 days, read once.

## Stage 1 verdict (check months, no prices) - is there an interaction at all?
Arm A against Arm 0; Arm B against Arm B0. Arm X is CONFIRMED only if both:
1. its log loss is below its control's, day-block bootstrap of the per-day mean difference (10,000 draws), one-sided p <= 0.025; AND
2. in windows with |hs_z| in the lowest third (fit-block cut), its strongest 10% of picks (by side chance, cut from its own check predictions) beat its
   control's strongest 10% in hit rate (same day bootstrap, p <= 0.025) and are right at least 55%.
If neither arm is confirmed, interactions do not count; the better control by check log loss is the candidate.

## Stage 2 verdict (forward real asks, read once after 14 days) - do interactions help profit?
All four arms frozen with hashes at the end of stage 1, before any forward book is opened. Every rule of "15 Dec read - FINAL RULES" in
PREREG_2026-12-08_crypto-5m-1h-models_v1.md applies (book time, size, rule, fee, clustered t). "Interactions help profit" for a confirmed Arm X only if:
1. information: official result on the market's log-odds (offset) + control's log-odds + (Arm X - control) log-odds; coefficient on the last > 0,
   window-clustered one-sided p <= 0.025; AND
2. money: per-window profit of Arm X's rule trades minus the control's > 0, hour-block bootstrap p <= 0.05; AND
3. Arm X alone clears 50+ trades, +4% a trade, clustered t >= 1.5.
Two weeks can only separate a gap of about 7 points a trade; the information test is the sensitive one.

## Expected, written first
- Step 1 showed +0.0005 from depth at most. Chance Arm A CONFIRMED ~25%, Arm B ~20%. Chance a confirmed arm then helps profit at the ask ~25%.

## Stage 1b - RESERVED YEARS, new rule (owner 9 Dec, 09:00 AEST: "I would highly encourage doing backtest on reserved data using new rule"; added 09:01,
## before stage 1 has run and before any reserved row is opened)
- Years: **2021, 2022 and 2024**, BTC + ETH, every 5-minute window, label = the new TWAP-60 rule by the Binance stand-in (y5). No 5-minute model has
  read any of them (PREREG_2026-12-08_crypto-5m-1h-models_v1.md kept 2021 - 22 reserved and 2024 sealed). **2023 stays untouched** as the last reserve.
- Read ONCE, after the stage-1 freeze, nothing refit or retuned. Models read: the four frozen arms (Arm 0, A, B, B0) and the five 15 Dec models
  (v2, v3-5m, M3-5m, BLEND-5m, N2), all as frozen today.
- No Polymarket 5-minute markets existed then, so there are no asks: this reads direction, not profit. Profit stand-in: the lowest third of |hs_z|
  (fit-block cut), where the price sits near 0.50; each model's strongest 10% of picks there, hit rate (break-even at an ask near 0.51 is about 52%).
- Per year and pooled: log loss, AUC, and that low-third hit rate, for every model.
- Interactions HOLD on the reserved years only if, for a stage-1-CONFIRMED arm, both stage-1 conditions hold on the pooled three years (day-block
  bootstrap, p <= 0.025, right >= 55%) AND its log-loss gain over its control is positive in each of the three years.
- For the 15 Dec models this is descriptive only; the 15 Dec FINAL RULES do not change. Reported beside them for the owner.
- Script `crypto_5m_reserved_read_v1.py`, audited before it runs. 2023: no window built or scored; only its last day is read as lookback for 1 Jan 2024.

## Amendment 1 (9 Dec 2026, 09:05 AEST, from the pre-run code audit; before any number)
- Ridge penalty grid widened downward for BOTH ridge arms: C in {1e-4, 1e-3, 0.01, 0.1, 1} (the old grid barely penalised ~420k mirrored rows);
  Arm A interaction scale still {0.3, 1}. Optimiser max 1,000 iterations, tol 1e-5, iterations printed per fit. At most 4 BLAS / OpenMP threads.
- The arms are frozen (pickle + sha256 + script hash + library versions) right after fitting and BEFORE the check months are scored; the stage-1
  verdict is saved separately (m5_three_arm_verdict_v1.json) and read by stage 1b.
- Logged beside the verdict: trees per bag for Arm B and B0 (flag if any bag reaches the 3,000 cap - an under-fitted B0 would flatter Arm B), and the
  largest |logit| and number of clipped predictions per arm on the check months.

## RESULT stage 1 (9 Dec 2026, 09:59 AEST): NO INTERACTION CONFIRMED - the additive control is the best model; frozen before scoring
`crypto_5m_three_arm_v1.py` (train2; early5m/three_arm_v1.out; 3,198 s).
- FROZEN m5_three_arm_frozen_v1.pkl sha256 468f9b47630ce5f32d72a2b8975b5ffabc29cefcb8038a7bed57782e924af3a1 (2026-12-08 23:57:52 UTC = 9 Dec 09:57 AEST),
  script sha256 81d9ac3be1856d27; lightgbm 4.7.0, xgboost 3.4.1.
- Penalties by 2025 quarter folds: Arm 0 C 0.01 (0.67967; flat across the grid). **Arm A chose the HEAVIEST corner (C 1e-4, interaction scale 0.3,
  0.67921)**; every lighter setting was worse - the data keep pushing the interaction surfaces toward zero. (The grid could not go further without a
  second amendment; the corner choice itself says interactions do not pay.) Arm A at C 1.0 hit 1,000 iterations (not chosen; chosen fits converged in
  31 - 126). Trees per bag: B 659 - 1,089; B0 1,434 - 2,983 (none at the 3,000 cap; one bag close). No prediction clipped; largest |logit| 1.17 - 2.73.
- Check Mar - Oct 2026 (base 0.69313): **Arm 0 additive 0.67813, AUC 0.5974** | Arm A 0.67837, 0.5960 | Arm B 0.67830, 0.5964 | Arm B0 0.67821, 0.5973.
- Arm A vs Arm 0: gain -0.00024 (p 0.969); low-|hs_z| top 10% right 56.0% vs 56.5% (p 0.81): not confirmed.
  Arm B vs Arm B0: gain -0.00009 (p 0.708); 56.5% vs 57.2% (p 0.83): not confirmed.
- **NO INTERACTION CONFIRMED; the candidate is Arm 0 (additive).** Stage 2's interaction questions fall away; stage 1b (reserved years) runs as written.
- Reading: an 18-input ADDITIVE model (each input on its own, smooth bends, no combinations) matches the best tree model tonight (N2 0.67789 / 0.5972)
  with far fewer moving parts. In the calm third of windows (head start small, price near 0.50), its strongest 10% of picks were right 56.5%.
- Against what was written first: Arm A confirmed (chance written 25%) and Arm B (20%) - neither happened.

## RESULT stage 1b - reserved years (9 Dec 2026, 10:09 AEST): read once; interactions do NOT hold by the rule, but they help log loss on all three
## old years; N2 (the 15 Dec main model) is the best picker in calm windows on every reserved year
`crypto_5m_reserved_read_v1.py` (train2; early5m/reserved_read_v1.out). Frozen arms hash matched (468f9b47...). 2021: 209,156 windows (365 days);
2022: 210,240 (365); 2024: 210,816 (366). No 2023 window built or scored. Base log loss 0.6931 each year.
- Pooled (630,212 windows): log loss / AUC / calm-third top 10% right (22,059 picks each):
  Arm 0 additive 0.68255 / 0.5806 / 55.1% | Arm A surfaces 0.68181 / 0.5825 / 55.4% | Arm B extra trees 0.68162 / 0.5833 / 55.8% |
  Arm B0 stumps 0.68252 / 0.5808 / 55.5% | v2 0.68614 / 0.5657 / 52.7% | v3-5m 0.68302 / 0.5792 / 55.5% | M3-5m 0.68306 / 0.5789 / 55.4% |
  **N2 0.68184 / 0.5832 / 57.1%** | BLEND-5m 0.68344 / 0.5769 / 54.9%.
- By year, calm-third top 10%: N2 57.7% / 57.4% / 56.0% (2021 / 2022 / 2024) - best or tied best in each; v2 lowest every year (52.4 - 53.2%).
- Interactions: Arm A vs Arm 0 log-loss gain +0.00073 (p 0.0000; +0.00096 / +0.00053 / +0.00071 by year); Arm B vs B0 +0.00090 (p 0.0000; +0.00085 /
  +0.00073 / +0.00112). Calm-third top 10%: 55.4% vs 55.1% (p 0.17) and 55.8% vs 55.5% (p 0.20). **Does not hold** (not confirmed in stage 1, and
  no gain where trades happen). Reading: on 2021 - 2024 the combinations add a small, steady amount of direction reading overall; on Mar - Oct 2026
  they did not (-0.0002 / -0.0001); in the calm windows where the price is near 0.50 they add nothing in any period.
- Profit stand-in (no asks in those years): at an ask near 0.51, break-even is ~52%; N2's calm-window picks at 56 - 58% would be about +8 to +12% a
  trade IF the market priced those windows near 0.51. Not shown at real prices; the 15 Dec read (N2 main) is the test.
- Against what was written first: written chance of an interaction confirming 20 - 25%: it did not confirm at stage 1 and does not hold here.
