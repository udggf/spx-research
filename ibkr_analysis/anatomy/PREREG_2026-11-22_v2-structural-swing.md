# v2 - low-turnover multi-day / overnight structural sleeves on SPY (written 22 Nov 2026 BEFORE running; owner pasted Antigravity's v2 brief)
v1 is archived as a negative result (SPEC "A100 v1 ARCHIVED"). The 2024-25 lockbox and the Massive holdout stay CLOSED until the owner
explicitly approves opening them. Fixed textbook rules only: NO parameter search. The trial ledger counts every evaluated rule.

## Honesty note (written before running)
- Several sleeves were ALREADY tested on 2016-2023, so their 2020-23 "confirm" is not a fresh test. They are labelled SEEN:
  - T1 macro days (round2_batchA H4);
  - T3 turn of the month (H1);
  - T4 RSI(2) and T6 Double 7's (connors_test_v1 R1 / R3);
  - T13 OpEx week (H2);
  - T15 / T16 Giot (H5 / H6);
  - T7-T11 Chan gap rules (chan_test_v1 C1 / C2, other exits);
  - T2 FOMC (Layer 4 E2).
- New here: the multi-day exits on the Chan gap rules, T12 late-day fade, T14 post-OpEx, T17 EWMAC daily continuous, T18-T24 IVTS / VIX
  gates.
