# CHECKLIST ADDENDUM: factors in the Carbon / Gemini-Carbon files, the dealer-gamma report and the next-hour claims, checked against the 111 (v1, 10 Dec 2026)

Addendum to `CHECKLIST_2026-12-09_all-factors_v1.md` (the "111"; IDs T01-T44, P01-P36, S01-S04, N01-N27). That list was built from four reports only.
This file reads the sources it missed, keeps every market-state factor or signal input that can be computed at or before a decision time on SPY
intraday or daily data, matches each one to the 111, and gives the new ones IDs C01-C66. It was built from the files only. Nothing was run.

## Sources (read as data)

Short names used below:
- **VP**: `research/GEMINI_2026-12-05_carbon-vix-prediction-plan_FULL.md`. It is almost all daily: signals after the Cboe close, entry next morning, 1-20 day
  holds. Its "(a)" figures are literature claims. The only project numbers it quotes are the owner's.
- **V4**: `research/GEMINI_2026-12-05_carbon-v4-design_FULL.md`. **V31**: `research/GEMINI_2026-12-05_carbon-v3.1-design_FULL.md`.
- **V32**: `research/GEMINI_2026-12-05_carbon-v3.2-design_FULL.md` and `..._CONT.md`. One document: FULL stops mid-sentence and CONT carries on.
- **NI**: `research/GEMINI_2026-12-05_carbon-new-ideas_FULL.md`. **RA**: `research/GEMINI_2026-12-05_carbon-regime-adaptation.md`.
- **SF**: `research/GEMINI_2026-12-05_carbon-setup-first-screen.md`. **OR**: `research/GEMINI_2026-12-06_carbon-incorporate-owner-read_v1.md`.
- **AE**: `research/CARBON_2026-12-06_adaptive-exits_v1.md`.
- **AR**: `research/CARBON_2026-12-06_adversarial-review.md`. Byte-identical to `pages/reviews/carbon_review.md`.
- **NH**: `research/CARBON_2026-12-06_no-hardcode-design.md`. Byte-identical to `pages/reviews/carbon_design.md`. The file itself is cut off at "#### F. 'Clarity'". Its protocol and plan are lost.
- **V33**: `research/CARBON_2026-12-06_v3.3-transfer.md`. **MT**: `research/CARBON_2026-12-08_many-trades-ideas.md` and its prompt
  `CARBON_PROMPT_2026-12-08_many-trades-ideas.txt`. **LM**: `research/CARBON_2026-12-08_loss-minimisation.md` and `NOTE_2026-12-08_carbon-loss-minimisation-read_v1.md`.
- **CB**: `research/CARBON_2026-12-08_crypto-binary-round2.md`, `NOTE_2026-12-08_carbon-crypto-round2-read_v1.md` and `PROMPT_2026-12-08_carbon-crypto-binary-round2_v1.md`.
  These are crypto, excluded (see the end).
- **SE7**: `research/CARBON_2026-12-07_second-edge-ideas.md`. **R2**: `research/CARBON_2026-12-07_round2-ideas.md`. **R3**: `NOTE_2026-12-07_carbon-round3_v1.md`.
- **FT**: `fable_tools/new_ideas_carbon_v1.md`. This is a prompt, not an answer. Its only factor content is the owner's indicator list.
- **DG**: `RESEARCH_2026-12-10_deep-research_dealer-gamma-from-free-data_v1.md`. Written in Chinese. **All 22 display-equation lines are blank in the file**
  (lines 23-24, 28-29, 35-36, 42, 44, 50-51, 57-58, 64-65, 71, 80-81, 86-87, 162, 166-167). Only formulas written inline survive. Where a definition below says
  "formula lost", that is why.
- **NHP**: `RESEARCH_2026-12-07_next-hour-predictors_claims_v1.md`.
- Test status was looked up in `CYCLE_LOG_0dte_v1.md` and these preregs:
  - the four carbon preregs: `PREREG_2026-12-07_carbon-ideas-1-and-3-share-stage_v1.md`, `..._carbon-idea-5-1000-releases_v1.md`,
    `..._carbon-r2-hyg-shock_v1.md`, `..._carbon-r2-index-change-flow_v1.md`;
  - the preregs that ran Carbon designs: `PREREG_2026-12-05_vix-post-peak-calls_v1.md`, `..._v3-full-scope_v1.md`, `..._v3.1-sweep-reclaim_v1.md`,
    `..._v4b-opening-drive_v1.md`, `..._air-pockets_v1.md`, `PREREG_2026-12-06_v3.3-step0-measurements_v1.md`;
  - the 8 Dec reads of the NHP claims: `PREREG_2026-12-08_hourly-research-ideas_v1.md` (hri), `..._gap-rejection-and-month-end_v1.md` (hde),
    `..._last-half-hour-momentum_v1.md` (lhm);
  - cycle 31 (17 indicator events, 1-15 min) and cycle 32 (34 end-of-day events, 1993-2026) in the cycle log.

## Data labels (as set for this addendum)
- **FREE-NOW**: SPY / ES 1m bars, VIX-family daily closes, same-day SPY option quotes 2016-2023, daily GEX / DIX, macro calendars.
- **FREE-FROM-2018-11**: moomoo 1m bars for QQQ, IWM, DIA, XLE, XLF, XLK, SMH, TLT, HYG, VXX, GLD and sectors.
- **FREE-FORWARD**: needs SPY chain open interest. That exists only from the recordings started 9 Dec 2026.
- **PAID**: anything else.

Label notes:
- **VIX3M daily** is counted FREE-NOW here. The 111 (T32) says it is not held, but hri (8 Dec) used held VIX3M daily closes, and V32 says VIX3M is held from 2009.
  **VIX1D daily** is on train2 per NHP, though the 111 (P26) calls VIX1D PAID. **VVIX and SKEW** are free from Cboe per VP but not held, so they stay PAID.
  Same-day option trade prints 2022-2025 are held (FT, NI) besides the quotes.
- **Option inputs.** Inputs that need IV from expiries other than the same day (7-, 14-, 21-, 30-DTE) are PAID by the rule above. The 111 IDs they match keep their own labels.

Status words as in the 111: **TESTED-ALONE / PARTLY / IN-SCREEN-ONLY / NOT-TESTED**. **VAGUE** = the source names it without enough to code it.

## Counts

**66 new factors (C01-C66).** Every other item in the sources matched an existing ID (section 2, grouped by ID). Most of them are defined differently from the 111.

| Status | FREE-NOW | FREE-FROM-2018-11 | FREE-FORWARD | PAID | All |
|---|---|---|---|---|---|
| TESTED-ALONE | 11 | 1 | 0 | 1 | 13 |
| PARTLY | 10 | 0 | 0 | 0 | 10 |
| IN-SCREEN-ONLY | 6 | 0 | 0 | 0 | 6 |
| NOT-TESTED | 22 | 0 | 2 | 13 | 37 |
| All | 49 | 1 | 2 | 14 | 66 |

- New free factors (FREE-NOW + FREE-FROM-2018-11) not yet tested as defined: **38** (10 PARTLY, 6 IN-SCREEN-ONLY, 22 NOT-TESTED, all FREE-NOW). Three of them
  are VAGUE (C10, C29 in part, C44). They are listed in section 5.
- VAGUE new factors: 13 (C10, C12, C24, C29 in part, C39, C43, C44, C54, C62, C63, C64, C65, C66; see each line).
- Of the 13 TESTED-ALONE: 4 failed or were not found as Carbon's own event rules on 5-7 Dec (C03, C23, C55, C59). One failed as part of the v3.1 test (C45).
  The other 8 were tested before these sources, in the project's own cycles.

---

## 1. NEW factors (C01-C66)

Format: **ID name**: definition. Bars. Data label. Source. Status. Unless stated, "ATR14d" is the 14-day daily ATR and d is the trade side (+1 call, -1 put).

### Daily: VIX state (read at the prior close for intraday use; Cboe closes about 16:15)
- **C01 VIX excess over its 63-day median (Z)**
  - Definition: Z = ln VIX_t - ln median(VIX over t-62..t). Uses: Z >= 0.18 marks a turn; VIX <= 0.90 x M63; "> 2 SD above the 63-day anchor" (SD not defined).
    A "252-day anchor" is named only.
  - Daily. FREE-NOW. VP Q4.1, Q4.3, Step 2.
  - PARTLY: the VIX post-peak test's 1993-2009 replication used "VIX >= 1.2 x its 63-day median" as its stress trigger (FAIL, -0.20% vs +0.26% matched, 207 signals).
    Z itself never tested.
