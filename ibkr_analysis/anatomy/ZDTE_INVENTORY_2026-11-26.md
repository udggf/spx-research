# Same-day, next-day and intraday SPY / SPX: inventory of everything tested (26 Nov 2026)

Purpose: a new search must not repeat old work. This file lists the data, every test, what failed and why, what was real, and what
has never been tried.

How it was made: read-only. Nothing was run. Every number is copied from a RESULT section of the named file, from the project log
(`SPEC_2026-11-21_trade-anatomy-v1.md`) or from the saved notes. Back-test arithmetic, not advice.

Owner's limits used throughout: SPX / SPY options, account about US$5,000, long options and defined-risk spreads only, no margin,
no naked short option, no standing stock position. Same-day preferred; overnight or a few days is acceptable.

Words used:
- **crossed** = buy at the ask, sell at the bid. **mid** = the middle of bid and ask.
- **ATM / ITM / OTM** = at, in, out of the money. **bp** = 0.01%.
- **(AG)** = Antigravity's own search and report. I found no re-run by Claude in the folder. Treat as less checked.
- Verdicts: **pass**, **fail**, **lead not trusted**, **closed** (do not re-test), **measurement** (no money claim).
- Files are in `D:\0dte\ibkr_analysis\anatomy` unless a path is given. `two_tier\` means `D:\0dte\two_tier\` (the earlier
  project, 18-20 Nov; known here through the saved note `0dte-options-takeover`, its files were not opened).
- The owner's own reversal rule is confidential. It is named only as "the owner's reversal rule".

**Bottom line in four lines.**
1. About 75 test families. One pass on unseen data: Playbook B (a multi-day dip-buy in SHARES). Nothing same-day has passed.
2. Direction models stop near 0.55. The owner's bar is 0.60.
3. One-contract option structures lose to costs both ways: about $3.70 a single SPY option, $11-13 a four-leg SPY trade,
   $25-83 a four-leg SPX butterfly.
4. One sealed sample is left: 625 days of SPX last-hour quotes (2024 to Jul 2026). Everything else is used. New ideas are
   confirmed on forward paper only.

---

## 1. Data on hand

| Dataset | What it holds | Dates | Where | Status |
|---|---|---|---|---|
| SPY 1-minute bars (the panel) | SPY shares, open / high / low / close / volume, regular hours. No bid / ask | 2016-01-04 to 2023-12-29 | Laptop `D:\0dte\market_data\spy_1m_2016_2023_panel.parquet`. train2 `~/mm/in/` | USED by almost every test |
| SPY 1-minute bars, "the lockbox" | Same | 2024-01-02 to 2025-10-31 | Laptop `D:\0dte\ibkr_analysis\minute_matrix\lockbox_open_2024_25\` (use the file WITH volume) and `holdout_work_lockbox\panel_lockbox_2024_25.parquet` | USED. Was sealed. Opened once on 24 Nov for B, E and the close-drift model. Also spent on 19 Nov for the direction rebuild |
| SPY 1-minute bars, "Massive holdout" | Same | 2025-11-03 to 2026-07-09 | train2 `~/anatomy_holdout/`. Laptop `minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet` | USED. Was sealed. Opened once on 24 Nov for B and E |
| SPY same-day option quotes | Calls and puts expiring that day. 1-minute bid / ask (Databento OPRA). Only strikes within $2 of the day's range. 1,204 expiry days (Mon / Wed / Fri at first, every day from late 2022). One day missing (2021-10-01) | 2016-01-08 to 2023-12-29 | train2 `~/mm/in/opra_0dte/`. Laptop copy `rev0_mm\in\opra_0dte` | USED many times (rows 43-58). A row is the quote at the END of its minute |
| SPX same-day quotes, last hour, group A | SPXW calls and puts expiring that day. 1-minute bid / ask, 14:55 to 16:05 only. 5-point strikes within 40 points of the last hour's range. 1,356 expiry days | 2016 to 2023 | train2 `~/mm/in/spx_0dte_lasthour/a_2016_2023` | USED once (row 57) |
| SPX same-day quotes, last hour, group B | Same layout. 625 days | 2024-01 to 2026-07-09 | train2 `~/mm/in/spx_0dte_lasthour/b_2024_2026_sealed` | **SEALED.** Rule: never read. It opens ONCE, for ONE pre-registered SPX same-day question, on the owner's word. Limits: last hour only. The option prices are untouched, but SPY's own prices for those days have been seen |
| Owner's whole SPY option chain | Every strike and expiry, calls and puts, 1-minute bid / ask. 249 usable days. Plus SPY share quotes every second | 2025-11-03 to 2026-10-29 | Laptop `D:\0dte\databento\` (also three databases cut to 0 / 1 / 2 days to expiry). train2 `~/mm/in/owner_spy_chain_20251103_20261030/` | USED, not fresh. The old 0DTE bot was built and tested on it (its sealed nights 10 Jul to 29 Oct 2026 were spent on 18 Nov). Read again for row 65 |
| SPY option TRADE bars (free, Hugging Face) | 1-minute trade prices and volume for the SPY chain. No bid / ask | 2014 sample; 2016-2021 on train2 `~/spy_opts/`; 2022-2025 on the laptop `D:\0dte\market_data\hf_spy_options_*.parquet`; 0-5 day cuts in `D:\0dte\two_tier\` | Laptop and train2 | USED. 2018-23 heavily. 2024-25 used by Antigravity as its last test period (rows 52, 64). Never download the 2026 file |
| SPY end-of-day option quotes | Bid / ask and open interest by strike, one row a day | 2014 to 2025 | Laptop `D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet` | USED (dip-buy calls). Quote time is after 15:59, not exact |
| SPX closing quotes on dip-buy days | SPXW calls 0.955 to 1.035 x spot, 15:50-16:00, 700 days | 2014 to 2025 | Laptop `optB_out_v1\spx\spx_close_dipbuy.parquet`. train2 `~/spxopt/data` | USED |
| Minute quotes of the dip-buy trades' own calls | 85 contracts, 599 days, bid / ask each minute | 2016 to 2025 | Laptop `optB_out_v1\spy_intraday_calls_v2trades_v1.parquet` | USED |
| Small quote pulls for single studies | E nights (15:50-16:00 and next morning), B call days, 79 crisis Fridays | 2016 to 2026 | train2 `~/mm/in/opra_e_overnight`, `opra_b_calls`, `opra_crisis_fridays` | USED |
| Option order flow | 5-minute buyer / seller volume for SPY, QQQ, IWM (and AAPL, TSLA) options | 2015 to 2025-10-31 | Laptop `hf_gemini\options_flow_5m_universe_pre20251103.parquet` | USED to 2023; 2024-25 read once for the close-drift model |
| Dealer gamma and open interest (free) | SqueezeMetrics DIX / GEX daily from 2011; SPY open interest by strike | 2011 on | Laptop `hf_gemini\batch4\` | GEX used in the earlier project and Layer 1b. Open-interest gamma on same-day quotes: not used |
| Daily series | SPY daily from 1993 (Yahoo), dividends, VIX, VIX1D, VIX9D, VIX3M, VVIX, SKEW, Fed decision days 2016-2026, CPI and jobs dates 2018-2024 | 1993 to 2026 | Laptop `ext\spy_daily.csv`, `hf_gemini\cboe_*`. train2 `~/mm/in/long_hist/` | USED (pre-2016 daily data too). Note: 25 opens in 2016-17 of `spy_daily.csv` are copies of the prior close |
| Other 1-minute bars | QQQ, IWM, DIA, GLD, TLT, HYG, VIXY, ES futures; IWM same-day option trade bars 2022-24 | to 2025-10-31 | Laptop `hf_gemini\` | Partly used (as inputs and for overnight checks). IWM option bars unused |
| Minute input matrix | 1,000 layer inputs for every SPY minute | 2016 to 2023 | Laptop `D:\0dte\ibkr_analysis\minute_matrix\v1`. train2 `~/mm/out/full` | USED |
| Forward paper records | Daily cron jobs, no AI: `~/fwdB` (B and overnight), `~/fwdD`, `~/fwdF`, `~/fwdV`, `~/fwdQ` (real closing quotes of the paper calls), `~/fwd6040`, `~/fwdta`, `~/fwdmag7` | from Jul / Nov 2026 | train2 | FRESH and growing. The only new evidence |

**Not on hand (matters for a new search):**
- SPY same-day quotes for 2024 to Oct 2025.
- SPX intraday quotes before 14:55, for any year. SPX next-day or 2-day quotes.
- Anything for XSP (the one-tenth-size SPX option).
- Intraday VIX (`vix_1m_pre20251103.parquet` is empty).
- Cost guide from past pulls: 8 years of SPY same-day quotes cost about $1.43; the SPX last hour about $1.01; the whole SPX
  chain at the close was estimated at $132 and not bought. The owner runs or approves every paid pull.

---

## 2. Everything tested

One table. Bold lines mark a group. "2016-19 / 2020-23" means the two halves, in that order.

| Idea | Structure | Entry timing / signal | Exit | Data and years | Result, key numbers | Verdict | File |
|---|---|---|---|---|---|---|---|
| **GROUP 1: direction of SPY, models** | | | | | | | |
| 1. Old bot "System A", 200 inputs | Long same-day options | Model | Fixed | Owner's SPY quotes, Nov 2025-Jul 2026 | AUC 0.49 | closed | note `0dte-options-takeover` |
| 2. Old bot "System B", one-shot sealed test | Long SPY options | Model, 8 inputs | Fixed | 79 sealed nights, Jul-Oct 2026 | 61 trades, -14.0% a trade, 36% winners | fail, closed | `two_tier\sealed_test_sealed.log` |
| 3. Predictability map | SPY move only | 44 cells, 1 minute to 5 days | - | 2018-23 | Direction 0 of 44. Size IS predictable (VIX vs next-day move 0.43) | fail on direction | `two_tier\PREREG_2026-11-19_predictability-map.md` |
| 4. Direction models, 55 and 364 inputs | SPY move | 15 min, 60 min, daily | - | 2018-23 | 0 of 8 and 0 of 6. Ranking real within the day, traded edge under 1 bp | fail | `two_tier\PREREG_2026-11-19_direction-model.md`, `..._ensemble-direction.md` |
| 5. Direction rebuild, one shot on 2024-25 | SPY / MES | 15 min, 60 min | - | Train 2018-23, test 2024-25 | 15 min: ranking passes barely (t 2.28). Money: +0.84 bp before costs, -1.16 bp after | fail on money | `two_tier\PREREG_2026-11-19_direction-rebuild-2024-25.md` |
| 6. Direction batch (8 signals) and 16 "driver" tests (macro releases, earnings, rates, sectors) | Shares | Various | Various | 2016-25 | 0 of 8. 16 tests, 1 pass that failed on 2024-26 | closed | `two_tier\research\SPY_DIRECTION_DRIVERS_scoreboard.md` |
| 7. A100 search: 57 setups x 13,860 settings, plus a model filter | SPY shares, flat by the close | 15-minute and 1-hour setups | Stops, targets, clock | Choose 2016-19, confirm 2020-23 | 0 finalists. Best t 1.85 | fail | SPEC "A100 SEARCH v1 RESULT" |
| 8. Stage 1: model filter on playbooks B and E | Shares | Playbook signals | Playbook exits | 2016-23 | B positive on 7 of 7 paths but no better than keeping trades at random (46%) | fail | SPEC "Stage-1 filter RESULT" |
| 9. Stage 2: minute-by-minute model, 926 inputs | SPY shares | Every minute | Stop, target, clock | 2016-23 | 1 of 7 paths positive, t -2.76. AUC 0.67 on training data, 0.50 on new data | fail | SPEC "Stage 2 RESULT" |
| 10. Stage 3 fast gate: at triggers, at fixed times, with model-led confirmation | SPY direction | Triggers or clock | To the close | 2016-23 | AUC 0.531, 0.534, 0.520. Next-hour RANGE 0.81 | below 0.60, no money test | `PREREG_STAGE3_DRAFT_v1.md`, `PREREG_STAGE3_C1b_DRAFT_v1.md` |
| 11. Stage 3: option order flow added; cross-asset inputs added | SPY direction | Fixed times | To the close | 2016-23 | Flow lifts AUC to 0.549 / 0.554 (+0.015 / +0.020). Holds at other clock times, 7 of 8 years. Nothing on a 60-minute hold. Cross-asset +0.001 | real, small, below 0.60 | `PREREG_STAGE3_L3F_orderflow_v1.md`, `..._L3F_robustness_v1.md`, `..._L3G_crossasset_v1.md` |
| 12. Stage 4: six test rules (trend, VWAP fade, opening-range breakout, level reversal, flow, kit) and a chooser | SPY shares | Every 30 minutes | Fixed | 2016-23 | AUC 0.486, 0.466, 0.543, 0.532, 0.533, 0.529. Each loses 0.7-2.8 bp. 0 of 90 rule-by-condition cells profitable | fail, closed | `PREREG_STAGE4_strategy-menu-check_v1.md`, `PREREG_STAGE4_CMB_strategy-combination_v1.md` |
| 13. Stage 4: clean flow model; "stand aside" gate; AAPL / TSLA own flow; flow score on B / E trades | Direction | 8 clock times | To the close | 2016-23 | 0.536 / 0.548. Gate changes nothing. AAPL 0.54, TSLA 0.56. B 0.515, E 0.484 | fail | `PREREG_STAGE4_P2_...`, `_DALTON_...`, `_S1_...`, `_PBF_...` |
| 14. Stage 5 L5-M: the model picks side, hold and exit (92 versions) | SPY shares | Model | 5 intraday holds x 7 exits, plus multi-day | 2016-23 | 0 of 92 reach 0.60. Best is "to the close" 0.549 / 0.552. Its favourite, "long 3-5 days", is no better than holding | fail | `PREREG_STAGE5_L5M_*.md` |
| **GROUP 2: the layers 1-9, as far as they bear on intraday moves** | | | | | | | |
| 15. Layer 1 trend state | Measure | Swings on 5 timeframes | - | 2022-23 | A stable label. Says nothing about the NEXT hour (33-36% = guessing) | measurement | `PREREG_2026-11-21_layer1-measurement-quality.md` |
| 16. Layer 1 volatility; layer-by-layer check | Measure | - | - | 2016-23 | Next-hour range AUC 0.81. Direction 0.50-0.52 for every layer | real for size only | `DIAG_2026-11-23_layer-by-layer_v1.md` |
| 17. Layer 1b gamma regime (prior-day dealer gamma) | Measure | Late-day momentum, 30-minute follow-through, opening-range follow-through | - | 2022-25 | Not confirmed. Negative-gamma days: 14% in 2022-23, only 10 days in 2024-25. One group shows late-day REVERSAL in 2024-25 (t -2.26) | fail | SPEC "Layer 1b RESULT" |
| 18. Layer 2 levels against random prices; level memory | Measure | 23 kinds of level | 60 minutes | 2022-23 | No kind differs from random. Opening-range high / low BOUNCE 5-9 points less than random. First touches break 3.7 points more (t 2.8 / 3.0) | candidate, never confirmed | `PREREG_2026-11-21_layer2-level-behaviour.md` |
| 19. Layer 3 candles, volume, engulfing | 3-bar continuation | - | - | 2016-23 | Coin flip. Volume adds nothing | fail | `PREREG_2026-11-21_layer3b-candle-volume.md`, `..._engulfing.md` |
| 20. Late-day momentum (12 versions) | SPY shares | 15:30 | 15:59 | 2022-25 | No version reaches t 2.6. 2024-25: -0.19 bp a day | fail | `PREREG_2026-11-21_layer3-momentum.md` |
| 21. Published intraday trend rule (noise band + VWAP). Tested twice | SPY shares | Half-hour marks from 10:00 | Back inside band or VWAP; flat at the close | 2016-Jul 2026 | 2016-23 +5.1% a year, 5 of 8 years. 2024-26 +1.5% a year. Latest 8 months negative | fail (fading) | same; `PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md` |
| 22. Gap fade; VWAP trend; "volatility surprise" momentum | SPY shares | The open; every minute; 10:01 | Noon or close | 2022-25 | Gap fade t 0.3 in 2024-25. VWAP trend eaten by costs | fail | `PREREG_2026-11-21_layers4-5-8-batch.md` |
| 23. Layer 4 book setups: patterns in context, volume sequences, anchored-VWAP cross, Crabel opening-range breakout, upthrust / spring, pivots, 5 paper rules (third-Friday reversal, first-half-hour rule, weekday, ES 02:00-03:00 drift) | SPY shares | 15 minutes to daily | A few bars | Choose 2016-19, confirm 2020-23 | All fail. Breakout after a quiet day: +6.9 points (t 2.19), then +2.1 (t 0.67). ES overnight drift +0.6 bp, gone after one tick. Only pass: drift before the Fed (row 38) | fail | `LAYER4_RESULTS_FOR_OWNER.md`, `PREREG_2026-11-22_layer4A` to `4G` |
| 24. Layer 4 judged as identification (6 parts, about 500 items) | Measure | - | - | 2016-23 | About 63 items mark what they claim. All went into row 7. None made money | measurement | `LAYER4_IDENTIFICATION_PASSES_v1.md` |
| 25. Layers 5, 7, 8 judged as identification | Measure | Entry, stop and exit rules | - | 2016-23 | Waiting for confirmation finds real turns (71-76% vs 55%) but enters 1.66 ATR late. A stop at the signal candle stops out 73% of TRUE turns. "Not in profit after 10 minutes" ends a loser 63-68% vs 51%. A limit at the signal close fills 95-97% | measurement | `PREREG_2026-11-22_layer5-8-identification-v1.md`, `..._layer7-execution-identification-v1.md` |
| 26. Owner's reversal rule as a share trade | SPY shares | 15-minute signal | 30 minutes best | 2016-23 | 2016-19 every exit loses. 2020-23 +3.36 bp a trade (t 1.99), carried by 2020 | fail | `PREREG_2026-11-22_layer5-8-owner-rule.md` |
| 27. Daily book rules: Connors (9), Chan (4), calendar / VIX / Davey (8), 24 structural rules | Shares, 1-20 days | Daily | Book exits | 2016-23 | None beats SPY's normal drift. Closest: late-day fade overnight (became Playbook E); Fed drift +41.9 bp (t 1.75) | fail | `PREREG_2026-11-22_connors-alvarez-v1.md`, `..._chan-v1.md`, `..._round2-batchA-v1.md`, `..._v2-structural-swing.md` |
| **GROUP 3: playbooks, with the project's own letters** | | | | | | | |
| 28. Funnel playbooks A30 / A7 (put credit spreads, 25-45 and 5-10 days), B, C (breakout + trend), D (events), E | Credit spreads priced on trade bars; shares | Layer gates | 50% take, expiry | 2016-23 | 0 of 6. A7: t 8.12 in 2016-19, then -0.70. The regime gate removed edge on later years. A needs real quotes | fail | `PREREG_2026-11-22_v2-9layer-funnel.md` |
| 29. **Playbook B**: dip-buy in an uptrend (rule in section 4) | SPY shares | The close | First close above the 5-day average | 2016-23; sealed 2024-25; sealed Nov 2025-Jul 2026; 1994-2015 | 67 trades, 71-73% winners. Sealed: +0.88% a trade (16) and +0.55% (8), 75% winners both. 2008-15 +0.38%, not clear of zero | **PASS** on two unseen periods. Small sample | `PREREG_2026-11-22_v2-1-playbook-B_v1.md`, `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md` |
| 30. B: 49,679 settings, layers as gates, stops, sizing, EMA / candle filters, other funds | Shares | - | - | 1994-Jul 2026 | "The book values stay." QQQ and DIA positive, IWM not | closed | `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` |
| 31. **Playbook E**: late-day fade held overnight (rule in section 4) | SPY shares | 15:59 | Next 09:30 open | 2016-23; both sealed periods | +2.8 bp, then +34.0 bp a trade. Sealed 2024-25 +0.15% (marginal). Nov 2025-Jul 2026 -0.10% | FAIL on the second sealed period | `PREREG_2026-11-22_v2-1-playbook-E_v1.md` |
| 32. E only when prior VIX is 25 or more | Shares | - | - | Sealed periods | 8 trades, -0.34% without the 2 best; then 2 trades | not supported | lockbox file above |
| 33. Playbook F, below the 200-day average: rally fade short; dip-buy; follow a strong morning to 15:55 | Shares | - | - | 2016-23, check 2024-26 | +0.81% (25 trades, too few); +0.53% (33); -0.01% (163) | fail | `PREREG_2026-11-24_playbook-F-below-200-day_v1.md` |
| 34. Playbook G: turn of the month; VIX-spike bounce; **G3 overnight in an uptrend** | Shares | The close | G3: next open | same | Turn of month +0.36%, then +0.03%. VIX spike +0.31% / +0.47%. G3 +0.038% a night (1,616), then +0.061% (576) | G3 found (shares; gone at $0.05 a share of cost). Others no | `PREREG_2026-11-24_playbook-G-three-situations_v1.md` |
| 35. Playbook H2: overnight BELOW the 200-day average | Shares | The close | Next open | same | -0.005% a night (395) | fail | playbook H file |
| 36. Playbook I1 / I2: follow the day into the last half-hour (every day; only after a 1% move) | SPY shares | 15:30 | The close | 2016-23; 2024-26 | +0.003% and 0.000%. Since 2024: -0.028% a day, the close goes AGAINST the day | fail | `PREREG_2026-11-24_playbook-I-close-fed-gap-gold_v1.md` |
| 37. Playbook I4 (buy a 0.5% gap-down open in an uptrend) and I5 (gold overnight) | Shares / GLD | 09:31; close | Close; next open | same | -0.01% (159). Gold fails its test | fail | same |
| 38. Playbook I3: before the Fed | Shares | Close of the day before the decision | 13:55 on the day | 2016-23; 2024-26 | +0.18% a meeting (63), +0.12% (20). An older version: +44 bp vs +8 bp normal (t 2.14) | positive both periods, not proven (8 a year) | same; SPEC "Layer 4 E2" |
| 39. Playbook J: weak close in an uptrend. J1 close to next close; J2 next day session only | Shares | 15:50 price in the bottom fifth of the day's range | Next close | same | J1 +0.112% (251), then +0.279% (88); mostly the night G3 already holds. J2 +0.015% | J1 near miss; J2 fail | `PREREG_2026-11-24_playbook-J-weak-close_v1.md` |
| **GROUP 4: same-day (0DTE) options** (SPY quotes 2016-23 unless stated) | | | | | | | |
| 40. Owner's reversal rule, first option look | Long ATM call / put | 15-minute signal | 5 min; 20 min (+25% / -20%); 60 min (+50% / -25%) | Trade prints 2022-23, 196 signals | -$0.24 / +$1.39 / -$3.09 a contract. No better than shares | fail | `PREREG_2026-11-22_layer5-options-owner-v1.md` |
| 41. P1: does volatility knowledge find mispriced straddles? | Short or long ATM straddle | 10:00, 11:30, 13:00 | Expiry | Trade bars + haircut | AUC 0.497 (short), 0.525 (long). Short wins 60.6% but loses more when wrong | fail | `PREREG_STAGE4_P1_0dte-straddle_v1.md` |
| 42. L5-G: last-half-hour momentum by dealer gamma | SPY move | 15:30 | 15:58 | 2016-23 | Mechanism real (t 4.1; zero on dealer-long days). As a predictor 0.531 / 0.546 | not pass | `PREREG_STAGE4_L5G_gamma-last30_v1.md` |
| 43. L5-O v1: the model picks among 208 trade types | Long call / put at the money, 1 and 2 strikes out; straddle; strangle; $2 debit spreads; $2 credit spreads; $2 iron butterfly | Model, every 30 minutes | 15 / 30 / 60 / 120 min; +50% / -50% | Quotes 2016-23 | 80 types reach AUC 0.60; none makes money. Single options: -3.05% a trade (3,577 trades). Before costs +1.3%. Taking every trade: ATM -6% to -12%, OTM -12% to -21%, credit spreads -3.5% to -4.8%, butterfly -15% to -17% | no edge | `PREREG_STAGE5_L5O_options-model-chooses_v1.md` |
| 44. L5-O v3 (every minute, 970 inputs); v2 (every minute, 69 inputs) | Same | Every minute | Same | Same | v3 paused at 160 of 208, none pass. v2 never run | closed by the owner | `PREREG_STAGE5_L5O_v3_...`, `..._v2_every-minute.md` |
| 45. OPT-1: which indicator at which timeframe | ATM call / put | Model | 15-120 min; to 15:55 | Same | No improvement. The 69 inputs are best. Best timeframe 15 minutes. SPY direction to 15:55: 0.554. Call held to 15:55, best fifth: +18.9% before costs, +10.6% after [-1.9%, +22.9%], 5 of 8 years. Puts fail | no improvement; one lead (row 48) | `PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md` |
| 46. L5-O v4: "hold while it runs" | Single ATM call / put | Model, each minute | Model exit, 15:55 latest | Same | -1.72% a trade [-2.83%, -0.52%], 3,415 trades. The model exit is no better than 120 minutes or 15:55 | no edge | `PREREG_STAGE5_L5O_v4_hold-while-it-runs.md` |
| 47. Hold with the day's trend to 15:55 (descriptive) | ATM single | 10:00-14:00, strong move since the open | 15:55 | Same | With the trend +6.2% before costs, -1.1% after, 4 of 8 years. Against the trend -15.5%. Typical trade -52%; 19% at least double | descriptive, not money | row 43 file, DIAGNOSTIC 2 |
| 48. Close-drift model (CD) | SPY to 15:55; one ATM call a day | First model signal of the day (typically 10:03) | 15:55 | Built on 2016-23; sealed 2024-25 once | 2016-23: +9.6 bp [+2.9, +16.4], 57.6% right, 8 of 8 years; as a call about break-even. Sealed: +9.1 bp vs +0.3 bp, low end -16.6 bp, 72 signal days | FAIL, final | `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md` |
| 49. Strikes and "big day" follow-ups (X4, X5) | Calls from 3 strikes in to 3 strikes out | CD signal; big-move model | 15:55 | 2016-23 | 1 / 2 / 3 strikes out: -4% / -13% / -29%. $1-2 in the money: about +2%. The model lifts the big-move rate from 15% to 25%. Negative without each year's 2 best days | exploratory, not enough | row 45 file, EXPLORATION |
| 50. Playbook K1 / K2: sell premium | Short $2 iron butterfly | 10:00 | 15:55 | Quotes 2016-23 | Quiet uptrend days -$9.91 (529). Every day -$10.93 (1,196). Before costs +$1.52 / +$2.15. Costs $11-13. Plain straddle at mid: +4.2% to +4.5% of its price | fail | `PREREG_2026-11-24_playbook-K-selling-option-premium_v1.md` |
| 51. Stage 5 waves 1-2 (AG), 57 candidates | Short straddle / strangle; $2 and $1 credit spreads; lone short put / call with a stop; $2 debit spreads; single long | 10:00-14:00 clock with trend, VWAP, opening-range and flow gates | 15:55; stops; profit targets | Design 2016-21, test 2022-23 | Debit spreads and longs -$4 to -$17. Credit spreads -$1.15 to -$6.06 (mid +$2 to +$5). Straddles about zero after $8-12 costs. Best: short ATM put at 12:00 in an uptrend, +$10.13, then -$0.76; worst losses all on Fed days | fail. A lone short put is outside the owner's rules | `PREREG_STAGE5_0DTE_L1L9_SEARCH_v1.md` |
| 52. Stage 5 waves 3-4 (AG), about 2,000 candidates | Long call / put; $1-2 debit spreads; short put, call, straddle | Every indicator on 6 timeframes; the owner's reversal rule direct (234 versions) and as a veto; "option is rich / cheap" gate; no-Fed-day gate; high-VIX gate; noise-band and opening-range breakouts | Stops, 50% targets, 15:55 | Design 2016-21; test 2022-23 (quotes); 2024-25 (trade bars + modelled cost) | Reversal rule 0 of 234. Single indicators 0 of 234. Rich-premium short put at 14:45: +$10.21, +$15.52, then -$3.59. Opening-range break + trend + cheap option, LONG CALL: +$9.03, +$4.86, +$1.48 (-$4.59 without the 2 best; one day carries it). Four others fail 2022-23 | none promoted; one watchlist | `PREREG_STAGE5_WAVE3_MTF_REVERSAL_0DTE_v1.md`, `REPORT_ANTIGRAVITY_2026-11-24_stage5-0dte-L1L9-search_v1.md` |
| 53. MACD + KDJ rule, 6 versions | Long call ATM / 1 ITM, puts mirrored | 09:45-11:30, 1-minute trigger | Indicator target, invalidation, 30-minute stop, +25%, 14:30 | SPY 2016-Jul 2026; quotes 2016-23 | SPY's own move about 0 (0-2 cents in 7-18 minutes). Options -2.1% to -5.7% a trade, every version and period | fail, closed | `PREREG_2026-11-24_0dte-macd-kdj_v1.md` |
| 54. Owner's reversal rule on real quotes, 36 cells | Long call / put, ATM and 1 ITM | 15-minute bar closes 09:45-15:15; 3 rule versions; then calls only in an uptrend | Back to the middle; 30 minutes; 15:55 | Quotes 2016-23 | First 18 cells all negative (-0.4% to -25.6%). Primary -30.7% / -6.5%. Negative before costs too. Puts -31.5%, calls +4.3%. Calls in an uptrend -19.0% / +16.3% | FAIL, closed | `PREREG_2026-11-25_reversal-0dte-quotes_v1.md` |
| 55. Structural diagnostics of row 54 (25 Nov) | Single ATM, 1 ITM, 1 OTM; $1 / $2 / $3 debit spreads | Same signals | +5 minutes to 16:00 | Same | Mid: +0.3% at 5 minutes, negative after. Crossed: -5.0% at 5 min, -9.0% at 30 min, -35.4% at 15:55. 87% of trades were above cost at some minute. Debit spreads -12% to -21%. Tighter spreads after Nov 2022 changed nothing | measurement: no signal edge. Stays closed | `PREREG_2026-11-25_structural-diagnostics_v1.md` |
| 56. 0DTE price map, 27 cells + about 400 conditional cells | Long straddle; short and long $2 (and $1) iron butterfly | 09:35, 10:00, 10:30, 11:00, 12:00, 13:00, 14:00, 15:00, 15:30 | Held to the close, settled the SPX way | Quotes 2016-23 | Long straddle -$13 to -$18 a unit at EVERY hour. Long butterfly negative at every hour. Short butterfly about zero 11:00-14:00; 15:00 +$6.19, 15:30 +$4.09 | 15:00 / 15:30: **lead not trusted** (SPY options keep $0.16-0.33 of value at the bell). Rest fail | `PREREG_2026-11-25_0dte-price-map_v1.md` |
| 57. SPX last-hour test | Short 20-point iron butterfly. Shown beside it: 10 and 30 points, long straddle, long butterfly | 15:00, 15:30 (15:45 shown) | Official SPX close | SPXW quotes 2016-23, 1,356 days | 15:00 -$24.9 a butterfly (2 of 8 years). 15:30 -$45.7 (1 of 8). At mid +$18.7 / -$2.1. Nothing positive at the full spread | FAIL, lead closed | `PREREG_2026-11-25_spx-0dte-lasthour_v1.md` |
| 58. "What changed in 2020" and the option-price regime filter (recent realised volatility against VIX) | ATM call 10:00 to 15:55; dip-buy calls; reversal calls | "Cheap" vs "dear" days | - | 2016-23; 2014-25 | Same-day ATM call lost in EVERY year (-1.9% to -21.5%). The straddle was priced above the move in 7 of 8 years. Cheap vs dear separates 0 of 5 cells | not confirmed, closed | `PREREG_2026-11-25_what-changed-2020-calls_v1.md` |
| 59. Earlier project: gamma regime as a trade | Long straddle on short-gamma days; $3 iron butterfly on long-gamma days; 56 fixed structures (straddle, strangle, butterfly, condor; 0 / 1 / 2 / 3 / 5 days) | Pre-open dealer gamma | Same day, take-profit, expiry | Trade bars 2018-23 | Step 1 PASS: short-gamma days move 23-28% more than VIX implies (t 10-12; only +8% in 2022-23). As trades: straddle -$9, butterfly +$0.12, 0 of 56 pass | fail as a trade | `two_tier\PREREG_2026-11-19_gex-layer1-volatility.md`, `..._gex-structure-search.md` |
| 60. Earlier project: move size vs straddle price; 182-input score; an earlier reversal scorecard | Straddles, butterflies | Includes a straddle at 13:55 on Fed days | The close | Trade bars 2018-23 | 0 of 4 (Fed-day straddle leaned positive in 2022-23, t 1.9). Buyers lose in every tenth of the score. Straddle held to the close loses 5% (10:00), 11% (13:55), 17% (15:00) before costs. The reversal scorecard worked 2018-20 and reversed 2021-23 | fail | `two_tier\PREREG_2026-11-19_layer1-size-vs-straddle.md` |
| **GROUP 5: next-day, overnight and multi-day options** | | | | | | | |
| 61. Buying single calls / puts, 1-5 days to expiry | Long single | - | 1-7 days | Trade bars 2018-23 | 0 of 10 slices survive $0.05 of slippage | closed, no variants | `two_tier\PREREG_2026-11-18_single-leg-slippage-gate.md` |
| 62. Decay by expiry (descriptive) | ATM straddle | 10:00 | Expiry; 1 day | 2018-23 | Held to expiry loses 7.9% at 0 days, 0.7-4.4% at 1-5 days. A 1-day hold loses 1-3% at any expiry from 1 to 10 days | measurement | `two_tier\ml\decay_1to5.log`, `decay_1to10.log` |
| 63. Rebalancing signal; expiry overnight; Fed press-conference reversal; expiry Friday | 1-2 day ATM option; shares | 15:55 | Next 15:55 | 2016-23 | Option -$0.29 a trade (836). The wrong side loses $21.70: the direction is worth about $21, equal to decay plus costs. Thursday 15:55 to Friday 09:35: t -0.28 | fail | `two_tier\PREREG_2026-11-19_layer1-batch3-events-rebalancing.md` |
| 64. Stage 6 (AG): next-day-expiry search, 1,090 candidates | Overnight short straddle / put / call / $2 credit spread; overnight long call / put / $2 debit spread; reversal rule on next-day options; same-day trades in next-day options | 15:45-15:55; intraday; opening-range breakout | Next 09:35, 10:00, 11:00 or close | Trade bars + modelled cost. Design 2022-23, test 2024-25 | Weekend short straddle (Fri 15:50 to Mon 15:50): +$82.03, then +$12.98 (-$2.25 without the 2 best); on real quotes of 2016-21 crisis Fridays -$65.18. Breakout long call +$15.61, then -$2.91. Overnight short call +$13.52, then -$7.23. Reversal rule 0 of 132 | fail. The weekend straddle is a naked short | `PREREG_STAGE6_1DTE_L1L9_MTF_SEARCH_v1.md` |
| 65. Expiration-evening test (from Augen's book) | Short $2 / $5 iron butterfly on next-day options | 15:55 | Next 09:31, 09:35, 10:00 | Owner's SPY chain, 244 nights, Nov 2025-Oct 2026 | -$13.21 a butterfly, 11% winners, 0 of 12 months. At mid +$0.51. The straddle is a typical 10.4% cheaper next morning: the decay is real and already in the price | FAIL, closed | `PREREG_2026-11-25_augen-overnight-fly_v1.md` |
| 66. K3: sell premium overnight, every night | Iron butterfly, wing = straddle price | 15:55 | Next 09:45 | - | Never run. Published premium $2.50-4 against costs $11-13 | not run (row 65 tested its near twin) | Playbook K file |
| 67. Playbook E with OTM options on high-VIX nights, 50 cells | Long call / put 1-3% out | 15:59 on E nights | Next 09:31 or 15:59 | Quotes 2016-23; then 2024-26 | 2016-23: mean +148%, typical -45%, 98% of the money from 2020. 2024-26: -0.73 of premium, 0 of 7 paid 3 x | FAIL | `PREREG_2026-11-24_E-highVIX-options-study_v1.md` |
| 68. Weekend tail options; crisis Fridays | Long 1% OTM option against the day's move | 15:59 before a weekend, VIX 25 or more | Next session 15:59 | Quotes 2016-26 (79 nights); model 1993-2014 | 12 known nights +1.36. VIX 20-25 check: 6 of 6 lost. 61 unseen nights: -0.57 of premium, 0 of 8 years | FAIL, closed | `PREREG_2026-11-24_E-weekend-tail-options_v1.md`, `..._crisis-friday-options_v1.md` |
| 69. Playbook B with 3-week calls | Long call at the money, 1% and 2% in | B's entry | B's exit | Quotes 2016-26 | 1% in: +2.5% a trade [-7.4, +11.8] in 2016-23; +18.3% in 2024-25; +2.4% after. Calls earn less than the same exposure in shares | fails the money gate | `PREREG_2026-11-24_B-calls_v1.md` |
| 70. Dip-buy calls programme: which call, option stops and targets, call spreads, short puts, deep ITM, far OTM, rolling 1-day calls, exit models, sizing, a 96,480-setting grid | Long call (main); 1% debit spread; put credit spread; deep ITM call | The close | First close above the 5-day average, or 5 days | End-of-day quotes 2014-25; minute quotes of 85 trades | Calls lost 2014-19, won 2020-25. "v2.0": 100 trades, 64% winners, +26.2% a trade (in-sample). Debit spread +4.5% (+15% at mid). Option stops / targets: 1 of 20. Three exit models lose. Rolling 1-day calls much worse. Deep ITM main cell fails | on forward paper, not confirmed | `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` (Parts AD-BI), `STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`, `PREREG_2026-11-26_forward-paper-v20_v1.md` |
| 71. Fear dip (2-day RSI dip and VIX 30 or more) | Long call 5% OTM, 30+ days | The close | 5 trading days | Quotes 2014-25; model 1994-2013 | 20 trades, 75% winners, +51% a trade. Shares on 53 older trades: +1.67%, 72% winners. A VIX 25 version loses (not smooth) | best candidate; forward paper; about 1.7 trades a year | `STRATEGY_2026-11-25_fear-dip-calls_v1.md` |
| 72. Below the 200-day average with options, 4 rules | 1-week ATM call / put; 3-week ITM put | Calm dip; rally fade | Days | 1994-2015 estimate; quotes 2014-25 | The rally-fade DIRECTION holds (73 trades, 70% winners, +0.64% short). The 1-week put still loses about 9.6% | fail | row 70 file, Parts BF-BH |
| 73. Call plus put credit spread on fear dips (McMillan) | Long call + put credit spread | - | - | 2014-25 | +20.6% against +46.6% for the lone call, per dollar at risk | not a lead | row 70 file, Part BI; `book_skills\SYNTHESIS.md` |

Not covered here (other markets): single stocks and the "Mag 7" earnings tests, MES futures, KOSPI, Nikkei, crypto. See the saved
note `0dte-options-takeover` and `D:\0dte\mag7`, `D:\0dte\mes`.

---

## 3. What the failures have in common (my reading, not a result)

**a. Three different kinds of failure. They need different cures.**

1. **No move behind the signal.** The trade is flat or negative before any cost.
   - Owner's reversal rule: mid +0.3% at 5 minutes, then negative at every hold (row 55).
   - MACD + KDJ: SPY moves 0-2 cents in 7-18 minutes (row 53).
   - Direction models: 0.53-0.55 (rows 9-14).
   - Cheaper execution cannot fix these.
2. **A real move, too small for the option.** The effect exists in SPY and is about the size of the premium's decay plus the spread.
   - Close-drift: +9.6 bp to 15:55 is about break-even as one ATM call (row 48).
   - Rebalancing signal: direction worth about $21 a contract, equal to decay + costs (row 63).
   - Dip-buy first night: about +1.6% to +2.3% of premium against about 1.1% of cost plus a night of decay.
   - An ATM same-day option with 4 hours left needs about a 3 bp move to pay 15 minutes of decay and the spread (Natenberg check
     in the SPEC).
3. **A premium at the middle price that the structure's costs eat.**
   - Short $2 iron butterfly, 10:00: +$1.52 to +$2.15 before costs, $11-13 of costs (row 50).
   - Next-day butterfly overnight: +$0.51 at mid, -$13.21 crossed (row 65).
   - SPX 20-point butterfly at 15:00: +$18.7 at mid, -$24.9 crossed (row 57).

**b. How much of each loss is the bid-ask spread.**

| Test | Before costs | After costs | Share of the loss that is cost |
|---|---|---|---|
| L5-O v1 single options (model's picks) | +1.3% of premium | -3.05% | All of it. Spread 2.5 points, commission 1.8 points; $3.71 a contract |
| Short $2 butterfly, SPY, 10:00 | +$1.52 to +$2.15 | -$9.91 to -$10.93 | All of it. Costs are 6-8 times the premium |
| Short 20-point butterfly, SPX, 15:00 | +$18.7 | -$24.9 | All of it. The four-leg spread alone is $20-78 by year |
| Next-day butterfly, overnight | +$0.51 | -$13.21 | All of it (about $8 of spread, $5.60 of fees) |
| Short ATM put at 12:00 (AG) | +$13.68, later +$2.80 | +$10.13, later -$0.76 | Cost fixed at $3.55. The edge shrank under it |
| Owner's reversal rule, 5-minute hold | +0.3% | -5.0% | All of it |
| Owner's reversal rule, held to 15:55 | -28.7% | -35.4% | About a fifth. The rest is decay with no move |
| Long straddle, any hour | -$11 to -$16 | -$13 to -$18 | Little. The straddle is simply priced above the move |
| Dip-buy calls (multi-day) | direction +83 | net +26 | Friction only 5 points. Time decay takes 42 |

- A single SPY same-day option costs about 4.3% of its price round trip on the model's picks: about 6% at the money on average,
  12-17% out of the money, 9% after 14:00.
- Every extra leg pays the spread again. A debit spread roughly doubled the loss of the single option on the same entries (row 55).

**c. Volatility is predictable, and the price already holds it.** The layers call the next hour's range at 0.81. They cannot tell
which straddle is mispriced (0.497 / 0.525, row 41). A high score on a "win after costs" label mostly ranks volatility and time of
day (row 43).

**d. Buying same-day volatility loses on its own.** Long straddles lost at every hour. A same-day ATM call lost in every year
2016-23. The straddle was priced above the move in 7 of 8 years.

**e. Edges fade with time.** Design years look good, later years do not.
- Short-premium mid edge in uptrends: +$8.56 (2016-23), +$0.89 (2024-25) (AG).
- Last-half-hour momentum: real in 2016-23, reversed since 2024.
- The published intraday trend rule: +5.1% a year, then +1.5%, then negative.

**f. A few days carry the result.** Most "positive" option cells turn negative without each year's 2 best days (rows 49, 52, 67).

**g. The period decides the sign for calls.** Calls lose in 2016-19 and win in 2020-23 in every subset (rows 54, 70). Puts lose
almost everywhere in this rising sample.

**h. Exits do not create an edge.** Option stops and targets, model exits and "hold while it runs" were never better than a fixed
time or 15:55 (rows 46, 55, 70). Stops on the signal candle remove most true turns (row 25).

**i. Regime gates help the design years and hurt the later ones** (rows 28, 30).

**j. Data traps that produced false leads.**
- SPY-priced options settled the SPX way (row 56). SPY options trade to 16:15 and keep value at the bell.
- Trade bars with a modelled cost instead of quotes (rows 28, 52, 64).
- A look-ahead input once made a test "pass" (SPEC, Layer 5/8 Test F).

---

## 4. Effects that WERE real (raw material)

Sizes are as measured. "Real" means seen in the underlying or in mid prices in more than one period. None is tradable as tested.

**In the size of moves**
1. **Move size is predictable.** Next-hour range AUC 0.81. By prior VIX the typical 60-minute move was 12 bp (VIX under 15), 20 bp
   (15-20), 25 bp (20-25), 37 bp (over 25). VIX against the next day's move: 0.43.
2. **Dealer gamma and move size.** On pre-open short-gamma days SPY moved 23-28% more than VIX implied (t 10-12, 6 of 6 years).
   Only +8% in 2022-23. Negative-gamma days are now rare.
3. **A day-type signal finds big up days.** Close-drift signal days were big up days 14.5% of the time against 5.4% (2016-23), and
   15.3% against 3.6% on the sealed 2024-25 data. SPY to 15:55: +9.6 bp, then +9.1 bp (the second not clear of zero).
4. **A "big move" model.** It lifts the rate of "move to 15:55 bigger than the straddle price" from about 15% to about 25%
   (AUC 0.577, 8 of 8 years).

**In direction, intraday**
5. **Option order flow tells a little about the move into the close.** AUC +0.015 to +0.023, 7 of 8 years. Not for a 60-minute
   hold. Every flow test loses in 2016.
6. **With the trend beats against the trend.** ATM options held to 15:55 after a strong move since the open: +6.2% with the move,
   -15.5% against it, before costs. About 21 points apart.
7. **The last half-hour.** In 2016-23 about 4% of the day's move carried into the last 28 minutes, and not on dealer-long days.
   Since 2024 the last half-hour goes AGAINST the day: -0.028% a day on 625 days (about 3 standard errors).
8. **Opening-range levels break and run.** They bounce 5-9 points less often than random prices, in both 2022 and 2023. First
   touches of real levels break 3.7 points more often.
9. **Opening-range break + trend + a cheap option, long call (AG).** Positive at mid in all three eras: +$12.71, +$8.23, +$5.05 a
   contract. After about $3.57 of cost: +$9.03, +$4.86, +$1.48, and negative without the 2 best in 2024-25.
10. **The owner's reversal rule marks real 15-minute turns.** 51-61% against a 24% base, 8 of 8 years. But the true extreme is
    0.77-0.84 ATR further on and comes 1-3 bars later in about 68% of hits. Calls after bottom signals are flat at mid for
    30 minutes. Fading tops with puts is the worst part.
11. **The 10-minute clock.** A trade not in profit after 10 minutes ends a loser 63-68% of the time, against 51%.
12. **Where indicators say anything.** Direction readings reach 0.54-0.56 in the high-VIX third and after a fresh 1-hour downturn;
    about 0.50 in calm markets. 15 minutes is the best timeframe. Time of day makes no difference.

**In option prices**
13. **The day-session premium at mid.** A straddle sold at 10:00 and bought back at 15:55, at mid: +4.2% to +4.9% of its price.
    A defined-risk butterfly keeps only $1.50-2.15 of it.
14. **SPX late-day premium at mid.** The 15:00 short 20-point butterfly earns +$18.7 before the spread. At 15:59 an SPX ATM
    straddle is only 0.35 points above its payoff (SPY: 2.1 to 3.3 points). 2022 and 2023 were the only positive years crossed.
15. **Overnight decay is real and priced.** The next-day ATM straddle is a typical 10.4% cheaper by 09:35. Fridays no different.
16. **Decay per day falls fast with time to expiry.** A straddle held to expiry loses 7.9% at 0 days and 0.7-4.4% at 1-5 days.
17. **Weekend premium in next-day straddles (AG, trade bars).** +$82 a straddle in 2022-23, +$13 in 2024-25. A naked short, and
    it lost on crisis Fridays of 2016-21.

**Overnight and multi-day (the only place money showed up)**
18. **Playbook B, the rule.** At the close: the 2-day RSI of today plus yesterday is under 35, and SPY's adjusted close is above
    its 200-day average. Buy at the close. Sell at the close of the first day above the 5-day average. No stop.
    - 2016-19 +0.23% a trade, 2020-23 +0.52% (67 trades, 71-73% winners). About nine trades a year, in the market 10-11% of days.
    - Sealed 2024-25: 16 trades, 75% winners, +0.88% (+0.68% without the 2 best).
    - Sealed Nov 2025-Jul 2026: 8 trades, 75%, +0.55% (+0.34%).
    - 1994-2015: 173 trades, 76%, +0.58%. After publication (2008-15): +0.38%, low end -0.07%.
    - The gain is OVERNIGHT. The day session after a signal: +0.036% (2016-23), -0.229% (2024-26).
    - As 3-week calls it fails the money gate (row 69). Calls are a capital-saving form that gives up 25-80% of the share profit.
19. **Playbook E, the rule.** At 15:59: if the 15:50 to 15:59 move is more than 1.5 times its usual size (60 sessions), take the
    other side at the close and exit at the next 09:30 open.
    - 2016-19 +2.8 bp over drift (110 trades, 46% winners). 2020-23 +34.0 bp (128 trades, 54%).
    - Without the three March 2020 nights: +14.7 bp. Without Brexit night 2016-19 is +0.3 bp.
    - By prior VIX in 2016-23: 30 or more: 32 trades, 69% winners, +1.11%. 25-30: +0.27%. Under 20: about zero.
    - Sealed 2024-25: 54 trades, +0.15% (2024 +9.8%, 2025 -1.8%). Sealed 2025-26: 16 trades, -0.10%. It has not held up.
20. **Overnight in an uptrend (G3).** Buy the close, sell the next open, only above the 200-day average: +0.038% a night
    (2016-23), +0.061% (2024-26), 57-61% winners. QQQ +0.055% / +0.122%. After a weak close about 2.5 times an ordinary night
    (+0.094% / +0.178%, seen after the fact). Below the average: nothing. Gone at $0.05 a share of cost.
21. **Weak close in an uptrend (J1).** +0.112% (251 trades), then +0.279% (88). Mostly the same night as G3.
22. **Before the Fed.** Close of the prior day to 13:55: +0.18% (63 meetings), +0.12% (20). Too few to prove. Fed afternoons are
    also where short-premium trades took their worst losses (row 51).
23. **Fear dips.** RSI dip with VIX 30 or more: SPY +2.62% in 5 days (19 trades 2014-25); shares +1.67% at 72% winners on
    53 older trades. As a 5% OTM call: about +47% to +51% a trade, 75% winners. Direction earned 89 points of premium, decay took 25.
24. **Rally fade below the 200-day average.** 73 trades, 70% winners, +0.64% short (1994-2015). The move is about the size of a
    put's premium.
25. **Bear-market exception (AG).** Its same-day signals were strongest below the 200-day average, 5-15 a crisis year. Too few
    to test.

---

## 5. Gaps: what has NOT been tested

"Partly" names the part that was done. Data column: what is on hand for it.

| Group | Gap | Status | Data on hand |
|---|---|---|---|
| Structure | Long option chosen by DELTA (for example 0.25, 0.40, 0.60, 0.80) | Partly: strikes by dollar distance only (ATM, 1-3 strikes in or out). Deep ITM (0.83 delta) only on multi-day dip-buys | SPY quotes within $2 only: deep or far strikes are not in the 2016-23 file |
| Structure | Debit spread held to cash settlement | Partly: $2 debit spreads for 15-120 minutes (row 43), to 15:55 on breakout / flow signals (row 51), $1-3 on reversal entries (row 55). Never on SPX, never to settlement, never on a signal with a real move | SPX: last hour only |
| Structure | Defined-risk credit spread, late in the day when the option is rich | Partly: $2 and $1 credit spreads at 10:00-14:00 (row 51). The only short-premium idea that held 8 of 8 years (short put at 14:45) was tested naked, never as a spread | SPY quotes 2016-23; SPX last hour |
| Structure | Iron condor, short strikes away from the money | Partly: earlier project on trade bars (row 59). Never on quotes | SPY file too narrow; needs a pull |
| Structure | Butterfly placed AWAY from the money as a cheap direction bet | Never. Only at-the-money butterflies | Needs wider strikes |
| Structure | Broken-wing butterfly | Never | Same |
| Structure | Calendar or diagonal between same-day and next-day expiry | Never | Owner's SPY chain Nov 2025-Oct 2026 only (used year) |
| Structure | Ratio with defined risk; backspread | Never | Same |
| Structure | Long strangle or straddle only on chosen days (event, short gamma, cheap option) | Partly: every-day straddle at 9 hours; gamma days and Fed 13:55 on trade bars only | SPY quotes 2016-23 |
| Structure | Scaling out, selling the next strike against a winner, rolling up, on same-day trades | Never (only on multi-day calls, as an observation) | On hand |
| Execution | Limit orders at or near the middle price, with a fill model | Never. Every test crosses the full spread; mid and half-way are shown as sensitivity only. Several structures are positive at mid | No trade-through data in the 1-minute quotes; owner's SPY 1-second quotes exist for one year |
| Timing | Pre-open: buy at the close, sell at the next open, with LONG options or debit spreads, in the direction of the overnight drift | Never on quotes. Only arithmetic for the dip-buy's first night (about break-even). The SHORT side was tested (rows 64, 65) | Owner's chain, one year. E-night and B-day pulls |
| Timing | First minutes, 09:30-09:45 | Partly: price map at 09:35; reversal rule's 09:45 bucket (59 trades). Never a first-15-minutes breakout with options | SPY quotes 2016-23 |
| Timing | Around the 14:00 Fed release and the 14:30 press conference | Partly: Fed days split out in the price map (56 days, descriptive); a 13:55 straddle on trade bars (t 1.9); shares before the Fed. Never on quotes as its own test | SPY quotes 2016-23; SPX from 14:55 only |
| Timing | Last 30 minutes with LONG options or debit spreads | Partly: short butterflies at 15:30 / 15:45; share rules. The post-2024 "close goes against the day" was never tried with options | SPX last hour group A (used) and group B (sealed) |
| Timing | Last 10 minutes | Never | 1-minute quotes are coarse for it |
| Timing | Weekend holds with defined risk | Partly: tail options on crisis Fridays (fail); weekend short straddle on trade bars (naked) | Crisis-Friday pull; owner's chain |
| Conditioning | Gap size at the open | Partly: share rules only (gap fade, gap-down in an uptrend: fail) | On hand |
| Conditioning | Prior-day range (narrow or wide day, inside day) | Partly: as share identification (fails; a quiet day is followed by a quiet day). Never with options | On hand |
| Conditioning | VIX level | Partly: thirds and bands, descriptive; a VIX 18+ short-put gate (fail) | On hand |
| Conditioning | VIX CHANGE on the day, or VIX1D against the straddle price | Never as a same-day option test. A realised / VIX "cheap vs dear" filter failed (row 58) and is closed | Daily VIX family; no intraday VIX |
| Conditioning | Day of week | Partly: weekday split shown in the price map; a Wed-Fri lean in shares (one period only) | On hand |
| Conditioning | CPI and jobs-report mornings | Partly: shares only (fail). Never with options | Dates 2018-2024 on hand |
| Conditioning | Expiry type (monthly third Friday, quarter end, month end) | Partly: shares only (third-Friday reversal, expiry week: fail). Never for option structures. Month-end closes hurt one short-premium test | On hand |
| Conditioning | True open-interest dealer gamma on same-day quotes | Partly: free proxy and prior-day GEX; trade bars | GEX and open-interest files unused |
| Conditioning | A big-day or trend-day detector paired with a convex structure | Partly: single calls only (row 49) | On hand |
| Conditioning | Below the 200-day average, same-day | Partly: descriptive; too few days since 2024 | - |
| Underlying | SPX on its own quotes, any time before 14:55, any long structure | Never. Only the last-hour short butterfly (row 57) | Needs a pull |
| Underlying | XSP (one-tenth of SPX, cash-settled) | Never | None |
| Underlying | QQQ / IWM same-day options | Never | IWM trade bars only |
| Expiry | Next-day expiry on real quotes | Partly: Stage 6 on trade bars; one year of overnight butterflies on quotes | Owner's chain (used year) |
| Expiry | 2 days to expiry | Never as its own test (expiry 2 was one arm of the gamma search on trade bars) | Owner's chain; `databento-2dte.db` |
| Expiry | Intraday signals traded in 3-14 day options | Never (AG's own recommendation). Single 1-5 day buying failed a slippage gate and is closed | Trade bars; end-of-day quotes |

Size note (my arithmetic): one ATM SPX same-day option is about ten times SPY's average ask of $0.79, so about $790, or about 16%
of a $5,000 account for ONE contract. That is why XSP and spreads matter for this account.

---

## 6. Rules a new test must obey

**Before the run**
1. **Write it down first.** A file `PREREG_<date>_<name>_v1.md`, with the clock time, BEFORE any result. It states: what is
   already known, the data, the exact trade, fills, costs, the pass rule, and how many tries it adds to the count.
2. **Name the primary cell in advance.** The best cell of a table is never the reading. Every cell tried is counted.
3. **No tuning after results.** Any change is a new numbered test. Amendments are allowed only before a result exists.
4. **State the expected strength.** If the test cannot reach its own bar even when the effect is real, do not run it as pass / fail.
5. **Check the earlier lists first:** this file, `research\books\BOOKS_INDEX.md`, and the SPEC's "v2 STRUCTURAL SLEEVES RESULT".

**Fills and costs**
6. **Cross the spread.** Buy at the ask, sell at the bid, every leg, every time. Mid and half-way prices are shown beside it only.
7. **One minute of delay.** Decide at a bar's close; fill at the quote stamped one minute later. Check what a stamp means in each
   file first (the SPY file stamps the END of the minute).
8. **Commission:** $0.70 a contract a leg on SPY; $1.30 a contract a leg on SPX.
9. **Bad or missing quote:** skip and count it. Never fill from an old quote.
10. **Never settle SPY-priced same-day options at intrinsic value.** Close them at the 15:55 quotes, or use SPX's own quotes.
    SPX settles on the official close.
11. **Strikes must exist without hindsight.** The SPY file holds only strikes within $2 of the day's range.

**Judging**
12. **The usual pass rule:** above zero in BOTH 2016-19 and 2020-23; the low end of a day-block bootstrap above zero, tightened
    for the number of cells (99.8% for 27 cells); at least 6 of 8 years positive; still above zero without each year's 2 best
    days; enough trades (300 days for a clock rule, 30 a half for a signal).
13. **Money beside every score.** Add a placebo or random-entry control.
14. **The 0.60 gate.** A pure direction model, or a score that ranks a playbook's trades, needs out-of-sample AUC of 0.60 before
    any full money replay. For OPTION trades the gate is money: the best fifth above zero before costs, interval above zero,
    6 of 8 years, and the same after costs.
15. **A "lead"** is a cell that meets the whole pre-set rule on used data. It earns forward paper, nothing more. A lead explained
    away by a later check is "not trusted" and goes nowhere.
16. **"Found"** (playbook rule): passes the test, stays above zero after allowing for every rule tried, and the later period is
    also clear of zero.

**Sealed data**
17. **One shot.** Opened once, on the owner's explicit word, with the scorer tested on seen data first. The result is final.
18. **What is left:** SPX last-hour group B (625 days). One pre-registered SPX same-day question. Last hour only.
19. **Forward paper is the only other confirmation.** Rules and review counts fixed in advance; cron jobs on train2, no AI.

**Scope and conduct**
20. Options only. No "hold SPY" ideas, no margin, no naked short option. SPX for same-day work. Report risk as a share of a
    $5,000 account and say when one contract does not fit.
21. Keep every rule inside the layer 1-9 structure. Use a layer as a gate only where it has shown it separates that rule's trades.
22. Apply the optimisation-study defaults: the 69 inputs; 15 minutes first; calls before puts; at or just in the money, not out;
    longer holds cover costs; time of day does not matter.
23. The owner's reversal rule stays on the laptop. Never copy it to train2 or describe it.
24. Downloads and heavy runs go on train2. Paid data needs the owner's OK on the dollar amount; free estimate first.
25. SPY minute bars are not dividend-adjusted. Cut data at load and run a look-ahead check.

**Closed: do not re-test**
- The owner's reversal rule as a same-day option trade (36 cells), and MACD / KDJ timing variants.
- Late-day momentum, the published intraday trend rule, gap fades, opening-range breakout in shares.
- Regime switching between the six share test rules.
- Option-price regime filters (realised volatility against VIX).
- Same-day and next-day iron butterflies at other widths or minutes on the same data.
- High-VIX tail options and crisis Fridays.
- Single 1-5 day option buying "variants"; playbooks F1-F3, G1-G2, H1-H2, I1-I5, J1-J2.
- Settings grids on the dip-buy.