- For SEEN sleeves the only clean test is the lockbox (owner's approval needed).

## Data and costs
- SPY 1-minute panel 2016-2023 (frozen Layer 0); daily OHLC from it, with half-days from ext\spy_daily.csv.
- VIX and VIX3M daily closes (CBOE).
- Event dates 2018-2023 (us_events_2018_2024.csv): FOMC rate decisions, CPI, NFP. There is no PPI and nothing before 2018, so macro
  sleeves have a 2018-19 design.
- Dividends: SPY ex-dates from batch3\spy_dividends.csv (2018+, rows <= 2023 only). Before 2018: 0.40% on the 3rd Friday of
  Mar / Jun / Sep / Dec. Total-return prices (back-adjusted).
- Costs per round trip:
  - $0.009 a share commission;
  - plus $0.01 a share for each MARKET leg (09:31 entries, stops). Auction legs (market-on-close, market-on-open) pay commission only.
  - Shorts pay 0.30% a year borrow for the days held.
- Measure:
  - excess per trade = side x (trade return - days held x that year's average SPY day) - costs;
  - daily P&L series (zero on flat days) for Sharpe, PSR, DSR, the bootstrap and the concentration measures.

## Trials (24 sleeve trials + 2 ML + 3 portfolio = 29; all logged in M)
- **T1 Macro days (4B.1):** long the close before -> close of each CPI / NFP / FOMC-rate day.
- **T2 FOMC drift (Lucca-Moench):** long the close of t-2 -> 14:00 on the decision day.
- **T3 Turn of the month (4B.2):** long the close of T-1 -> close of T+3.
  - [info, not a trial] T-8 .. T-4 drift.
- **Connors (4B.5).** All three sleeves are taken only when close > SMA200 and enter at the close (market-on-close):

  | Trial | Entry | Exit |
  |---|---|---|
  | T4 | RSI(2) < 5 | first close > SMA5 |
  | T5 | RSI(2)(t) + RSI(2)(t-1) < 35 | first close > SMA5 |
  | T6 | Double 7's: close = 7-day low | close = 7-day high |

  - [info] By VIX 1-year percentile tercile.
- **Chan buy-on-gap (4B.22):**
  - Rule: open < prior low x (1 - k x sigma90) AND open > SMA20(prior close).
  - Entry: long at the 09:31 close (market).

  | Trial | k | Exit |
  |---|---|---|
  | T7 | 0.5 | 16:00 close |
  | T8 | 1.0 | 16:00 close |
  | T9 | 0.5 | first close > SMA5 |
  | T10 | 1.0 | first close > SMA5 |

  - [info] VIX(t-1) > 35 vs <= 35.
- **T11 Chan gap-up breakout (4B.26):**
  - Rule: open > prior high x (1 + 0.1 x sigma90) and VIX(t-1) <= 35.
  - Long 09:31 -> 16:00, on (close - open) / open.
- **T12 Late-day fade (4B.4 proxy):**
  - Signal: r = 15:50 -> 15:59 close; |r| > 1.5 x the sd of that same 10-minute window over the previous 60 days.
  - Trade: fade it from the 16:00 close (market-on-close) to the next 09:30 open (market-on-open).
- **T13 OpEx week (4B.3):** long the Monday open -> the 3rd-Friday close.
- **T14 Post-OpEx unwind:** short the next Monday open -> Tuesday close.
- **T15 / T16 Giot (4B.7):** VIX close >= 90th percentile of the previous 504 days -> long at the close, hold 5 / 20 days, one at a time.
- **T17 Carver EWMAC (4B.46):**
  - Forecast: daily continuous; EWMAC 16/64, 32/128, 64/256 (scalars 3.75 / 2.65 / 1.87); mean x FDM 1.10; capped +/- 20.
  - Position = forecast / 10 x (16% / annualised 36-day EWMA vol), capped at +/- 2.
  - Inertia: trade only when the change exceeds 10% of the average position.
  - Long and short; trade at the close.
- **T18 IVTS timing (4B.28):** long SPY on days whose previous-close VIX / VIX3M < 0.92, flat otherwise.
- **T19-T23 IVTS filter:** T1, T3, T4, T6, T15 taken only when the previous-close VIX / VIX3M <= 1.00.
- **T24 VIX gate (4B.27):** long SPY while the previous close VIX < 35 and VIX < EWMA(0.95) of VIX, flat otherwise.
- **T25 / T26 Stage 2 meta-labeler.** Trained only on the UN-OPTIMISED canonical trades of T1-T17, 2016-19.
  - Label: trade excess > 0.
  - 17 causal inputs known at entry:
    - VIX, its 1-day change and 1-year percentile; VIX / VIX3M;
    - Yang-Zhang 20-day vol; ATR14 / ATR100;
    - FFD daily log close (d from 2016-19);
    - Corwin-Schultz, Roll, Amihud and VPIN (daily, 20 days);
    - Kontoyiannis entropy (v2 form);
    - ADF t of the last 60 days' log close;
    - 5-day and 20-day return;
    - sleeve id; direction.
  - Feature check first (AFML 5B.31): purged 5-fold MDA on 2016-19 (embargo 1% of days); drop inputs with MDA <= 0.
  - T25: Bagged decision trees (AFML 5B.30): 1,000 trees, criterion entropy, max_features 1, min_weight_fraction_leaf 0.05,
    class_weight balanced_subsample, max_samples = average uniqueness. Sample weights = return attribution x linear time decay (c 0.5).
  - T26: L2 logistic regression (C = 1, standardised inputs).
  - Take a trade if p > 0.5.
  - Frozen on 2016-19, scored once on 2020-23 against the same raw trades.
  - Gates:
    - paired daily p < 0.05;
    - still > 0 without its 2 best days;
    - beats >= 90% of 2,000 random filters keeping the same share.
- **T27-T29 Portfolio** (only if >= 2 sleeves pass): equal weight / Carver handcrafting (FDM capped at 2.5, negative correlations
  floored at 0) / HRP. Weights from 2016-19 daily P&L; 36-day vol targeting. Scored on 2020-23.

## Gates (a sleeve PASSES only with all of these)
1. Confirm 2020-23:
   - >= 20 trades (T17-T18, T24: >= 200 days in the market);
   - mean excess > 0;
   - >= 3 of 4 years positive;
   - one-sided p passes Holm at 5% across T1-T24.
2. Random-entry benchmark: 8,000 runs, same count per year, same hold length and direction (for T17 / T18 / T24: random sign-preserving
   circular shifts of the position series). The 2016-23 net total beats >= 90% of them.
3. Bootstrap (2,500 resamples of 2016-23 daily P&L): P(total < 0) < 5%.

## Reported (not gates)
- PSR and DSR: non-annualised daily SR, raw kurtosis. DSR with N = 29 (this ledger) AND with N = 29 + v1's 428,291 (strict).
- HHI of positive / negative days and total without the 2 best days.
- Carver cost speed (flag > 0.13 SR / yr).
- AFML strategy-failure probability:
  - P[precision < precision needed for an annual SR of 1.0];
  - 10,000 trade bootstraps;
  - uses the sleeve's own trade frequency and average win / loss.
- Tharp expectancy in R (R = ATR14 at entry) and R x trades per day.
- PBO is not applicable (no search); reported as n/a.

## Look-ahead check
Every sleeve's signals rebuilt on data cut at 2020-12-31 must give identical entries up to 2020-12-23.

## Not run (data)
- PPI; SPX / XSP options VRP (v3: SPY-options proxy data is now on train2).
- MOC imbalance (T12 is a price-only proxy); VX futures.
- OU optimal trading rules (8B.22): not run, to keep the trial count fixed.
