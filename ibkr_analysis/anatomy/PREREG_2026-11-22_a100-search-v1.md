# A100 search v1 - pre-registration (written 22 Nov 2026 BEFORE any money result is seen)
Owner 22 Nov: "we won't make decisions; let the A100 decide based on the best data and strategies we have." The rules below decide;
nothing is chosen by hand after a result is seen. Kit: D:\0dte\colab_kit\anatomy_a100 (a100_main.zip, a100_lockbox.zip, notebook).

## Data and signals
- SPY 1m, one source (frozen Layer 0), 2016-2023 in the main bundle; 2024-01-02 .. 2025-10-31 in the lockbox bundle (opened once).
- 72 setup x timeframe combos (65 + 7 Carver EWMAC added 22 Nov before any run) = every Layer 4 identification PASS (LAYER4_IDENTIFICATION_PASSES_v1.md), detection code unchanged
  (a100_signals_v1.py, local only: the owner's rule leaves the laptop only as event times named OWN_rev). Look-ahead check
  (5B.12 T-N): rebuilding on data cut at 2020-12-31 gives identical events up to 2020-12-23 (export_log.txt).
- Design = 2016-2019 (daily setups start 2017: SMA200 warm-up), confirm = 2020-2023, lockbox = 2024-25.

## Trade model (frozen Layers 5-8)
- Instrument SPY shares (Layer 5). Costs (Layer 7): $0.009 a share round trip; market fills (next open, confirmation entry, stops,
  time / clock exits, end of day) pay $0.01 a share; limit fills (signal-close limit, deeper limit, targets) pay no slippage.
  Limits fill only if price trades 1 cent through. Stop and target in the same minute: the stop counts.
- Governor (Layer 6): one position at a time (E), at most 2 trades a day (B), no new trade that day after a loss (A), flat by the
  close (D; a signal on the 16:00 bar trades the next session). C (no SPX outside US hours) and F (size cap) do not bind here.
- Five searched settings per setup (5B.12 / 5B.23 cap):
  1. entry: limit at the signal close (5 min) / next open / confirmation (close beyond the signal bar within 3 bars; 15m and 1h only) /
     limit 0.25, 0.5, 0.75, 1.0 ATR better (30 min);
  2. stop: signal-bar extreme + 0, 0.25, 0.5, 0.75, 1.0, 1.5 ATR, or entry -/+ 1, 1.5, 2, 3, 4 ATR;
  3. time exit 30 / 60 / 90 / 120 min / close, each with or without the Crabel 10-minute clock;
  4. profit: none / full at 1, 1.5, 2, 3 R / half at 1 R then stop to breakeven;
  5. higher-timeframe Layer 1 state: any / with the trade / against it.
  7 x 11 x 10 x 6 x 3 = 13,860 configurations per setup, 997,920 in all; every one is counted as a trial.

## Choice (design only)
- Per setup, configurations with >= 60 design trades. Score = median day-clustered t of the configuration and its grid neighbours
  (one step along one setting). The setup's choice = highest score; it needs its own t > 0 and score > 0 (plateau, not peak).
- Deflated Sharpe (Bailey & Lopez de Prado) of the choice, with N = all scored configurations: reported, not a gate.

## Gates (all must pass) -> finalist
1. Confirm 2020-23 with the frozen choice: >= 30 trades, mean net > 0, >= 3 of 4 years positive, and the one-sided day-clustered
   p passes Holm-Bonferroni at 5% across all setups that reach confirm.
2. Random-entry benchmark (5B.20 / 4B.42): 8,000 runs of random bars of the same timeframe, same direction, same signal count per year,
   same configuration and governor; the setup's 2016-23 net total beats >= 90% of them.
3. Monte Carlo (5B.21): 2,500 bootstrap resamples of daily P&L 2016-23; report the 95th-percentile drawdown and P(total < 0).
   Gate: P(total < 0) < 5%.
- Reported for every finalist: expectancy x trades a day (5B.23), Sharpe, trades a year.

## Book and lockbox
- Book = all finalists together under one governor (first signal wins). No weights are fitted.
- Lockbox (run once, after the finalists and book are printed and saved): each finalist and the book on 2024-25 with frozen
  settings. Pass = mean net > 0. The result is reported as it falls; nothing is re-chosen after it.
- Real money stays the owner's switch whatever the lockbox says.

## Owner confirmations (22 Nov 2026, before any run)
- Rule D kept: daily setups trade the next session intraday, flat by the close.
- Gates, costs and lockbox accepted as written above.
- Scope v1 as written (trailing stops, sizing, too-rare / failed items left for a possible v2).
- Where it runs: pending (the search uses CPU cores only; a GPU is not needed).

## STAGE 2 - strict ML filter on top of the rules (added 22 Nov 2026 on the owner's instruction, BEFORE any run)
Owner: "it should look at multiple timeframes at each decision time" (past models saw one timeframe).
- Question: can a model learn WHICH signals of the 72 setups to take? It never invents trades: it only keeps or skips signals.
- Inputs at the signal minute, every one known at that minute (a100_features_v1.py; covered by the look-ahead check):
  - the same indicators on EACH timeframe 5m, 15m, 1h, 4h, daily, read from the last COMPLETED bar of that timeframe: Layer 1
    state, distance to the last swing high / low, EMA20 position and slope, MA 3/10/21 alignment, MACD histogram, RSI 14,
    Bollinger z, Keltner position, ATR% and its ratio to its own median, relative volume, close position and body in the bar,
    3- and 10-bar return, NR4 / NR7 / inside bar, EWMAC 4:16 and combined forecast;
  - the FORMING 1h, 4h and daily bar so far (return from its open, position in its range, range so far / ATR);
  - cross-timeframe agreement (how many timeframes are up / down, and agree with the trade);
  - session: minute of day, weekday, gap, distance to prior-day high / low / close, opening range, session VWAP, nearest active
    Layer 2 level above / below, VIX prior close, its 1-day change and 1-year percentile;
  - the signal: setup, timeframe, direction, signal bar shape.
  - confluence (owner 22 Nov: "50 of 100 indicators in a trade vs none in others"): 72 indicator votes (13 indicators x 5
    timeframes, the 3 forming bars, VWAP, prior close, gap, opening range), each up / down / neutral; inputs = share agreeing with the
    trade, share against, net, per timeframe, and per indicator across timeframes. [info] report: result by agree-share bucket,
    2016-19 and 2020-23 (not a gate, not used to choose anything).
- Label: net bp of the signal traded with that setup's stage-1 setting (chosen on 2016-19) and no governor.
- Model: LightGBM (L2 on the label clipped at its 1st / 99th training percentile; setup as a categorical input). Training 2016-19
  only; inside it, walk-forward by year (fit on all earlier years, predict 2017, 2018, 2019 - no year is used for its own fitting);
  a fixed grid of 8 settings (leaves 7 / 15 x minimum leaf 100 / 300 x 150 / 400 rounds; learning rate 0.03; no early stopping).
  Take-threshold from {-1, 0, 1, 2, 3, 5, 8} predicted bp. Setting and threshold = the pair (56 tried, all counted) with the highest
  day-clustered t of the governed book on the stacked 2017-19 out-of-year predictions, with >= 100 trades. Final model refit on
  2016-19 with that setting; frozen with its threshold.
- Books compared on 2020-23 (one shot): RULES-ALL = every setup with a stage-1 setting, one governor; ML = the same signals kept
  only if predicted bp > threshold, one governor.
- Gates (all): ML confirm mean > 0 and t >= 2; ML beats RULES-ALL on paired daily P&L (one-sided p < 0.05); ML total still > 0
  without its 2 best days; ML beats >= 90% of 2,000 random filters that keep the same share of signals.
- If stage 2 passes, the lockbox also scores the frozen ML book once. If it fails, stage 1 stands alone.
- Info only (not a gate): the same model refit each year on all earlier years (expanding walk-forward) on 2020-23.

## ADDENDUM 1 (22 Nov 2026, BEFORE any run; owner "continue") - from Antigravity's round-2 plan (A100_V1_vs_ANTIGRAVITY_PLAN_v1.md)
All REPORTED, none is a new gate; the gates above are unchanged.
1. PBO (CSCV, Bailey et al.; AFML 11): per setup, on the design-period daily P&L of a fixed random sample of 2,000 qualifying
   configurations (>= 60 design trades; seed 11) plus the chosen one. 16 equal blocks of design days, all 12,870 half / half splits,
   in-sample best by per-day Sharpe, PBO = share of splits where that configuration's out-of-sample Sharpe ranks at or below the median.
2. Concentration (AFML 14): for every chosen setup, on confirm and on 2016-23: HHI of positive and of negative daily P&L
   ((sum w^2 - 1/n) / (1 - 1/n)) and the total without the 2 best days.
3. Cost speed (Carver ch. 12): annual cost / annual standard deviation of daily P&L (both bp), cost per trade from the cost model
   ($0.009 a share + $0.01 for each market-filled leg: entry by config, exit counted as market). Flag > 0.13.
4. Stage-2 inputs (AFML 17-19), per timeframe 5m / 15m / 1h / 4h / daily on completed bars, 20-bar windows unless stated:
   Corwin-Schultz spread, Roll spread, Amihud illiquidity, bulk-volume VPIN (buy share = Phi(change / 50-bar sd)), fractionally
   differentiated log close (d = smallest of 0.1 .. 1.0 whose ADF t, lag 1, beats -2.86 on 2016-19 bars only; weights to |w| < 1e-4),
   Kontoyiannis entropy of the last 100 bars' returns coded in 10 bins (bin edges from 2016-19 bars only), window 50.
   30 inputs (6 x 5 timeframes) added to the 144; the look-ahead check is rerun on all of them before the kit is used.