- **C02 VIX spike start**
  - Definition: VIX_t0 >= 18.0 AND VIX_t0 / min(VIX over t0-10..t0-1) >= 1.25. No prior start in [t0-10, t0-1]. Strict variant: VIX >= 30, de-clustered 10 days.
  - Daily. FREE-NOW. VP Q4.2, Step 2.
  - PARTLY: the post-peak test used a different stress definition (VIX / VIX3M >= 1 and VIX >= 20 within 10 sessions).
- **C03 VIX post-spike turn**
  - Definition (VP): first day s in [t0+1, t0+15] with Z_s >= 0.18 AND (VIX_s <= 0.93 x max VIX over [t0..s], OR VIX9D crosses from above to below VIX).
  - Variants:
    - VP Q2b: VIX closes >= 7% below its 5-day high while > 20.
    - V31 §1.B.4: VIX 7% off its 10-day high, SPY > 5-day SMA and an RSI recovery (RSI length not given).
  - Daily, horizon 5-15 days. FREE-NOW. VP Step 2, Q2a-b; V31 §1.B.4, §5.B.
  - **TESTED-ALONE: FAIL** (`PREREG_2026-12-05_vix-post-peak-calls_v1.md`, 5 Dec). Tested form: stress, then VIX 7% below its 10-session high close, SPY above its
    5-day average, 2-day RSI sum >= 35. Results: 96 signals 2009-2020, +0.28% over 5 sessions vs +0.82% on matched same-VIX days (p 0.89); replication 1993-2009
    -0.20% vs +0.26%. "The high VIX level carries the drift, not the turn."
- **C04 HAR components of log VIX**
  - Definition: vbar5 = mean ln VIX over t-4..t; vbar22 = mean over t-21..t; each minus ln M63 (C01). Also the "1d vs 5d HAR VIX spread".
  - Daily. FREE-NOW. VP M2, Q1.6, Q1.8.
  - NOT-TESTED. P19 is HAR of realised variance, not of VIX.
- **C05 VIX change over 1, 5 and 20 days ("5-day VIX momentum")**
  - Definition: ln VIX_t - ln VIX_{t-k}, k = 1, 5, 20. V32 names "5-day VIX momentum" with no formula.
  - Daily. FREE-NOW. V4 X6, Step 2; V32 §2.2.
  - PARTLY: cycle 32 event "VIX up / down 10% in a day" (set U lead VIX up 10%: +0.16% next day, 217 events); the 5- and 20-day forms never tested alone.
- **C06 Model forecast of the VIX change**
  - Definition: direct h-step forecast of ln(VIX_{t+h} / VIX_t), with inputs:
    - VP (OLS, h in {1, 3, 5, 10, 20}): C01, VIX/VIX3M, VIX9D/VIX, C04, C13 and ln RV_YZ,10 - ln VIX, plus regime x Z interactions.
    - V4 X6 (monthly-refit Ridge, alpha 10, from 2010): ln VIX, C05, VIX/VIX3M, SPY 5d/20d return, SPY 5d/20d Yang-Zhang vol.
    - V32 §2.2 (Ridge from 2009, read at 09:29): VIX, VIX/VIX3M, RV5, RV20, VIX/RV20, 5-day VIX momentum.
  - Thresholds used: top 40% of |forecast| (v4-C), top / bottom quartile or quintile, dVIX_10 <= -2.0, dVIX_5 >= +1.2.
  - Daily. FREE-NOW. VP Step 3, Q1.8; V4 X6, v4-C, Step 11; V32 §2.1-2.3, Route C.
  - IN-SCREEN-ONLY: it is the v3 "Step V" model (`PREREG_2026-12-05_v3-full-scope_v1.md` Amendment 1). Forecast vs actual 5-session VIX change r 0.31 pooled
    2022-25 (0.30 / 0.29 / 0.52 / 0.19). Used only as an input inside v3 (v3 FAIL). VP's own claimed OOS R² (1-22% by horizon) is a literature figure.
- **C07 Chance SPY is up in 5 sessions, from the daily VIX / SPY model**
  - Definition: p-hat of the SPY close 5 sessions ahead above the previous close (v3 Step V output). V31 input `vix_5d_spy_score` = d x (p-hat - 0.50).
    V31 §4.B gate: sign agreement when |p-hat - 0.5| > 0.02. Its inputs are in the v3 prereg, not in these sources.
  - Daily. FREE-NOW. V4 v4-C, Step 11; V31 §1.A.1, §2.C, §4.B.
  - IN-SCREEN-ONLY: AUC 0.56 / 0.53 / 0.64 / 0.56 in 2022-25 (0.54 pooled). Inside v3, top vs bottom fifth +0.07 vs 0.00 R.
- **C08 Fear regime: VIX >= 20 AND VIX / VIX3M >= 1**
  - Daily, horizon 5 sessions. FREE-NOW. V31 §1.A.1, Step 10; V32 §1.2 Clue B.
  - PARTLY: it was the stress precondition of the post-peak test (C03). The "+0.82% over 5 sessions" the sources quote is that test's matched same-VIX-level
    control, not a test of this joint rule.
- **C09 VIX at an N-day high while SPY is at a 5-day low**
  - Definition: VIX_t > max(VIX over t-5..t-1) (VP calls it a "10-day high" but defines it over 5 days), or VIX_t = its 20-day high (V4 / VP Design 2 veto).
    Paired with SPY at a new 5-day low or below its 5-day SMA.
  - Daily. FREE-NOW. VP Q2c, Designs 1-2.
  - NOT-TESTED.
- **C10 VIX overreaction residual (VAGUE)**
  - Definition: the day's VIX change far beyond what the SPY return and intraday RV warrant (example: VIX +25% on a -1.2% SPY day); predicts a 1-5 day pullback in VIX.
    No fit given.
  - Daily. FREE-NOW. VP Q1.7, Q1.8.
  - NOT-TESTED. It is the daily-VIX analogue of T35, which works on intraday straddles.
- **C11 VIX settlement Wednesday**
  - Definition: dummy for the Wednesday 09:30 SOQ settlement of VIX futures and options. SE7 idea 7 trades the settlement print vs spot VIX at 09:32 to 11:00.
  - 1m, open. Dummy FREE-NOW; the print-vs-spot gap needs intraday VIX (PAID). VP Step 6 Trap 4; SE7 idea 7.
  - NOT-TESTED. SE7 idea 7 PARKED: "No intraday VIX held".
- **C12 "Macro regime state" (VAGUE)**: a name only, in VP's 20-day row. Inputs unknown, so it is counted PAID. VP Q1.8. NOT-TESTED.

### Daily: SPY price state
- **C13 Asymmetric 5-day SPY return**: r5- = min(5-day log return, 0), r5+ = max(..., 0). An input to the VIX forecast. Daily. FREE-NOW. VP Q1.7, M2. NOT-TESTED.
- **C14 252-day drawdown**: DD252 = S_t / max(S over t-251..t) - 1. Daily. FREE-NOW. VP Q4.1. NOT-TESTED.
- **C15 Regime label BULL / BEAR / TRANSITION**
  - BULL: S > SMA200 and DD252 > -0.10 and M63 < 22.0.
  - BEAR: (S < SMA200 and DD252 <= -0.12) or (S < SMA200 and M63 >= 22.0).
  - TRANSITION: all other days.
  - Daily. FREE-NOW. VP Q4.1, Step 4. NOT-TESTED as a label (its parts are T33, C14 and C01).
- **C16 2-day RSI sum (RSI2_sum)**
  - Bands used in VP: < 35 (dip-buy), 35-75, > 85, >= 80 within the last 3 days, [40, 75]. VP does not give the formula (VAGUE in the source). The project's
    own definition is in the dip-buy and cycle 32 code.
  - Daily. FREE-NOW. VP Q3.1, Designs 1/4/5.
  - **TESTED-ALONE**:
    - cycle 32 set U lead "2-day RSI sum under 35": +0.25% next day (290 events); "2-day RSI under 10": +0.26% (491). The whole set PERSISTs, but the tradeable
      line is under the bar.
    - Z6 (26 Nov), with VIX >= 30: +77% a trade on 21 real-quote same-day calls.
    - It is a dip-buy v2.0 trigger part.
