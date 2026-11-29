# Layer 3 plan from the book library (21 Nov 2026) - PROPOSAL, nothing runs until the owner says go

Source: research\books\BOOKS_L3_momentum_volume.md (44 methods, 3.1-3.44; Crabel's methods merged as 3.41-3.44 on 21 Nov).
Layers 1 and 2 stay frozen. Design years: 2022 and 2023, reported separately. 2024 onward stays locked.

## How each method is judged (same as Layers 1-2)
Each method's OWN claim is turned into something we can count, and compared with a baseline:
- First by eye: charts with the method drawn on them.
- Then by numbers.
- A method "does what it claims" only if it beats the baseline by a clear margin (>= 3 points, day-level t >= 2), in the
  same direction, in BOTH 2022 and 2023.
- Volume is always compared with the usual volume for that time of day.

## Step 3a - volume baseline (foundation for every volume method)
- Relative volume (RVOL) per bar = volume / average volume of the same time-of-day slot over the last 20 days.
- Computed on 1m, 15m, 1h, 4h and daily.
- Methods covered: 3.29 (normalised volume, +-2 SD bands), 3.24 (>= 1.5x shock), 3.33 intraday note.
- Check: charts of SPY with volume bars coloured by RVOL. By eye: do the "big volume" bars look big to you?

## Step 3b - one candle + its volume (the owner's main question)
Methods:
- 3.10 Coulling effort vs result 2x2;
- 3.12 hammer / shooting star / doji with volume;
- 3.18 Weis bar logic;
- 3.27 Dormeier bar spread;
- 3.32 Williams 4-state facilitation index;
- 3.43 Crabel doji.

Candle "spread" is tested three ways:
- body |C-O|;
- range H-L;
- true range.

Claim tested:
- a big-volume candle that moves well (effort = result) continues;
- a big-volume candle that does not move (effort without result), or a wick rejection on big volume, warns of a reversal.

Count: after each candle class, how often the next 1, 3 and 6 bars continue vs reverse. Baseline: candles with the same
price move but normal volume.
Timeframes: 1m, 15m, 1h, 4h, daily.

## Step 3c - short sequences of candles and volume
- 3.13 stopping volume / topping-out volume (2-4 bars).
- 3.14 low-volume test of supply / demand.
- 3.11 volume divergence across trend waves.
- 3.21 shortening of the thrust (3-4 pushes, each smaller).
- 3.28 Dormeier four phases.
- 3.19 + 3.41 narrow-range contraction (NR4, NR7, ...). Claim: a range expansion follows. Count: next bar's range vs
  normal; a very clean test.
- 3.15 multi-timeframe "ripple".
- 3.42 Crabel trend-day vs non-trend-day early classification.

## Step 3d - momentum strength: price-only vs volume-weighted
- Price-only:
  - 3.3 volatility-scaled momentum;
  - 3.4 smoothed (tanh) momentum;
  - 3.5 MA alignment;
  - 3.9 HP-filtered MAs.
- Volume-weighted:
  - 3.35 VWMA, VW-MACD and TTI;
  - 3.36 VPCI;
  - 3.34 MFI-14.
- Anchored VWAP:
  - 3.23 AVWAP slope and flat-chop filter;
  - 3.25 Shannon 3-timeframe alignment.

Claims tested:
- (i) the reading describes the current move (graded like Layer 1);
- (ii) "strong" readings are followed by continuation more than at random times;
- (iii) volume-weighted versions beat their price-only twins (Dormeier's main claim).

## Step 3e - cumulative volume flow and volume from other markets
- 3.30 OBV, VPT, VZO.
- 3.31 Intraday Intensity, CMF, Twiggs.
- 3.33 PVI / NVI.
- 3.20 Weis Wave (strictly causal).
- 3.22 Renko with volume and duration.
- 3.37 capital-weighted volume and TRIN from the megacap 1-minute data.
- Options flow at bid vs ask (Layer 0 data).
- SPY vs ES volume; leveraged ETF volume.
- 3.17 delta: we have no trade-by-trade data, so only a bar-based estimate is possible (flagged).

## Parked / not Layer 3
- 3.2 (needs futures open interest; we have none).
- 3.7 (needs implied volatility by strike).
- 3.26 (single-stock short interest).
- 3.40 (statistics rules; belongs to Layer 9).
- 3.38 / 3.39 / 3.8: volatility forecasts and VIX regime. Layer 1's volatility reading is frozen, so these are scored as
  "challengers" only, reported, not adopted, unless the owner reopens Layer 1.
- 3.16 news-release volume: the data has FOMC / CPI / NFP day flags; tested in Step 3b as a subgroup.
- 3.1, 3.6 go into Step 3d (IBS = close position in bar; SPY vs QQQ / IWM relative strength).

## Layer 2 note
BOOKS_L2 (10 methods: floor pivots, Donchian, 3-bar pivots, Wyckoff ice / axis lines and channels, anchored VWAP anchors /
role reversal / handoff, 3-touch trendlines) and Crabel 2.11 (stretch, ORB levels) were not in the frozen Layer 2.
Anchored VWAP is the most distinct new level type. Owner to decide: a short Layer 2 addendum later, or leave Layer 2 as frozen.
