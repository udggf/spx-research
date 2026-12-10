# Deep-research prompt: improving an intraday interaction-surface ranking model for SPY without overfitting (v1, 10 Dec 2026)

Paste everything below the line into the research tool.

---

I have an intraday SPY model whose ranking of trade moments works out of sample, but whose money edge is too small and too concentrated
to be sure of. I want evidence-based ways to make it stronger and more robust. Please answer with methods that have published or
well-documented out-of-sample evidence, and say how each could overfit.

## The model as it is (frozen; I will test any change on new data only)
- **Decision:** every 5 minutes in the US session, choose between two fixed actions ("call target" = a long SPY move with a profit target
  and a stop, "put target" = the mirror). Median hold about 23 minutes. One position at a time.
- **Inputs (20, all intraday, restarted each day):** eight candle and sequence summaries over 3-20 bars (5-minute body, body persistence,
  tail asymmetry, range expansion, progress of highs and of lows, lowest / highest distance from a moving middle line over 4 bars); six
  momentum and stretch inputs (position in 1-, 5- and 15-minute volatility bands, 5-minute slope, acceleration, 5-minute RSI); six
  context inputs (volume against the same minute of the last 20 days, band width, distance to support and to resistance, time of day,
  a larger-timeframe side).
- **Model:** a ridge regression on main effects (splines with knots at the 20th / 50th / 80th percentiles) plus pairwise interaction
  "surfaces" (candle x momentum, each modulated by volume, band width, room to the nearest level, time of day and the larger frame).
  Outcome in volatility units. Penalties chosen by cross-validation sat at the top of their grids, so predictions are heavily shrunk:
  predicted size about 1 unit where real outcomes of the top moments are 9-14 units.
- **Entry:** rank only: trade when the better action's score is at or above the 98th percentile of the previous 60 sessions' scores.
- **Results, out of sample 2022 - Nov 2025 (907 trades):** +18 cents of SPY a trade before cost, +9 after a 9-cent cost, standard error
  6 cents (bootstrap p 0.084). Ranking is strong: the top 5% beat the weakest half (p 0.004); entries beat the same minutes on random
  other days (p < 0.001 before cost). But: the ten best days carry ~100% of the after-cost total; the volatile years (2022, 2025) carry it,
  calm years are about zero; an additive-only model's top moments were flat; a random-forest arm ranked worse (all its picks were puts).
- Interaction contributions to the score: break-or-stall with trend 38%, larger-frame / wall / time modulation 37%, volume and band-width
  modulation 6%, stretch with candle rejection 4%, velocity with persistence 2%, additive part 4%.

## Questions
1. **Shrinkage at the ceiling.** When cross-validated penalties sit at the top of the grid but the ranking still works out of sample, what
   does the literature say about better choices: explainable boosting machines (EBM / GA2M), GAMs with interaction selection, monotone or
   shape constraints, hierarchical shrinkage, rank-based objectives (learning-to-rank, pairwise losses) instead of squared error? Evidence
   for intraday financial data specifically, if any.
2. **Regime conditioning.** The edge lives on volatile days. What robust ways exist to condition an intraday model on regime (realised vs
   implied volatility, VIX level and term structure, dealer gamma) without fitting the regime split to the outcome? Evidence that such
   conditioning holds out of sample.
3. **Concentration risk.** When 10 days carry the whole result, which statistical tests and design choices (block bootstrap by week, trimmed
   means, day-capped P&L, stability across sub-periods) separate a real but lumpy edge from luck? What sample size would be needed?
4. **Exits.** The actions use fixed targets and stops. What evidence exists on adaptive exits (volatility-scaled targets, time stops,
   trailing stops) for short intraday holds, and on how to test exit changes without re-using the same trades?
5. **Entry threshold.** Rank-only top 2% over a rolling 60-session window. Better ways to set an adaptive threshold for a ranking model in
   non-stationary data (conformal prediction, quantile calibration, regime-specific thresholds)?
6. **What to change first.** Given the facts above, rank the three changes most likely to raise the after-cost edge on new data, with the
   reason and the overfitting risk of each, and what to hold fixed.

Cite sources with links and dates; mark claims you could not verify.
