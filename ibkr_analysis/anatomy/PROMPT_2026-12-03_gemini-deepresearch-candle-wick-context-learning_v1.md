# Deep Research request: what candle wicks and bodies say in context, and how a model can learn it

Please research, across any liquid market (stock indices and index futures, ETFs, single stocks, FX, commodities, crypto) and any timeframe from 1 minute to 1 day, the questions below. Academic papers first, then serious practitioner research; say clearly which is which. For every claim give the source with a link, the market and sample years, the timeframe, the exact definition used, and the effect size as reported (write "not reported" when a number is missing). Do not invent numbers. If the evidence is weak, mixed or absent, say so plainly; an honest "this has not been shown" is more useful to us than a confident summary.

## Background (prior observations to confirm or refute)
From our own testing on liquid markets at 1- to 15-minute horizons:
- Single candle patterns, static indicator thresholds and simple sums of "reversal signs" did not predict reversals after costs.
- After sharp short-term pushes, price more often continued or stalled than reversed.
- A model built mainly on momentum readings (short-period RSI, position inside volatility bands, slope) gave almost all its weight to those readings and very little to candle shape. Experienced discretionary traders disagree: they read wick size, body size and the SEQUENCE of the last few candles as an inseparable part of momentum.
- Two examples traders point to: (1) after a run of large same-direction bodies, one long wick against the run with a small body, at or beyond the outer band, followed by a long sideways stall rather than a reversal; (2) several candles in a row with long wicks against a push at the band ("absorption"), followed by a sharp snap-back.
- A blind test in which an analyst read charts cut at the decision point did not beat simple baselines, while the same reads looked convincing with hindsight.

## Questions
1. **Evidence on wicks (shadows) and bodies as predictors.** Upper and lower shadow length, body size, close location within the range, and range expansion: do they predict the next return, volatility, or continuation vs stall vs reversal? At what horizons and in which markets? Include quantitative factor research on shadows (for example "upper shadow" / "lower shadow" factors in equity cross-sections, including Chinese A-share research), range-based measures, and any intraday studies. Does the meaning depend on location (at a band, at an earlier high or low), on momentum (RSI zone), on the prior run length, on volume, or on time of day?
2. **Sequences, not single candles.** Evidence that patterns across 2-6 candles (wick then follow-through, repeated wicks against a push, shrinking bodies with growing wicks) carry information beyond single candles. Any formal tests, and how they controlled for data snooping.
3. **The "stall" outcome.** Research that separates continue / pause (consolidation) / reverse after a push, rather than only up / down. How is a stall defined and measured? Is a stall predictable, and from what?
4. **Inside-the-bar information.** Whether the order of high and low inside a bar, where volume traded inside the bar (bar VWAP vs close), or volume at the wick explains what a wick means (rejection vs absorption vs news spike).
5. **How to feed candles to a learning model.** Representations of OHLC(V) sequences for machine learning: hand-built shape features vs learned encoders (1-D convolution, transformers, images of charts as in "(Re-)Imag(in)ing Price Trends"), normalisation choices, multi-timeframe stacking. Self-supervised or supervised PRETRAINING on many instruments and later fine-tuning on one: does it help at intraday horizons, and what are the documented failure modes?
6. **Letting the model weigh candles against momentum without hard-coding it.** Architectures or constraints that make a model read candle structure first and use momentum indicators as modifiers (interaction terms, gating, monotonic or grouped constraints, attention over candles conditioned on indicator state), and evidence on whether such structure beats an unconstrained model out of sample.
7. **Labels and honest evaluation.** Labelling for continue / stall / reverse (triple-barrier and variants, barrier sizes scaled by volatility, horizons), avoiding look-ahead and the overlap leakage between neighbouring samples (purging, embargo), and judging a new model when most of the usable history has already been used by earlier designs (forward testing, deflated Sharpe, held-out markets as a substitute for held-out time).
8. **Reasons this may not work.** Evidence that candle-shape information is fully priced, decays after publication, or only appears before costs. What would have to be true for wick context to be worth trading at minute horizons?

## Output
- An executive summary of at most 10 bullets.
- One section per question, each ending with a verdict: supported / mixed / not supported / not studied.
- A ranked list of the 10 most promising, precisely defined, look-ahead-free candle or wick features or representations to test, each with its definition, horizon, the strongest source, and the data it needs.
- A short list of what has been tested and failed, with sources.
- A source list split into peer-reviewed papers, working papers, books and practitioner material, with links.
