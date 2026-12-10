# PREREG K1: Kronos, a pre-trained candlestick model, as it comes (no fitting), on SPY at 15 minutes

**Status:** plan, written before any forecast exists. Nothing has been downloaded or run. Claude, 2 Dec 2026.
**Owner:** "I want to explore a state of art model we can use", then "Try kronos" (2 Dec 2026). The run waits for his yes to the download and the Modal cost in section 8.

## 1. What is tested and why it is different
- **Kronos** (Shi et al., arXiv 2508.02739; code github.com/shiyu-coder/Kronos, MIT): a transformer pre-trained on over 12 billion candles from 45 exchanges, at 7 bar sizes including 1 and 5 minutes, US stocks and ETFs among them.
- **Nearest earlier tests:** cycle 3 (a 0.63M-parameter transformer on 2017-22 bars: direction equal to random), the chart encoder v1-v4 (pre-trained on SPY's own charts), A11-A16 (small transformer and trees). All learned from our own data only.
- **Why this one differs:** it arrives trained on thousands of other markets. That is the one model-side idea never tested here.
- **Honest prior, written now:** independent studies find pre-trained forecasting models weak on returns (daily returns in 94 countries; "forecast collapse" on hourly equity returns) and better on volatility. Kronos's own results rank many stocks against each other; timing one index is another task. Claude's estimate that this clears the cost: about one in ten.

## 2. The clean period
- The paper says its training data "extends up to June 2024" and its tests begin in July 2024. The model has seen prices before that date, so nothing before 1 Jul 2024 is used as a test.
- **Test period: 1 Jul 2024 to 30 Apr 2026** (about 460 trading days). May-Oct 2026 stays sealed and is not loaded.
- **The freeze:** the A-line rule is that no design is chosen on 2022 to April 2026. Here nothing is fitted and nothing is chosen on those months: the model is used as downloaded and every setting below is fixed in this file. It is **one read**. If it fails there are no second versions (no other bar size, horizon, model size as primary, or threshold).

## 3. Fixed settings
- **Model:** Kronos-base (102M parameters, the largest public one) with its tokenizer, the code at a pinned commit recorded in the result. Kronos-small (25M) is run beside it and reported, but the reading is on Kronos-base.
- **Input:** the last 400 one-minute regular-session SPY bars up to and including the decision bar (open, high, low, close, volume, amount = volume x typical price), with their timestamps. 400 is the README's example value. Bars from the moomoo history on train2.
- **Forecast:** the next 15 one-minute bars; `T=1.0`, `top_p=0.9` (the README defaults), 5 sample paths averaged.
- **Decisions:** every 15 minutes from 09:45 to 15:30 New York (24 a day, about 11,000 in all).
- **Signal:** forecast return = forecast close 15 minutes ahead / decision close - 1.

## 4. The trade rule (the yardstick)
- Trade when the size of the forecast return is at or above the 90th percentile of its size over the previous 60 trading days (none until 20 days exist). Side = the sign of the forecast.
- Enter at the close of the minute after the decision. Exit 15 minutes later. No stop, no target. One position at a time.
- Outcome in cents of SPY move at a $680 price, as in the A-line. No option is priced: by the roadmap rule, a direction idea must clear the cost on the index first.
- **Cost references:** 5.7 cents (same-day option) and 9 cents (next-day option).

## 5. Controls on the same decisions and rule
- **Momentum:** the "forecast" is the last 15 minutes' return. **Reversal:** its negative.
- **Random side:** 500 draws on the same trade times.
- **All decisions, not only the strongest tenth:** rank correlation of the forecast with the realised 15-minute return, and the hit rate.

## 6. How it is read (fixed now)
- Expected precision: about 2.4 trades a day, about 1,000 trades, a 15-minute move of about 65 cents standard deviation, so a standard error near 2 cents. A true 9 cents would show a t of about 4.5; a true 5.7 cents about 2.8. So this is a real test, not only a measurement.
- **LEAD:** mean at or above +5.7 cents with day-clustered t at least 2.0, above zero in each half (Jul 2024 - May 2025; Jun 2025 - Apr 2026), above both the momentum and the reversal control, and above 95% of the random draws. A lead earns a forward paper book from the next session and an audit by Antigravity before anything else.
- **Strong lead:** the same at +12 cents.
- **No lead:** anything else. Then Kronos as downloaded has no usable 15-minute direction on SPY, and it is closed without variants.
- **Side reading, no decision attached:** does the forecast bars' high-to-low range rank the realised 15-minute range (rank correlation)? Reported because every earlier model forecast move size better than direction. The owner has ruled out option selling, so this changes nothing by itself.

## 7. What can go wrong
- **Hidden look-ahead inside the model:** ruled out by the dates (section 2), provided the public weights are the ones the paper describes. If the repository states a later training cut-off for the public weights, the test period starts after that date instead; this is checked before the run.
- **The pre-training set may contain SPY itself up to June 2024.** That is why only later dates are tested.
- **Third-party code:** it runs only inside a Modal container that holds nothing but SPY bars. It is never installed on train2 or the laptop.

## 8. What needs the owner's yes before the run
- **Download, inside the Modal container only:** the Kronos code (github.com/shiyu-coder/Kronos, MIT licence, a few MB) and three files sets from Hugging Face: `NeoQuasar/Kronos-base` (about 400 MB), `NeoQuasar/Kronos-small` (about 100 MB), `NeoQuasar/Kronos-Tokenizer-base` (tens of MB). Sizes are estimates from the parameter counts; the licence of the weights is not stated on the page read (the code is MIT).
- **Modal cost:** a hard cap of US$1.00, on a small GPU. A smoke run of 64 forecasts is timed first; the full run starts only if the projected cost is under the cap. Modal spend so far on this work is an estimated US$6 to US$7 of the roughly US$8 limit, so this would reach the limit.

## RESULT (2 Dec 2026): NO LEAD; closed without variants
Full text in `CYCLE_LOG_0dte_v1.md`, "K1 RESULT". Kronos-base: 755 trades, +12.24 cents a trade, day-clustered t 1.32, halves +20.33 / +3.27, above 96.2% of random draws; the plain reversal control made +13.10 cents (t 1.73) on the same rule, so Kronos does not beat it. All decisions: rank correlation with the realised move -0.011, hit rate 48.9%. Section 6's precision estimate was wrong: the traded moments have a standard deviation of 195 cents, not 65, so the standard error was about 9 cents, not 2. Only Kronos-base was run (cost cap). Cost about US$1.20.