- **C17 Daily close vs its 20-day SMA / EMA**
  - Definition: side or distance. Close below SMA20 is a put trigger; 2 closes back above = exit; above SMA20 is a call gate. V4 Step 11: "distance to 20d / 200d SMA",
    "SPY < 20d EMA".
  - Daily. FREE-NOW. VP Q2e, Designs 3/5; V4 Step 11.
  - PARTLY: cycle 32 event "close crossing its 20-day mean down / up" (set U; not among the named leads). Distance and side never tested alone.
- **C18 Daily close vs its 5-day SMA**: close >= SMA5 means "the waterfall has paused"; close < SMA5 is part of a stop. Daily. FREE-NOW. VP Design 1; V31 §1.B.4.
  PARTLY: one condition of the post-peak test (C03, FAIL).
- **C19 N-day lowest close**: S_t <= min of S_{t-1}..S_{t-9}. VP says "past 10 trading days", but the index runs 1..9. Daily. FREE-NOW. VP Q2e, Design 3.
  PARTLY: cycle 32 "lowest close of 20 days" +0.21% next day (279 events, set U lead). The 10-day form not tested.
- **C20 Three consecutive down closes**: named by Carbon in R3 among rejected generic effects ("three down days"). Daily. FREE-NOW. R3.
  **TESTED-ALONE**: cycle 32 set U lead "three closes down" +0.27% next day (408 events). The setup 1 of Model V1 is the project's stricter form.
- **C21 Bear-rally stall**: S_t < S_{t-1} after RSI2_sum >= 80 within the last 3 days. Daily. FREE-NOW. VP Design 4. NOT-TESTED.
- **C22 One-week stretch**
  - Definition: V4 X4 = z-score of the 5-day SPY return (window for the z not given). V31 input 8 `daily_5d_ema_z` = d x (S_t - EMA_1d,5) / ATR14d.
  - Daily. FREE-NOW. V4 X4, Step 2; V31 §2.C.
  - NOT-TESTED. Cycle 32's "pullback in an uptrend" uses the 5-day return against the 200-day mean, a different form.
- **C23 Vol-target echo (a 2% day leaving the realised-vol window)**
  - Definition: a day of |r| >= 2% leaves the 10- or 20-day realised-vol window on a calm day (|r| <= 0.65%), trailing vol steps down >= 15%, and there is no
    Fed / CPI / jobs release the next day. Buy at the close, hold one session, calls only.
  - Daily. FREE-NOW. SE7 idea 1.
  - **TESTED-ALONE: FAIL** (`PREREG_2026-12-07_carbon-ideas-1-and-3-share-stage_v1.md` part A, 7 Dec):
    - 154 signals 1994-2025 (5 a year, bar 18); +29.45 bp (bar 30); t 3.15.
    - Minute-true 2016 on: 32 trades, +50.2 bp.
    - Lag profile NOT window-tied (lag 10 +30.7 bp, but lags 14 and 30 about +26 and lags 9 and 16 about -19). Closed.
- **C24 Dip-Buy v2.0 trigger state (VAGUE in these sources)**
  - Definition: "SPY within 1.0 x ATR14d of triggering" dip-buy v2.0 (V4 §3.2.3), and an F1-signal exclusion (V32). The triggers are not defined in these files.
    They live in `~/dipq/plan.json` and the forward tracker.
  - Daily. FREE-NOW.
  - **TESTED-ALONE** in the project's own record. Sources quote +35% of premium on 33 trades and +29% to +35% on 180 trades (2013-26, t 2.9). It is on forward paper.

### Multi-day levels and higher-timeframe trend
- **C25 Prior 2-day high / low level**
  - Levels: prior 2-trading-day H/L; when H2d = H5d, one confluent level.
  - Event (V4 v4-A): a 5m bar comes within 0.10 x ATR14d of the level or pierces it by up to 0.35 x ATR14d, and closes back inside, 09:35-13:30.
  - Bars 5m. FREE-NOW. V4 §1.3, v4-A, Step 4; V32 / SF level set.
  - PARTLY: it was in the v3 level set (v3 full scope FAIL overall: 0.00 R 2022-25, fake levels +0.08 R). Sources quote week and 2-day levels at +0.22 to +0.36 R
    on N = 13-35 each (t about 1.1-1.8). Not tested on its own.
- **C26 Channel position over a trailing window**
  - Definition: s x (2P - H_W - L_W) / (H_W - L_W + eps). The window W is either intraday dyadic (NH §C3: W in 2..2048 one-minute bars) or multi-day
    (V31 `htf_2d_loc` = d x (2(S_t - L_2d) / (H_2d - L_2d) - 1); V4 X3 "position within trailing 3-day high-low channel", formula not given).
  - Bars 1m to daily. FREE-NOW. NH §C3; V31 §2.C input 6; V4 X3.
  - NOT-TESTED. Nearest is T30, which works within the bar or the day.
- **C27 Multi-day sweep proximity**: exp(-dist(S_sweep, nearest 2-day or 5-day extreme) / ATR_5m). Bars 1m / 5m. FREE-NOW. V31 §2.C input 7. NOT-TESTED.
- **C28 Uncharted-price flag**: binary, price above the 2-day range (empty volume profile). NI uses it to cap the target at 1.5 x rolling 15-min ATR.
  Intraday. FREE-NOW. NI Idea 4. NOT-TESTED.
- **C29 Higher-timeframe EMA slope / trend agreement (partly VAGUE)**
  - Definition: V4 X3 = signed slope of the 1h EMA(20) and the 4h EMA(10), over a 3-trading-day lookback (the slope window is not given). V31 §1.B.3 "1-hour trend
    agreement"; SF / OR `tr_h1`, `tr_w` (not defined).
  - 1h / 4h. FREE-NOW. V4 X3; V31 §1.B.3; SF §3-4; OR §2.
  - IN-SCREEN-ONLY: a v3 input. Top vs bottom fifth on the trade's side -0.08 R vs -0.03 R (v3 OOS, as quoted).
- **C30 1h EMA(20) cross near a multi-day level (v4-C trigger)**
  - Puts: SPY touches or crosses below the 1h EMA(20) while within 0.50 x ATR14d of a 2-day or weekly high, or breaks below the 2-day low.
  - Calls: the mirror.
  - Read at 10:30, 11:30 ... 15:30. Bars 1h. FREE-NOW. V4 "ALTERNATE 2 (v4-C)". NOT-TESTED.

### Intraday path, trend shape and scale
- **C31 OLS trend t-statistic and R²**: slope t-statistic of log P on time over [t-W, t] and its R², for W in {2, 4, ..., 2048} one-minute bars. Bars 1m to
  multi-day. FREE-NOW. NH §1.1, §C1. NOT-TESTED.
