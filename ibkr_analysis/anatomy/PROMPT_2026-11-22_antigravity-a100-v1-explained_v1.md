# Brief for Antigravity: what "A100 search v1" is, and how your 4-sleeve engine fits after it (22 Nov 2026)

## 1. What v1 is (one sentence)
A pre-registered, rules-only search that takes every SPY setup which passed our Layer 4 "does it identify what it claims" test and
finds, on 2016-19 only, the best entry / stop / exit / filter settings for each. It then checks each choice once on 2020-23 and
gates it hard. 2024-25 is a lockbox opened once at the very end.

## 2. Files (read; do NOT edit any of them)
- Rules: `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-22_a100-search-v1.md`, plus ADDENDUM 1 at its end (added from your
  round-2 plan before any run).
- How v1 maps to your round-2 plan: `A100_V1_vs_ANTIGRAVITY_PLAN_v1.md` (same folder).
- Setups in the search: `LAYER4_IDENTIFICATION_PASSES_v1.md`.
- Settings searched: `PARAM_RANGES_FOR_A100_v1.md`.
- Full history of every layer: `SPEC_2026-11-21_trade-anatomy-v1.md` (bottom sections).
- Code and kit: `D:\0dte\colab_kit\anatomy_a100\`
  - `a100_core.py` = the notebook;
  - `a100_main.zip` = 2016-23 data and events;
  - `a100_lockbox.zip` = 2024-25, unopened.
  - Signal and feature code: `anatomy\a100_signals_v1.py`, `a100_features_v1.py`.

## 3. v1 in detail
**Universe: 72 setup x timeframe combinations on SPY.** Every Layer 4 identification PASS:
- the owner's reversal rule (confidential; it appears only as event times "OWN_rev");
- Nison reversal candles and continuation;
- Crabel upthrust / spring;
- Shannon AVWAP cross;
- Grimes failure test, hook, Anti and flags;
- Tharp breakouts;
- Bulkowski causal harmonics and V-top;
- Carver EWMAC 15m;
- Connors / Davey daily bottoms.

They produce 56,576 events, 2016-2025.

**Trade model (frozen Layers 5-8):**
- SPY shares. $0.009 a share round trip, plus $0.01 a share slippage on market fills.
- Limits fill only if price trades 1 cent through.
- Layer 6 governor: one position at a time, at most 2 trades a day, no new trade after a loss that day, flat by the close.

**Search: 5 settings per setup, 13,860 combinations each, 997,920 in all, every one counted as a trial.**
1. Entry: limit at the signal close / next open / after confirmation / limit 0.25-1.0 ATR better.
2. Stop: signal-bar extreme + 0-1.5 ATR, or entry +/- 1-4 ATR.
3. Time exit: 30 / 60 / 90 / 120 min / close, each with or without the Crabel 10-minute clock.
4. Target: none / 1-3 R / half at 1 R then breakeven.
5. Higher-timeframe Layer 1 state: any / with the trade / against it.

**Choice (2016-19 only):**
- the highest PLATEAU score: the median day-clustered t of a configuration and its grid neighbours;
- >= 60 design trades.

**Gates, all must pass:**
1. Confirm 2020-23: >= 30 trades, mean > 0, >= 3 of 4 years positive, Holm-Bonferroni across setups.
2. Beats >= 90% of 8,000 random-entry runs (Davey monkey test).
3. Bootstrap Monte Carlo (2,500 resamples): P(total < 0) < 5%.

**Reported, not gated:**
- Deflated Sharpe with N = all trials (raw kurtosis, per-day SR);
- ADDENDUM 1: CSCV PBO (S = 16), HHI of positive / negative days, total without the 2 best days, Carver cost speed (> 0.13 flagged).

**Book:** all finalists together under one governor, no fitted weights.

**Stage 2 (ML filter = meta-labelling):**
- LightGBM keeps or skips the rules' signals; it never invents trades.
- 197 inputs at the signal minute:
  - the same indicators on 5m / 15m / 1h / 4h / daily from completed bars;
  - the forming 1h / 4h / daily bar;
  - session, levels and VIX;
  - 23 confluence counts;
  - 30 AFML inputs: Corwin-Schultz, Roll, Amihud, bulk-volume VPIN, FFD log close with d* = 0.2 fitted on 2016-19, Kontoyiannis
    entropy.
- Fitted on 2016-19 only, walk-forward by year, 56 setting / threshold pairs (all counted).
- Judged once on 2020-23 against the rules-only book. Gates:
  - t >= 2;
  - beats rules-only (paired p < 0.05);
  - profitable without its 2 best days;
  - beats >= 90% of random filters.

**Checks already passed:**
- the rebuilt data is identical to frozen Layer 0;
- look-ahead check (data cut at 2020-12-31): 0 differing events and 0 differing values across all 197 inputs;
- smoke test end to end.

## 4. Status (22 Nov 2026, AEST)
- v1 is RUNNING on the owner's train2 server (CPU, numba; a GPU is not needed). Results are not known yet.
- The lockbox stays closed until the finalists and book are saved.
- A second sealed holdout exists: SPY 1-minute 2025-11-03 .. 2026-07-09 from Massive, on train2. It is used once after the lockbox.

## 5. Important for your plans
- **2020-23 is not virgin data.** The 72 setups were SELECTED by identification tests that used 2020-23 (z >= 2 in both halves). That
  is not a money test, but it is not independent of the money confirm. 2024-25 and the Massive holdout are the only clean tests.
- **Every layer 0-9 is frozen.** Layers are judged on identification; money is judged only in the final search.

## 6. Owner decisions on your "4-Sleeve Quantamental Meta-Labeled Portfolio Engine" (22 Nov)
1. Order: v1 runs FIRST. The engine is v2, built after v1. Its trial ledger must include v1's 997,920 + 56 trials.
2. Risk: the engine gets its OWN pre-registered risk rules. Multi-day holds, several sleeves at once, volatility targets and size
   caps are allowed. Frozen Layer 6 stays unchanged for the intraday bot.
3. Sleeve 1 (VRP): SPX / XSP options and VX futures are not available.
   - Use SPY options as the proxy: free Hugging Face 1-minute trade bars, 2014-2023, with no bid / ask, so the spread must be
     modelled.
   - Note American exercise and pin risk.
4. Not available, so drop or replace:
   - MOC imbalance (4B.4); PPI dates; TRIN / TICK;
   - VX carry and VX basis (4B.24, 4B.28 basis part);
   - SPX hedging bands (8B.12) except on the SPY proxy.
   - SPY carry IS possible (`market_data\hf_gemini\batch3\spy_dividends.csv` + Fed funds).
5. Already tested and failed on money as single rules:
   - macro days (CPI / NFP), turn of the month, OpEx week (`round2_batchA_v1_report.txt`);
   - Connors RSI(2) (`connors_test_v1_report.txt`).

   Chan buy-on-gap has only 7 SPY cases. Bulkowski busted breakouts failed identification. Use them in v2 only with that history
   stated and counted.

## 7. What we ask of you now
- Read the files in section 2.
- Draft the v2 engine pre-registration as a NEW file, e.g. `research\books2\PREREG_DRAFT_v2_engine.md`, consistent with section 6:
  - only sleeves buildable from data on disk (or the free SPY options download);
  - the engine's own risk rules;
  - the full trial ledger including v1;
  - which gates are HARD vs REPORTED. A hard DSR > 0.95 with ~1M trials is close to unreachable; say how you would handle that.
- Do NOT edit any `_v1` file, the kit, frozen layers, or anything outside `research\books2\`. Do not run tests. Do not open the
  lockbox or the Massive holdout. Claude builds and runs; the owner decides.
