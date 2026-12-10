# Plan: confluence model for 0DTE / 1DTE (owner 1 Dec 2026; filed before any build or result)

Owner: "go all the way back to lean model testing, inputs blended with my strategies that returned highly ... no one strategy should only
include one TA, should be many types of TA + pattern confirmation + trend confirmation like I have told you in the replays."

## What already failed (so this is not another lap)
- **Lean 18-input direction model (26 Nov):** no pass on direction at 15 min / 60 min / to the close, on 2016-23 and on 2024-25.
- **Patterns added to it:** nothing gained.
- **Minute learner with 926 inputs:** overfit.
- **Single-indicator books (Bollinger A-D):** equal to random.

All of those scored a direction forecast (AUC), or one indicator at a time.

## What is different now
1. **Target = money in the quick-exit frame, on real quotes.**
   - A same-day ATM option with a take / cut exit costs about 1 point of premium over random (book R: −0.1%, 1 Dec).
   - So the model is asked "which moments beat random by 2+ points of premium?", not "which way does SPY go?".
2. **Confluence, as the owner reads a chart.** A decision exists only when three blocks agree. The model ranks those moments.
   - **Trend block (sets the side):**
     - the forming daily and 4h candle shape and Bollinger middle line;
     - the EMA stack 8 / 20 / 60 / 120 / 250 (hold / break / rejection);
     - the 1h and 15m middle-line state.
   - **TA block (several families together):** Bollinger position on 1m / 5m / 15m / 1h, RSI(6), NEW0 (short / mid / long), MACD, volume surge, VWAP.
   - **Pattern block (confirmation):**
     - a solid confirming 1m candle, or 2-3 one-minute rejections at a level;
     - an earlier significant swing high / low held or broken;
     - not chasing a stretch (no call at the 1m / 5m upper band, no put at the lower band).
   - **Plus the lean 18 inputs** and the conditions that paid in his real trades at flat size: first setup of the day, calls 10-11, puts once price is in the bottom third of the day's range.
3. **Lots of training data, not his 600 trades:** every 1-minute confluence moment in SPY 2016-2023.
   - Label: the quick-exit outcome, a triple barrier on SPY scaled to the option's +8% / −11%, with a 15-minute limit.
4. **Find, then confirm, on real quotes:**
   - fit on 2016-2023 (SPY moves);
   - choose the cut-off and the exit on SPX quotes 2 Jan 2024 - 30 Oct 2025;
   - confirm ONCE on SPY quotes 3 Nov 2025 - 30 Oct 2026;
   - then the paper bots.
   - 1DTE is run beside 0DTE on the confirm year (the 1-day database).

## Fixed before running
- **Models:** regularised logistic + depth-2 boosted trees (the existing NumpyGBDT). No deep model.
- **Trades:** moments in the model's top fifth of the confluence set; at most 2 a day; none after a loss that day (his rules).
- **Controls:**
  - a random book on the same days;
  - the "any one block removed" versions (trend only, TA only, pattern only), to show whether confluence adds anything;
  - calls and puts apart;
  - the result without the best 3 trades;
  - both halves of each period.
- **PASS on the confirm year:**
  - mean at ask / bid > 0;
  - at least 3 points above the random book;
  - > 0 without the best 3 trades;
  - > 0 in both halves;
  - the full confluence beats each single-block version.
- **Looks:** every one is counted. The confirm year has had 9 Bollinger-book looks and 28 v3 / v4 looks; this adds 1 (+1 for 1DTE).

## Dates (AEST)
- **Fri 4 Dec:** features and labels built; the 2016-23 fit; the SPX 2024-25 table.
- **Mon 7 Dec:** the confirm-year result, 0DTE and 1DTE.
- **A pass** goes onto the paper bots as a new book the same week.
