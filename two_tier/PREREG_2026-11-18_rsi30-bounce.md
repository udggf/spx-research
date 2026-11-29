# Pre-registration: SPY daily RSI below 30 -> 5-day bounce (owner idea, 18 Nov 2026; written before any number)

**Owner's idea.** When SPY's daily close puts RSI below 30 (or 30.5), the chance it recovers over the next 5 days is high.

**Data.** SPY 1-minute bars (`market_data/hf_spy_stock_1m_pre20251103.parquet`), regular session; daily close = last
bar before 16:00 ET. Development period 2016-01-01 .. 2023-12-31. **2024-2025 are held out**: read once only, on the
owner's word, after this test passes.

**Signal.** RSI(14), Wilder smoothing (the default on TradingView), on daily closes. Primary threshold 30; 30.5 reported
beside it (not a second test). An EPISODE starts on the first close below the threshold; the next episode can only
start after the 5-day window ends (no overlapping counts).

**Outcome.** SPY return from the signal-day close to the close 5 trading days later. "Recovered" = that return > 0.

**Comparison.** The same 5-day return from EVERY day in 2016-2023 (SPY rises in most 5-day windows anyway).

**PASS** (go on to how to trade it with options) if, on the episodes of 2016-2023:
1. the mean 5-day return beats the all-days mean, with a one-sided bootstrap P < 0.05 (resampling episodes), AND
2. the up-rate beats the all-days up-rate, AND
3. it holds in both halves (2016-2019 and 2020-2023).

Otherwise FAIL, no variants (no other RSI lengths or thresholds afterwards). Note the sample will be small (RSI(14)
below 30 is rare on SPY), so a FAIL can mean "not enough evidence" rather than "no effect".

## Results (run 18 Nov 2026, `rsi30_bounce.py`, `rsi30_bounce.log`)

**VERDICT: FAIL (not enough evidence).** 14 episodes in 2016-2023: up after 5 days in 9 (64%) vs 61% on all days;
mean +1.06% vs +0.26% on all days, bootstrap P = 0.32. Second half: up-rate 57% vs 59% all days. One crash week
(9 Mar 2020, -12.75%) next to one rebound (23 Mar 2020, +17.6%) dominates the mean. Threshold 30.5: 57% up, P = 0.41.
2024-2025 holdout NOT read. No variants (other RSI lengths / thresholds) afterwards.

**Owner clarification (same day): the rule also requires the lower Bollinger band (20-day, 2 sd) to be touched.**
Descriptive check only (not a new test; 2016-2023, same episode rule): RSI<30 AND band touched: 12 episodes, up 58%,
mean -0.48%; band touched alone: 65 episodes, up 60%, mean +0.05%; all days: up 61%, mean +0.26%. The band condition
makes it worse, so the FAIL stands.
