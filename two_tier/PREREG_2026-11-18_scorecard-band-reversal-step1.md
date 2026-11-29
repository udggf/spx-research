# Pre-registration: strategy scorecard, step 1 (signal) for the owner's band reversal (18 Nov 2026, before any number)

Owner, 18 Nov 2026: "I agree" to a three-step scorecard (1 signal on SPY alone, 2 trade construction with options,
3 robustness), starting with the dashboard v0.1 band reversal. This file covers step 1 only.

**Strategies (the owner's own settings, unchanged, from `0dte-workbench/config/bench-measure.yaml`):**
- primary `rev-trend-single-60`: 1-minute candles, Bollinger 20 / 2 sd, RSI(6); calls when a candle closes below the
  lower band with RSI < 25, puts when it closes above the upper band with RSI > 80 and NEW0's top signal; trend filter
  on 15 / 60 / 240-minute charts ("with"); entries 10:00-15:00, up to 5 a day, exit after 60 minutes (time exit 15:30).
- secondary `rev-afternoon-single-60`: the same, entries 12:00-15:00 (reported, not a second chance to pass).

**Code.** The workbench's own rule (`core/decision/rule.py`) and its own screen (`tools/signal_screen.py`: `screen`,
`random_comparison`, `verdict`), unchanged. Only the input differs: SPY 1-minute bars 2018-01-01 .. 2023-12-31 from
`market_data/hf_spy_stock_1m_pre20251103.parquet` (trade bars, bar-start stamps) instead of recorded quote mids, with
10 earlier sessions carried in as the bench does. 2024-2025 are not read (held out).

**What is measured.** For every signal: SPY's move in the trade's direction after 5, 15, 30 minutes and at the rule's
own exit, in dollars per SPY share. No options, no costs.

**PASS (go to step 2, the option trade)** = the screen's own verdict KEEP for the primary strategy:
1. right way on average at the exit, with t >= 2, AND
2. right way in both halves of the nights, AND
3. better than 95% of 1,000 random sets of trades at the same times of day, directions and holds.

Otherwise FAIL for the signal: the band reversal's direction is not better than chance on 2018-2023, and step 2 is
not run for it. No variants of its numbers afterwards.

## Results (run 18 Nov 2026, `scorecard/step1_band_reversal.py`, `scorecard/step1_band_reversal.log`)

**VERDICT: FAIL (screen verdict DROP).** Primary `rev-trend-single-60`, 3,090 signals on 1,493 days 2018-2023
(2,533 calls / 557 puts): at the 60-minute exit SPY moved the signal's way 53% of the time but averaged -$0.025 a share
(t -1.3); random trades at the same times did as well in 95.8% of sets.

| Year | avg $/share at exit | right way | signals |
|---|---|---|---|
| 2018 | +0.060 | 56% | 496 |
| 2019 | +0.008 | 51% | 563 |
| 2020 | +0.072 | 59% | 558 |
| 2021 | -0.071 | 50% | 513 |
| 2022 | -0.067 | 54% | 453 |
| 2023 | -0.167 | 46% | 507 |

It worked in the first half (2018-mid 2020: +$0.048, 55%, t +2.2) and reversed in the second (-$0.101, 50%, t -3.2).
Secondary `rev-afternoon-single-60`: WEAK (+$0.005, 54%, t +0.2; random sets as good in 52%). Step 2 is not run for
the band reversal; no variants of its numbers.