- **C32 Moving-mean slope**: Delta mu_W / sigma_t for W in {8, 16, ..., 512} min (the owner's r01 1m mid-band slope rule, generalised). Bars 1m.
  FREE-NOW. NH §1.2E. NOT-TESTED. The z part of the same NH line matches P13.
- **C33 Normalised drawdown / drawup**: (P - H_W) / (sigma_t sqrt(W)) and (P - L_W) / (sigma_t sqrt(W)). Bars 1m. FREE-NOW. NH §C3. NOT-TESTED.
  Nearest is P01, which measures from a swing.
- **C34 Time since the high vs time since the low**: (t - t_high,W) / W - (t - t_low,W) / W. Bars 1m. FREE-NOW. NH §C3. NOT-TESTED.
- **C35 Zigzag swing trend (higher highs and higher lows)**
  - Definition: `Day.trend` needs two confirmed swing lows and two swing highs. AR's proposed fix: strict AND, L2 > L1 - 0.1U and H2 > H1 + 0.25U.
    Zigzag reversal at 0.4U (1m), 1.0U (5m), 1.8U (15m). Seed each day with the previous 5 sessions.
  - Bars 1m / 5m / 15m. FREE-NOW. AR §2 defect 4, §4.
  - IN-SCREEN-ONLY: learned weights came out negative (trend15 -0.0625, t5_ok -0.0924). v3 trend about zero: owner weights -0.05 bp on 1,722 trades; learned
    +0.11 bp; reviewer rebuild -0.15 bp on 5,529 trades.
- **C36 Local volatility units** (scales for other inputs; listed because the sources feed them to models)
  - V_t: 20-bar exponentially weighted RMS of 1m true ranges (AE §2).
  - U: "one average 5-minute range" (AE §4, AR; window not given).
  - B_t: RMS of non-overlapping 5-min price changes over the past 60 min. In the first hour, the prior afternoon is blended in, scaled by today's opening 5-min
    range / its 20-day median (AE §4).
  - sigma_t: causal 64-min EWMA RMS of 1m log returns with prior-session carry, deseasonalised by the 20-day time-of-day median profile; Sigma_t = sigma_t sqrt(390)
    (NH §1.1).
  - Bars 1m / 5m. FREE-NOW. NOT-TESTED as a factor. Nearest are T31 and P19.
- **C37 Expected daily move x clock factor (RA normaliser)**
  - Expected_Daily_Move = 0.5 x 10-day intraday RV (5-min regular-hours bars, no overnight, EWMA with a 10-day half-life) + 0.5 x the 09:30 ATM implied move.
  - Clock_Factor = that minute's median range over the prior 60 sessions / the full-day median.
  - Every range, wick and tolerance is divided by their product. "Big" = top 30% of scaled values over 100 sessions.
  - Bars 1m / 5m. FREE-NOW: the implied move needs same-day quotes, so it is held on the 1,204 expiry days only. RA §1-2, §7.
  - NOT-TESTED. The Clock_Factor part is close to P17's "usual at the same slot".

### Candles, owner indicators and owner setups
- **C38 Candle vector**
  - On rolling 1 / 5 / 15-minute bars (the last 32, 24 and 16), each divided by sigma_t sqrt(Delta):
    - signed body s(C - O);
    - supporting wick;
    - opposing wick;
    - bar-to-bar gap s(O_k - C_{k-1}).
  - Bars 1m / 5m / 15m. FREE-NOW. NH §D1-4.
  - IN-SCREEN-ONLY: per FT, learned trees on "bodies, wicks on 1m to daily" (69 to 337 inputs) gave out-of-fold R² about zero. The wick parts are close to T28,
    without the location and volume conditions.
- **C39 Opposing-candle and engulfing patterns (VAGUE)**
  - Named: two opposing 1m candles; a big engulfing; three opposing candles with rejection wicks; massive (3x) engulfing; 2x engulfing; dark cloud cover missing
    the midpoint by 5 cents.
  - Bars 1m / 5m. FREE-NOW. AE §1; AR §2; NH §D; V33 §2.
  - **TESTED-ALONE**: cycle 31 "engulfing" and "three solid candles" events (1-15 min leads do not carry over). Massive engulfing 50.3% vs 49.0% random. As exits
    +0.02 to -0.17 bp.
- **C40 RSI(6) (owner's)**
  - Bars 1m / 5m (FT; NI does not state the bar). V33: v2 entries sit at the 98th RSI percentile (period not stated). NI claim, not a test: RSI(6) stays pinned at
    75-85 on positive-charm afternoons.
  - FREE-NOW. FT; NI all ideas; V33 §2.
  - **TESTED-ALONE**: cycle 31 "RSI(6) on 1m / 5m" events (no carry-over). Also an input of the option-money tree (FAIL, -1.5% a trade).
- **C41 MACD (owner's)**: standard MACD; multi-timeframe agreement. Bars 1m-1h. FREE-NOW. FT. **TESTED-ALONE**:
  - cycle 31 MACD event;
  - pool 4 (8 Dec): "MACD agreement across timeframes" the one qualifier (2.61), then 2017-18 +2.3c, score 0.44, FAIL.
- **C42 EMA 8 / 20 / 60 / 120 / 250 distance, pullback and reclaim**
  - Forms: 5-min 20 EMA pullback (SF); gap-adjusted 1m 20 EMA, computed without the overnight gap (RA); 9 / 20 EMA reclaim and distance from the 9 EMA (OR).
    "Reclaim" is not defined exactly. OR's candidate gate: within 0.3 x the average 5m range of a 2-touch zone or an EMA / VWAP reclaim (about 15-25 a day).
  - Bars 1m / 5m. FREE-NOW. FT; SF; RA §7; OR §2.
  - **TESTED-ALONE**: cycle 31 "EMA 8 / 20 / 60 pullback" event (no carry-over). Also an option-money tree input.
- **C43 15-minute Bollinger mid-band side / reclaim (mid15) (VAGUE)**
  - Owner interactions: after a gap down a 1m floor call needs a 15m mid-band reclaim; a 1m floor below a falling 15m mid band = "bear pause"; "2-bar mid-band reclaim".
  - Bars 15m with 1m. FREE-NOW. AR §2, §3; NH preamble, §D; V33 §2.
  - **TESTED-ALONE**: cycle 31 "middle-line reclaim" event (no carry-over). V33: the v3 15m mid-band veto must not transfer to v2.
- **C44 NEW0 (owner's own indicator) (VAGUE here)**: FT says the formula is held; none of these sources gives it. Bars 1m-4h. FREE-NOW.
  IN-SCREEN-ONLY: an input of the option-money tree and v3 (both FAIL).
- **C45 Impulse bar ("Trade #1")**
  - Definition: a 5m bar closing at t0 in [09:35, 10:50] with |C - O| >= 0.50 (H - L) and range >= 0.50 x the 20-day median 5m range; d = sign(C - O).
  - Virtual stop L - 0.00005 S (mirror for puts); R1 = |C - stop| clamped to [0.5, 2.0] x the median range.
  - Tier variants: a rolling 15m swing break that reverses (VAGUE); a 30m swing breakout 09:35-14:30 (VAGUE).
  - Bars 5m. FREE-NOW. V31 §2.B.1, §3.B.
  - **TESTED-ALONE**: in the v3.1 test the first impulse taken as a virtual trade lost -15.9 bp, 8% winners (`PREREG_2026-12-05_v3.1-sweep-reclaim_v1.md`).
- **C46 Reclaim latency**: minutes from the first stop breach to the reclaim close, in [1, 10]. Bars 1m. FREE-NOW. V31 §2.C input 2.
  PARTLY: v3.1 compared its 10-minute reclaim with a slow 15-35 min control: "no better than fake-level, slow and midday versions" (sweep-reclaim -4.0 bp, t -2.3).
- **C47 Reclaim impulse x volume**: (C_{t-1} - S_sweep) / R1 x (reclaim-bar volume / 20-day median volume at that clock minute). Bars 1m / 5m. FREE-NOW.
  V31 §2.C input 3. NOT-TESTED.
- **C48 Support / resistance kernel field**
  - NH §1.2B:
    - Floor-rejection impulse w+ = (min(O,C) - L) / (H - L + eps) x exp(-(L_u - min of L over u-4..u) / sigma_u), placed at L_u.
    - Survival S+ = exp(-1/8 x sum of softplus((L_u - C_v) / sigma_v)); the broken share goes to a "polarity flip" channel.
    - Grid of 33 bins over +/-4 Sigma, Gaussian kernel h = 0.25 Sigma, half-lives 16 / 64 / 256 min.
    - Ten channels: supporting, opposing, broken, volume-at-price, reference lines.
  - OR §5.2 variant: a Gaussian kernel (width 0.25 x average 5m range) at every intraday swing pivot, weighted by volume and by how sharply price moved away, decayed
    when price chops through. Weights and decay are not quantified.
  - Bars 1m. FREE-NOW. NOT-TESTED. Its parts touch T23, T26, T28, P14 and S02.
- **C49 1-second high / low arrival order**: s x (t_high,sec - t_low,sec) / (60 Delta) within a bar. Needs 1-second bars (held only around about 5,000 level
  touches, none for 2021). PAID. NH §D8. NOT-TESTED.

### Dealer gamma (DG unless stated)
- **C50 Intraday gamma hedging pressure Gamma^HP (and Method B: Gamma^HP x GTBR gate)**
  - Definition: dollar gamma imbalance Gamma^IB = sum over strikes and expiries of OI x P_mid x Gamma (calls long / puts short), / prior-quarter ADV.
    It is rescaled by S x the previous close, times the move since the previous close r_pre = S_t / S_close,t-1 - 1, divided by the slot's historical dollar volume
    (the last-30-min mean of the prior month at the close).
  - The written formula is lost. Method B gates it with GTBR. Untested on SPY (DG gap 1).
  - Bars 1-15 min, target the next hour / last 30 min. FREE-FORWARD (SPY OI; option mids from same-day quotes on expiry days only). DG Method 3; §6 Method B.
  - NOT-TESTED. DG quotes Barbon, Beckmeyer, Buraschi, Moerke 2012-19 single stocks: +1 sd lowers the last-30-min return by 113% of its mean; positions 10 days
    earlier t -6.95; in-sample.
- **C51 Minutes beyond GTBR since the open**
  - Definition: count of minutes since 09:30 with |S_t / S_close,t-1 - 1| beyond the gamma break-even band. DG's band is sigma_ATM / sqrt(365) from today's ATM IV;
    the 111's T01 uses a VIX / RV band.
  - Bars 1m. FREE-NOW: T01's band, or ATM IV from same-day quotes on expiry days, plus the gamma sign from daily GEX. DG §6 Method B.
  - NOT-TESTED. DG quotes Park & Zhao Table 3 (single stocks): effects grow with cumulative breakout minutes, coefficient 2.00-3.09 (t 2.80-8.23) after a break
    vs 0.23 (t 0.40) with none.
- **C52 Shadow gamma**: ShadowGEX_t(delta) = GEX_t evaluated at S_t (1 - delta), delta = 2%, 5%, 10%, vol surface held fixed. Daily or 1-15 min. FREE-FORWARD.
  DG Method 5. NOT-TESTED. DG quotes only a structural description (Terstegge 2011-23); no direction test.
- **C53 Hedge gamma vs information gamma**: HedgeGamma = netGamma_t(t-tau, S_t) - netGamma_t(t-tau, S_{t-tau}); the rest is InfoGamma. Daily. PAID (needs true
  dealer inventory). DG Method 10. NOT-TESTED. DG quotes Ni, Pearson, Poteshman, White 2021 (single stocks): HedgeGamma predicts lower volatility.
- **C54 Commercial gamma indicators (VAGUE)**: SpotGamma Volatility Trigger ("distribution-derived, not the zero-gamma flip"), HIRO, Volland mid-flow, SGOI,
  DDOI. Names without definitions. PAID. DG intro, §2, §5. NOT-TESTED.

### Cross-market, events and calendars
- **C55 Treasury-auction TLT jump with the SPY-TLT correlation sign**
  - Definition: on 10Y / 20Y / 30Y auction days, the TLT 12:59 -> 13:02 move is >= 1.5 sd, SPY has not yet moved 0.35%, and the sign of the 60-day SPY-TLT
    correlation (|corr| > 0.15) gives the side. Hold to 15:55.
  - Bars 1m. FREE-FROM-2018-11. SE7 idea 3.
  - **TESTED-ALONE: FAIL** (part B, 7 Dec): 47 signals 2018-12 to 2025, +5.0 bp (t 0.62); non-auction days with the same TLT jump +2.2 bp. Closed.
  - Relation: P27 is a 24-bar 5-min correlation with TLT 30-min z on any day. This is an event-window form, so it gets its own ID.
- **C56 Treasury-auction result surprise**: FiscalData API fields high_yield, median_yield, bid_to_cover_ratio, primary_dealer_accepted. "Ugly" = primary dealers
  take > 18% plus a drop in bid-to-cover; ranked by the primary-dealer-accepted z, confirmed by the IEF 1m move 12:59 -> 13:01. PAID (free API, not held).
  NI Idea 5. NOT-TESTED. Source's own chance 20-25%.
- **C57 Macro release surprise z**
  - Definition: z = (Actual - Consensus) / sd of prior surprises (expanding window). Cuts at |z| >= 1.5 (V32 Route B) or > 2.0.
  - Releases: CPI, core CPI, NFP, unemployment, PPI, retail sales (08:30); ISM, JOLTS, confidence, UMich (10:00); FOMC rate and dots (14:00).
  - VAGUE add-ons: "against the prior 5-day positioning"; NI's Shock_Z merges macro and auction surprises.
  - 1m around the release. PAID (consensus archives not held). V32 Source 4, Route B, Step 7; NI Idea 5.
  - NOT-TESTED. T06 covers only the price reaction.
- **C58 Equal-weight vs cap-weight thrust (RSP - SPY)**: 1m / 5m RSP minus SPY return from 1m VWAP prices, standardised by rolling time-of-day volatility.
  PAID (no RSP bars). NI Idea 2; NHP #9. NOT-TESTED. Nearest test: big-7 lead, LEAN 2.78 (7 Dec).
- **C59 S&P 500 index-change float gap**
  - Definition: on the day before a change takes effect, float value added minus removed > +$30B -> SPY put at 15:45; < -$30B -> call; out at 15:59.
  - Daily event, last 15 min. PAID (public change list and Yahoo values, not held). R2 idea 1.
  - **TESTED-ALONE: NOT FOUND** (7 Dec): 13 complete dates; SPY rose 9.6 bp into the close (t -1.4); T-2 and T looked the same; size buckets not rising. Closed.
- **C60 Fed overnight reverse-repo one-day drop > $40B (13:15 ET)**: same-day put 13:20 to 15:50. PAID (Fed / FRED, not held). R2 idea 2.
  NOT-TESTED: PARKED. The balance has been near zero since late 2025, so it cannot fire forward, and the big drops sit on month / quarter turns.
- **C61 Day into an evening of large-company earnings (Jan / Apr / Jul / Oct)**: SPY's own move on the day before several of the largest companies report after the
  close. About 11 clean days a year. FREE-NOW (dates on train2 `~/mm/conf_v1/c43`, from 8-K filings). R3.
  PARTLY: cycle 43 (2 Dec) read the seven largest names' own moves into their releases (+0.18% 2015-26, t 1.5; -0.02% 2022-26). SPY's own move on cluster days
  NOT RUN; Carbon's spot check: 17 days, +0.14%.
- **C62 Dividend payout days (VAGUE)**: Carbon names it and rejects it: +0.16%, 10 a year. Which dividends is not defined. PAID. R3. NOT-TESTED.
- **C63 Low-turnover-skew days (VAGUE)**: named and rejected (2.5 a year). PAID. R3. NOT-TESTED.
- **C64 Buyback windows (VAGUE)**: named and rejected. PAID. R3. NOT-TESTED.
- **C65 Constituent last-half-hour reversal (VAGUE)**: Baltussen, Da, Soebhag (2025), last-half-hour reversal across S&P 500 members; no formula in DG. PAID
  (constituent 1m bars; moomoo has the mega caps only). DG §3.2. NOT-TESTED. DG quotes 3.40 bp (2016-19) -> 0.74 bp (2023-26, t 0.55).
- **C66 Stock correlation (VAGUE)**: named with breadth and dropped by RA as "> 0.70 correlated with VIX term structure in sell-offs". PAID. RA §3. NOT-TESTED.

---

## 2. Items that match an existing ID

"Same" = this source defines it as the 111 does. "Differs" = this source's definition differs (how). Test facts the 111 does not have are added after "New test".

### Dealer gamma and flows
- **T01 GTBR gate**
  - Differs:
    - DG M4: band = sigma_ATM / sqrt(365) from today's ATM IV, with no 0.75 factor, no time fraction and no 126-day median; gamma sign from OI. DG notes the AFA 2024
      draft misprints it as sqrt(sigma/365).
    - DG exact portfolio band sqrt(2|Theta_daily| / (S² |Gamma|)) (FREE-FORWARD).
    - SE7 idea 2: GEX in the bottom quarter of 252 days and SPY >= 1.25 daily sd from the previous close at 14:00, same sign since the open, follow to 15:55.
      Not run; record check "Low" (near the gamma follow-through, cycle A1 and cycle 15).
    - MT Candidate 3: GEX < 0 from OI and |r30m| > 1.75 x the 20-day time-of-day sd at 30-min closes 10:00-15:00; follow 60 min. Not run.
  - DG quotes Park & Zhao on single stocks only; no SPY test.
- **T02 Dealer gamma regime**
  - Differs:
    - DG M1 naive-OI net GEX scaled by market cap (NGE), plus a neutral band near zero.
    - DG M2 intraday-repriced OI GEX (D-1 OI, live S, IV and tau; 0DTE tau floored at about 4 h).
    - DG M3 dollar gamma imbalance / quarterly ADV.
    - DG M5 sign-parameterised call / put weights (A +1/-1, B -1/-1, put-only 0/-1, +1/+1).
  - Labels: FREE-FORWARD for the OI forms; daily vendor GEX stays FREE-NOW.
  - DG quotes:
    - Baltussen et al. 2021: last-half-hour on rest-of-day slope 5.08 (t 4.72), negative-NGE interaction 5.05 (t 3.04).
    - Chilingarian 2026: net GEX negatively related to rest-of-day RV, in-sample, small increment.
- **T03 / T04 Late-day momentum**
  - Differs:
    - MT Candidate 1: 15:30 move since the previous close, traded only if |r| > 0.75 x the 20-day sd.
    - NHP #1: the day's move to 15:00 continues 15:00-16:00.
  - New test:
    - lhm (8 Dec, MT form) CLOSED: edge / noise 0.018 (2019-20) and 0.158 (2022-23), needed 0.10 in both.
    - hri idea 1 at 14:35: up +0.92, down +0.43 (score; 0 PASS), money in 2022 and afternoon slots only.
  - DG quotes Rosa 2022: Gao's effect vanishes out of sample 2014-20 (E-mini).
- **T05 / T06 / N09 / N10 Event windows**
  - Differs:
    - VP / V31 / OR / MT use them as vetoes or flags (VIX9D/VIX > 1.08 event-crush veto; pre-news freeze; exclude release bars).
    - SE7 idea 5: a 10:00 ISM / JOLTS release with a 6-minute SPY move >= 0.25% on top-fifth volume, follow to 15:55.
    - SE7 idea 6: FOMC press-conference fade.
    - NHP #6: pre-release drift only when short-dated IV built up (NOT-TESTED).
  - New test:
    - idea 5 FAIL (7 Dec): 36 signals, +25.8 bp, t 1.34; non-release days +21.8. JOLTS alone +69.5 bp on 14 (t 2.07): forward paper only.
    - idea 6 FAIL (6 Dec).
- **T07 Turn of the month**: differs. SE7 idea 4 adds the condition that T-8..T-2 fell 0.5%+ (T-1, T+1, T+2). Not run (calendar closed by rule, cycle 32).
- **T08 Month-end 60/40**: same (NHP reply 3 E). Already recorded (hde, wrong way -18c).
- **T36 / T37 Signed option flow**
  - Differs:
    - DG M7: gamma-weighted signed volume accumulated from the open (quote rule).
    - DG M8: trade-size and depth rules (PAID; sign error at least 31% at 65% accuracy).
    - DG M9b: bid / ask depth split, VAGUE.
    - V32 / NI: 5-min option sweep imbalance (NOFI) and OPRA quote-signed delta-hedging demand over 1-5 min (PAID).
    - NHP #7: last 30 min (same as T36).
- **T35 IV surprise**: differs. DG M9a: an IV rise beyond the static-skew move signs dealer gamma per contract (Weak, no inverse test).
- **N12 0DTE gamma**
  - Differs:
    - DG Method A: same-day and 1-60 DTE buckets, SPX + SPY combined per 1% of the S&P 500 (FREE-FORWARD for SPY; SPX PAID).
    - V32 / NI: "intraday dealer gamma proxy from cumulative option volume across strikes": VAGUE.
  - The free proxy (same-day-expiry-exists dummy, 0DTE regime from Apr / May 2022, Mon / Wed / Fri before Nov 2022) is named in DG §2, NI, SF and OR. NOT-TESTED.
    DG quotes Adams et al.: 0DTE days lower 10-min RV by 61 annualised bp.
  - 0DTE volume share (DG): context only, VAGUE.
- **N13 Walls / pinning**: differs. DG Call Wall / Put Wall (largest positive GEX strike above spot, most negative below) is FREE-FORWARD; NI's "distance to the
  largest afternoon gamma strike" is VAGUE. DG quotes Popovici 2026 (pre-registered, SPY): no strike-local wall effect.
- **N14 Charm / vanna**
  - Differs:
    - NI Idea 3: net dealer charm flow = sum over K of -Inventory_K x dDelta_K/dt, inventory = cumulative net customer buying per strike (0DTE trades signed by
      Lee-Ready vs BBO, 09:30-13:00), read each minute 13:00-15:35. Needs held 2022-23 0DTE trades + quotes, so a FREE-NOW form for 2022-23 only.
    - DG M6 GEX+ (gamma + vanna with a preset spot-vol slope): FREE-FORWARD, formula lost.
  - NOT-TESTED.
- **N15 Net dealer delta**: differs. DG late-day 0DTE dealer net delta at 15:30 (PAID, true inventory); DG option-induced order imbalance (Hu 2014, PAID).
- **P32 Gamma flip**: differs. DG portfolio zero-gamma root S* on a spot grid, and the commercial strike-profile crossing. FREE-FORWARD. DG quotes Chilingarian: S*
  adds nothing beyond the sign of net GEX; the strike crossing has no predictive value.

### Volatility and option pricing
- **T31 Volatility level**
  - Differs:
    - fixed VIX gates (>= 16, 18, 20; tiers < 15/16 / 15-22 / > 22; VIX > 18 in MT);
    - ln VIX (VP);
    - day volatility vs normal (V33: calm < 0.8x, volatile > 1.3x, intraday + 5-day RV vs 60-day RV);
    - ATM 0DTE IV as an alternative (OR);
    - RV terciles (RA, dropped).
  - New test: v3.3 step 3 volatile days (prior 14-day vol >= 1.3x): +5.35% at real bid / ask on 45 trades, FAIL (too few). VP: fixed thresholds fail across cycles
    (claim).
- **T32 Term structure**
  - Differs:
    - VIX/VIX3M cuts at 0.88-0.92, 1.00, 1.02, 1.10, 1.12;
    - VIX9D/VIX cuts at 1.03, 1.08, 1.10-1.25, and a "wake-up" (>= 1.03 after < 0.95 within 10 days);
    - intraday option-implied ratios IV_0DTE/IV_7DTE, IV_1DTE/IV_30DTE, IV_1DTE/IV_14DTE (V32, RA; PAID, other expiries);
    - NHP reply 3 B: as a switch on the last hour.
  - New test: hri B (8 Dec): nothing in any year. V32 quotes cycle 44 (12 end-of-day skew / term / put-call metrics, max |t| 1.88 vs shuffled 2.69).
- **T33 200-day**: same (VP, V4, RA). RA drops it for lag.
- **T34 Skew**: differs. V32 25-delta put vs call IV velocity over 15-30 min; V31 per-leg IV used to choose the leg; VP downside skew slope (VAGUE).
- **P19 Intraday volatility / HAR**
  - Differs:
    - VP 5-min RV with the overnight return and Yang-Zhang 5/10/22-day;
    - V4 / V31 HAR on RTH + overnight;
    - V32 Expected_Session_Range (HAR plus VIX and |gap|, read 09:30:05);
    - V31 ln(RV_15m / RV_5d same clock window);
    - AE per-minute variance-clock increment;
    - NHP #2: next-hour size from deseasonalised RV + VIX1D + an event dummy.
  - New test: hri idea 2 (8 Dec), size not direction. Rank correlation of next-hour size with last-hour movement 0.51 / 0.39, with yesterday's VIX 0.44 / 0.35.
- **P20 Variance risk premium**
  - Differs:
    - VP ln(RV_YZ,10) - ln VIX; BTZ VIX² - HAR_RV²; RV5 >= 1.05 x VIX;
    - VP / V4 option VRP = 21-DTE ATM call IV - HAR RV (PAID);
    - V32 VIX/RV20 ratio; V32 VolRatio = RV-hat / IV_1DTE; RA IV_Ratio = 1DTE ATM IV / 10-day intraday RV (cuts 1.25, 1.40);
    - MT overnight implied vs overnight realised variance (VAGUE).
  - New test: v3 "Step B" (move vs option price), inside v3: top vs bottom fifth +0.17 vs -0.04 R, option +3.0% vs -4.1% (`PREREG_2026-12-05_v3-full-scope_v1.md`).
    VP / V31 quote the owner's in-sample dip-buy figure (+53% vs -11% on about 30 trades).
- **P24 Straddle demand / IV change**: differs. MT DeltaIV_15m, DeltaIV_30m (ATM IV change over the bar).
- **P25 VXX divergence at a new low**: differs. V32 Step 8: synthetic VIX9D from 7- and 30-day SPY options (PAID); new SPY low after 10:00 with VIX_prev >= 18
  while synVIX9D is >= 5% below its intraday high. Not run.
- **P26 VXX spike**: differs. V32 "VIX9D spike while SPY flat": VAGUE.
- **P33 SKEW, P34 VVIX**: same idea (VP Q7, V32 1-min VVIX VAGUE). VP: no evidence for either as an SPY signal.

### Price, levels, candles, volume
- **T10 Noise band + VWAP**: same (NHP reply 3 A, Zarattini). New test: hri A (8 Dec), up +1.28 / down +1.48, 0 PASS; money in 2022 and 13:35-14:35 only.
- **T11 / P05 Path efficiency and overlap**: differs. AE / NH / OR Kaufman efficiency ratio over 15 min and dyadic windows; OR overlapping-bar ratio over 6 bars
  ("barbed wire") is the same as P05.
- **T12 / T13 Extension and jumps**
  - Differs:
    - AE rolling 3-min return percentile within the last 120 min (95th climax, 15th cut, 50th hold; 15-min > 85th = breakout regime);
    - NI top-decile SPY 3-min impulse;
    - MT 15-min rally > +2.0 sd with ATM IV falling and VIX > 18 -> 1DTE put for 30 min (also P22 mirror). Not run.
- **T14 High-volume move reverses**: differs. NHP #5: only when VIX is high and there is no news. New test: hri 5 (8 Dec) flips with the regime: falls kept falling in
  2020 (-68c), bounced in 2022 (+55c).
- **T15 Autocorrelation**: V32 "short-horizon mean reversion 09:35-15:00", VAGUE.
- **T17 Same slot yesterday**: same (NHP #3). hri 3 already recorded (0 PASS; three-session mean slightly negative).
- **T18 Overnight**: V32 "virtually 100% of the premium accrues 15:50 -> 09:35", literature claim, VAGUE.
- **T19 Gap**
  - Differs: gap scaled by Sigma_t (NH), by the HAR forecast (V32), or |gap| vs 5-day RV (V31, VAGUE); NHP reply 3 D gap rejection (hde, recorded).
  - New test: v4-B opening 5-minute drive with an ATR14d range band 0.12-0.60, recorded (t 0.6).
- **T21 / T23 / T25 Static levels**: same ($5 numbers, prior-day and opening-range H/L in the v3 level set). Fake-level control +0.08 R beat real 0.00 R.
- **T24 Sweep and reclaim**
  - Differs: anchored to the impulse bar's own stop (V31, with sweep depth / R1 and a 0.75 R1 limit) or to the opening 5m bar's range, midpoint and VWAP
    (V4 v4-B Event 2).
  - New test: v3.1 -4.0 bp (t -2.3), recorded. v4-B re-entries +0.80 R on 13 cases.
- **T26 Touch count**: differs. V4 X5 touches over 5 days (touch not defined); OR 2-touch zone distance / average 5m range; AR zone-set fixes.
- **T27 / P13 VWAP and band distance**
  - Differs:
    - V4 X1 VWAP plus 5m EMA(21) distance over the day range;
    - AE / NH / V33 1m Bollinger(20) z, multi-window z, the "not-stretched" gate max(zz) <= 1;
    - NH s(P - VWAP) / s_vwap.
  - Results quoted: outer-band take-profit +0.65 bp vs the base exit; the gate's +2.93 point lift was a random-control artifact (AR).
- **T28 Wick rejection**
  - Differs: V4 continuous wick fraction of the trigger bar; V32 / SF two-bar wick >= 40% then body >= 50%; SF higher-timeframe wicks rj_w / rj_h4 > 70th percentile;
    V33 wick vetoes V1 / V2; V32 single stabilisation bar at the morning low ((C-L)/(H-L) >= 0.5, volume >= 10-min median).
  - New test: higher-timeframe rejection wick -0.13 R, t -3.0 (2018-20); v3.3 wick vetoes: 1m wrong way, 5m right way but not shown.
- **T29 / P11 Volume**
  - Differs: V4 X8 15-min volume / same-minute 20-day median; NH per-bar log relative volume.
  - v2 / N6 = "a plain 5-minute push on above-normal volume" (v3.3 step 0): +12.3c before cost, options lose. Already in T29.
- **T30 / P23 Close location**
  - Differs: AE 2-bar signed CLV; V4 trigger-bar CLV; V32 weak close at 15:50 Mon-Thu in the bottom quarter of the day's range.
  - New test: CLOSED by cycle 32, as V32 itself notes: 97 weak-close days outside dip-buy F1 lost -25% a trade as next-day calls.
- **P06 Deceleration**: differs. V4 1m ROC over 5 vs 30 minutes (VAGUE how combined); NH Legendre curvature; AE 5-bar deceleration (VAGUE).
- **P07 One-timeframing**: nearest for C35.
- **P08 Compression**
  - Differs: V31 Range_30m / daily ATR; V31 30-minute coil breakout 09:45-11:00 with 5-min volume > 1.2x the clock median; OR 5m range vs 20-day average, "inside a
    10-cent range for 40 min"; AE opening 5-min range ratio; V33 multi-day range and IV both in their bottom deciles (VAGUE).
  - R2 HYG idea uses SPY 30-min range in the top tenth of 60 sessions as a speed gate.
- **P14 Polarity flip**: same (NH channel 7-8; owner 6 Dec).
- **P16 ADR / flush**: differs. V32 Flush_Depth_Z = drop from the 09:30 open (or the 09:30-09:35 high) by 10:45, / Expected_Session_Range, cut 0.50. OR day range / ADR.
  Not run.
- **P17 Time of day**: same or close. V31 minutes since open / 90; V33 sin / cos splines (v2: 11:00-13:00 +27.2c, 13:00-15:00 -7.4c); OR minutes to 16:00.
- **P22 Inventory reversal**: see T12 (MT rally-fade mirror).
- **N07 Prior-week high / low**: differs. V4 X4 signed distance to the nearest rolling 5-day high / low in ATR14d (V4 Step 11).
- **S01 Signed semivariance**: differs. NHP reply 3 C "signed jumps": squared 1m up-moves minus down-moves over their sum, last 120 min, plain return taken out.
  New test: that form TESTED-ALONE in hri C (8 Dec): high -0.20, low +0.98, nothing in any year. S01 as defined in the 111 (5-min, 60 min) stays IN-SCREEN-ONLY.
- **S02 Volume profile**: differs. NI two-session profile in 10-cent bins with "air pockets" (LVN) and HVN targets; NH profile with 3-session decay.
  New test: the air-pocket input in the option-money tree, FAIL -1.4% a trade (`PREREG_2026-12-05_air-pockets_v1.md`).
- **P36 Aggressor imbalance**: differs. NH 1-second signed dollar-volume imbalance inside the bar (tick rule on 1s data): +0.07 to +0.12 bp out of sample (V33).
- **T42 Mega-cap leadership**: differs. NI Top3_Concentration = share of SPY's 3-min move from NVDA + AAPL + MSFT (weighting not given). FREE-FROM-2018-11 via moomoo
  mega caps.

### Cross-market
- **P27 Bonds**: differs. NI Bond_1m_Z (IEF / TLT volume-weighted 1m z around a release; IEF PAID). NHP #8 "bond move not yet answered by stocks": TLT last hour
  nothing (hov, 7 Dec). See also C55.
- **P28 Credit**: differs. NI Credit_Confirm_Z (5-min HYG - IEF impulse z; IEF PAID). R2 HYG shock (HYG 5-min bar >= 0.20% against a flat SPY bar, SPY 30-min range in the top tenth).
  New test: NOT FOUND (7 Dec): 15 trades, 2.8 a year, -154c, 47% right; SPY had moved first. Closed with cycle 21.
- **P29 Sector breadth**: differs. NI Sector_Diffusion_Z over the 11 SPDRs weighted by volume surprise (window not given). RA dropped breadth as noisy.
  V32: cycle 45 closed daily breadth / QQQ / DIA.
- **P35 Breadth thrusts**: R3, named and rejected.
- **N16 / N17 Auctions**: same. MT: MOC imbalance at 15:50:01 in the top / bottom decile of 60 days (> about $1.5B) with ES moved < 3 bp; V32 opening imbalance
  09:28-09:29:50. PAID.
- **T09 Day of week**: V32 says Friday down closes keep falling into Monday (claim).
- **P21 OpEx**: nearest for C11.

### Named models and composites (not counted as factors)
- v3 34-input every-minute tree and its 22-input set (V4, V31): -1.5% a trade; 14 trades at -23%.
- v2 / N6 continuation surface (V33): +18c gross; -2.87% a trade on 405 trades at real 2022-23 quotes.
- The owner's 7 coded sign scores and votes N, L, M, WM, A (SF, OR): VAGUE.
- AR "owner-read verdicts" (recovery / rejection / pullback-hold / continuation; ext_ok undefined): v_turn on 97.4% of candidates; top third 50.56% vs bottom 50.35%.
- VP M0-M4 VIX models: these are C06.

---

## 3. Execution, sizing and exit items (not market state; not counted)
- **Timing and settlement**
  - VP: daily signals after 16:15, enter 09:35 next day; for same-day entry read IV from 15:55 option bars, not the Cboe close.
  - VP / V4 / V32: cash-account forced liquidation 14:30-15:35 on expiry day; T+1 settlement and the good-faith rule.
  - VP: ex-dividend early exercise of deep ITM calls before 15:45 on the Thursday.
- **Fills and costs**
  - V4: buy O + 0.35(H - O) + fee. V31: max($0.015, 1.5% of P) + $0.004 a leg. RA: $0.02 / $0.05 / $0.10 a side by VIX tier.
  - V32: 1DTE about 1.3% round trip vs 0DTE 2-4.5%. MT: 2.5-5.0% of premium; SPXW about 1.9% vs 4.0%.
  - NHP: shares 0.4-0.75 bp. NHP: count a resting bid as filled only when a later bar trades below it.
  - V33: live (ask - bid) / mid and theta / delta as a cost gate. DG: Bryzgalova 2022, under-1-week options 12.6% quoted / 6.6% effective spreads.
- **Liquidity filters**: V4 traded in >= 8 of 15 prior minutes and >= 50 contracts; V31 P >= $0.60; RA >= 50 option trades in 15 min; NI skip if the spread is > 12c.
- **Contracts**
  - VP deltas and DTE per design. V4 v4-A 1DTE 0.65 delta, v4-C 7-10 DTE.
  - NI "noon theta shield": 0DTE ATM only after 14:00. RA: 1DTE when VIX > 25 or after 11:00.
  - V33: choose 0DTE vs 1DTE per trade.
- **Exits**
  - AE strategies 1-5: Ridge exit, efficiency ratchet, structural pivot, "prove it fast", quantile climax.
  - V33: k-sigma band take-profit, 12-20 min stall cut, runner trail.
  - V4 / V31 stops in ATR14d or R units; OR +20% / -12% / 12 min; SF 15-20 min time stop.
  - VP exits on VIX / VIX3M <= 0.90 or the forecast floor.
- **Sizing**
  - VP / V4 / V31 half-Kelly and outlay caps.
  - LM: Kelly 2p - 1; fractional Kelly c(2 - c); Baker-McHale shrink; correlated bets f / (1 + (N - 1) rho); CUSUM / SPRT edge-death alarms.
  - NL: $15 day stop vs CUSUM. CB: phi = (2/pi) arcsin(rho) for paired binaries.
  - V31: halve size at -15% from the high-water mark.
- **Method** (controls, pass gates, label definitions): AR §4, AE §3-4, VP Q5, V31, RA §2, OR §3-4, MT power walls. Not factors.
- **Engineering, DG §5**: point-in-time OI (D-1 only); AM vs PM SPX expiry clocks; SPY discrete-dividend spot adjustment; $ per point vs $ per 1% units; chain
  filters; the OPRA timestamp issue; the free OI sources list.

## 4. Excluded: not SPY
- Crypto (CB, NC, PC):
  - Polymarket 15-min BTC / ETH / SOL / XRP binaries, Chainlink TWAP settlement, fees, maker orders;
  - funding / Deribit / CME CF fixing hour boundaries; pre-window momentum "inverted by funding".
  - The only generic carry-over is "scheduled-flow clock boundaries". Its SPY analogues are N16, P17 and P21; the SPY form is not defined (VAGUE).
- Single-stock post-earnings 0-4 DTE trades on NVDA, TSLA, META and others (V32 Source 6).
- SPX / XSP routing (NI Idea 1): an instrument choice outside the SPY-only v1.

---

## 5. Candidates for the next scorecard: the 38 new free factors not yet tested as defined

All are FREE-NOW. None of the FREE-FROM-2018-11 new factors is untested (C55 was tested). VAGUE ones are marked: code them only after the definition is fixed.

**Daily (read at the prior close)**
1. C01 Z = ln VIX - ln 63-day median VIX (PARTLY).
2. C02 VIX spike start: VIX >= 18 and VIX / min of the prior 10 closes >= 1.25 (PARTLY).
3. C04 HAR components of log VIX: 5- and 22-day means minus ln M63 (NOT-TESTED).
4. C05 VIX change over 5 and 20 days (PARTLY; the 1-day +/-10% form was in cycle 32).
5. C06 Forecast 5-day VIX change, monthly-refit Ridge (IN-SCREEN-ONLY).
6. C07 Chance SPY is up in 5 sessions from the daily VIX / SPY model (IN-SCREEN-ONLY).
7. C08 VIX >= 20 and VIX / VIX3M >= 1 as a regime on its own (PARTLY).
8. C09 VIX at a 5-day (or 20-day) high while SPY is at a 5-day low (NOT-TESTED).
9. C10 VIX change residual after the SPY return and RV (NOT-TESTED; VAGUE).
10. C11 VIX settlement Wednesday dummy (NOT-TESTED).
11. C13 min(5-day return, 0) and max(5-day return, 0) (NOT-TESTED).
12. C14 252-day drawdown (NOT-TESTED).
13. C15 BULL / BEAR / TRANSITION label (NOT-TESTED).
14. C17 close vs 20-day SMA, side and distance in ATR14d (PARTLY).
15. C18 close vs 5-day SMA (PARTLY).
16. C19 lowest close of 10 days (PARTLY; 20-day tested).
17. C21 down close within 3 days of RSI2_sum >= 80 (NOT-TESTED).
18. C22 (close - 5-day EMA) / ATR14d; 5-day return z (NOT-TESTED).
19. C61 SPY's own move on the day into a large-company earnings evening (PARTLY).

**Multi-day and higher timeframe (5m to 1h)**
20. C25 prior 2-day high / low touch-and-close-back, alone (PARTLY).
21. C26 channel position over W (intraday dyadic windows; 2- and 3-day channels) (NOT-TESTED).
22. C27 exp(-distance of a sweep to the 2-day / 5-day extreme / ATR_5m) (NOT-TESTED).
23. C28 price above the 2-day range flag (NOT-TESTED).
24. C29 signed slope of 1h EMA(20) and 4h EMA(10) (IN-SCREEN-ONLY; slope window to be fixed: partly VAGUE).
25. C30 1h EMA(20) cross within 0.5 ATR14d of a 2-day / weekly level (NOT-TESTED).

**Intraday (1m to 15m)**
26. C31 OLS trend t-statistic and R² over dyadic windows (NOT-TESTED).
27. C32 moving-mean slope / sigma_t over W = 8..512 min (NOT-TESTED).
28. C33 (P - H_W) / (sigma_t sqrt(W)) and the mirror (NOT-TESTED).
29. C34 time since the window high minus time since the window low, / W (NOT-TESTED).
30. C35 zigzag higher-high / higher-low trend with U-scaled thresholds (IN-SCREEN-ONLY).
31. C36 local volatility units V_t, B_t, sigma_t (NOT-TESTED as inputs; mostly scales).
32. C37 Expected_Daily_Move x Clock_Factor scaling (NOT-TESTED; implied part on expiry days only).
33. C38 candle vector on rolling 1 / 5 / 15-minute bars (IN-SCREEN-ONLY).
34. C44 NEW0 (IN-SCREEN-ONLY; VAGUE here, formula held elsewhere).
35. C46 reclaim latency after a stop sweep (PARTLY).
36. C47 reclaim distance / R1 x reclaim volume / clock-minute median (NOT-TESTED).
37. C48 support / resistance kernel field (NOT-TESTED).
38. C51 minutes beyond the gamma break-even band since the open, with the gamma sign from daily GEX (NOT-TESTED).

Not on this list but worth noting for a later screen:
- FREE-FORWARD only: C50 Gamma^HP and C52 shadow gamma, from the OI recordings once there is enough history.
- The FREE-FORWARD forms of P32, N13 and the OI forms of T02 (DG).
- The 2022-23 free form of N14 (NI charm flow from signed 0DTE trades).
