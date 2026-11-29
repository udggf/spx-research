# Lockbox candidate CD ("close drift"): frozen 24 Nov 2026, 11:06 AEST, BEFORE the lockbox is opened

Owner: "Go" (24 Nov 2026, about 10:47 AEST) to the plan "freeze this exact rule and check it once on data it has never seen".
This document freezes the rule. It does NOT open anything: the 2024-25 lockbox stays sealed until the owner says so, once.
The candidate is scored at the same single opening as the B / E candidates (`PREREG_2026-11-24_lockbox-candidates-B-E_v1.md`).

## 1. Where it came from (exploratory, on 2016-2023; description only)

Found on 24 Nov while taking apart OPT-1's closest-to-money cell (the at-the-money call held to 15:55). Full text: the EXPLORATION
section of `PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md`; logs `train2:~/mm/out/X1/` and `~/mm/out/CD/freeze.log`.

- The call model's first signal of the day marks days on which SPY tends to rise into the close. Leave one year out, the 57-input
  version: signal days +10.7 bp from the entry to 15:55 [+3.2, +17.7], right direction 57.8%, 8 of 8 years (524 days, 43.5% of days);
  days without a signal, from 10:00: -6.2 bp [-11.4, -1.0]; every day from 10:00: +2.2 bp.
- Placebo (200 runs, each day given another day's outcomes, 69-input version): the real one-a-day figure (+9.6 bp) is reached by
  1 of 200 runs (p = 0.010). That p does not allow for the search that found the rule (about 10 to 40 things looked at), so the
  evidence is suggestive, not proven.
- As one at-the-money call a day it is about break-even after costs (+5.3% [-6.0%, +15.9%], 5 of 8 years); the option version is
  secondary here.

## 2. The frozen rule

| | |
|---|---|
| **Model** | `CD57_frozen_v1.joblib`, sha256 `fb884c60de48797dbe045f9baec4d7162985304c76fe5050107f009edff58831` (copy in this folder; original `train2:~/mm/out/CD/`). Average of a logistic regression (C 0.005) and LightGBM (depth 2, 4 leaves, 100 trees, learning rate 0.03, lambda 25, sampling 0.8, at least 150 rows a leaf), seed 42, fitted ONCE on all 71,749 rows of 2016-01-08 .. 2023-12-29 (1,198 days). The bundle also holds the LightGBM text and the logistic coefficients. |
| **Label it was fitted on** | the at-the-money same-day SPY call, bought at the ask one minute after the decision and sold at the bid stamped 15:55, $0.70 a contract a side, returns above zero |
| **Inputs (57)** | the 41 layer inputs, the 12 order-flow inputs and the 4 intraday-regime inputs of L5-O v1. No option-quote inputs, so the signal needs no option quotes. Scaled with the bundle's own medians and interquartile ranges, clipped to +-4, missing = 0. |
| **Decision rows** | full trading days (no early closes); the rotating 5-minute grid 10:00-15:00 as in OPT-1 (minute - 599 - day index mod 5, divisible by 5), the day index continuing from the 2016-2023 calendar |
| **Signal** | the FIRST decision of the day whose score is at or above **0.553630** (the 80th percentile of the frozen model's scores on its own fitting rows) |
| **Entry and exit of the measurement** | from the close of the minute after the decision to the close of the 15:54 bar (the 15:55 stamp) |

Nothing is refitted, re-scaled or re-thresholded on 2024-25.

## 3. What is scored, once

**Primary (a test of the signal, in SPY itself, no costs):** the mean SPY move on signal days (entry to 15:55, basis points) MINUS
the mean SPY move on the days without a signal (from the first decision of the day, 10:00, to 15:55).

**PASS** needs both:
1. that difference is above zero with a one-sided 95% bootstrap bound above zero (10,000 resamples of days);
2. the signal-day mean itself is above zero.

Anything else is a FAIL, and a fail is final for this rule on 2024-25.

Why the difference and not the signal-day mean alone: 2024-25 was a rising market, so "SPY rose into the close" could pass by drift
alone. The difference asks whether the rule picks the right days.

**Expected size and power (said now, so the result is read fairly):** on 2016-2023 the difference was about 17 bp; with about 200
signal days and 260 other days in the lockbox the standard error is about 7.5 bp. If the true difference is 17 bp the test passes
about 7 times in 10; if it is 8 bp, about 3 times in 10. A fail therefore does not prove there is nothing; a pass is real evidence.

**Secondary (reported, not part of the pass rule):**
- the same with the stricter threshold 0.588836 (the 90th percentile);
- `CD45_frozen_v1.joblib` (sha256 `7a843e0e0c5018af2eb6d20d01e2bdd4ccc2481a2609dce1e443a704dbeadc3c`): the same without the order-flow
  inputs (45 inputs; thresholds 0.548262 / 0.584129), the version that can be tracked forward with only SPY minute bars and VIX;
- the share of signal days that turn out big up days (2016-2023: 14.5% against 5.4% on other days);
- the at-the-money call on signal days, after costs, held to 15:55: ONLY if the owner buys the 2024-25 same-day quotes (Databento,
  owner's key). Without them this line is left empty; it does not affect the primary.

## 4. What the opening needs (nothing sealed has been read)

1. The 2024-25 minute matrix: `minute_matrix_holdout_v1.py` on the laptop (prepared 22 Nov, token `lockbox_2024_25`).
2. The 12 order-flow inputs at the decision rows: `lockbox_C2f_inputs_v1.py` (prepared 23 Nov; same token) with CD's rows instead of C2's.
3. The 4 regime inputs from the holdout MarketWorld (same code as `stage6_OPT1_indicator_timeframe_v1.py`), with the 20-session
   medians continuing from 2023.
4. A scorer that loads the bundle, checks its sha256, scores, and prints section 3. It is written and tested on 2023 (pretend
   holdout, must reproduce the 2023 scores of the frozen model) BEFORE the opening.

Period: 2024-01-02 .. 2025-10-31 (`spy_1m_lockbox.parquet`). The Massive holdout (from 2025-11-03) is a separate seal and is not
touched.

## 5. Ledger and honesty notes

- Trials today that led here are counted in OPT-1 (+1,050), v4 (+64) and the explorations X1-X4 and the freeze (about 1,800 fits,
  exploratory). This candidate adds +1 to the lockbox's own count (with B_base, E_base, E_highVIX: 4 candidates at one opening).
- The 57-input version was chosen over the 69-input one because it needs no option quotes and the lockbox flow pipeline exists; in the
  robustness table it was also the best of seven variants (+10.7 against +9.6 bp), which is a small selection effect, stated here.
- This is a rule about which days SPY drifts up into the close. It is not yet a trading plan: instrument, size and costs come after,
  and only if it passes.

## 6. Status of the preparation (11:24 AEST, 24 Nov 2026; nothing sealed read)

- Scorer written: `lockbox_CD_scorer_v1.py` (checks the bundle's sha256, refuses without the token `lockbox_2024_25`, prints section 3).
- Self-test on 2023 as a pretend holdout (`train2:~/mm/out/CD/selftest_CD57.log`, `selftest_CD45.log`): **PASS** for both bundles. All 14,810 research rows of 2023 are found; largest score difference 5.6e-17; every input and the outcome equal; the scorer adds only the two days that had no option quotes in the research set (2023-04-26, 2023-06-27). Reference: `make_CD_reference_v1.py` -> `CD_reference_2023_v1.parquet` (the frozen bundles scored inside the research pipeline).
- Without the token the scorer prints REFUSED and reads nothing.
- Steps at an opening, in order: (1) the owner gives the word; (2) `minute_matrix_holdout_v1.py` builds the 2024-25 matrix on the laptop (its own prefix check must pass); (3) this scorer runs once with `CD57_frozen_v1.joblib` (primary) and once with `CD45_frozen_v1.joblib` (secondary); (4) the result is written into this document, pass or fail, and is final.

## 7. Owner's decision and the opening procedure (11:36 AEST, 24 Nov 2026; still nothing sealed read)

- **Owner (about 11:30 AEST), to "I recommend opening ... the opening should wait until the B and E script has passed its test": "Stick to recommendation".** Read as: open the 2024-25 lockbox, once, in one shared opening, after the B / E scorer of the other session has passed its self-test.
- Found and fixed before the opening: `market_data.load_market_world` refuses every cut after 2023, so the real run would have stopped. The scorer now lifts that refusal for its one call, only after the token check and only up to the lockbox end. Re-tested through a file named like the sealed one: self-test PASS for CD57 and CD45 (score difference 5.6e-17); the report code also ran on 2023 as a code-path check (in-sample, not a result). Scorer sha256 `99e3cd9f44449355603319ed1dfd988aa09e0d219c7e4a21605af8b998605bb8`.
- `lockbox_flow_extract_v1.py` (laptop): order-flow rows for the lockbox period to a file the scorer reads on train2; self-test on the 2023 window PASS (70,386 rows, difference 0); refuses without the token.
- The laptop has no lightgbm / scikit-learn / joblib, so the scorer runs on train2, where the bundles were made.

**Procedure (run once, in this order):**
1. Extract `spy_1m_lockbox.parquet` from `D: dte\colab_kitnatomy_a100100_lockbox.zip` to `D: dte\ibkr_analysis\minute_matrix\lockbox_open_2024_25\`; message the B / E session.
2. Laptop: `OWNER_OPENED_HOLDOUT=lockbox_2024_25 py -3.14 -I minute_matrix_holdout_v1.py --owner-opened lockbox_2024_25 D:/0dte/market_data/spy_1m_2016_2023_panel.parquet ext/spy_daily.csv D:/0dte/ibkr_analysis/spy_bt/ctx/VIX_History.csv D:/0dte/market_data/hf_gemini/batch3/spy_dividends_2015_2023_v1.csv D:/0dte/market_data/hf_gemini/batch3/spy_dividends_2024_20260709_v1.csv D:/0dte/ibkr_analysis/minute_matrix/v1 D:/0dte/ibkr_analysis/minute_matrix/holdout_work_lockbox --lockbox <extracted file>` (its 2016-23 prefix check must pass or nothing is written).
3. Laptop: `lockbox_flow_extract_v1.py` with the token; daily and VIX files cut at 2025-11-02.
4. Copy to `train2:~/mm/lockbox_2024_25/`: the blocks base, L1, L2, L3a, L4 (2024, 2025), `panel_lockbox_2024_25.parquet`, `dividends.csv`, the flow extract, the cut daily and VIX files.
5. train2: `lockbox_CD_scorer_v1.py` with the token, once with CD57 (primary) and once with CD45 (secondary).
6. Write the result below, pass or fail. It is final.

## 8. The opening (24 Nov 2026) and two deviations from section 7, both written down BEFORE any score was computed (11:51 AEST)

- **Opened on the owner's word** ("Stick to recommendation", then "Ok" at about 11:42 AEST). `spy_1m_lockbox.parquet` extracted at 11:42 AEST (sha256 bd6e56d2...70e8).
- **Deviation 1 (file source):** the zip's file has prices only; the builder needs volume. `lockbox_panel_with_volume_v1.py` rebuilt the same rows with volume from the export's own source (`hf_spy_stock_1m_pre20251103.parquet`): 2023 equals the frozen panel exactly, prices and volume (97,138 rows); the lockbox period equals the zip's file exactly at its float32 precision (179,074 rows, 461 sessions, 2024-01-02 .. 2025-10-31).
- **Deviation 2 (the builder's all-or-nothing prefix check):** the build ran (70 seconds) and refused to write: 392 of the 2016-2023 cells differed from the delivered matrix. `diag_holdout_prefix_mismatch_v1.py`: 391 are `L4_B_supdist_prev` on 2016-10-14 (0 against 1.3e-14, floating-point noise in a Playbook B input); 1 is `L3c_STx_daily_pend` at 15:59 on 2023-12-29 (the last minute of the delivered data, an end-of-data flag). **CD reads neither column.** `lockbox_CD_matrix_extract_v1.py` applied the same exact-equality check to the columns CD does read (base 7, L1 16, L2 12, L3a 4, L4 6): 0 mismatched cells in 783,992 rows a block. Only then were CD's 2024-25 inputs written (252 + 209 sessions). The rule in section 7 ("the prefix check must pass or nothing is written") is therefore met for every input of the frozen model, and not for two columns outside it.
- No rule, threshold, model or input of section 2 was changed. No 2024-25 outcome had been looked at when this was written.

## 9. RESULT on the lockbox (24 Nov 2026, scored 11:52 AEST, once; `train2:~/mm/out/CD/lockbox/`): **FAIL**

Period 2024-01-02 .. 2025-10-31, 457 full days, 27,510 decision rows. Pre-check just before: the 2023 dry run with the exact files of the real run reproduced the frozen scores (5.6e-17).

| | Signal days | SPY to 15:55 on signal days | On the other days | Difference | One-sided 95% bound | Verdict |
|---|---|---|---|---|---|---|
| **Primary: CD57, threshold 0.553630** | 72 of 457 | +9.1 bp, rises on 61.1% | +0.3 bp | +8.8 bp | -16.6 bp | **FAIL** |
| CD57, threshold 0.588836 (reported only) | 39 of 457 | +7.1 bp, rises on 56.4% | +1.8 bp | +5.3 bp | -38.7 bp | fail |
| CD45, threshold 0.548262 (reported only) | 105 of 457 | +6.7 bp, rises on 59.0% | -0.1 bp | +6.9 bp | -12.2 bp | fail |
| CD45, threshold 0.584129 (reported only) | 54 of 457 | +15.7 bp, rises on 63.0% | 0.0 bp | +15.7 bp | -16.5 bp | fail |

- The pass rule needed the difference above zero with the one-sided 95% bound above zero. The difference is positive and about half of 2016-2023's (17 bp); the bound is far below zero. **By the written rule the candidate fails, and that is final for this rule on 2024-25.**
- Big up days (open to close +95 bp or more): 15.3% of signal days against 3.6% of the other days (2016-2023: 14.5% against 5.4%).
- Description after the score (not part of the rule): the signal fired on 16% of days, not the 44% of 2016-2023, because the frozen model's scores sat lower in 2024-25 (median 0.43; only 5.6% of decisions above the threshold). With 72 signal days the test had much less power than the 7-in-10 stated in section 3. By year: 2024 +7.8 bp on 31 signal days against -1.7 bp; 2025 +10.1 bp on 41 against +3.0 bp. Daily standard deviation 75 bp.
- The call line was not scored (no 2024-25 option quotes were bought).
- Reading: every figure points the same way as in 2016-2023, and none of it is statistically distinguishable from nothing. The lead is not confirmed. No trading plan follows from it.
