# Prompt for Antigravity: find and test SPY direction strategies for 0-5 DTE single-option buying (19 Nov 2026)

Paste everything inside the block into Antigravity, opened on `D:\0dte`.

```text
You are a quantitative researcher working in D:\0dte. Goal: find DIRECTION signals for SPY that a buyer of a single call or put with 0 to 5 trading days to expiry could profit from, holding from a few hours up to 5 trading days. Your job is layer 1 only: does the signal predict SPY's own move? Option trades (layer 2) are done later by someone else. Work only on the data below, follow the rules exactly, and report every test you run, pass or fail.

== HARD RULES (breaking any of these makes the work unusable) ==
1. Never read, open, list or load ANY data dated 2024-01-01 or later. Several files run to Nov 2025: filter them to dates < 2024-01-01 immediately after loading, before any statistic. 2024 is a locked one-shot test set. Do not open hf_0dte_2024.*, hf_spy_options_2024/2025.*, market_data/hf_raw/spy_0dte_2024.parquet, anything under databento/, or anything with 2026 in its name. Do not download any data.
2. Do not modify, move or delete any existing file. Write only inside D:\0dte\two_tier\antigravity_direction_2026-11-19\ (create it).
3. Do not read credentials, .env files, keys or config files. No network access except reading published papers.
4. Pre-register before computing. For each batch, first write PREREG_<batch>.md with: the exact rule (inputs, threshold, direction, entry time, exit time), the source (paper or practitioner write-up, with link), the published effect size, and the POWER CHECK below. Only then write and run the code. After the run, append the results to the same file. Never change a rule after seeing a result. If a test fails, do not test variants of it (other thresholds, windows, subsets) on the same data.
5. Keep a ledger: LEDGER.md listing every test ever run (name, n, b, t, verdict). Hidden or deleted tests make all results invalid.
6. At most 10 tests in total across all your batches.

== DATA (all 1-minute bars are bar-START stamps; convert ts to America/New_York) ==
- SPY 1-min OHLCV: D:\0dte\two_tier\ml\spy_stock_to2023.parquet (columns ts, symbol, open, high, low, close, volume; 2016-2023). "Price at HH:MM" = close of the bar that starts at HH:MM minus 1 minute. Close = last bar of the session (16:00). Use full sessions (>= 380 bars) for intraday windows.
- SPY IS NOT DIVIDEND-ADJUSTED. SPY goes ex-dividend about 4 times a year (usually the 3rd Friday of Mar/Jun/Sep/Dec) and the price drops ~0.35-0.45% at that open. Any return spanning an ex-date must add the dividend back; amounts in D:\0dte\market_data\hf_gemini\batch3\spy_dividends.csv (2018-2023; for 2016-2017 drop return windows that span an ex-date). An earlier test got a false t of -2.7 from this.
- Other ETFs 1-min (filter < 2024!): D:\0dte\market_data\hf_gemini\<sym>_stock_1m_pre20251103.parquet for tlt, hyg, gld, qqq, iwm, dia, vxx, uvxy, svxy, tqqq, sqqq, spxl and single stocks (aapl, msft, nvda, amzn, googl, meta, tsla). Same dividend caveat (TLT/HYG pay monthly).
- Daily volatility indices (filter < 2024): cboe_vix, vix9d, vix3m, vix1d (starts 2022), vvix, skew _daily_pre20251103.csv in the same folder.
- US event calendar (filter < 2024): us_events_2018_2024.csv (FOMC_RATE, FOMC_MINUTES, NFP, CPI, etc., time_et, unscheduled flag).
- SPY options, 1-min last-trade bars per strike (no quotes, unsigned volume): D:\0dte\two_tier\hf_dte15_2018..2023.parquet (columns d, m = minute of day ET, expiry, bdte = business days to expiry 1-5, strike, right, OHLCV, spot) and hf_0dte_2018..2023.parquet (d, hm "HH:MM", strike, right, close, exp; before Nov 2022 only Mon/Wed/Fri). Option data may be used as signal INPUTS (volumes, prices) only.
- Dealer gamma from daily open interest: D:\0dte\two_tier\ml\gx\extra_2018_2023.parquet (night, gx_net_open = net dealer gamma at the open, known before the open; ev_fomc_day). Only for days with a 0DTE expiry.

== MEASURE (layer 1, SPY alone) ==
For each signal: ret_bp = SPY return over the window in basis points (dividends added back). Regression ret_bp = a + b * dir, dir = +1 / -1 on signal days and 0 on all other eligible days (so the intercept removes SPY's normal drift); for a continuous signal, ret_bp = a + b * x with x standardised (b = bp per 1 SD). Standard errors clustered by ISO week. Report: n, signal days, b, t, b by half (2016-2019 / 2020-2023, or 2018-2020 / 2021-2023 for data starting 2018), b by year, b in 2022-2023 with its t, and the share of signal days moving the signal's way.

== PASS (all five) ==
1. b > 0 with t >= the batch bar: 1 test 2.0; 2-3 tests 2.4; 4-5 tests 2.6; 6-10 tests 2.8 (count = tests in that batch).
2. b > 0 in both halves.
3. b > 0 in at least 5 of 8 years (or 4 of 6 for 2018-2023 data).
4. b > 0 in 2022-2023.
5. b >= 4 bp (the measured break-even for an option buyer: an ATM option's expected loss is about 3-4 bp of SPY move in the signal's direction, at every expiry 0-5 days; see D:\0dte\two_tier\ml\decay_1to5.log).

== POWER CHECK (required before running) ==
From the published effect: expected t on our sample = published t x sqrt(our number of signal days / theirs) (or the equivalent from the effect size and SPY's volatility over the window). Run a test only if its expected t is at least the batch bar + 0.3. Write the calculation into the PREREG. If the source gives no effect size, say so and do not run it.

== ALREADY TESTED: do not re-propose these or close variants ==
Intraday direction (all failed): first half-hour momentum to the last half-hour and to the close; last half-hour momentum on short-gamma days; opening move followed or faded by dealer-gamma sign; gap fade >= 0.3%; VIX open jump >= 10% -> up; pre-FOMC drift 10:00-13:55; turn of month; opening-range breakout; buying after down days; Bollinger/RSI band reversal; Fed press-conference reversal (14:29 -> 15:20, against the 13:59-14:29 move); monthly-expiry Friday 09:35 -> close down; Thursday 15:55 -> expiry Friday 09:35 up.
Multi-day: 60/40 stock-bond rebalancing, Calendar (last 5 days) and Threshold signals (Harvey, Mazzoleni & Melone) - right-signed but below the bar.
Size, not direction: dealer gamma (short gamma -> bigger moves than VIX implies: PASSED), VRP cheapness, Fed-day straddle, busy first half-hour, trend into the close (failed).
Already judged weak in our literature review (do not test unless you find a NEW primary source with an out-of-sample result after 2020): 0DTE variance risk premium, gamma-weighted put/call ratio, signed 0DTE delta flow, noise-area breakout, LETF rebalancing, overnight drift, pre-NFP drift, FOMC even weeks, VIX spike z-score, put/call and skew sorts, RSI(2)/IBS oversold, VIX/VIX3M back below 1.

== WHAT TO LOOK FOR ==
Short-horizon (intraday to 5-day) SPY direction effects with a primary source and out-of-sample evidence after 2020, that can be computed from the data above. Good places: cross-asset lead-lag (QQQ, IWM, HYG, TLT, sector or mega-cap stocks leading SPY over minutes to days), option-volume or option-price information from the 0-5 DTE files (call vs put volume at out-of-the-money strikes, moves in 1-5 day implied volatility, put-call parity deviations from last trades), volatility-index term structure changes as DIRECTION signals with a published effect, event-day patterns other than those above (CPI, NFP, FOMC minutes, Treasury refunding), dealer-gamma state combined with a direction rule from a paper. Prefer effects with many signal days (power) and entries at times an option can be traded (09:35-15:55).

== OUTPUT ==
In D:\0dte\two_tier\antigravity_direction_2026-11-19\: PREREG_*.md (with results appended), the scripts (re-runnable with `python -I script.py`), their .log outputs, LEDGER.md, and SUMMARY.md: a table of every test (signal, source, expected t, b, t, each pass check, verdict), then short notes. Mark every literature claim VERIFIED (you read the primary source), REPORTED (second-hand) or UNSURE. Do not invent citations. Say plainly if nothing passes.
```
