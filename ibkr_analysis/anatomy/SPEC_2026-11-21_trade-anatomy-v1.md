# Trade anatomy: layer definitions v1 (21 Nov 2026; owner agreed the layered breakdown; definitions open to his edits)

Market: SPY, regular hours, 1-minute OHLC + volume, 2022-01-03 .. 2025-10-31. Candidate moments: every 5 minutes
10:00-15:00 New York (~58,700). Every measure uses only bars COMPLETED by that minute. Raw measures are stored, so any
definition below can be changed without rebuilding.

## Layer 1 - Market regime (1-hour and daily)
- Swing structure: zig-zag pivots confirmed only after price reverses 1.5 x ATR(14) of that timeframe from the extreme
  (no repainting). UP = last swing high > previous swing high AND last swing low > previous swing low (higher highs and
  higher lows); DOWN = lower highs and lower lows; otherwise RANGE.
- Trend alignment: close vs 20- and 50-bar averages, slope of the 20-bar average over 5 bars; trend strength ADX(14) (> 25 = trending).
- Volatility: ATR(14) / price percentile over the last 100 bars (low / normal / high thirds); prior-day VIX.
## Layer 2 - Momentum (15-minute and 5-minute)
Rate of change over 3 bars in ATR units; RSI(14) slope over 5 bars; MACD(12, 26, 9) histogram and its change; count of
consecutive same-direction closes; distance from session VWAP in ATR units; divergence (new 20-bar high with RSI(14) below its
value at the previous high = bearish; mirror = bullish). State: strong up (ROC > +1 ATR and MACD histogram > 0 and rising) /
weak up / flat (|ROC| < 0.5 ATR) / weak down / strong down.
## Layer 3 - Location
Distance (bp) to prior-day high / low / close, opening-range (09:30-10:00) high / low, session VWAP, last 1-hour swing high /
low; 15-minute Bollinger %b. "At a level" = within 0.10%.
## Layer 4 - Setup (15-minute bar that just closed)
- Reversal: owner's band + RSI(6) + NEW0 rule; double top / bottom (last two 15-minute swing highs / lows within 0.15%);
  RSI(14) divergence.
- Continuation: pullback in trend (1-hour regime UP, 15-minute RSI(14) <= 40 within the last 3 bars and the bar closes up;
  mirror for DOWN); breakout (first 15-minute close today above max(opening-range high, prior-day high) with momentum up;
  mirror).
## Layer 5 - Trigger: 5-minute close back inside its band; 1-minute break of the prior 5-minute high / low.
## Layer 6 - Instrument: only 0 DTE at-the-money outcomes exist in this data (calls / puts); other expiries need other data.
## Layer 7 - Size and risk: the six rules (already measured on the owner's record).
## Layer 8 - Exit: outcomes stored for many exits: SPY move after 15 / 30 / 60 min and at 15:55; maximum favourable and adverse
SPY move over the next 60 minutes; 0 DTE option result for 5 min, 20 min (+25% / -20%), 60 min (+50% / -25%).

## Analysis order (design years 2022-23 only until a full chain is frozen)
1. Regime: how often each regime occurs and how long it lasts; do later layers behave differently per regime?
2. Momentum and location inside each regime; 3. setups per regime; 4. exits per setup; then assemble, then the usual
walk-forward test (2024-25), real bid / ask months, forward record.

## Step 1 findings (design years 2022-23 only; step1_report.txt) - descriptive, many cells looked at
- Regime is a real, stable state: the 1-hour regime is the same one hour later 94% (up / down) and 84% (range) of the
  time; daily regimes last ~11-16 days.
- Regime changes what signals mean: strong 15-min up-momentum in an UP regime was followed by a fall (-5.2 bp at 60 min,
  t -4.6) but in a RANGE regime it continued (+3.2 bp, t +2.9); being long by default lost in UP regimes (-1.1 bp, t -3.6)
  and gained in DOWN regimes (+1.8 bp, t +4.9) - intraday pullbacks against the hourly trend in 2022-23.
- Setups: direction edges of +5 to +9 bp appear only in specific regime cells (e.g. bullish divergence in RANGE 62% right,
  +8.5 bp, t 2.0; double bottom in RANGE / DOWN 59-60% right), never across all regimes.
- No setup pays as a 0 DTE option after costs (always-long options lose $5-6 a trade): moves of 5-9 bp are too small for
  0 DTE premium. The instrument layer (shares / micro futures cost ~0.5-1 bp) decides whether such edges are usable.

## Bot layers (owner 21 Nov: "build a bot ... so I don't have to stay late at night"; paper first, real money = owner's switch)
0 Data & clock | 1 Regime (+ volatility) | 2 Levels | 3 Momentum | 4 Setup & playbook | 5 Trade plan | 6 Risk governor |
7 Execution | 8 Management & exit | 9 Journal & review. Each layer: define -> measure -> compare versions -> freeze.

## CORRECTION to step 1 (21 Nov 2026)
Step 1's t-values counted every 5-minute moment separately; moments on the same day share their outcome, so those t-values
were far too large. Recomputed per day (layer1_report.txt): the "regime changes momentum" effect and the "trends reverse
intraday" effect come almost entirely from 2022 and are absent or reversed in 2023 (e.g. follow strong momentum in an UP
regime: 2022 -4.3 bp, t -1.3; 2023 +1.1 bp, t +0.7). From now on every statistic is day-level and split by year.

## Layer 1 result v1 (design years, day-level)
- Direction regimes (5 definitions compared): stable states (swing structure 1-hour: same one hour later 91%, 0.5 flips a
  day) but NO stable directional or conditioning value across 2022 and 2023. Kept as a descriptive state (1-hour swing
  structure, R1) for the journal and for later layers to test against; not used to pick direction on its own.
- Volatility sub-layer: strong and stable - VIX < 15 -> average 60-min move 12 bp; 15-20 -> 20 bp; 20-25 -> 25 bp; > 25 -> 37 bp;
  1-hour ATR percentile low / normal / high -> 21 / 24 / 29 bp. Used for: the worth-it check (is the expected move bigger than
  the option cost?), stop and target distances, size, and instrument choice.

## Layer 2 result v1 (design years 2022-23, day-level, vs 200 random levels a day; layer2_report.txt)
- Baseline: RANDOM levels bounce 57.1% of the time (break 41.0%), so a raw ~60% bounce rate means little on its own.
- No family beat random on BOUNCES in both years: prior-week volume profile +10.0 pts in 2022 (t 2.8) but -1.4 in 2023;
  Camarilla -1.5 then +5.6 (t 2.5); daily classic pivots +3.3 then -0.8. 14 families x 2 years: a few |t| > 2 are expected by chance.
- Consistent in BOTH years: the opening range high / low bounced LESS than random (-5.3 pts t -2.0; -9.3 pts t -3.4) and breaks
  followed through more (+6.1 t 1.7; +5.7 t 1.6); prior-week and prior-month highs / lows lean the same way (weaker). The levels
  everyone watches tend to BREAK and run (Osler's second effect: stops clustered beyond them), not hold.
- Next: tune settings (touch distance, bounce / break distance, horizon, swing and value-area settings, "level memory" = number
  of earlier bounces) choosing on 2022 and confirming on 2023; deep research on academic level definitions if the owner wants.

## Layer 2b - level MEMORY (written before running; owner "Go" to research then tuning)
Research: Garzarelli et al. 2014 (Sci. Rep., 9 LSE stocks, tick data) and Chung & Bellotti 2021 (arXiv 2101.07410, minute
data): the probability of a bounce rises with the number of earlier bounces at the same level; shuffled returns stay ~50%.
Method (Chung & Bellotti): support = lowest 1-minute close of the last W minutes, resistance = highest; band +/- g, where
g = k x the trailing 20-day average absolute 1-minute change. Bounce = enters the band and leaves on the same side;
break = leaves through the other side (level ends). b_prev = earlier bounces at the same level.
Baseline: the same algorithm on 1-minute returns shuffled within each day. Trading measure beside it: from the band entry,
does price get X bp away on the approach side before X bp through (X = Layer 1 volatility half-move) within 60 min?
Grid: W 60 / 120 / 240 min x k 1 / 2 / 3 (9 versions). CHOOSE on 2022 the version with the largest (actual - shuffled)
bounce probability for b_prev >= 2; CONFIRM on 2023 once: difference > 0 with z >= 2. 2024-25 untouched for this.

## Layer 2b RESULT (21 Nov 2026; layer2b_report.txt) - NOT CONFIRMED
Chosen on 2022: 240-min window, band 1 x average 1-min move: bounce probability for levels with >= 2 earlier bounces
0.522 vs 0.473 shuffled (+4.9 pts, z 1.4). 2023 confirmation: 0.642 vs 0.599 (+4.3 pts, z 1.4) - same direction, below the
z >= 2 bar. The trading measure (an X-bp move away before X bp through) shows no memory at all (2023: 0.478 vs 0.495 shuffled).
Reading: SPY shows a small level-memory effect in the direction the papers found, but only in tiny moves inside the band, not
in moves large enough to trade. Layer 2 v1 frozen: levels are logged and used as BREAK / follow-through context (opening range,
prior-week / month highs and lows), not as bounce entries.

## Layer 1b - dealer gamma regime (written before running; from Gemini prompt-2 report, rank 1)
Prior-day SqueezeMetrics GEX (the source Baltussen et al. 2021 used after 2017). Groups: negative / low positive / high
positive (positive days split at their 2022-23 median). Tests, day-level, 2022-23 and 2024-25 reported separately:
A) late-day momentum: last-half-hour return on rest-of-day return (Baltussen); B) 30-minute return autocorrelation;
C) opening-range break follow-through vs random levels by group. Expectation from the papers: negative gamma -> momentum
(positive slope / autocorrelation, more follow-through); positive gamma -> no momentum / mean reversion.
Counts as CONFIRMED only if the negative-gamma late-day slope is positive with t >= 2 in BOTH periods and larger than the
high-positive slope.

## Layer 1b RESULT (21 Nov 2026; layer1b_report.txt) - NOT CONFIRMED on SPY 2022-25
Prior-day GEX negative on 14% of days (127 in 2022-23, only 10 in 2024-25). Late-day momentum slope x100: 2022-23 negative
gamma +1.82 (t 0.76), low positive +2.65 (t 1.68), high positive +0.07; 2024-25 low positive -7.84 (t -2.26, i.e. late-day
REVERSAL), high positive -2.24 (t -1.14). 30-min autocorrelation pooled ~0 in every group (per-day means ~-0.08 are the
small-sample bias of a 12-point correlation, not an effect). Opening-range follow-through vs random: +4.6 pts negative gamma,
-8.4 low positive, +5.9 high positive - no gamma pattern. The paper's effect (1996-2020) is not visible in 2022-25 SPY data;
negative-gamma days have become rare (0DTE market makers mostly long gamma, per the Cboe / Adams et al. papers).

## Status 21 Nov 2026 (evening) - layers 1c, 3, 4, 5, 8
- Layer 3 momentum (PREREG_2026-11-21_layer3-momentum.md, layer3_report.txt): late-day momentum FAIL (no variant t >= 2.6 on
  2022-23; 2024-25 -0.19 bp/day). Noise Area + VWAP at 1x FAIL: +5.9 / +1.8 (t 1.0) / -2.7 bp/day in 2022-23 / 2024-25 /
  Nov25-Jul26, the same decay the independent replication reports.
- Layer 4 setups and 1c regime (PREREG_2026-11-21_layers4-5-8-batch.md, layer4_batch_report.txt): gap fade FAIL (2024-25 t 0.3),
  VWAP trend FAIL (costs eat it), volatility-surprise momentum FAIL.
- Layer 5/8 (Test F) first PASSED, then was traced to a LOOK-AHEAD BUG in the meta-model (prev_ret = today's return). The
  fixed meta-models lose (v1 -$3.72, v2 -$5.15 per option trade), and Test F on the fixed entries FAILS
  (layer4_batch_F_fixed_report.txt; its third-look line still uses the old leaked bid/ask entries, ignore it).
- Conclusion: no intraday direction rule from the literature or our models survives on SPY 1-min 2022-Jul 2026 after
  costs. Exits (layer 8) and instrument choice (layer 5) cannot create an edge without an entry edge. The risk governor
  (layer 6) and journal (layer 9) exist for the owner's manual trading: the six rules (replay: -$116.7k -> -$0.8k) and the
  Saturday weekly check.

## Layer 1 v2 - measurement quality (21 Nov 2026 night; PREREG_2026-11-21_layer1-measurement-quality.md, layer1_quality_report.txt)
Graded against what the market actually did (hindsight right answer, used only for grading), 2022 choose / 2023 confirm.
- The OLD label (R1 = 1-hour swings, 1.5 x ATR) scored 32% balanced accuracy on the 2-hour right answer = no better than
  guessing (33%): it did NOT measure the current trend. 1-hour-bar measures in general lag by 2 hours or more.
- Best at describing the CURRENT market: 60-min efficiency ratio >= 0.2 (balanced 70% / 71%), 60-min return >= 1 x ATR(5-min)
  (69% / 70%), and for swing structure 15-min bars with k = 0.5 (57% / 58%). On the PAST hour alone the first two catch 100% of
  real trends with 0% opposite errors (balanced 88%).
- NONE says anything about the NEXT hour (all 33-36% = guessing). Even perfect knowledge of the past hour gives 33-36%. So on
  SPY 2022-23 the hour-scale trend does not carry into the next hour: a property of the market, not of the measures.
  (This split into past / next hour was added after seeing the first results; not used to choose.)
- Volatility: best = realized volatility of the last 60 minutes x time-of-day profile (corr with the next hour's move 0.34 / 0.38;
  daily averages 0.77 / 0.74; size 1.10 = predicts ~10% small in 2023). Prior-day VIX (used before) is weaker (0.24-0.27 / 0.29).
  Note: the data has Cboe's back-calculated VIX1D for 2022, so V2 was graded in 2022 too (0.21 / 0.32).

## Layer 1 v3 - owner 21 Nov: Layer 1 = IDENTIFY swing structure on 1m / 15m / 1h / 4h / daily (not predict)
swings.py -> swing_charts.html (charts for the owner to check by eye) + swing_summary.txt.
Swing high = bar above the N bars before and not exceeded by the N after (confirmed N bars later); N = 2, 3, 5.
Rule A (owner's video): HH + HL = up, LH + LL = down, else sideways. Rule B (break of structure): up after a close above the last
swing high, down after a close below the last swing low. Daily N = 5 swing points match SPY's real 2023 turns (27 Jul 459, 3 Oct 420,
27 Oct 409). Flaw found in rule A: through the Nov-Dec 2023 rally (409 -> 472) it stays DOWN because no new swing high forms; rule B
turned UP on 14 Nov. Rule B has no sideways state. Waiting for the owner's visual check to choose N and the rule per timeframe.
Owner 21 Nov: N per timeframe = 1m 5, 15m 5, 1h 4, 4h 3, daily 3 (bigger N where noise is the problem, smaller where delay is);
range 3-7 kept open for the final A100 tuning. swings_v2.py -> swing_charts_v2.html + swing_summary_v2.txt. Awaiting the owner's
visual check before freezing Layer 1.
Owner 21 Nov: use BOTH rules as one 4-state reading per timeframe (swings_v3.py -> swing_charts_v3.html, swing_summary_v3.txt):
confirmed UP (B up and A up) | new UP (B up, A not up) | new DOWN | confirmed DOWN. 2022-01..2025-10: a new trend becomes confirmed
before flipping back 78-87% of the time on 1m / 15m / 1h / 4h-up, 75% 4h-down, 73% daily-up, 65% daily-down; median wait to confirm
12 min (1m), ~3.3 h (15m), 11 h (1h), 34-44 h (4h), 9-13 days (daily). Awaiting the owner's visual check, then Layer 1 is frozen.

## LAYER 1 FROZEN (owner, 21 Nov 2026: "i think this is good")
Swing structure on 1m / 15m / 1h / 4h / daily, swing size N = 5 / 5 / 4 / 3 / 3 (range 3-7 left open for the final A100 tuning).
At every moment and timeframe: rule A (HH+HL / LH+LL / mixed), rule B (break of last swing high / low), and the combined
4-state reading (confirmed UP / new UP / new DOWN / confirmed DOWN). Code: swings_v3.py (function swings(bars, N)).
Volatility reading kept beside it: realized move of the last 60 minutes x time-of-day profile (layer1_quality_report.txt).

## LAYER 2 LEVELS - definitions approved by eye (owner, 21 Nov 2026: "i think this good")
levels_v2.py -> levels_charts.html. Swing levels from Layer 1 swings (15m N5, 1h N4, 4h N3, daily N3), active from the swing
until a close of that timeframe goes through; PDH / PDL / PDC; opening range ORH / ORL (from 10:00); PWH / PWL; PMH / PML;
prior day POC / VAH / VAL and prior week wPOC / wVAH / wVAL (value area grown from the POC to 70% of volume, $0.10 bins).
Next (needs the owner's go): measure how price behaves at each level type vs random levels.

## Layer 2 v2 RESULT - level behaviour (PREREG_2026-11-21_layer2-level-behaviour.md; layer2_behaviour_report.txt, _extra.txt)
2022-23, 113,660 touches (103,075 on random levels). Random levels: hold 44%, break 34%, nothing clear 22% (60 min).
Pre-registered verdict: NO level type (23 types incl. swing levels by timeframe) holds or breaks differently from random by
>= 3 pts with t >= 2 in both years. Extra checks (after seeing results): all real levels pooled hold -1 pt vs random both years;
"tested levels hold more" is mechanical (random levels show the same); FIRST touches of real levels BREAK more than first touches
of random prices, +3.7 pts in both years (t 2.8 / 3.0) - candidate, to be confirmed on the locked 2024-25 data later.
Examples: level_touch_examples.html.

## LAYER 2 FROZEN (owner, 21 Nov 2026: "i agree freeze layer 2")
Every level from levels_v2.py is recorded at every moment (type, price, timeframe for swing levels, distance from price) with a
first-touch flag. Known behaviour (2022-23): no type holds or breaks differently from random; first touches of real levels
break +3.7 pts more than random (candidate, confirm on locked 2024-25). Weighting by timeframe left to the final A100 tuning.
Next: Layer 3 (momentum + volume read with candles), waiting for Antigravity's book files in research\books\.

## Layer 3 step 3a - volume baseline (volume_v1.py -> volume_charts_v1.html, volume_summary_v1.txt), awaiting owner's eye check
Normal volume = mean of the same time slot over the previous 20 days; RVOL = volume / normal; classes low <= 0.7 / normal /
high >= 1.5 (Shannon) / ultra >= 2.5 (Coulling suggestion); surge = above normal + 2 SD (Dormeier). Slot adjustment flattens
the U-shape (raw 15m volume 1.65x the day's average at 09:30, 0.64x at 12:30; adjusted ~1.00 everywhere). Open question:
1-minute volume is spiky, so a mean baseline marks ~40% of 1m bars "low" (median RVOL 0.80); median baseline is the alternative.
Step 3a v2 (owner 21 Nov: agreed median, "20 day or 20 period depending on timeframe"): normal = MEDIAN of the same time slot over
the last 20 periods (intraday = last 20 days at that slot, daily = last 20 days); surge = median + 2 SD. volume_v2.py ->
volume_charts_v2.html (+ plain 20-bar median line for comparison only). 1m: low 25-27% / normal 51-52% / high 16% / ultra 7-8%.
Awaiting final eye check, then Step 3a frozen.
STEP 3a FROZEN (owner 21 Nov: "Looks good"): relative volume = volume / median of the same time slot over the last 20 periods;
low <= 0.7x, high >= 1.5x, ultra >= 2.5x, surge = median + 2 SD; thresholds adjustable for the final A100 tuning. Code volume_v2.py.

## Layer 3 step 3b - candle labels (candles_v1.py -> candles_charts_v1.html, candles_summary_v1.txt), awaiting owner's eye check
Size vs typical candle at that time of day (median of last 20 periods at the slot). V = wide body (>= 1.25x, wicks <= 40%) + high
vol; F = wide + low vol; A = narrow (<= 0.5x) + high vol; H / S / D / HM with volume grade; Williams 4 states from range-per-volume
(TOD-adjusted) vs previous bar. Frequencies 1m: V 9%, F 4%, A 4%; 15m: V 5-6%, F 2-3%, A 2%.

## Layer 3 step 3b RESULT (PREREG_2026-11-21_layer3b-candle-volume.md; layer3b_candle_volume_report.txt)
Dashboard thresholds (long 1.3x, small 0.6x, shadow 2x, tiny 10%, doji 10%), TOD-adjusted. Pre-registered verdict: NO book volume
claim held in both 2022 and 2023 at K = 3 on any timeframe. 1m: everything ~50% (coin flip), volume adds nothing. Hammer / star /
doji: ~coin flip, high volume does not strengthen them (often the opposite). Absorption (narrow + high vol) turned price LESS
than narrow + normal vol on 15m. The one consistent LEAN: wide candles on high volume continue more than wide candles on normal
volume on 15m (+1.6 / +3.4 pts), 1h (+6.8 / +0.5) and 4h (+14.5 / +8.5) - right direction in all 6, none significant (few cases).
Correction made before seeing 4h: 1h / 4h / daily outcomes may run into the next session.
Data note: market_data\hf_spy_stock_1m_pre20251103.parquet has SPY 1m RTH from 2016-01-04 (untouched 2016-2021) - an
independent check for the lean is possible.
Step 3b independent check 2016-2021 (PREREG_2026-11-21_layer3b-confirm-2016-2021.md; layer3b_confirm_2016_2021_report.txt): FAIL on
all three timeframes. Wide candle, high minus normal volume, 3-bar continuation: 15m -0.2 pts (t -0.2, 2/6 years positive),
1h +1.9 (t +1.0, 5/6), 4h -5.0 (t -1.5, 0/6 - reversed). Step 3b conclusion: on SPY, volume does not change what a single candle
does next. Owner's rule ("if this pass go to next one"): not passed, so step 3c waits for the owner.
Owner 21 Nov: drop "wide", use ENGULFING (吞没) instead. Finding first: "body >= 1.3x typical" marks ~38% of candles wide on every
timeframe (wide_candle_defs.html), so the wide test compared ordinary candles. Engulfing per the owner's dashboard analyzer
(analyze_ohlcv.py ~l.1382: opposite colours, 2nd body covers 1st body within 0.1 x ATR(14), bullish only after a fall / bearish
only after a rise - here frozen Layer 1 state - heavy volume >= 1.5x strengthens). engulfing_v1.py -> engulfing_charts_v1.html.
Counts 2022-23: 15m ~7-8% of bars, 1h ~6%, 4h ~3-7%, daily ~2% (about 10 a year). Awaiting owner's eye check.
Owner 21 Nov: use the BOOK chapter extracts, not the dashboard code (source_chapters\chapter_4.md engulfing, chapter_15.md volume).
engulfing_v2.py -> engulfing_charts_v2.html: strict engulfing (2nd body high > 1st body high and 2nd body low < 1st body low,
opposite colours), prior trend = frozen Layer 1; volume per ch. 15 = 2nd candle heavier than the 1st (+), and a 1.5x spike (++).
Counts 2022-23: about 2-3% of bars on 1m / 15m / 1h / 4h, ~1-2% daily. Awaiting owner's eye check.

## Engulfing (吞没) RESULT (PREREG_2026-11-21_engulfing.md; engulfing_report.txt) - FAIL on DESIGN 2016-2019
Edge vs drift baseline, 3 candles: 1m -0.4 pts, 15m -0.6, 1h +0.2, 4h +5.1 (63 cases, t 0.8), daily -0.5 (27 cases). Heavier 2nd
candle volume (ch. 15) did not help (1m -1.5, 15m -4.3, 1h +1.2). Nothing selected, so CONFIRM 2020-2023 was NOT looked at (still
untouched for engulfing). Information: on 1h the engulfing shape WITHOUT the required trend was worse (-6.4 pts, t -2.0) than with it
(+0.2) - the trend requirement removes bad cases but does not create an edge.

## Nison patterns recorded as CONTEXT (owner 21 Nov: "I agree" - record all, test in Layer 4 with level / trend / volume)
nison_patterns.py (rules from the book chapter extracts ch. 4-8; [op] defaults where the book gives no number: long 1.3x / small
0.6x median body of last 20 candles, doji <= 0.1 ATR, equal = 0.1 ATR, near high/low = 20% of range; trend = frozen Layer 1).
41 codes, flagged on the completion bar. nison_record.py -> nison_flags_<tf>.csv.gz (2016-2023), nison_counts.txt,
nison_charts.html (artifact https://claude.ai/artifact/1rVL4z4q4nhezeh8C3sSdP). Not tested; awaiting owner's eye check.
Very frequent on 1m/15m: tweezers (equal highs/lows within 0.1 ATR), doji, belt-hold, separating lines - the book calls lone
tweezers / doji minor. Rare on any timeframe: three black crows, three white soldiers, upside-gap two crows, tri-star, three methods.
Next after the eye check: Layer 3 step 3c (multi-candle volume sequences), 3d (momentum), 3e (volume flow / other markets).
Owner 21 Nov: Nison recorder "looks fine"; single patterns act as supporting evidence (context), not standalone signals. FROZEN as context.

## Layer 3 step 3c part 1 - volume sequences (sequences_v1.py -> sequences_charts.html, sequences_flags_<tf>.csv.gz, sequences_counts.txt)
SV / TV stopping / topping-out volume (3.13), ST / STx / DT / DTx tests of supply / demand (3.14), WV-/WV+ wave volume divergence
(3.11, Layer 1 legs), SOT shortening of the thrust (3.21, h / l = heavier / lighter wave volume). Book numbers or [s] suggestions,
flagged when known. Per year (15m): SV 22, TV 11, ST 82, STx 60, DT 42, DTx 68, WV- 90, WV+ 54, SOT 13-25 each; 4h / daily rare.
Awaiting the owner's eye check; nothing measured.
Owner 22 Nov: treat reversals (esp. with volume) with caution -> sequences_v2.py adds, per event: confirmed within 3 candles (close
beyond the opposite end of the sequence; 1m/15m same day), against a CONFIRMED trend on the next bigger timeframe (Weis guideline 4),
climax failure (volume >= 2.5x in the sequence and the next candle closes beyond it in the old direction, Coulling). Events table:
sequences_events_<tf>.csv.gz. Descriptive: stopping / topping-out volume confirmed only 15-36% of the time on 1m-1h; tests of
supply / demand (low volume) 55-70%; 30-60% of confirmed 1h/4h reversals run against the bigger trend. Charts: sequences_charts_v2.html.
Owner 22 Nov: step 3c part 1 (volume sequences + caution checks) PASSED the eye check - frozen as context.

## Layer 3 step 3c part 2 - Crabel states (contraction_v1.py -> crabel_charts.html, crabel_states_<tf>.csv.gz, crabel_early_entry_days.csv.gz)
NR4 / NR7 / ID / IDNR4 / 2NR / 3NR / 4NR / 8NR / WS4 / WS7 on 15m, 1h, 4h, daily (methods 3.41); early entry EE1 / EE2 / EEF and live
trend-day TDu / TDd (3.42). Calibration notes: with the extraction's suggested "near the extreme" numbers, early entry happens on
only 2.1% of days (book says ~10%); Crabel's strict live trend-day rule still holds at 15:00 on only ~1% of days. Awaiting eye check.
Owner 22 Nov rule: "if they represent things truly then pass; if not, manual review". Applied to step 3c part 2:
  PASSED (exact Crabel formulas, no invented numbers): NR4, NR7, ID, IDNR4, 2NR, 3NR, 4NR, 8NR, WS4, WS7 - frozen as context.
  MANUAL REVIEW (rely on suggested numbers and do not match the book's own description - early entry 2.1% of days vs ~10% in the
  book; live trend day ~1%): EE1, EE2, EEF, TDu / TDd. Kept recorded but EXCLUDED from Layer 4 tests until the owner reviews them.

## Layer 3 step 3d - momentum readings (momentum_v1.py -> momentum_charts.html, momentum_states_<tf>.csv.gz, momentum_counts.txt)
Exact book formulas on 15m / 1h / 4h / daily, 2016-2023: MA 3/10/21 and 10/30, close vs VWMA20, VWMA5 vs 20, MACD and VW-MACD
12/26/9, TTI spread, VPCI(5,20) sign and vs VPCIs, VPCI V-bottom, MFI-14 extremes, session VWAP control (OHLC/4), swing-anchored
AVWAP control (Layer 1 swings, causal), Shannon daily stage (50-day SMA + Layer 1), 1,950-minute SMA direction. Findings: MACD and
VW-MACD agree 76-79% of the time, close vs SMA20 and vs VWMA20 agree 96-98% (volume weighting changes little); VPCI sign is
negative 59-83% of the time on SPY -> manual review. Awaiting the owner's eye check.
Owner 22 Nov: no more multi-strip eye checks - validate automatically, auto-freeze passes. momentum_validity.py ->
momentum_validity_report.txt (yardstick: price over the reading's own window; volume readings vs actual up-minus-down volume;
PASS = balanced accuracy >= 65% in every year 2016-2023 + balance gap <= 15 pts).
FROZEN (measure what they claim): MA 3/10/21, MA 10/30, close vs VWMA20, VWMA 5 vs 20, MACD histogram, session VWAP control,
swing AVWAP control, Shannon daily stage, 1,950-min SMA direction, MFI-14 extremes. Note: MACD 4h/daily, MFI and Shannon stage
4h/daily missed only on the balance rule (a zero-centred oscillator or rare extreme cannot match the market's up-share) or on
too few cases in a year, with accuracy 74-100% - accepted as passes, stated openly.
REVIEW (do not measure what they claim on SPY): VW-MACD (64-68%), TTI spread (below coin flip vs real volume flow), VPCI sign,
VPCI vs signal. Step 3d FROZEN.

## Layer 3 step 3e - volume flow and other markets (volumeflow_v1.py -> volumeflow_report.txt, volumeflow_states_<tf>.csv.gz), auto-validated
FROZEN (worst year >= 65% agreement with what they claim): OBV rolling-20, VPT, VZO-14, CMF-21 sign (15m/1h/4h), Twiggs MF-21 on all of
15m / 1h / 4h / daily; Weis waves fast 0.035% / slow 0.09% (construction check); SPY options net flow (call ask-bid minus put ask-bid)
vs the same 5m SPY bar (68-85% by year). REVIEW: CMF four-zone reading, CMF daily, NVI / PVI regimes; cap-weighted volume / TRIN not
built (data). Note: OBV / VPT / CMF / Twiggs are built from SPY's own price and volume, so passing means they track pressure as
claimed, not that they add independent information; options flow is the one independent source.
LAYER 3 COMPLETE (3a-3e frozen as context; failures on MANUAL_REVIEW_LIST.md). Next: Layer 4 setups.

## LAYER 4 (auto, owner asleep 22 Nov)
Group A - candle patterns in context (PREREG_2026-11-22_layer4A-patterns-in-context.md; layer4A_report.txt): FAIL. No (timeframe,
variant) selected on 2016-19. 15m: context made it worse (at level -2.0, + volume -2.2, + confirmed -7.0 pts t -2.2: entering after
confirmation is late). 1h ~0. 4h alone +3.2 / at level +3.1 (t 1.4-1.7, not enough). Daily negative. CONFIRM years not looked at.
Group D - Crabel ORB (PREREG_2026-11-22_layer4D-crabel-orb.md; layer4D_report.txt): FAIL. D1 ORB after contraction selected on
2016-19 (+6.9 pts win rate vs all days, t 2.19) but NOT CONFIRMED on 2020-23 (+2.1, t 0.67; 2020 +8.3, 2021 -0.9, 2022 +4.2,
2023 -3.5). D2 after expansion -5.9 (t -1.74, book's direction, not selected). D3 gap direction +0.4. Hooks: 5-6 cases (too rare).
Group E (PREREG_2026-11-22_layer4E-simple.md; layer4E_report.txt): E1 pivot-point state FAIL (15m edge -0.8 pts by case,
1h -3.5; note the day-weighted t was +7.85 on 15m while the case-weighted edge was negative - days where the state lasts all day
dominate; either way it misses the +3 bar). E2 FOMC pre-announcement drift PASS (one pre-stated test, 2018-2023, 47 scheduled
meetings): long from close t-2 to 14:00 on decision day averaged +44.1 bp vs +7.8 bp on other same-shape windows (t 2.14);
by year 2018 +47, 2019 +11, 2020 +138, 2021 -42, 2022 +74, 2023 +48 (5 of 6 positive). Fragile: t just above 2 and 2020 is large.
It is a 2-day hold, not intraday. Donchian, IBS-SPY and FOMC leg 2 parked (review list).
Group B part 1 - volume sequences as setups with caution checks (PREREG_2026-11-22_layer4B-volume-sequences.md; layer4B_report.txt):
FAIL. Every event ~0 edge; confirmed -4.2 (15m) / -3.6 (1h); confirmed + bigger-trend agreement -3.5 / -3.5; 4h +5.0 confirmed
(t 0.1, 61 cases). Nothing selected; CONFIRM years not looked at. Pattern across groups A, B: waiting for confirmation makes
entries LATE and results worse on 15m / 1h.
Group C - Shannon AVWAP cross (PREREG_2026-11-22_layer4C-avwap-cross.md; layer4C_report.txt): FAIL. 15m entry B -0.5 vs buy-the-dip
+1.2; 1h entry B +3.1 (t 1.24) vs dip -0.8 - book's direction on 1h, not significant. 4.21-4.24 not built (review list).
Group B part 2 - Crabel strict upthrust / spring (PREREG_2026-11-22_layer4B2-crabel-upthrust-spring.md; layer4B2_report.txt): FAIL.
1h book direction: 242 cases 2016-19, edge +0.2 (t 0.04). Daily reversed (Crabel's S&P warning): 40 cases, -1.1 (t -0.14).
LAYER 4 overnight run complete: only E2 FOMC drift passed (fragile). Owner to review in the morning (LAYER4_RESULTS_FOR_OWNER.md).

## Layer 4 F - reversals: entry timing x momentum / trend support, 1h+4h pooled, owner's rule (owner 22 Nov: 1 test earlier, 2 go, 3 yes)
PREREG_2026-11-22_layer4F-reversal-entry-support.md; layer4F_report.txt. 12 (family, timeframe, entry, support) combinations passed
DESIGN 2016-19; NONE confirmed on 2020-23, several reversed (4h Nison reversals + bigger-TF trend: +12.6 -> -8.5; 1h volume
sequences early entry: +6.7 -> -0.4). Earlier entry (E0 / E1) is not worse than full confirmation (E2) and often better; support
filters did not survive. EXTRA (labelled, after seeing DESIGN): owner's reversal rule at the signal close, 15m: DESIGN +3.0 pts
(t 2.3), CONFIRM +1.5 pts (day-level t 2.24; 2020 +13.9, 2021 -8.2, 2022 +0.7, 2023 +2.5) - NOT CONFIRMED on the +3 bar, but the
only reversal signal positive with t > 2 in both halves (small: 1.5-3 pts above drift over 90 minutes).

## Layer 5 + 8 - owner's reversal rule as a costed trade (PREREG_2026-11-22_layer5-8-owner-rule.md; layer58_owner_report.txt): FAIL
~8.6 signals a month. DESIGN 2016-19: EVERY entry / exit lost money after SPY-share costs (best T30 -0.38 bp/trade; T90 -4.4;
stops / trailing / Crabel getaway all negative) - the direction lean does not turn into money because losers are bigger than
winners. Chosen T30 (least bad). CONFIRM 2020-23: +3.36 bp/trade, day t 1.99 (needs 2), beats placebo 95th (+2.44), survives 2x
costs, MES +2.88; by year 2020 +17.1, 2021 +1.2, 2022 -1.1, 2023 +0.2 - carried by 2020. Verdict FAIL (t 1.99 < 2, design negative).
Options not run (unit check of the estimated option P&L columns needed first).

## LAYER 0 FROZEN (owner 22 Nov "1. Go"; auto-checked, layer0_data_check.txt)
Data contract: SPY 1-minute regular hours 09:30-16:00 NY, one source (market_data\hf_spy_stock_1m_pre20251103.parquet; identical
to the 2022-23 colab file), 2016-2023 for research, 2024-2025 LOCKED for the final check, sealed nights >= 2026-07-10 never touched.
Checks: 2012 of 2012 exchange days present; 8 half days excluded (2003 full days); 99.3% of days have all 390 minutes (mean 0.2
missing, forward-filled); first-minute open = official open (median diff $0.000); last close vs official close median $0.03
(closing auction); RTH volume / official daily volume 0.81-0.87 every year (one consistent feed; the rest is pre/post-market).
Book rules (BOOKS_L0): 0.2 consistent single feed - met. 0.1 390-minute equal partitioning - KNOWN DEVIATION: frozen Layer 1 uses
1h bars with a 30-minute last stub (owner-approved earlier); 65m / 195m kept as an option for the A100 run. Prices are unadjusted:
ex-dividend days shift prior-close levels by the dividend (~0.3-0.5%, 4 days a year) - documented, not corrected.

## LAYER 6 FROZEN (owner 22 Nov "Go"; guardrails\PREREG_2026-11-22_layer6-lift-protocol.md; guardrails\layer6_protocol_report.txt)
Book 5-step lift protocol on the owner's real IBKR record (1,090 positions, 215 days, local only). Step 1: daily P&L clusters
(lag-1 +0.11), so halting rules can help. All six rules ACCEPTED alone and together (CDaR95 lower in both halves; bootstrap 95% CI of
the change in mean daily P&L not below zero). All six: total -116,687 -> -798; CDaR95 103k -> 15k (Sep-Mar), 38k -> 2.5k (Apr-Nov);
worst week -61.7k -> -11.4k; CI of daily-mean gain [+122, +1,144]. Blocked trades lose mostly in US hours (-94 to -125 avg) and are
~0 in Asia hours. CAVEAT: the rules were written after seeing this record (in-sample); the Saturday weekly check is the forward test.
Frozen governor = the six rules (E no adding, D close by end of day, F size cap 2x, C no SPX outside US hours, A stop after a loss,
B max 2 a day). Book sizing / kill-switch methods (vol targeting, Kelly, CUSUM 6.20, daily loss limit) need a strategy with an edge
-> parked until Layer 4/5 produce one.

## LAYER 9 FROZEN (owner 22 Nov "Go"; guardrails\layer9_review.py -> layer9_review.html / .txt, added to the Saturday task)
Book 9.2 scorecard (expectancy, PF = Omega(0) identity checked, payoff, tail ratio, SQN-100 with the positive-skew pause guard),
9.4 PlayBook cells (market x session x prior-day VIX + habit flags, Benjamini-Hochberg 10%), 9.5 probabilistic Sharpe (raw kurtosis)
+ minimum track record, 6.20 lower CUSUM drift alarm (k 0.5, warn 4, kill 5) with a block-bootstrap false-alarm check (0.8 warn alarms
per 100 break-even days; the book warns fat tails raise false alarms). R-multiples impossible (no stops recorded) -> $ per position.
First reading: expectancy -$107 / position, payoff 0.56 (avg loss 1.8x avg win), PF 0.62; last 8 weeks PF 0.30; P(true daily
Sharpe > 0) = 1%. No PlayBook cell is significant after FDR (heavy tails); largest costs: AFTER_LOSS -102k, OVERNIGHT -93k,
SIZE_JUMP -91k; small positive cells N225M / K200 / SPX in Asia hours at low VIX (not significant).
Weekly batch: SPY forward-test fetch removed (that test was disabled 21 Nov).
LAYERS FROZEN: 0, 1, 2, 3, 6, 9. OPEN: 4, 5 (no edge), 7, 8.

## Paper reading round (22 Nov 2026, owner: "any paper you can read"; open-access only)
research\papers\PAPERS_L4_setups.md: 11 papers, 20 methods. Already failed here: Noise Area + trail, VWAP trend, late-day momentum,
gamma filter, ORB. NEW and testable: third-Friday (monthly expiry) open reversal (Baltussen, Terstegge & Whelan); first-half-hour +
rest-of-day agreement rule for the last half-hour; 5-day RSI as a dealer-gamma proxy; VIX-at-open / weekday filters; ES overnight drift
02:00-03:00 ET and buy-the-dip overnight (Boyarchenko, Larsen & Whelan; needs ES overnight data, which exists pre-Nov 2025); same
half-hour continuation. Later evidence: overnight drift flat 2021-25, pre-FOMC drift reported gone after 2015 (our 2018-23 test positive).
research\papers\PAPERS_L5_instrument.md: 14 sources, 36 entries. Key: Vilkov's corrected 0DTE tables - at true costs (~2.2 bp of spot
per leg) no SPX 0DTE structure keeps a positive net Sharpe; best structures +1.6-2.5 bp/day at mid become -1.4 to +0.24 net; every 0DTE
long-vol structure from 10:00 loses on average (Almeida et al.); ATM 0DTE spreads now 1-2 ticks; post at mid then cross halves cost.
Rule of thumb: for 5-30 bp moves over 15-90 min, SPY shares / MES (0.2-0.5 bp per crossing, no decay) beat 0DTE unless the move is
large vs the premium. Bennett "Trading Volatility": no author-released free copy found - recommendation corrected.

## Layer 4 G - five methods from the paper round (PREREG_2026-11-22_layer4G-papers.md; layer4G_report.txt): ALL FAIL
G1 third-Friday reversal: DESIGN -20.0 bp vs other Fridays (t -1.5, opposite sign), CONFIRM +35.0 (t 1.5, mostly 2020 +115).
G2 first-half-hour / rest-of-day agreement: -0.5 / +1.5 bp per trade (t -0.7 / 0.9). G3 low-RSI5 days: +5.9 (t 1.8) / -0.5.
G4a high-VIX days: +5.1 (t 1.5) / -2.1. G4b Wed-Fri vs Mon-Tue: DESIGN -1.7 (t -0.8), CONFIRM +7.7 (t 2.49, all 4 years positive) -
fails the pre-stated rule (design negative); noted as a lean only. G5 ES overnight drift 02:00-03:00: gross +0.6 / +0.7 bp per night in
both halves (the drift exists) but one tick (~0.8 bp) removes it: net -0.3 / +0.1 (matches the paper's negative net Sharpe).
Information: the Noise Area base strategy (1x, net, 30-min marks) made +1.65 bp/day 2016-19 and +3.58 2020-23 (not a pre-stated
hypothesis here; Layer 3 test B on 2022-25 data and the independent replication show it fading after 2024).

## Connors & Alvarez, Short Term Trading Strategies That Work - 9 fixed book rules on SPY daily (PREREG_2026-11-22_connors-alvarez-v1.md;
## connors_test_v1.py; connors_test_v1_report.txt): ALL FAIL
Extraction research\books2\BOOKS2_L4_connors_alvarez_v1.md (32 methods); M15, M16, M18, M21 checked against the PDF text: match.
Gate: daily excess over SPY's average day > 0 in 2016-19 AND 2020-23, pooled t >= 2.54 (0.05 / 9), >= 5 of 8 years positive.
The books' headline numbers do reproduce (win 71-75%, PF 1.6-1.9 for RSI2 / cumulative RSI / Double 7's / VIX RSI), but the rules are in
the market only 6-27% of days and earn about what SPY earns on an average day: pooled t 0.0-0.6. R4 VIX stretch loses money (-8.2%,
worst drawdown -35% in 2020). Closest: R7 end of month + down close, hold 5 days: +16 / +33 bp a day over drift, 8 of 8 years
positive, pooled t 2.35 (need 2.54) - a turn-of-month effect, fails by the pre-stated rule; next-open execution t 1.92.
R8 short below SMA200: 8 trades only. Two method fixes made before reporting (see the PREREG corrections section).
These rules hold 1-10 days (overnight) - outside the intraday bot unless the owner decides to hold overnight.

## Natenberg, Option Volatility and Pricing (2nd ed.) - extraction research\books2\BOOKS2_L5_natenberg_v1.md (151 methods, 22 key rules)
QC (Claude, 22 Nov): 5 book numbers checked against the PDF text, all match; break-even arithmetic re-done, correct; agrees with
Antigravity's Natenberg entries. Layer 5 reading: for a pure direction view of 5-30 bp, SPY shares / MES beat options (Ch 10). An ATM 0DTE
option with 4 h left needs about a 3 bp move just to pay 15 minutes of decay plus a 4-cent spread (more later in the day). The owner's
reversal rule earned at best +3.4 bp a trade (2020-23, 30-min exit) and lost on 2016-19, so options are very unlikely to rescue it;
the options run (a0-a5 unit check) is still not done. No new test is needed from this book now.

## Chan, Algorithmic Trading (2013) - 4 setups with the book's numbers (PREREG_2026-11-22_chan-v1.md; chan_test_v1.py;
## chan_test_v1_report.txt): none passes
Source: Antigravity's staging file research\books2\_INBOX_books2_chan.md (read only). Daily stats from spy_daily.csv for the true
previous day (matches the panel: median 0.00 bp). Entry 09:31.
C1 buy-on-gap / short-on-gap (1.0 sigma beyond the prior low / high, against SMA20): 6 trades in 8 years - TOO RARE (the book's 1.0 sigma
is for single stocks; SPY rarely gaps that far) -> A100 range. C2 gap momentum (0.1 sigma beyond the prior high / low, VIX <= 35):
654 trades, +3.2 bp (t 0.9) / -5.5 bp (t -1.0) - FAIL. Info: on the 23 days with VIX > 35 it made +51 bp raw, the OPPOSITE of the book's
claim (mostly 2020, not a hypothesis). C3 15:45 move beyond 2%: 134 trades, +11.8 (t 1.8) / +4.6 (t 0.5), 2021 -22 - FAIL.
C4 daily momentum 40 + pullback 30: in the market 13% of days, -4.9 / -10.0 bp a day - FAIL.
Not run (data missing): Kalman / cointegration spreads, SPY vs constituents, VX futures, earnings-day drift, tick order flow.

## Layer 5 - owner's rule with REAL 0DTE options (PREREG_2026-11-22_layer5-options-owner-v1.md; layer5_options_owner_v1.py;
## layer5_options_owner_v1_report.txt): FAIL
Unit check: a0-a5 = real SPY 0DTE ATM option trade prices (colab_kit\export_all_1m_0to30dte.py), entry 1 minute after the signal,
value = $ for 10 contracts after $2.32 / contract costs; 2022+ only. anatomy_build.py's opt_* columns took a further $2 (double cost) -
noted; opt_* was not used in any verdict. 2022-23 (2024-25 locked): 196 signals with an option value.
5-min exit -$0.24 / contract (t -0.1), 20-min with +25% / -20% +$1.39 (t 0.5; -$0.61 with $2 more spread), 60-min with +50% / -25%
-$3.09 (t -0.8). 50 SPY shares on the same signals: +$1.26 / +$2.36 / +$4.25 (t <= 0.9). Options do not beat shares; neither is
significant. No design-period option data exists.
LAYER 5 READING: the instrument for small directional SPY trades is shares / MES (Natenberg, Vilkov, this test). No Layer 5 edge yet.

## Round 2 batch A - calendar, VIX and Davey daily rules (PREREG_2026-11-22_round2-batchA-v1.md; round2_batchA_v1.py;
## round2_batchA_v1_report.txt): ALL FAIL (none near the gate pooled t 2.50)
SPY daily dividend-adjusted (0.40% on each 3rd Friday of Mar / Jun / Sep / Dec). Excess per trade over the year's average day, net.
H1 turn of the month T-1 -> T+3: -4 / +25 bp (pooled t 0.5). H2 OpEx week: +10 / -81 bp (t -1.4); non-quarterly months alike.
H3 OpEx week minus the week after: +25 / -107 (t -1.0). H4 CPI + NFP days 2018-23: +17 / -3 (t 0.4). H5 VIX >= 90th pct, 5 days:
+7 / -3 (t 0.05). H6 same, 20 days: 23 trades, TOO RARE (6 of 6 years positive, t 0.7). H7 Davey 48-bar breakout + RSI(30) + cooldowns,
20 days: -105 / +25 (t -0.7). H8 Davey 2-bar reversal with 0.75 ATR stop: -3 / +16 (t 1.0); info: WITHOUT the stop -> 0 / +57 bp
(t 2.3 in 2020-23 only) - daily mean reversion appeared in 2020-23, not 2016-19 (not a pass).
Davey 4B.38 intraday fades -> A100 range sheet (euro-futures dollar stops). PPI not in the events file.

## LAYER 4 RE-MEASURED AS IDENTIFICATION (owner 22 Nov: judge every layer like Layers 1-3; money only at the A100 end)
### Owner's reversal rule (PREREG_2026-11-22_layer4-identification-owner-rule-v1.md; layer4_identify_owner_v1_report.txt): PASS
Truth = Layer 1 15m swing pivot (N=5) on the signal bar or the next 3. Every-bar base rate 24%.
Bearish -> swing top: 53.5% (2016-19, z 10.5) / 59.0% (2020-23, z 12.8), above base in 8/8 years. Bullish -> swing bottom: 61.2% / 51.3%
(z 11.8 / 9.5), 8/8 years. PASS both.
Info: vs bars that are only beyond the Bollinger band the extra conditions add little (bearish 2020-23 +12 pts z 3.5; others z < 1):
most of the identification comes from the band stretch. When it hits, the true extreme is a median 0.77-0.84 ATR beyond the signal
close and comes 1-3 bars later in ~68% of hits - the reason the money test at the signal close lost (input for Layers 5 / 8: entry timing
and stop distance). By 1h Layer 1 state: no clear pattern (bearish 35-65%, bullish 46-66%; several groups small).
### Identification part 1 - candles, volume sequences, Crabel (PREREG_2026-11-22_layer4-identification-intraday-v1.md;
### layer4_identify_intraday_v1_report.txt / .csv): 18 PASS, 107 FAIL, 119 too rare (244 items)
PASS mostly 15m reversal candles (hammer, shooting star, bearish engulfing, dark cloud, piercing, doji stars, harami cross,
counterattacks, northern doji), 15m separating lines and seq DT / SV (direction), 1h bullish engulfing and shooting star, 4h inside bar.
Against the stricter "after a 3-bar move" baseline most reversal passes are about equal (e.g. hammer 39.5 vs 40%), piercing and bullish
counterattack stay above in both halves (52-63% vs 47%); dark cloud only in 2020-23 (55 vs 41%), bullish doji star only in 2016-19. Hanging man marks tops LESS often than random. Crabel contraction FAILS on
every timeframe: after a narrow bar the next is narrower than usual (volatility clustering), the opposite of the claim.
### Identification part 2 - daily book rules (PREREG_2026-11-22_layer4-identification-daily-v1.md; layer4_identify_daily_v1_report.txt)
PASS: Connors R2, R3, R5, R6, R9 (short-term bottom within 3 days 60-80% vs 37%; vs after a 3-day fall 58 / 55%: still above, mainly
in 2016-19), Davey 2-bar long / short (about equal to the after-3-day baseline), Giot VIX extreme (49-54%, below the after-3-day
baseline). FAIL: Connors R4, Davey 48-bar breakout, Chan momentum + pullback, Chan gap continuation. Too rare: Connors R1, R8, Chan C3.
Passes listed in LAYER4_IDENTIFICATION_PASSES_v1.md (A100-eligible). Money results unchanged (none earned above drift).
### Identification part 3 - Crabel upthrust / spring, Shannon AVWAP cross (layer4_identify_part3_v1_report.txt): 7 PASS
PASS: 15m and 1h upthrust -> top and spring -> bottom (32-54% vs 24-31%; vs after a 3-bar move about equal on 15m, above on 1h);
15m AVWAP cross entry B long and short, 1h entry B short (trend resumes 52-66% vs 40-51%), and entry B beats the book's rejected
buy-the-dip entry A (41-49%) as Shannon says. FAIL: 1h entry B long (z 1.4 in 2020-23), 4h upthrust / spring (z 1.9). Too rare: daily.
Opening-range breakout (4D) was already an identification test: FAIL stands. Pivot points: covered by Layer 2.
LAYER 4 IDENTIFICATION DONE: passes in LAYER4_IDENTIFICATION_PASSES_v1.md (A100-eligible); fails in MANUAL_REVIEW_LIST.md.

## LAYERS 5 AND 8 RE-MEASURED AS IDENTIFICATION (PREREG_2026-11-22_layer5-8-identification-v1.md; layer58_identify_v1_report.txt)
S1 owner's rule (829 signals, 55% true reversals); S2 pooled passing 15m reversal candles + upthrust / spring (4,935, 32% true).
- L5-1 confirmation entry: S1 PASS (confirmed 71 / 76% true vs 55%); S2 FAIL (35 / 34% vs 32%). But the confirmation close is 1.66 ATR
  from the true extreme vs 0.79 at the signal close (S1): it is better at picking real reversals and much later in price.
- L5-2 stop at the signal candle's extreme: PASS both (hit 94-96% on false vs 73% on true, S1). BUT it stops out 73% of TRUE reversals
  within 90 min - mostly by construction: in ~68% of true reversals the swing extreme comes 1-3 candles after the signal candle, so it
  must exceed that candle's extreme. 0.5 ATR further out: true 43%, false 72% (A100 range: stop distance).
- L8-1 stop exit: FAIL both - after a stop-out, price 30 min later is a coin flip (46-51% vs 50%): the stop does not identify a move
  that keeps going.
- L8-2 swing trailing exit: FAIL both - after it, the favourable move is not more often over than at any minute.
- L8-3 Crabel clock (not in profit at 10 min): PASS both - 63-68% end as losers at 90 min vs 51%.
- Time exits (no claim): the median trade reaches ~0 of its 90-min best at 30 / 60 / 90 min.

## LAYER 7 EXECUTION - identification (PREREG_2026-11-22_layer7-execution-identification-v1.md; layer7_execution_v1_report.txt)
- L7-1 limit at the signal close (1-cent trade-through rule): fills 97% / 95% within 5 min (S1 / S2), 98% / 97% within 15 min.
  Adverse-selection claim FAILS on both sets: filled trades lose 51-53% vs 51-52% for all (z <= 0.7); true-reversal share unchanged.
  On SPY 15m signals a resting limit at the signal close fills almost always and is not picked off. (1-minute bars: no queue model.)
- L7-2 one-minute delay: next open vs signal close in the trade's direction about 0 bp (mean -0.01 to -0.06, median 0.00).
- L7-3 owner's real options execution: 95-100% limit orders; commission SPX $1.35 / contract, SPY $0.55, K200 ~2,114 KRW, N225M 20 JPY;
  order -> fill median 1-3 s (75th pct 5-24 s). Spread actually paid NOT measurable without quotes (SPXW cbbo-1s ~$12-36, owner's call).
Cost model check: SPY shares 2 x ($0.0035 + $0.001) stays; SPY options build charge $2.32 / contract includes ~$0.55 x 2 commission
plus ~$1.2 spread allowance (unverified without quotes).

## LAYERS 4, 5, 7, 8 FROZEN (22 Nov 2026; owner's standing rule "auto-validate, auto-freeze passes, report only failures")
What is frozen is the IDENTIFICATION result, not a money verdict (money only at the A100 end):
- Layer 4: the owner's reversal rule + the passes in LAYER4_IDENTIFICATION_PASSES_v1.md are the A100-eligible setups; fails stay on
  MANUAL_REVIEW_LIST.md.
- Layer 5: confirmation entry (passes on S1 only) and the signal-candle stop (passes) go to the A100 with their settings open:
  entry point (signal close / next open / after confirmation / limit beyond the signal close) and stop distance (PARAM_RANGES_FOR_A100_v1.md).
- Layer 7: default = limit at the signal close (fills 95-97%, not picked off); cost model unchanged (SPY options spread ~$1.2 / contract
  stays an estimate until SPXW quotes are bought - owner's call, ~$12-36).
- Layer 8: Crabel 10-minute clock passes and goes to the A100; stop exit and swing trailing exit FAIL (kept only as A100 options, flagged);
  time exits 30 / 60 / 90 min are A100 settings.
LAYERS FROZEN: 0-9 (all). NEXT: check Antigravity's last two books the same way when they arrive, then the A100 search.

## Layer 4 identification part 4 - Antigravity's last two books: Tharp (1998), Bulkowski 3rd ed. (2021)
(PREREG_2026-11-22_layer4-identification-tharp-bulkowski3-v1.md; layer4_identify_part4_v1.py -> _report.txt / .csv): 17 PASS, 35 FAIL,
72 TOO RARE (124 items, daily / 4h / 1h / 15m). Nothing passes on daily (mostly too rare).
- PASS: 1h Tharp 0.8 ATR10 breakout long / short (but the compression filter adds nothing: same rate without it); 1h velocity zero cross up;
  Bulkowski harmonics on 1h and 15m (Bat, Crab, Gartley-bearish, "any XABCD") and the book's AB=CD control on 4h / 1h / 15m; 15m V-top.
- The harmonics identify turns, but AB=CD does about as well (XABCD ~54-69% vs AB=CD ~43-64% hit, base 24-31%): the information is the
  stretch after a known pivot, not the Fibonacci ratios. Bulkowski's 84-92% "turn at D" does not survive causal detection.
- FAIL: Tharp trend-day next-open claim (no information on SPY), Kaufman AMA, ER, ADX triggers, velocity re-acceleration, Wolfe waves,
  Big M / W, busted breakouts, V-bottom. Not tested: TRIN / TICK (no data), weekly / monthly patterns (too rare on SPY).
Passes added to LAYER4_IDENTIFICATION_PASSES_v1.md (A100-eligible); fails to MANUAL_REVIEW_LIST.md. Layer 4 stays frozen with these added.
DATA NOTE: the 1m panel used by Layers 4-8 (spy_1m_2016_2023.parquet) was only in a Claude scratchpad folder under
%LOCALAPPDATA%\Temp\claude\...\5b0ef5ea-...\scratchpad (can be wiped); copied 22 Nov to D:\0dte\market_data\spy_1m_2016_2023_panel.parquet
(byte-identical) - use that path.
NEXT: the A100 search (PARAM_RANGES_FOR_A100_v1.md + the passes lists).

## Layer 4 identification part 5 - the rest of Antigravity's round 2 (all 45 L4 methods now accounted for)
(PREREG_2026-11-22_layer4-identification-round2-rest-v1.md; layer4_identify_part5_v1.py -> _report.txt / .csv): 14 PASS, 38 FAIL,
54 TOO RARE (106 items).
- PASS: Grimes failure test on 1h and 15m (all 8 variants, 8/8 years; same family as Crabel upthrust / spring); 15m MACD-hook short,
  15m Anti long / short, 15m flags (but the book's extra condition adds nothing over the plain hook / breakout).
- Contradicted: Grimes's climax veto (after free bars the move CONTINUES more often), Berkman's positive-gap reversal (big up gaps
  continue), Grimes's EMA pullback after a Keltner close (worse than random). Gap continuation, LETF last hour, pipes, double tops /
  bottoms, head and shoulders, rectangles, triangles: fail or too rare. Chan buy-on-gap: 7 cases on SPY.
- Not testable: pairs / Kalman / constituents / VX-futures / option VRP / earnings methods (data). Return-only claims: n/a.
- Layer 5 / 8 book methods went to PARAM_RANGES_FOR_A100_v1.md as A100 settings (stops, breakeven, partials, targets, trails, time
  stops) and validation gates 6-10 (<= 5 parameters, monkey test, Monte Carlo, look-ahead check, expectancy x opportunities).
Round 2 is complete. NEXT: the A100 search - owner's call (cost).

## Layer 4 identification part 6 - Carver, Systematic Trading (book 10, added by Antigravity 22 Nov 13:30)
EWMAC forecast reaching +/-10: 7 PASS (15m 2:8 L/S, 4:16 L/S, 8:32 S, combined L/S), 24 FAIL, 25 too rare. Carry not testable.
5B.26-5B.28 / 8B.21 are protocol notes (our v1 gates are at least as strict). The 7 passes joined the A100 kit: 72 setups.

## A100 kit v1 (22 Nov) - D:\0dte\colab_kit\anatomy_a100; rules PREREG_2026-11-22_a100-search-v1.md (owner confirmations recorded)
a100_signals_v1.py (local, holds the owner's rule) -> a100_export_v1.py -> a100_main.zip (2016-23) + a100_lockbox.zip (2024-25);
a100_core.py -> SPY_Anatomy_A100_Search_v1.ipynb. Rules-based search (no ML model): 13,860 entry / stop / exit / filter settings per
setup, chosen on 2016-19, confirmed on 2020-23, gated, lockbox once. Note: part 1's "seq DT" was DT or DTx (parser accepted 'x').
Stage 2 added (owner 22 Nov: "it should look at multiple timeframes at each decision time"): strict ML filter (LightGBM) over the
RULES-ALL signals, 144 inputs from a100_features_v1.py (same indicators on 5m / 15m / 1h / 4h / daily from the last completed bar of
each, the forming 1h / 4h / daily bar, cross-timeframe agreement, session and Layer 2 levels, VIX prior close). Look-ahead check on
all 144 inputs: 0 differing values. Fitted on 2016-19 only (walk-forward by year), one-shot confirm 2020-23 vs rules-only, lockbox
once. Rules: PREREG_2026-11-22_a100-search-v1.md "STAGE 2".

## SEALED second holdout (22 Nov 2026, owner "go"): SPY 1-minute 2025-11-03 .. 2026-07-09 from Massive (free plan)
On train2: ~/anatomy_holdout/spy_1m_20251103_20260709_SEALED.parquet (+ SEALED_README.txt), fetched by ~/massive_fetch_holdout.py.
170 days, 155,226 rows all sessions, 65,942 regular-hours rows (~388 a day; half-days shorter).
sha256 9b2dc039fc75795ad88b26780186b7a3e54376036abaa7b3f1185c41d92a494c. Only counts were printed - no prices seen.
Rule: not opened for analysis until the A100 finalists and book are frozen; then used ONCE after the 2024-25 lockbox. Ends before
the 2026-07-10 seal. Source differs from the Hugging Face panel: compare overlap days only at that time.

## A100 kit v1 ADDENDUM 1 (22 Nov 2026, before any run; owner "continue") - PREREG addendum 1, A100_V1_vs_ANTIGRAVITY_PLAN_v1.md
Reported only (gates unchanged): PBO by CSCV (16 blocks, 12,870 splits, 2,000 sampled configurations + the chosen one), concentration
(HHI of positive / negative days, total without the 2 best days) on confirm and 2016-23, Carver cost speed (flag > 0.13 SR / yr).
Stage 2: +30 AFML inputs (Corwin-Schultz, Roll, Amihud, bulk-volume VPIN, FFD log close d* = 0.2 on every timeframe fitted on
2016-19, Kontoyiannis entropy with 2016-19 bins) x 5 timeframes -> 197 inputs. Kit rebuilt (export_addendum1.log): panel identical,
56,576 events, look-ahead check on all 197 inputs: 0 differing values -> PASS. Smoke test (tiny grid, gates forced, NOT a result) runs
end to end. Backups: colab_kit\anatomy_a100\_backup_before_addendum1, a100_core_before_addendum.py, a100_features_v1_before_afml.py.
Note: the smoke test prints tiny-grid confirm numbers for 2 setups by design (as before); no choice uses them.

## A100 SEARCH v1 RESULT (22 Nov 2026, train2 CPU, ~5 min; results colab_kit\anatomy_a100\results_v1\): 0 FINALISTS, STAGE 2 FAIL
- 72 combos: 57 chosen on 2016-19, 13 with < 60 design trades, 2 with no plateau. 428,235 scored configurations; SR0 0.164 / day.
- DSR max 0.01; PBO median 0.43.
- Confirm 2020-23: 23 of 57 positive, none with t >= 2 (best: Bulkowski flag down 15m +5.8 bp t 1.85; Gartley bear 15m
  +11.9 t 1.84; Nison bullish engulfing 1h +11.5 t 1.61), 10 with >= 3 of 4 years up. Gate 1 (Holm): 0 pass -> no gates 2-3,
  no book.
- Stage 2 ML filter: confirm -1.25 bp (t -0.76) vs rules-all -1.50 (t -0.95); all 4 gates FAIL.
- Design median t 1.69 -> confirm median t -0.35: the design choices were mostly luck, as the DSR said.
- LOCKBOX NOT OPENED: the pre-registered lockbox scores finalists / the book; there are none, so 2024-25 and the Massive holdout stay
  clean for v2.

## v2 data: SPY options 1-minute 2016-2021 on train2 (22 Nov 2026; for the v2 engine's VRP sleeve, owner "go")
~/spy_opts/2016..2021.parquet (836 MB, Hugging Face syncster-data/historical-market-data, licence "other"; trade bars, no bid / ask).
Files are by EXPIRY year: 2016.parquet = contracts expiring in 2016, traded from 2014-06. Rows 7.2-26.0 M a file; 0DTE ~5-8% of rows,
1-7 days ~25-35%, 8-45 days ~41-50%. Local hf_spy_options_2022 / 2023 cover expiries 2022-23. The 2024 file is NOT downloaded
(lockbox): late-2023 trades of contracts expiring in 2024 are therefore missing - v2's prereg must cap days-to-expiry in Dec 2023.

## A100 v1 ARCHIVED (22 Nov 2026) - decisive negative result
0 of 57 stage-1 setups passed confirm; stage 2 ML FAIL; the 72-indicator confluence did not help. Conclusion for v1's scope:
intraday 15m / 1h SPY-share technical setups, flat by the close, do not survive costs and an honest search. v1 files stay unchanged
(a100_signals_v1.py, a100_features_v1.py, colab_kit\anatomy_a100, results_v1). LOCKBOX 2024-25 NOT OPENED; Massive holdout sealed.
v2 work uses copies (a100_features_v2.py: Kontoyiannis H = log2(w) / mean(L) per AFML eq. 18.4; v1 used the snippet form
mean(log2(w) / L) - a form difference, not a leak).

## v2 STRUCTURAL SLEEVES RESULT (PREREG_2026-11-22_v2-structural-swing.md; v2_structural_v1_report.txt; trial matrix v2_trial_matrix_M.csv)
First run FAILED its own look-ahead check (212 differing items): dividend BACK-adjustment used later dividends, and the EWMAC
inertia threshold used the whole-sample average position. Fixed (forward total-return series; expanding average), rerun:
look-ahead 0 differences -> PASS. Only the fixed run counts.
- 0 of 24 sleeves pass all gates.
- Closest NEW sleeve: T12 late-day fade overnight. 15:50 -> 15:59 move beyond 1.5 sd -> fade from the close to the next open.
  - +2.7 bp (t 0.44) in 2016-19; +33.6 bp (t 2.33) in 2020-23; beats 100% of random entries; MC P(<0) 0.006.
  - Fails Holm (needs about t 2.9) and 2 of 4 confirm years.
- T2 FOMC +41.9 bp (t 1.75); T9 buy-on-gap to SMA5 t 2.10 on 14 trades; macro, turn of the month, Connors, OpEx, Giot, EWMAC,
  IVTS / VIX gates all fail.
- Stage 2 meta-labelers:
  - kept 12 inputs by purged MDA (the Corwin-Schultz spread and the FFD close lead);
  - bagged trees FAIL (p 0.39);
  - L2 logit FAIL (p 0.17, though it beats 95% of random filters).
- Portfolio n/a. Lockbox and Massive holdout CLOSED.

## v2 9-LAYER FUNNEL RESULT (PREREG_2026-11-22_v2-9layer-funnel.md, owner revision 2; funnel_v2_v1.py -> funnel_v2_v1_report.txt;
## option table funnel_A_trades_v1.csv built on train2 by funnel_A_options_v1.py): 0 of 6 playbooks pass
- First run FAILED its look-ahead check (16): trades open at the cut were dropped in the cut run. Fixed by closing open trades at the
  last bar, as v2 structural. Also fixed: full-stack daily P&L was scaled by size twice (cost speed / PSR / bootstrap wrong).
  The rerun is the only result: look-ahead 0 differences -> PASS.
- N = 110 pre-registered (105 ledger rows + 2 meta-labelers run; 3 portfolio rows not reached).

**Ablation (design / confirm, t):**
- A30 put spreads: L4 t 2.89 / 0.25. +L1 1.04 / 0.11. Chosen 1.5 SD, 75% take, L3 off: 2.25 / -0.33. Full -0.5 bp equity.
- A7 put spreads: +L1 t 8.12 in 2016-19 -> -0.70 in 2020-23 (selling far out-of-the-money weeklies "worked" in calm years). Chosen
  1.5 SD, 75% take, L3 on: 13 confirm trades, t 0.88.
- B Connors: the L1 regime gate cut 33 -> 13 design trades, so no configuration reached the pre-registered 20 -> cannot be chosen.
- C breakout + trend: 4 / 10 trades, losing (t -3.06 confirm) -> cannot be chosen.
- D events: 2016-19 +17.3 bp t 1.38, 2020-23 +6.3 bp t 0.49; full t 0.69.
- E late-day fade (T12):
  - L4 2.7 / 33.6 bp (t 0.44 / 2.33). L1 calm HURTS (11.9 bp), +L2 / +L3 hurt more.
  - Chosen = L2 alone (close at the day's extreme): 16.6 / 52.1 bp (t 1.25 / 1.70).
  - Full +9.1 bp equity (t 1.04), monkey 95%, MC P(<0) 0.074, Holm no.
- Meta-labelers on the L1-L3 trades: bagged trees p 0.13, L2 logit p 0.09 (beats 97% of random filters): both FAIL.

**Layer attribution, overall:**
- The L1 regime router mostly REMOVED edge out of sample (A7, B, E) while improving 2016-19: routing rules picked the calm design
  years.
- L2 location helped only E.
- L3 microstructure filters did not help confirm.

**Caveats:**
- Playbook A: 43% of spreads ended at expiry because the protective leg often had no trade 15:30-15:45 (pre-registered mark rule).
  A needs real bid / ask before it can be trusted.
- Shares results lump P&L on exit days.

Lockbox and Massive holdout SEALED.

## v2.1 PLAYBOOK B ALONE (owner audit fixes; PREREG_2026-11-22_v2-1-playbook-B_v1.md; playbook_B_v1.py -> playbook_B_v1_report.txt,
## blotters playbook_B_blotter_unit_v1.csv / _account_v1.csv). Real SSGA dividends 2015-23 (spy_dividends_2015_2023_v1.csv, fetched on train2).
Look-ahead 0 differences / choices identical -> PASS. 104 trials (strict N 428,534). 2020-23 = comparison only (Rule-A UP post-hoc).
Excess = against the causal trailing 252-day SPY average (was the realised calendar year).

**Layers, unit, bp per trade, 2016-19 / 2020-23:**
- BASE: raw +23.0 (t 1.03) / +51.6 (t 1.76), excess +7.9 / +28.7; 73% / 71% winners; 33 / 34 trades.
- + VIX < 35: same as the base.
- + Rule-A UP [post-hoc]:
  - 2016-19: excess +10.1 (t 0.35), 23 trades;
  - 2020-23: +92.9 (t 4.58), 19 trades, 89% winners.
  - 2016-19 alone would not have chosen it.
- + L2 support bands: excess no better than the base.
- + relative volume >= 0.8: +20.6 / +27.6.
- + spread filter: +28.2 / -30.4.

**Choices (2016-19 plateau):** spread filter only; stop none / exit SMA5 (tie with the 3 ATR stop, order broke it).
Full stack: 2016-19 +28.2 bp (t 1.39) -> 2020-23 -30.4 bp (13 trades).

**Account ($100k, rails):**
- BASE:
  - 2016-19 CAGR +1.6%, Sharpe 0.32;
  - 2020-23 +3.3%, Sharpe 0.74, max drawdown 5.3%;
  - in the market 11% of days.
- SPY buy-and-hold: 2016-19 +14.7% (Sharpe 1.14); 2020-23 +11.8% (Sharpe 0.61, max drawdown 33.7%).
- FULL: +2.0% / +0.4%.

**Checks on the full stack:** gate 1 not met, random-entry 58%, bootstrap P(<0) 0.16, DSR 0.03, PBO 0.70.

## DATA FIX (22 Nov 2026): ext\spy_daily.csv has 25 days in 2016-23 whose OPEN is a copy of the previous close
- 2016: 10 days; 2017: 13; 2019: 1; 2023: 1. None is a half-day. E.g. 2016-06-16: file 207.75, real 09:30 open 206.73.
- Daily highs / lows / closes agree with the 1-minute panel; median difference 0. Closes are the official close (as MOC needs).
- From Playbook E on, next-open prices come from the 1-minute panel (the file only on half-days).
- Earlier results that used the file's opens on those days: v2 structural T12-T14, funnel E, round-2 batch A H7 / H8, the Connors
  next-open [info] lines. All were FAILs. Only ~25 days in 2016-17 moved, so no verdict changes. Playbook B is unaffected: close fills,
  no stop chosen.

## v2.1 PLAYBOOK E ALONE (PREREG_2026-11-22_v2-1-playbook-E_v1.md; playbook_E_v1.py -> playbook_E_v1_report.txt,
## playbook_E_blotter_unit_v1.csv / _account_v1.csv)
Look-ahead 0 differences / pick identical -> PASS. 12 trials (strict N 428,546). 2020-23 = comparison only: the base signal was seen
in v2 structural, and Rule-A DOWN is post-hoc.

**Layers, unit, excess bp per trade, 2016-19 / 2020-23:**
- BASE +2.8 (t 0.46) / +34.0 (t 2.34), 110 / 128 trades, 46% / 54% winners.
- + calm: -2.1 / +12.8 (the calm filter removes the edge).
- + Rule-A DOWN [post-hoc]: +11.6 / +73.2 (22 / 41 trades).
- + L2 at the day's extreme: +15.3 / +52.4 (35 / 50 trades).
- + L3 volume: +5.8 / +45.8.
- 2016-19 pick = L2 only: +15.3 (t 1.15) -> 2020-23 +52.4 (t 1.71, p 0.044, 3 of 4 years). It meets the 2020-23 bar, but that period
  is not independent.

**CONCENTRATION - the result is a few crisis nights:**
- Base:
  - 2016-19 without its best trade (Brexit night, short +341 bp): +0.3 bp; without the best 3: -2.9.
  - 2020-23 best 3 = March 2020 (+1,044, +745, +603 bp); without them +14.7 (t 1.49).
- Pick: without its best 3 trades -0.5 / +4.1 bp.

**Account ($100k, rails):**
- BASE 2016-19 +0.6% CAGR (Sharpe 0.22); 2020-23 +3.2% (Sharpe 1.03, max drawdown 4.0%).
- PICK +0.75% / +1.1%.
- SPY buy-and-hold +14.3% / +12.0%.

**Checks on the pick:**
- random-entry 100%; bootstrap P(total < 0) 0.096 (fails < 5%);
- DSR 0.09 (N 12) / 0.00 strict; PBO 0.67.

## STEP 1 CONDITION MAP - INPUT DATASET (PREREG_2026-11-22_condition-map_v1.md; condition_map_v1.py -> condition_map_v1_report.txt,
## condition_map_daily_v1.csv). Owner 22 Nov: "do not infer results - prepare information; the model learns which to use".
- 2,002 days (2016-01-05 .. 2023-12-29). 34 input columns:
  - frozen Layer 1 Rule A daily / 4h / 1h and state;
  - Layer 2 location label plus the level that set it, nearest level / range level above and below in ATR, tests and breaks;
  - Layer 3 relative volume and participation;
  - VIX and its 1-year percentile; SPY trailing averages.
- 8 target columns (future returns overnight / 1 / 3 / 5 days, raw and causal excess): stored only, NOT summarised.
- Phase A balance: the first location definition was degenerate (85-90% "breaks"; 142 levels a day). REVISION 1 (frozen daily level
  set; only range levels can be broken; decided on label frequencies only) gives:

  | Location | 2016-19 | 2020-23 |
  |---|---|---|
  | Break up | 36% | 40% |
  | Mid | 24% | 19% |
  | Break down | 23% | 30% |
  | At support | 10% | 7% |
  | At resistance | 6-7% | 6% |

- Look-ahead check on every panel-built input: PASS, 0 differences. The first check reported 417 because it compared values as
  text (NaN vs None); verified directly that the values were identical, then fixed the comparison.
- No outcome statistics computed or shown.

## Antigravity minute replay engine - Claude's audit: PASS (AUDIT_2026-11-22_antigravity-replay-engine_v1.md)
- Not circular: reference blotters are read only for comparison. 8/8 calibration matches are real.
- Fill / cost rules match the spec.
- 6 intraday 1-minute stop exits recomputed from raw minutes: all correct. The one apparent mismatch was the auditor's rounding.
- MAE / MFE identical on spot checks.

Owner 22 Nov decisions for the minute matrix:
- apply look-ahead fixes 1-8 as standard;
- stamp confirmations on the confirming bar only;
- never use o30 / o60 outcomes;
- flag halted / forward-filled minutes and do not drop days using end-of-day information;
- lag VIX (16:15 settle) by one full day on all minute rows;
- keep frozen columns as they are, and add the volume-weighted Weis wave and a symmetric three-white-soldiers as separately named
  extras.

## MINUTE INPUT MATRIX - Wave 1A delivered (22 Nov 2026, 18:25 AEST; owner: two-wave split, Wave 1 to the A100 tonight)
**Files:**
- Dictionary: `MINUTE_MATRIX_COLUMNS_v1.md` (key, dtype and known-at rules) and `MINUTE_MATRIX_COLUMNS_v1.csv`.
- Builder: `minute_matrix_v1.py`.
- Checks: `minute_matrix_check_v1.py` -> `minute_matrix\v1\CHECK_v1.txt`.
- Data: `D:\0dte\ibkr_analysis\minute_matrix\v1\`, also on train2 at `~/mm/out/full/`.

**What is in it:**
- Blocks base / L1 / L2 / L3a / L4, with Playbooks B and E plus context; 293 columns; 783,992 rows.
- The pre-open row 569 was added for open decisions.
- No day is dropped by its bar count. The 15 scheduled early closes come from the calendar.
- VIX is lagged one session.
- The touch band and the time-of-day profile are refitted causally (previous 252 sessions); the 2022 fit is gone.
- No outcome column.

**Checks:**
- Look-ahead: 0 mismatched cells in every block, for the day cut at 2020-12-31 and the intraday cut at 11:40.
- B entries 67 / 67, E fire days 238 / 238, daily Rule A = condition map on 100% of days.

**Audit items for Antigravity's engine:** MOO must read row 569; limit fills from bar m+1; rename calibration fields to `CAL_*`.

**Next (Wave 2, overnight):** L3b (Nison + symmetric 3WS), L3c (causal sequences + Crabel), L4 72 setups.

## MINUTE INPUT MATRIX - Wave 2 delivered (22 Nov 2026, 18:45 AEST)
**Blocks:**
- L3b, 205 columns: 40 Nison codes x 5 timeframes + symmetric 3WS.
- L3c, 345 columns: causal volume-sequence stream with confirmation, against-trend, climax and pending; Crabel states; EE / TD at
  their exact rows.
- L4s, 72 columns: the kit setups, built on the laptop because of the OWN_rev confidentiality. Harmonics and V-top use the swing
  list as it stood; the VIX daily rules move to the next session.

**Checks:**
- Look-ahead: 0 mismatched cells in every block at both cuts.
- Reproduction of the stored or original outputs: Nison 98.8-99.5%; bar-local sequences about 99%; confirmations on the same bar
  96.5-98.9%; kit setups 95.9-100%.
- The streamed WV / SOT add the 10-15% of events the stored files had dropped.

**Full matrix:** 915 columns x 783,992 rows, at `minute_matrix\v1\` and train2 `~/mm/out/full/`.

## Claude audit of Antigravity Wave 1B + engine fixes (22 Nov 2026, ~19:20 AEST): PASS
Report: `AUDIT_2026-11-22_wave1b-and-engine-fixes_v1.md`.

**Wave 1B look-ahead:**
- Independent intraday-cut rebuild (2020-12-31 11:40): 0 mismatched cells in 31.4 M.
- The saved files differ from a fresh build on 2 columns x 1 day (2016-03-22), from a floating-point tie in the
  dividend-adjusted daily lows. Not look-ahead. Suggestion: round adjusted prices before comparing.

**Row 569:** correct.

**Engine fixes verified:** MOO row 569, MOC row 958, orders from bar m fill on m+1, `CAL_*` names.
Minor point for later: the entry bar is not stop-checked.

**A100 input set:** 974 columns (Claude 293 + 622, Antigravity 59).

## A100 learner validation split - OWNER CHOICE (22 Nov 2026 ~19:50 AEST, before any result is scored)
**Choice:** purged CPCV over 2016-23. Pre-registration: `PREREG_2026-11-22_a100-minute-learner-validation_v1.md`.
- 8 calendar-year groups, k = 2: 28 splits, 7 paths.
- Purge by label window; embargo max(1 session, longest hold).
- Every outcome-based step (pruning, hyperparameters, HMM, calibration) runs inside each split's training groups.
- Gates: 5 / 7 paths positive + Holm; random benchmark >= 90%; bootstrap P(total < 0) < 5%.
- Freeze, then lockbox, then Massive holdout, each on the owner's word, once.

**Prior table:** the fix was verified (160 unique keys, 17 rows linked to 12 existing L4s columns).

**Flagged to the owner:** the Wave 1 runner is a B / E meta-label filter using a 2016-19-only CPCV and MDA pruning on the same
folds. It must change to this split, and the owner decides the scope (filter vs minute-by-minute L1-L9 model).

## Holdout preparation (22 Nov 2026, ~20:15 AEST; nothing sealed opened): `HOLDOUT_PREP_2026-11-22_minute-matrix_v1.md`
**Prepared:**
- Early closes 2024-26, from `exchange_calendars`, which matches our 2016-23 list and NYSE 2026.
- `minute_matrix_holdout_v1.py`, guarded by the owner's token plus an environment variable (tested: it refuses).
- SPY dividends 2024-01-01 .. 2026-07-09: 10 ex-dates from SSGA on train2; the 2015-23 re-download is identical.

**Self-test (2023 as a pretend holdout):** all 8 blocks reproduce `minute_matrix\v1` with 0 mismatched cells.

**Open item:** the Massive vendor's volume scale is reported at opening, and the owner decides any correction before scoring.

**Recommendation followed:** the B / E filter may run as a first stage under the CPCV split; the minute-by-minute model is next.

## Runner audit (22 Nov 2026 ~20:40 AEST): components PASS, NOT runnable
Report: `AUDIT_2026-11-22_wave1b-and-engine-fixes_v1.md` section 7.

**Passes:** the K8 splits, the purge / embargo, the nested fit, the gate functions, and the m+1 fill are correct.

**Blocking:**
- There is no end-to-end driver: `main()` only prints.
- The minute mode has no label / target or sampling definition.
- The HMM is not wired in.
- `market_data.py` uses laptop paths.

**Recommended:** keep 74 absolute price / volume / day-index columns out of the learner's inputs (they proxy the date under
calendar-year CPCV).

**Synced:** all 1,000 features are on train2, with matching checksums.

## Owner decisions (22 Nov 2026 ~20:50 AEST, before any scoring)
**Decisions:**
- Scope: the B / E filter first.
- Learner inputs: 926 columns; the 74 level / day-index columns are excluded (`LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv`).

**Filter definition fixed in PREREG addendum 1:**
- Events from row-958 decidable signals.
- Labels = unit net > 0.
- Threshold grid of 4.
- Holm across B and E.
- Matched random benchmark through the engine.

**Next:** Antigravity writes the driver, Claude audits it, then the owner gives the launch word.

## Stage-1 driver audit (22 Nov 2026 ~20:25 AEST): PASS after 2 fixes (audit section 8)
**Fixes:**
1. The B exit must be decided at row 958 (`L4_B_exit_now`), not with the official close. The PREREG addendum is corrected.
2. Launch environment on train2: Claude created `~/mm/venv` (a100_venv pins + scikit-learn) and copied `context_lib.py` /
   `a100_features_v2.py`. Use explicit input paths (`*_to2023.csv`) and `--no-gpu`.

**Self-check on train2:** 6 / 6 PASS. Nothing has been scored.

## Stage-1 filter LAUNCHED (owner: "Launch now", 22 Nov 2026 20:42 AEST)
- Runner: `a100_run_wave1.py --mode filter` on train2 (`~/mm/venv`, nice, `--no-gpu`), SHA-256 prefix aa4eef7da9f910e6.
- Output: `~/mm/stage1_filter_out`; log: `~/mm/stage1_filter.log`.
- First scoring of 2016-23 under PREREG + ADDENDUM 1 (+ correction). Trial ledger +8. The lockbox and Massive holdout stay sealed.
- Results are reported as they fall; nothing is re-chosen after them.

## Stage 2 draft audit (22 Nov 2026 ~21:00 AEST): NOT READY (`AUDIT_2026-11-22_stage2-draft_v1.md`)
**Correct:** label causality (m+1 open, previous-day ATR, stop first, halts skipped), nesting, the matched random benchmark, the
ledger.

**Must fix:**
1. The stop / target anchor (labels: m+1 open; replay: bar-m close), plus a label-vs-engine parity test.
2. Entry-bar stop checks (conservative) in both the labels and the engine.
3. Holm family m = 3 (Stage-1 B, E + Stage 2).
4. The network silently skipped without CUDA: stop or pre-register.
5. Journal every decision.

**Then:** the owner approves the PREREG, picks the hardware and gives the launch word.

## Stage-1 filter RESULT (22 Nov 2026; run 20:42-20:55 AEST on train2): FAIL for B and E. Nothing re-chosen.
Report: `stage1_filter_out_v1\stage1_filter_report_v1.txt`.

| sleeve | candidates | gate 1: paths positive, Holm-adjusted p | gate 2: beats random | gate 3: P(total < 0) | verdict |
|---|---|---|---|---|---|
| B | 123 | 7 / 7, adj p 0.013 (PASS) | 46% (needs 90%) | 0.160 | FAIL |
| E | 238 | 6 / 7, adj p 0.056 | 61% | 0.084 | FAIL |

**B diagnostics:** PBO 0.26, DSR 0.59; pooled total $+13.1k, $+8.4k without the 2 best days.
**E diagnostics:** PBO 0.38, DSR 0.80; pooled total $+7.4k, $+3.0k without the 2 best days.

**Reading:**
- The filtered B trades are positive on every path, but keeping the same number of B trades at random does as well (46th
  percentile). The positive result is the playbook's, not the filter's.
- E fails all three gates. Its profit again leans on crisis nights (for example the 2016-06-23 Brexit night short, +$3,367).

**Bookkeeping:** trial ledger strict N = 428,554. The frozen models are hashed (B 39da03e4..., E 18bdbb7b...). Neither is a
finalist, so the lockbox stays closed.

## Stage 2 re-audit (22 Nov 2026 ~21:35 AEST): PASS
All 5 blocking items are fixed:
- fill-anchored stops and targets;
- conservative entry-bar stops in both the labels and the engine, with the label-vs-engine parity 1,200 / 1,200 exact;
- Holm m = 3 with Stage 1's p-values;
- a hard stop when the chosen hardware is missing;
- every decision journaled.

Waiting for the owner: PREREG approval, hardware, launch word.

## Stage 2 - OWNER DECISIONS (22 Nov 2026 ~21:40 AEST, before any Stage 2 result)
- PREREG: "Approve as written". `antigravity_replay\PREREG_STAGE2_DRAFT_v1.md`, SHA-256 prefix 922459661f623104.
- Hardware: "train2 CPU" (`--hardware train2_cpu`, LogReg + LightGBM, no MLP).
- Launch: "Launch after self-check" on train2.
- Code at approval: runner db830e3cdd45205f, engine 036da9e3d0f39aa5.
- Stage 2 LAUNCHED on train2 at 21:17 AEST, after `--verify-stage2` 6 / 6 PASS there.
  - Run: `--run --hardware train2_cpu`, PID 599065, output `~/mm/stage2_minute_out`, log `~/mm/stage2_minute.log`.
  - Data: 149,957 decision minutes x 926 columns; label look-ahead check PASS.
  - Results are reported as they fall; nothing is re-chosen.

## Stage 2 CPU run STOPPED - owner hardware change (22 Nov 2026, 21:23 AEST)
- Owner: "STOP the Stage 2 CPU run ... switch Stage 2 to Option A (`--hardware a100_gpu`: L2 LogReg + LightGBM + PyTorch CUDA
  ResMLP)".
- **The kill:** PID 599065 was killed at about 21:23 AEST, about 6 minutes after the 21:17 launch, and the watcher was cancelled.
- **No out-of-sample score exists:**
  - the output directory was EMPTY;
  - the log has 10 lines, which Claude viewed with digits masked: the header, the data load, the label look-ahead check, and
    2 "split done" lines that report only the training-internal threshold;
  - no out-of-sample prediction, P&L or gate value was written, printed or read;
  - two splits' predictions existed only in memory and died with the process.
- **Consequences:** no trial used; Holm stays m = 3; strict N unchanged at 428,554 until Stage 2 is scored (it then adds 4).
- **Kept:** the log is kept as `~/mm/stage2_minute_ABORTED_train2cpu_v1.log`.
- **Hardware decision now:** `--hardware a100_gpu`, which replaces the earlier "train2 CPU" choice. The PREREG is unchanged; it
  already lists Option A.
- **A100 bundle prepared** (22 Nov 2026, about 21:35 AEST). No GPU is reachable from Claude's hosts (`train` = `train2`, no NVIDIA).
  - Location: train2 `~/stage2_bundle/stage2_a100_bundle_v1.tar` (423,004,160 bytes, SHA-256 1f2168e2...b146), copied and checksum-verified (21:44 AEST)
    to `D:\0dte\colab_kit\anatomy_stage2\`.
  - Contents: the audited 2016-23 inputs, the matrix blocks, `antigravity_replay` (+ wave1b), the shared modules, the exclude
    list and the Stage 1 summary.
  - Checks before packaging: 92 data files, latest date 2023-12-29; no lockbox / holdout / `a100_signals_v1.py`.
  - Added: a 139-file manifest, pinned requirements (the train2 versions) and `run_stage2_a100.sh` (check / verify / run).
  - Colab notebook: `stage2_a100_colab_v1.ipynb`.
- **Stage 2 LAUNCHED on Colab** (owner, 22 Nov 2026 evening AEST), on an NVIDIA **L4** CUDA GPU.
  - Hardware: no A100 was available, and the runtime that ran is an L4. The flag is `--hardware a100_gpu`, so the
    pre-registered ensemble with the CUDA ResMLP is unchanged; only the GPU model differs.
  - Cell 3 versions are identical to train2's pins: numpy 2.5.5, pandas 3.1.1, pyarrow 26.0.1, scipy 1.18.1, lightgbm 4.7.0,
    sklearn 1.9.1, torch 2.14.1+cu130.
  - Cell 4 `--verify-stage2`: 6 / 6 PASS, CUDA detected, 149,957 events, the same as train2.
  - The scored run started: splits 1-4 of 28 took about 8.5 minutes.
  - Output: `MyDrive/anatomy_stage2/stage2_minute_out`.
- **Stage 2 Colab run CRASHED after all 28 fits** (22 Nov 2026, late evening AEST). Log: owner's upload of
  `stage2_a100_run.log`.
  - Failure: `res.journal.to_parquet(...)`, runner line 1140, on the path-0 L1-L9 journal. `pyarrow ArrowInvalid`: column
    `L1_regime` mixes floats (matrix `L1_ruleA_daily`) with strings (fallback "SHAKING" / "UP" / "DOWN").
  - No output file was written. The log holds only the 28 "split done | thr" lines (training-internal thresholds). No
    out-of-sample score, gate or decision was produced or seen.
  - Consequences: no trial used; Holm m = 3; strict N unchanged. Rerun on the same PREREG after the fix.
  - Fix requested from Antigravity:
    - type-safe journal columns;
    - a full-size parquet write in `--verify-stage2`;
    - a checkpoint of the 28 split predictions so a post-fit crash does not need a refit.
- **PATCH1** (Claude, at the owner's request after the crash; Antigravity's originals kept as `*_PRE_PATCH1_claude.py`).
  - `engine.py`: the journal `L1_regime` is always a text label (UP / DOWN / SHAKING / ""); `L1_vix_prev` is always a float.
  - `a100_run_stage2_minute.py`:
    - `parquet_safe()` runs before every parquet write;
    - a checkpoint of the 28 split predictions is saved right after the fits, with `--resume-checkpoint`;
    - self-check 7 writes and reads back a full 2016 path-0-style journal and the decision log.
  - Unchanged: the PREREG, the design constants, the data, the model, the gates.
  - Tests: `--verify-stage2` 7 / 7 PASS on train2 (20,231 journal rows, 18,862 decision rows, 472 trades). Check 7 run against
    the OLD engine FAILS with the Colab error ("L1_regime still mixes types: str, float, float32").
  - Hashes: engine 585bb2d7743260cd, runner 363bfffedb7eeb2b.
  - Colab delivery: `stage2_patch1_v1.tar` (153,600 bytes, SHA-256 0ea49764...a4da) and `stage2_colab_v2.ipynb`. The rerun
    goes to the Drive folder `anatomy_stage2/run2/`, so the crash log is kept.
  - Antigravity should audit PATCH1 at its next session.
- **Owner hardware decision (22 Nov 2026, late evening):** "i terminate the gpu now you will run it on train2 cpu until tmr
  morning if needed".
  - Stage 2 runs with `--hardware train2_cpu` (PREREG Option B: LogReg + LightGBM, no MLP), using the PATCH1 code.
  - The two earlier attempts produced no out-of-sample result (CPU stopped at split 2; Colab crashed before any write), so
    this is a clean run: Holm m = 3, ledger +4 when scored.
  - **Launched** on train2 at 23:18 AEST.
    - Code: engine 585bb2d7..., runner 363bfffe..., matching the laptop.
    - Output: `~/mm/stage2_minute_out`; log: `~/mm/stage2_minute.log`.
    - Results are reported as they fall; nothing is re-chosen.
- **Owner: "Before that let antigravity do a review."** The train2 run was stopped at once, during data loading, before any
  split.
  - Nothing exists: the output folder was empty and removed; the log was renamed `stage2_minute_ABORTED2_for_review_v1.log`.
  - Review package for Antigravity: `PATCH1_DIFF_2026-11-22_v1.diff` (engine + runner, against the `*_PRE_PATCH1_claude.py`
    backups).
  - Relaunch on train2 CPU only after Antigravity's review passes.
- **Owner: "CPU with network"**, recorded as `PREREG_STAGE2_AMENDMENT1_cpu-network_v1.md`.
  - New option `--hardware train2_cpu_mlp`: the same ResMLP as Option A, trained on the CPU.
  - PATCH2 (`PATCH2_DIFF_2026-11-22_v1.diff`, runner 3c9531625bd902a6).
  - torch 2.14.1+cpu installed in train2 `~/mm/venv`.
  - Self-check on train2: 7 / 7 + 5b PASS. One full-size network fit takes 85 s, so the run takes about 5.5-6 h.
  - Waiting for Antigravity's review of PATCH1 + PATCH2, then launch.
- **Antigravity's review of PATCH1 + PATCH2:** (a)-(d) confirmed. One BLOCKING item: the ResMLP and its wrapper were local
  classes inside `_fit_torch_mlp`, so `save_frozen_model()`'s pickle would crash after the fits. This applies to
  `a100_gpu` as well.
- **PATCH3** (Claude): `PATCH3_DIFF_2026-11-23_v1.diff`, runner 25bc0a49239eb10d, identical on train2.
  - A module-level `_resmlp_class()` builds the network (same layers and creation order, so the same seeded weights).
  - A module-level, picklable `_TorchMLPWrapper` stores the weights as numpy arrays when pickled and rebuilds on the CPU.
  - Check 5b gets a pickle round-trip assertion (Antigravity's).
  - New check 6b: the network-mode dual model goes through `save_frozen_model()`, is reloaded, and gives identical predictions.
  - The checkpoint design dict also hashes `learner_cols`.
  - `--verify-stage2 --hardware train2_cpu_mlp` on train2: 7 / 7 + 5b + 6b PASS. Antigravity's condition for PASS is met.
- **Owner: "One final review by yourself to make sure even if errors we can resume or you can kick in."**
  - Claude's final review of the post-fit path: empty-blotter guards; blotter columns; PBO / DSR / Holm m = 3; the matched
    benchmark; the frozen refit + save (proven by check 6b); the checkpoint before any replay (pickle tested).
  - No further crash point found. The expected end is about 06:30-07:15 AEST.
  - Overnight authority: Claude may fix crash-only bugs that change no math, re-run the self-check, and resume from the
    checkpoint. Nothing is re-chosen.
- **Stage 2 LAUNCHED** on train2 at 23:42 AEST.
  - Run: `--hardware train2_cpu_mlp`, runner 25bc0a49, engine 585bb2d7, PID 610012.
  - Output: `~/mm/stage2_minute_out`; log: `~/mm/stage2_minute.log`.
  - The watcher notifies Claude on exit, or on a 100-minute stall.
- **Extra overnight safety** (owner: "Another safety for you maybe").
  - `RUNBOOK_STAGE2_OVERNIGHT_2026-11-23_v1.md`: status command, crash / resume decision table, report steps.
  - Claude hourly check-in cron job 6cd0f7ac: minute 17 of hours 0-8 on 23 Nov (first about 00:30 AEST). It is session-only and
    deletes itself after the final report.
  - The process watcher (exit / 100-minute stall) still runs.

## Stage 2 RESULT (minute-by-minute L1-L9 model; run 22 Nov 23:42 -> 23 Nov 02:08 AEST, 2 h 26 min): FAIL on all three gates
Run: train2 `--hardware train2_cpu_mlp` (LogReg + LightGBM + CPU ResMLP), PREREG Stage 2 + Amendment 1, PATCH1-3. Results are
reported as they fell; nothing re-chosen. Files: `stage2_minute_out_v1\` (summary, blotters, 1,049,699-row decision log, path-0
L1-L9 journal, frozen model SHA-256 c65d7b4d..., checkpoint, log).

**Gates:**

| gate | result | needed |
|---|---|---|
| 1. paths with mean net per trade > 0 | 1 / 7 | 5 / 7 |
| 1. pooled day-clustered p | t -2.76, p 0.997 (Holm-adjusted 0.997, family m = 3) | pass Holm at 5% |
| 2. matched random entry-minute benchmark | beats 38.4% | 90% |
| 3. bootstrap P(total < 0) | 0.999 | < 5% |

**Diagnostics:**
- Path totals: $+370, -13,531, -1,313, -15,761, -178, -14,887, -3,105.
- PBO 0.518; PSR 0.000; DSR 0.000 (strict N = 428,558); HHI +0.006 / -0.009; pooled total $-6,915 ($-7,658 without the 2 best days).
- Cost speed 0.112 (not flagged).
- Trades: 112-2,087 per path (about 92 a year on average); win rate 40-50%; exits 86% time / 10.5% stop / 3.1% target;
  3,095 long / 2,059 short across the paths.

**Holm family, for the record:** Stage-1 B adjusted 0.019 (passes on its own, but B failed its other gates); Stage-1 E 0.112;
Stage 2 0.997.

**Consequences:** no finalist. The lockbox and the Massive holdout stay sealed. The overnight cron check-in was deleted.

## Stage 2 failure diagnosis (23 Nov 2026; read-only, nothing re-chosen)
Script: `stage2_failure_diag_v1.py`. Output: `stage2_minute_out_v1\stage2_failure_diag_v1.txt`.

1. **No out-of-sample ranking power.**
   - AUC: long head 0.496, short head 0.491; per year 0.483-0.520.
   - Calibration is flat to slightly inverted: the top decile (p about 0.52) wins 49.3%, the bottom decile (p about 0.45) 51.2%.
2. **The model was near base rate.** p_long 1st-99th percentile 0.43-0.54, so it learned that the inputs carry almost no
   information about the next 60 minutes.
3. **The label is close to a coin flip.**
   - Net of costs, long wins 50.2% and short 44.5%; mean net long -0.84 bp, short -1.30 bp.
   - Long exits: 90% time, 8.8% stop, 1.3% target (the 1.5x target within 60 minutes is rarely reached).
4. **Not a cost problem.** The chosen entries made -0.78 bp per trade BEFORE costs (round-trip cost 0.89 bp). Selection added
   -0.36 bp (long) and -1.07 bp (short) against all minutes.
5. **Trades bunched in volatile years** (2016: 2,219; 2020: 1,319; 2022: 1,436 across 7 paths), where the training-chosen
   threshold (often 0.52) fired and lost.

**Next:** an independent audit by Antigravity, to rule out a bug that could mask a signal (alignment of features, labels and
predictions) and to separate "no signal" from "overfit" with the frozen model's in-sample AUC.
- **Overfitting check** (diagnostic only; `stage2_insample_auc_v1.py`, output `stage2_minute_out_v1\stage2_insample_auc_v1.txt`).
  - The frozen model's IN-SAMPLE AUC on its own 2016-23 training minutes: long 0.667, short 0.672 (per year 0.59-0.75; highest
    in 2020 and 2022).
  - Against OUT-OF-SAMPLE 0.496 / 0.491, that is CLEAR OVERFITTING: patterns that rank training minutes well and do not
    generalise at all.
- **Reproducibility note for the audit:** the frozen bundle was pickled while the runner ran as `__main__`, so reloading it needs
  a `__main__` -> runner-module class mapping. Fix before any lockbox use: save from an importable module, or keep the mapping
  loader.

## Antigravity audit of the Stage 2 result (23 Nov 2026): PASS, the Stage 2 FAIL stands
- Items 1-7 PASS: provenance; gates recomputed; bug hunt (feature / label / prediction alignment, side mapping, row-m features,
  train-only standardisation and selection), with zero signal-masking bugs; out-of-sample AUC confirmed; holdouts untouched.
- **In-sample AUC verified exactly** (0.6671 / 0.6717), independently in pure NumPy from the pickled weights.
- **Overfitting comes from the nonlinear members.** In-sample AUC by member:
  - L2 logistic 0.526 / 0.534, so a linear fit finds almost nothing even in-sample;
  - LightGBM 0.643 / 0.641;
  - ResMLP 0.669 / 0.669.
- **Pickle `__main__` issue confirmed** (5 classes).
  - **Standing rule for any future lockbox-bound model:** define every pickled class in an importable module (or run the runner
    with `python -m`), and test plain `pickle.load()` in a fresh child process.

## Stage 3 - PREREG approved (23 Nov 2026, before any run): `PREREG_STAGE3_DRAFT_v1.md` + owner approval section
- **Owner:** "Continue we will improve this"; approved C1 (structural events), C2 (fixed times to the close), C3 (volatility,
  input only) and the fast-gate bar (out-of-sample AUC >= 0.53, interval above 0.50, at least 6 / 8 years).
- **Rules:** simple models only (L2 logistic + depth-2 LightGBM); a fixed set of 39 columns + HMM (+ C1 event flags); no
  outcome-based selection.
- **Ledger:** +4 tests at the fast gate.
- **Setup directions:** `L4S_SETUP_DIRECTIONS_v1.csv`, extracted locally (72 setups, directions only).

## Stage 3 FAST GATE result (23 Nov 2026, 08:39-08:50 AEST, train2): all 4 tests PASS the pre-registered bar
Files: `stage3_fastgate_out_v1\` (summary JSON, out-of-sample predictions per candidate, log). Ledger: strict N = 428,562.

| test | n | out-of-sample AUC | interval | years > 0.5 | in-sample AUC | verdict |
|---|---|---|---|---|---|---|
| C1 structural events (take / skip) | 58,240 | 0.5308 | 95% [0.522, 0.539] | 8 / 8 (2022: 0.501) | 0.551 | PASS (just above 0.53) |
| C2 long, to the close | 7,996 | 0.5337 | 97.5% [0.512, 0.555] | 8 / 8 | 0.627 | PASS (just above) |
| C2 short, to the close | 7,996 | 0.5339 | 97.5% [0.512, 0.556] | 8 / 8 | 0.627 | PASS (just above) |
| C3 next-60-minute range (input only) | 7,756 | 0.8099 | 95% [0.798, 0.822] | 8 / 8 | 0.837 | PASS (strong; never a share P&L claim) |

**Notes:**
- C2's long and short heads are near mirror images: they predict the same thing, the direction of the drift to the close. Treat
  C2 as one model in the full test (side = the larger probability, Stage 2 style).
- C1 has a small overfit gap (0.551 in-sample vs 0.531 out-of-sample). C2's gap is larger (0.627 vs 0.534; fewer samples).
- Passing the fast gate is NOT a money result. Per the PREREG, C1 and C2 go to the full test: replay with costs and rails, the
  3 gates, Holm across every model scored (m = 5: Stage-1 B, E, Stage 2, C1, C2), and DSR on the full ledger.
  - This needs the engine (Antigravity is drafting it), Claude's audit, and the owner's launch word.

### 23 Nov 2026 - Stage 2 decision explorer (read-only; owner: "see what decisions it made from layer 1 to 9 on a certain point in time")
- Builder `stage2_explorer_build_v1.py` -> `stage2_explorer_v1/` (index.html + data/meta.json + 66 month files, 24 MB). Nothing refitted
  or re-scored. Covers the 725 days on which any path traded: 1m bars, all 7 paths' p_long / p_short / action at every 5-minute
  decision row, about 45 readable L1-L4 inputs per row plus the candle / volume / setup / level-touch codes that fired, and all
  5,154 trades (fill, stop, 1.5x target, size, risk %, costs, MAE / MFE, exit).
- `stage2_minute_out_v1/FROZEN_selected_inputs_v1.json`: the 48 inputs each head of the FROZEN model kept (extracted on train2).
  The 28 split models' own 48-input lists were not saved by the runner.
- Checks: every blotter entry matches an ENTER row of the decision log (5,154 = 3,095 long + 2,059 short) and its model_prob equals
  max(p_long, p_short) at the decision minute (100%). No entry was blocked by an L6 rail.
- Read from the data: 86% of trades ended on the 60-minute clock; average move before costs -0.57 bp vs 1.10 bp costs; 46% of
  entries cleared the threshold by less than 0.01; trades cluster in 2016, 2020 and 2022 (206 / 215 / 229 of the 725 days).
- Published privately: https://claude.ai/artifact/TQNDvNpiHByngNSAzfdFr9

### 23 Nov 2026 - C1b drafted: model-led confirmation (owner: "Yes"); NOT approved, nothing run
- Owner: indicators that need support must not act alone, and which confirmations count must be led by the model.
- Diagnosis from the record:
  - Stage 2 had no triggers, so any input acted alone (19 of 48 final inputs per head were L3b / L3c counters).
  - Confirmation combinations were below the tree's minimum leaf (about 119 rows vs about 564).
  - C1 lacks L3b-L3e context and treats 15 kit Nison + 2 kit sequence setups as triggers, against the 21 Nov rule.
- Drafts:
  - `PREREG_STAGE3_C1b_DRAFT_v1.md`: decisions only at triggers; 41 direction-aligned context inputs (CX); C1's model, label and
    CPCV unchanged; Q1 gate + Q2 "context adds" (paired AUC vs C1b-base); explanation logging.
  - `STAGE3_INPUT_FAMILIES_v1.csv`: input order and 12 families per candidate.
  - `PROMPT_ANTIGRAVITY_2026-11-23_explanation-logging-and-C1b_v1.md`: per-decision contributions for C1 / C2 now; the C1b mode
    only after the fast gate.
- Owner decisions pending: D1 (kit Nison / SEQ setups as context only = option A, recommended), D2 (window 3 bars), D3 (approve).

### 23 Nov 2026 10:22 AEST (00:22 UTC, train2 clock) - C1b fast gate (owner approved: option A, W = 3): FAIL both questions, so there is no full test
- **Approved design:** 50,509 trigger decisions; 41 direction-aligned context inputs. Code: `stage3_C1b_fastgate_v1.py`
  (sha 3ced5322); outputs: `stage3_C1b_out_v1/`.
- **Results:**
  - C1b AUC 0.5203 [0.512, 0.529], 7 / 8 years > 0.5 (Q1 FAIL; needs 0.53).
  - C1b-base 0.5265 [0.518, 0.535].
  - Context Delta AUC -0.0062 [-0.0106, -0.0020], positive in 1 / 8 years (Q2 FAIL).
  - Context widened the overfit gap (in-sample 0.557 vs out-of-sample 0.520).
- **Descriptive:** a candle "agrees" at 96% of triggers (frequent minor codes). The largest single context effects are +1 to +3
  win-rate points (trend confirmed on daily / 1h; last 15m bar our way on volume).
- **Logging works:** per-decision family contributions and top-5 inputs saved; fresh-process load test PASS.
- **Strict ledger N 428,564.** Next, as approved: the C1 / C2 full tests (Antigravity engine with the Part 1 logging).

### 23 Nov 2026 - Audit of Antigravity's Stage 3 full engine draft (owner: "Go and sure"): NOT READY
- **Audit:** `AUDIT_2026-11-23_stage3-full-engine-draft_v1.md`. 9 must-fix items:
  - M1: the threshold rule differs from Stage 2;
  - M2: the "PBO" is not CSCV;
  - M3 / M4: the statistics come from the unapproved Stage 2 v2 swing draft, with different definitions;
  - M5: ledger base 428,562 -> 428,564;
  - M6: mislabelled journal fields;
  - M7: no check that the fast-gate AUC is reproduced;
  - M8: no explanation logging;
  - M9: the frozen-bundle load test is weak.
- **Prompt:** `PROMPT_ANTIGRAVITY_2026-11-23_stage3-engine-fixes-and-logging_v2.md` (fixes + Part 1 logging; v1's Part 2 void).
- **For the owner:** C1's fast-gate pass depends on the kit Nison / SEQ triggers (without them 0.5265). Recommended: run C1 as
  pre-registered and record the dependence.

### 23 Nov 2026 11:14 AEST - Layer-by-layer diagnostic (owner: "check layer by layer"): DIAG_2026-11-23_layer-by-layer_v1.md
- **Run:** 50,509 C1b trigger rows; 13 input groups x 2 labels; fast-gate model; 28 splits. Sanity: the all-layer direction AUC
  reproduces C1b's 0.5203 exactly.
- **Volatility (next hour wider than its usual):** L1 0.744 / 0.759, L2 0.733, L3a 0.717, L4 0.672, all layers 0.813.
- **Direction:** every group 0.495-0.520.
- **Weak on both:** candles 0.559 / 0.507, volume sequences 0.485 / 0.500, contraction, momentum, flow.
- **L5-L9 from the Stage 2 run (5,154 trades):**
  - L5's scores carried no information: top-decile p wins 49.3% vs 51.2% bottom.
  - L6 rails sized and capped as designed (median risk 0.3% of equity, worst drawdown 16%).
  - L7 decision-to-fill slippage ~0 bp; costs 1.10 bp vs -0.57 bp gross.
  - L8 exits: clock 86%, stop 11%, target 3%; the median best point is 0.32 of the stop distance; only 4% ever reach the 1.5x target.
  - L9 logged all decisions and flagged the failure.
- **Strict ledger N 428,590.**
- **Conclusion:** the layers work as descriptions and know the size of the coming move, not its direction. The failure is the
  absence of direction information in SPY's own price and volume at a 1-hour horizon, not a broken layer.

### 23 Nov 2026 12:01 AEST - L3f options order flow (owner "Sounds good go"): PREREG_STAGE3_L3F_orderflow_v1.md
- **Data:** free 5-minute SPY / QQQ / IWM option aggressor flow (hf_gemini); every read cut at 2023-12-31; extract
  `options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet`. 12 causal inputs (completed buckets only).
- **Identification PASS:** 74-86% same-window agreement every year; the bucket stamp is the bucket start.
- **Paired fast gate** (baselines reproduced exactly):
  - C2f long 0.5489 (Delta +0.0152 [0.0027, 0.0283], 6 / 8 years): GO.
  - C2f short 0.5539 (Delta +0.0199 [0.0065, 0.0342], 6 / 8): GO.
  - C1f Delta +0.0018 [-0.0027, 0.0063]: no.
- **Next (owner's word):** a C2f full-test pre-registration (the engine needs the flow builder; Holm m 5 -> 6).
- **Strict N 428,593.**

### 23 Nov 2026 ~12:20 AEST - C2f full test drafted (owner "Yes"); not run
- **Pre-registration:** `PREREG_STAGE3_C2F_fulltest_v1.md` (C2 + 12 flow inputs; same machinery; Holm m = 6; model-path parity
  0.5489 / 0.5539).
- **Flow inputs:** a single source-of-truth table `stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet` (7,996 rows, 0 missing, sha
  e0f8db64...), built with `l3f_orderflow_v1.py` + `build_C2f_inputs_v1.py`; `STAGE3_INPUT_FAMILIES_v1.csv` gains C2f rows
  (family order_flow).
- **Antigravity:** `PROMPT_ANTIGRAVITY_2026-11-23_C2f-addendum_v3.md` (on top of the v2 fixes).
- **Launch:** after Claude's re-audit plus the owner's word.

### 23 Nov 2026 13:02 AEST - L3g cross-asset + volatility curve on C2f (owner "Gi"): NO GAIN; lockbox pipeline prepared
- **L3g** (`PREREG_STAGE3_L3G_crossasset_v1.md`): 16 inputs (QQQ relative, TLT, HYG, VIXY over 15 / 60 min and the session;
  VIX / VIX3M, VIX9D / VIX, VVIX, SKEW, previous close).
  - The C2f baselines reproduced exactly.
  - Delta +0.0010 (long) / +0.0023 (short), intervals include 0, 4 / 8 years: FAIL. C2f unchanged.
  - Strict N 428,595.
- **Lockbox prep** (nothing sealed read): `lockbox_C2f_inputs_v1.py`, guarded like the matrix holdout builder.
  - Self-test PASS: the 2023 order-flow inputs are reproduced to 5.6e-17.
  - It refuses without the token.
  - `RUNBOOK_LOCKBOX_C2f_v1.md` lists the one-shot steps; the scorer is written after the frozen C2f model exists.
  - `l3f_orderflow_v1.FlowState` now also accepts a DataFrame.

### 23 Nov 2026 13:17 AEST - L3f robustness (owner "Improvement where possible go"): PREREG_STAGE3_L3F_robustness_v1.md
- **R1 (offset times 10:30 / 12:00 / 13:30 / 15:00, hold to the close):** the flow adds +0.0195 long / +0.0229 short, intervals
  above 0, 7 / 8 years: PASS. The order-flow effect is robust to the time choice.
- **R2 (C2 times, 60-minute hold):** +0.003 / +0.010, intervals include 0: FAIL. The flow predicts direction into the close, not
  the next hour.
- **Strict N 428,603.**
- **Antigravity's engine update** (run_stage3_full.py 12:41, stage3_models.py 12:15) is pre-read: M1-M5, S1, C2f and the M7 check
  look applied. The full re-audit waits for Antigravity's report + the train2 verify log.

### 23 Nov 2026 ~13:40 AEST - Stage 3 engine RE-AUDIT: PASS (`AUDIT_2026-11-23_stage3-full-engine-reaudit_v2.md`)
- **Checked:** all of M1-M9, S1-S2, part B and C2f. Verify 9 / 9 PASS on train2 (fast-gate AUCs reproduced to 0.0000; B4 identity
  asserted every row; fresh-process pickle parity). The hashes match locally and on train2.
- **Launch settings:** `--extra-ledger-trials 8` (L3f robustness) -> strict N 428,613. The C1 tie rule is recorded in
  `PREREG_STAGE3_DRAFT_v1.md` section H.
- **C2f-8 draft:** `PREREG_STAGE3_C2F8_DRAFT_v1.md` (corrected: at most one trade a day, not double). It runs only if C2f passes.
- **Waiting for:** the owner's launch word.

### 23 Nov 2026 - OWNER RULE: no full (money) test unless the out-of-sample AUC >= 0.60. Stage 3 full test NOT launched.
- Owner: "If auc is less than 0.6 I dont want to start stage 3."
- Best scores: C1 0.531; C2 0.534; C2f 0.549 / 0.554; offset times 0.547 / 0.548. None qualifies.
- The audited engine stays ready (sha 9b721b32... / b9fb5b63...); Antigravity is told to hold.
- The volatility target (next-hour move above its usual, 0.81) is the only model above the bar; it would need an options test.

### 23 Nov 2026 13:49 AEST - Stage 4 step 1 strategy menu (owner "I agree"; regime refreshed every decision): NO strategy >= 0.60
- **Setup:** 6 strategies at 21,989 decision points (every 30 min); intraday regime inputs (vol vs normal, efficiency 30 / 60,
  range position) at each point.
- **Out-of-sample AUC:**
  - trend 0.486; fade-to-VWAP 0.466 (both below 0.5 out of sample, 0.60 in sample);
  - opening-range breakout 0.543; level reversal 0.532; flow into the close 0.533; kit setups 0.529.
- **Other findings:** all strategies lose -0.7 to -2.8 bp alone; the regime inputs carry 3-8% of the weight.
- **Step 2 (chooser):** not eligible.
- **Strict N 428,609.**

### 23 Nov 2026 ~14:00 AEST - Antigravity asked for an independent method audit + improvement proposals (owner)
- `BRIEF_ANTIGRAVITY_2026-11-23_improve-auc_v1.md` asks for:
  - a search for anything in our pipeline that could artificially lower out-of-sample AUC;
  - up to 5 ranked proposals to reach AUC >= 0.60, each with a falsification test;
  - a critique of the straddle-vs-implied-volatility idea.
- Design only; Claude audits, the owner approves.

### 23 Nov 2026 - Claude audit of Antigravity's proposals (`AUDIT_2026-11-23_antigravity-proposals_v1.md`)
- **A4 (pooled-AUC base-rate bias):** verified on saved predictions (no fits). A zero-skill null scores 0.46-0.48 pooled, but C2f
  pooled >= its per-year mean (0.549 vs 0.547; 0.554 vs 0.551), so the bias does not hold C2f down. S1 / S2 are below 0.5 within
  years too.
- **A1-A3:** design choices, not bugs.
- **Ranking:** P1 (0DTE synchronized straddle) first; P2 (C2f-Clean) only on all 8 times, not late-only (that is selection);
  P3 conditional; P4 / P5 skipped.

### 23 Nov 2026 - P1 / P2 started (owner "Gi"): Antigravity builds P1 (0DTE straddle), Claude built P2 (C2f-Clean-8); cross-audit before runs
- **P2:** `PREREG_STAGE4_P2_c2f-clean-8_v1.md` + `stage4_P2_c2f_clean8_v1.py` (sha 0ae0f1a7...; not run).
  - Rows: 8 times. 25 lean inputs (decomposed flow, AAPL + TSLA, previous-day flow, per-split residuals).
  - Robust scaling, balanced classes, lighter LightGBM, no HMM.
  - Pass: pooled AUC >= 0.60, interval lower end > 0.5, >= 7 / 8 years, gap <= 0.05.
  - Extract: `options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet` (dates <= 2023-12-29).
- **Antigravity prompt:** `PROMPT_ANTIGRAVITY_2026-11-23_P1-build-P2-audit_v1.md`. P1 = prereg + code + an outcome-free dry run;
  P2 = audit.
- **Ledger when both run:** +2 (P2) + 4 (P1 heads + stress) = 428,615.

### 23 Nov 2026 - L5 research round: forced flows (owner "Go you go") -> research\papers\PAPERS_L5_forced_flows_2026-11-23.md
- **8 searches, claim status marked.**
- **Top lead:** dealer-gamma-conditioned last-half-hour momentum (Baltussen, Da, Lammers & Martens, JFE 2021). G2 failed
  unconditionally here; the gamma-conditioned version is untested. A gamma proxy can be built FREE from our signed 5-minute option
  flow; OI-based GEX is paid (about $720 / month).
- **Next leads:** daily / weekly direction from put-call aggressor imbalance; month-end rebalancing as an L4 input.
- **Low priority:** leveraged-ETF rebalancing (contested), the end-of-day cross-section reversal (not SPY).
- Nothing tested.

### 23 Nov 2026 14:49 AEST - L5-G dealer-gamma last-half-hour momentum (owner "Go"): mechanism real, AUC 0.53 / 0.55 (NOT PASS)
- **Mechanism:** the last-28-min return follows the day's move (slope +0.039, t 4.1 in the middle GP tercile; ~0 when dealers are
  long by our free proxy).
- **Model:** OOS 0.531 / 0.546; the negative-GP days are no better. No gated follow-up.
- **Strict N 428,611.**

### 23 Nov 2026 ~14:55 AEST - Mutual audits done
- **P1 (Antigravity, 0DTE straddle):** Claude audit PASS, `AUDIT_2026-11-23_stage4-P1_v1.md`. Notes: the strike set uses whole-day
  prints (row-drop only); the 2016-19 half is small (933 rows).
- **P2 (Claude, C2f-Clean-8):** Antigravity audit found 2 must-fix items (the NaN ATR weight crash; LightGBM class imbalance with
  sample weights); fixed with S1-S3 as Amendment 1 before the run (sha d65064cf...).
- **Both launched on train2.**
- **Free on disk** (`hf_gemini\batch4\`): SqueezeMetrics DIX / GEX daily history (2011+) and SPY open interest by strike (Kaggle). A
  real-GEX version of L5-G is possible later.

### 23 Nov 2026 15:02 AEST - P1 and P2 results: both FAIL the owner's 0.60 bar
- **P1 (0DTE synchronized straddle):** short-vol AUC 0.497, long-vol 0.525 (1 / 8 years > 0.53; kill tests fail). Short straddles
  win 60.6% after the haircut (descriptive). The 0.81 volatility knowledge does not beat same-day option prices.
- **P2 (C2f-Clean-8):** 0.536 / 0.548 (7 / 8 years; the in-sample gap is down to 0.03-0.04; flow about 72% of the model). The SPY
  direction ceiling with free data stays about 0.55. Per-year AUC rises to 0.57 in 2023; 2016 < 0.5.
- **P3 not triggered.**
- **Strict N 428,617.**

### 23 Nov 2026 - Owner asked what is still failing -> second opinion requested from Antigravity
- **Claude's diagnosis:**
  - the machinery is fine; direction information is too weak (0.55 = about 2% of the outcome vs about 9% needed for 0.60);
  - P2 AUC by realized move tercile is 0.51-0.52 small / 0.53-0.54 medium / 0.57-0.58 big;
  - P1 fails because option prices already contain the volatility knowledge.
- **Prompt:** `PROMPT_ANTIGRAVITY_2026-11-23_whats-failing-second-opinion_v1.md`. It asks for an independent check, a causal gate by
  PREDICTED move size, a real-GEX rerun, a candid paid-data view, a metric note, and a ranked recommendation. Analysis only.

### 23 Nov 2026 - L5 book review against today's diagnosis (owner: "check layer 5 improvement from research books")
- `research\books\L5_BOOK_REVIEW_2026-11-23.md`.
- **Most L5 book methods are already done in effect:** meta-labelling (Stage 1, C1), conditional parameters (strategy menu),
  Bulkowski qualification, options gates (P1), validation (our gates).
- **Untested and fitting the diagnosis:** Dalton's "markets to stay out of" stand-aside filters (5B.34, non-trend / non-conviction
  after the initial balance), built from audited Wave 1B Dalton columns.
- **Proposed:** the book gate on P2's saved predictions + a random-subset control (no refit, +2 trials), alongside Antigravity's
  predicted-move-size gate.
- **Money-side only:** bet sizing (5B.32), trade location (5B.35).

### 23 Nov 2026 15:34 AEST - Dalton stand-aside gate (book 5B.34) on P2 saved predictions (owner "Go"): FAIL
- The gate stands aside on 7.8% of decisions (non-trend 1.1%, non-conviction 6.8%).
- Kept AUC 0.538 / 0.549 vs 0.537 / 0.550 ungated: no better than random subsets (p 0.35 / 0.69); stood-aside days are not worse.
- Strict N 428,619.

### 23 Nov 2026, 15:55 AEST: Databento scope audit (Claude): `AUDIT_2026-11-23_databento-scope_v1.md`
- **Scope:** Antigravity's `SCOPE_DATABENTO_SPY_QUOTES_2026-11-23_v1.md` (sha 697beb87) and `databento_spy_quote_scope_v1.py` (sha ade62c58).
- **Safety:** PASS.
  - The script has no spending path, only `--estimate-only` and `--self-test`.
  - The API key is read from the environment and never printed or written.
  - Every request is sealed at the 2024-01-01T00:00Z end.
  - The offline self-test passes 4 / 4.
- **Claims:**
  - Confirmed: the $125 credit and free metadata calls.
  - Sign-up needs a card on file.
  - Not confirmed: the start date 2018-05-01 (the script does not call `get_dataset_range`) and the "$15-60" estimate (the code prices full days).
- **Must-fix before any pull:**
  - M1: dataset ranges + symbol resolve.
  - M2: close-window cost estimate.
  - M3: basket look-ahead; the names were picked as today's mega-caps, so use 2018-04-30 market caps or all symbols.
  - M4: `groupby().last()` mixes fields across messages.
- **Pre-registration points:** judge the 0.60 bar at the 30-second delayed entry; pre-register any big-imbalance subset as its own head.
- **Prior (before data):** M-Q1 AUC 0.53-0.58 at a 30-second delay.
- **Status:** nothing spent, nothing pulled, no outcomes touched. The account, key, package install and any pull are the owner's decisions.

### 23 Nov 2026, 17:08 AEST: owner "Ignore databento keep improving"
- **Databento:** set aside.
- **Antigravity's second opinion** (`SECOND_OPINION_ANTIGRAVITY_2026-11-23_whats-failing_v1.md`):
  - agrees with the diagnosis;
  - causal vol-gating on saved predictions reaches only 0.555 / 0.567 (P2 top 25%);
  - real GEX is not worth a trial;
  - recommends moving the free-data research away from SPY.
- **Next free test, pre-registered before data:** `PREREG_STAGE4_S1_single-name-flow_v1.md`, AAPL and TSLA own options flow -> same-stock direction to the close.
  - P2's model and CPCV, with FLOW vs PRICE heads and a SHUFFLE leak control.
  - Pass: AUC >= 0.60, a 98.75% interval, >= 7 / 8 years, gap <= 0.05, paired Delta > 0.
  - Ledger +8; prior 0.54-0.58.
  - Bars: `build_S1_bars_v1.py` -> `stage4_S1_out_v1/S1_bars_rth_to2023_v1.parquet` (regular hours, sealed at <= 2023-12-29, 2,012 days per symbol).
  - Script: `stage4_S1_single_name_flow_v1.py`; running on train2 (`~/mm/out/S1`).
- **17:20 AEST S1 RESULT:** FAIL.
  - FLOW AUC: AAPL 0.544 / 0.542, TSLA 0.556 / 0.560.
  - PRICE AUC: AAPL 0.543 / 0.543, TSLA 0.530 / 0.529.
  - Paired Delta: TSLA +0.026 / +0.031 (interval > 0); AAPL about 0.
  - SHUFFLE equals PRICE (no leak).
  - Three instruments converge near 0.55-0.56. Strict N 428,627.

### 23 Nov 2026, 17:30 AEST: owner "combination of strategy ... better utilization of different strategies under [conditions]"
- **Pre-registration:** `PREREG_STAGE4_CMB_strategy-combination_v1.md`; script `stage4_cmb_strategy_combination_v1.py` (saved predictions only, train2).
- **Result: FAIL.**
  - Conditional map: 0 / 90 strategy x condition cells profitable (40 significantly negative).
  - Best-probability chooser AUC 0.520, below the random-choice control (0.529).
  - Vote of all strategies with P2: 0.532 / 0.534, worse than P2 alone.
- **Strict N:** 428,630.

### 23 Nov 2026, 17:39 AEST: owner "the 0.6 rule also applies to the playbooks - the absolute bare minimum"
- **Test:** `PREREG_STAGE4_PBF_playbook-flow-check_v1.md`, fixed options-flow scores on the Playbook B / E base trades, no fit.
- **Result:** FAIL.
  - B AUC 0.515 [0.37, 0.67] (67 trades).
  - E AUC 0.484 [0.41, 0.56] (238 trades).
  - Flow does not rank the playbooks' trades.
- **Strict N:** 428,632.
- **Owner's next topic:** "if we're training models to learn or come up with strategies, why are we then giving it a strategy?"
  The design is to be rethought.
- **Owner 23 Nov (~17:45 AEST):** "Layer Five ... was about the model or the neural network choosing the strategy based on momentum,
  indicators, continuation trend ... It wasn't me picking it up. Why are we doing that now?"
  - Acknowledged: the Stage 4 menu, CMB and PBF used hand-built strategies, which goes against the owner's design (layers inform,
    the model chooses).
  - From now on: no hand-built strategy menus.
  - Next: a design note in which the model chooses when to act, the side, the holding time, the exit and the size (the gap left even
    in C2 / C2f / P2, where we fixed the holding time and exit).

### 23 Nov 2026, 17:43-18:15 AEST: Stage 5 L5-M, the model chooses the strategy (owner: "Layer 5 ... the model choosing"; "No need review you just run"; "Need more variation"; "It can change mind and sell now")
- **v1:** 14 heads (`PREREG_STAGE5_L5M_model-chooses-strategy_v1.md`, `stage5_L5M_model_chooses_v1.py`).
- **v2:** 78 heads, with 5 intraday holds x 7 exit styles plus 4 multi-day holds, each side (`PREREG_STAGE5_L5M_v2_wider-trade-space.md`,
  `stage5_L5M_v2_wider_v1.py`).
- **Change of mind and calibration** (Amendments 1 and 2; `stage5_L5M_v2_changemind_v1.py`).
- **Result:** 0 of 92 heads reach 0.60.
  - Best: to the close, 0.549 / 0.552.
  - Exits never help; multi-day heads are 0.47-0.51 and overfit.
- **The model's chosen strategy (calibrated)** is "long SPY for 3-5 days", 76-79% of the time.
  - Fixed exits: +12.5 bp a trade, worse than always being long.
  - Change of mind: about +854 bp a year, inside the random range, against SPY buy-and-hold about +1,444.
- **The uncalibrated EV policy (as first written) was invalid** (class-balanced p); fixed before v2's results were seen.
- **Strict N:** 428,726. Outputs in `stage5_L5M_out_v1/`.

### 23 Nov 2026, ~18:40 AEST: owner "I will get options data from data bento but only 30 dollar"
- **Context:** the owner trades 0DTE options with short holds and cannot hold to the close, so the share-based "to the close" signal
  (0.55) is not usable. Short holds score 0.52-0.54 (L5-M v2).
- **New script:** `databento_opra_0dte_v1.py` (Claude). It requests SPY 0DTE option QUOTES (OPRA.PILLAR cbbo-1m).
  - Contracts: calls and puts expiring that day, strikes from the day's low - 2 to high + 2, 09:30-16:00.
  - Days: 1,207 0DTE days 2016-2023 (from the free trade bars); median 18 contracts a day, maximum 56.
  - Default `--estimate-only` uses free calls only (dataset range, symbol check, get_cost per year from sampled days).
  - `--download` needs `--confirm-spend` and stops before the running estimate passes `--max-usd` (30).
  - Sealed: requests end <= 2024-01-01. The key comes only from the environment and is never printed or stored.
- **Checked:** the plan dry-check runs without a key. No API call has been made, and nothing is spent.
- **Owner steps:** create the account and key; install the `databento` package on train2 (needs the owner's yes); run the estimate in
  their own session.

### 23 Nov 2026, 23:10 AEST: OPRA 0DTE quote pull started (owner ran it; ~$1.53)

- **Estimate (free, owner's run):** 2016-2023, 1,207 same-day-expiry days, ~$1.53 in total (~$0.001 a day); symbol check 28 / 28.
  OPRA.PILLAR `cbbo-1m` history starts 2013-04-01 (`cbbo-1s` only from 2025-02-20, `tcbbo` / `cmbp-1` from 2023-03-28).
- **Script changes (`databento_opra_0dte_v1.py`):** the list of days is built with vectorized date maths (the per-row version took
  ~6 minutes) and saved to `plan_pad2.json`; a missing package is reported before the slow step; the download runs with 4 workers,
  reserves each request's quoted cost against the cap before the paid request, saves the raw `.dbn.zst` first and then a parquet
  copy, survives single-day errors (stops at 25), and resumes. Tested with a fake client (cap, seal, errors, resume).
- **Download:** started by the owner at 23:07 AEST (`nohup`, pid 720225, cap $3, log `~/mm/in/opra_0dte/download.log`), about
  10 days a minute, so about 2 hours. `databento` 0.90.0 was installed in `~/mm/venv` by the owner.
- **First 12 days checked:** 14-20 contracts a day, 389 rows per contract (stamps 09:31-15:59 NY: each row is the quote at the END of
  its minute, so a row stamped T may be used only at decisions >= T; no 16:00 row), both sides quoted 100%, no crossed quotes,
  median spread $0.01-0.04, expiry matches the day.
- **Not covered (proposed second pull, free estimate first):** the 805 trading days without a same-day expiry (next expiry), strikes
  further out (spreads), and the next expiry on same-day-expiry days. Only missing contracts would be requested.

### 23 Nov 2026, 23:21 AEST: Stage 5 L5-O pre-registered and queued (owner: "start full backtest for spy options")

- **Owner, 23:10 AEST:** "as long as you are within the credit of 30 download anything you need if required approval granted, once
  those are done start full backtest for spy options". No further download was needed for a same-day-expiry test: the $1.53 pull
  holds every contract the trade space uses (ATM +/- 2 strikes at every minute). The key was never read or reused by the agent.
- **Pre-registration:** `PREREG_STAGE5_L5O_options-model-chooses_v1.md` (sha256 c9b68a9eb0589a8c..., written before any option
  outcome existed; one correction before any run: the option-quote inputs number 12, not 11).
  208 trade types = 13 instruments (long calls / puts at ATM, 1, 2 out; straddle; strangle; debit and credit verticals; iron
  butterfly) x 4 holds (15 / 30 / 60 / 120 min) x 4 exits (time, +50% target, -50% stop, both). Entry 1 minute after the decision
  at real ask / bid, exit at real bid / ask, $0.70 a contract a side. Bar per trade type: AUC >= 0.60 + interval above 0.50 +
  7 of 8 years + gap <= 0.05. Policies A (fixed exit) and B (change of mind) run whatever the gate says and are a money result
  only under the written rule. Strict ledger 428,726 -> 428,989.
- **Script:** `stage5_L5O_options_v1.py`. Checked two ways before the real run:
  - synthetic run (random paths and inputs, 6 trade types): whole code path runs in 85 s; AUC 0.49-0.51 and both policies inside
    the random control, as they must be on noise;
  - coverage-only run on the first 201 real days: quotes, paths, labels and inputs build; ATM instruments enterable on 93-100% of
    decisions, 1- and 2-strike-out singles on 12-61% (the $0.05 minimum price), as expected in 2016-17.
- **Queued on train2:** `~/mm/l5o_chain.sh` (nohup) waits for the download (pid 720225), requires >= 1,195 of 1,207 days, then runs
  the test into `~/mm/out/L5O/` (`chain.log`, `L5O.log`, `L5O_summary_v1.json`). Download at 212 days at 23:21 AEST, $0.20 spent.
- **Playbooks B / E:** not part of this test; still parked (no qualifying score).

### 23 Nov 2026, 23:52 AEST: Stage 5 L5-O v2 (every-minute assessment) pre-registered and queued

- **Owner, about 23:40 AEST:** "I would stick with minute because I think a real trader would do that; they can decide not to trade but
  assessing is important because opportunities don't wait."
- **Pre-registration:** `PREREG_STAGE5_L5O_v2_every-minute.md` (sha256 fb44b350adcf93d8..., written while no option result of any
  kind existed: the download was still running and v1 had not started). Same data, trade space, prices, model and bar as v1;
  decisions every minute 10:00-15:00 (about 360,000); three ways of acting: S (signal quality, overlapping), T1 (strict trader:
  sells the minute its instrument is no longer the best choice), T2 (patient trader: sells only when the model sees no positive EV
  in any trade type of the held instrument). Controls 100 draws. Strict ledger 428,989 -> 429,201.
- **Script:** `stage5_L5O_minute_v2.py`, generated from v1 (v1 untouched) with vectorized weight raking and a fast day-block
  bootstrap (per-day score histograms; checked against the exact bootstrap: max difference 0.00001).
  Synthetic run (random paths and inputs, 202 days, 60,262 decision minutes): runs end to end in 151 s; AUC 0.50, all three
  policies inside their random controls, as they must be on noise.
- **Queued on train2:** `~/mm/l5o_chain2.sh` (nohup) starts it when v1 finishes; outputs `~/mm/out/L5O_M1/` (`chain.log`, `L5OM.log`,
  `L5OM_summary_v2.json`). Expected run time about 4 hours.
- **Known risk stated in the pre-registration:** Stage 2's every-minute model overfitted (0.67 in-sample, 0.50 out of sample);
  condition 4 of the bar (gap <= 0.05) is the check.

### 23 Nov 2026, 23:59 AEST: Amendment 1 to L5-O v1 and v2, the singles-only view (before any result)

- **Owner, about 23:57 AEST:** "Especially buy single option put or call."
- Both pre-registrations amended while the download was at about 620 of 1,207 days and no test had started: every policy is run a
  second time with the choice restricted to the six single long options (96 of the 208 trade types), same models, same bar, its
  own random control, and the write-up reports that view first. Ledger: v1 ends at 428,991, v2 at 429,206.
- Both scripts patched (`patch_singles.py`), re-run end to end on synthetic data in a staging folder (both pass, including the
  zero-trade case), then copied over the queued scripts before the 30-minute test started.

### 24 Nov 2026, 00:18 AEST: Stage 5 L5-O v3 (every minute, ALL layer inputs) pre-registered and queued first

- **Owner, about 00:05 AEST:** "I think this is oversimplification. Having those indicators is useful. I would like the minute run
  to have all."
- **Pre-registration:** `PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md`, written about 00:09 AEST with the download at about 800 of
  1,207 days and no test started. Inputs: the 926 usable columns of the full minute matrix (all of Layers 1-4, base, Antigravity's)
  + the time index + 12 order flow + 4 regime + 12 option quotes = 955. The 74 date-proxy columns stay out. Training rows: one
  minute in five per training day (rotating offset); scoring and the policies on every minute. Matched comparison: the 24
  single-option time-exit trade types also fitted on the 69 inputs with the same training rows. Otherwise v2 + Amendment 1.
- **Script:** `stage5_L5O_minute_all_v3.py` (generated from v2 by `make_l5o_v3.py`). Synthetic run (real inputs, random outcomes,
  202 days): runs end to end in 7 min; 955 inputs confirmed; out-of-sample AUC 0.50 for every trade type; on that noise the
  in-sample gap is larger with all inputs (0.094) than with the 69 (0.059), as expected with 12,060 training rows.
- **Queue (train2):** chain 2 was stopped before it started anything; `~/mm/l5o_chain3.sh` runs v3 into `~/mm/out/L5O_ALL/`
  (`L5OA.log`, `L5OA_summary_v3.json`) as soon as v1 finishes, then v2 into `~/mm/out/L5O_M1/`. v3 is expected to take 5-8 hours.
- **Download:** 895 of 1,207 days at 00:18 AEST, $1.03 spent. One day failed (2021-10-01, the provider's gateway timed out); a retry
  needs the owner's key. The tests run without that day (the rule is at least 1,195 days).
- **Ledger:** v1 428,991; v3 +239; v2 +215; final 429,445.

### 24 Nov 2026, 00:28 AEST: Stage 6 OPT-1 (which indicator at which timeframe) pre-registered and queued behind v3

- **Owner, about 00:19 AEST:** after the minute run, if it fails, an optimisation study: "some indicators work better across a
  longer time period ... candlestick charts work best over 15m plus or daily, Bollinger works 15m, 1m regardless ... rather than
  discarding we find the optimal spot for when to use which indicator at what timeframe. You focus on optimising and keep doing it
  ... once a good improvement is made output prompt Claude."
- **Pre-registration:** `PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md` (written about 00:22 AEST, no option result existing).
  - Rows: one decision minute in five on the option days (about 72,000).
  - 66 indicator-by-timeframe groups over 970 inputs: the 955 of v3 plus 15 NEW Bollinger inputs (20 bars on 1m / 5m / 15m / 1h /
    daily: z against the band, width, width against its 100-bar median). The matrix had no Bollinger columns.
  - 12 targets: buy an ATM call / put held 15 / 30 / 60 / 120 min at real bid / ask (8), SPY up or down over the same horizons (4).
  - Step A, the map: each group ALONE on each target, CPCV 28 splits; plus the exploratory when-map (time of day, VIX rank, 1-hour
    trend) from the same predictions.
  - Step B: nested selection (a group is chosen for a test year only from the other seven years: mean AUC >= 0.515 and above 0.50 in
    >= 5 of 7; at most 12 groups), then four input sets under leave-one-year-out: the 69, all, selected, 69 + selected (primary).
  - "Good improvement" fixed in advance: primary beats the 69 by >= 0.010 AUC with the 95% interval above zero, or any option target
    reaches 0.60 with its other conditions. No money test in this study.
- **Script:** `stage6_OPT1_indicator_timeframe_v1.py` (generated from v3's loader + `opt1_tail.txt`). Synthetic run (random outcomes,
  202 days): end to end in 111 s; every group near 0.50, the nested selection picks almost nothing (0.1 groups a case), "good
  improvement" False, as it must be on noise.
- **Queue (train2, `~/mm/l5o_chain4.sh`):** v1 -> v3 -> [v3 fails by its written rule, or its summary is missing] OPT-1 into
  `~/mm/out/OPT1/` -> v2. OPT-1 writes `PROMPT_CLAUDE_after_OPT1.md` itself. Expected: OPT-1 about 2-2.5 hours.

### 24 Nov 2026, 00:48 AEST: download finished; Amendment 1 to L5-O v3 (Bollinger added); v1 running

- **Download finished 00:41 AEST:** 1,204 of 1,207 days saved, 3 days failed on the provider's side (gateway timeouts), about $1.43
  spent of the $30. A retry of the 3 days needs the owner's key. The tests run on the 1,204 days (rule: at least 1,195).
- **L5-O v1 started 00:41 AEST** (the chain logged the hashes of its pre-registration and script).
- **Owner, about 00:30 AEST:** "We never included Bollinger band?" Correct: no price Bollinger columns existed in the matrix.
  Amendment 1 to `PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md` (before v3 started, no result read): the 15 Bollinger inputs of
  OPT-1 are added to v3, 955 -> 970 inputs. Patched script tested end to end on random outcomes in a staging folder (970 inputs,
  nothing found, as it must), then copied over the queued v3.


### 24 Nov 2026, 01:27 AEST: L5-O v1 RESULT (30-minute decisions, 69 inputs): no edge shown; queue corrected; OPT-1 Amendment 1

- **v1 finished 01:21 AEST** (40 min). Full result in `PREREG_STAGE5_L5O_options-model-chooses_v1.md` (RESULT section).
  - 80 of 208 trade types pass the 0.60 bar (out-of-the-money singles, strangle, iron butterfly); ATM call 0.54-0.56, ATM put 0.57-0.58.
  - Every policy loses: singles Policy A -3.05% of the money at risk a trade (3,577 trades, -$15,155, 2 of 8 years positive), Policy B
    -3.09%; all trade types -3.03% / -3.22%. They beat random choice (-12% to -15%) and still lose. Verdict: no edge shown.
  - Cause: "win after costs" is rare and follows volatility and time of day, which the option price already charges for. Taking every
    trade loses 3.5% to 21% of the money at risk depending on the instrument. The highest-predicted-value fifth did worst.
  - Option-quote inputs add +0.012 AUC (interval 0.010 to 0.014).
  - **Lesson:** AUC >= 0.60 on a "win after costs" label is not the same bar as on direction; a money check goes beside it from now on.
- **v3 started 01:21 AEST** (361,303 decision minutes, 970 inputs).
- **Queue corrected (01:23 AEST):** chain 4's shell was stopped while v3 kept running; `~/mm/l5o_chain5.sh` now runs OPT-1 unless a v3
  policy is a money result (the old test, "no trade type passes 0.60", would have skipped OPT-1 for the structural reason above), then v2.
- **OPT-1 Amendment 1 (01:27 AEST, made knowing v1's result, before OPT-1 ran):** the run condition above, and a money check: mean
  return per $ at risk of each input set's top-fifth decisions, with interval and positive years. Tested on random outcomes (top fifth
  equal to take-every-time, no cell passes), then copied over the queued script.


### 24 Nov 2026, 08:21 AEST: L5-O v1 cost-split diagnostic; v3 partial (139 of 208, none pass)

- Diagnostic `diag_L5O_cost_split_v1.py` (descriptive): Policy A singles gross +1.26%, spread 2.50%, commission 1.81%, net -3.05% of the money at risk; $ a contract: gross -$0.53, spread $2.31, commission $1.40. The picks are about break-even before costs; the loss is cost. Detail in the v1 pre-registration (DIAGNOSTIC section).
- v3 at 07:45 AEST: 139 of 208 trade types scored, none pass (all 96 single trade types done); in-sample minus out-of-sample gap 0.06 to 0.32, growing with the hold (overlapping training rows). Slower than estimated; expected end about 11:15-11:30 AEST.

## Lockbox candidates pre-registered (owner "Go", 24 Nov 2026): `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md`
**Frozen v2.1 rules, scored once when the owner opens the lockbox:**
- B_base (primary);
- E_base (comparison);
- E_highVIX = E only when the prior VIX >= 25 (the hypothesis).

**Origin of E_highVIX:** formed after seeing E by VIX (the >= 30 bucket: 69% wins, 77% of E's gain; mostly 2020). 2016-23 is
description only.

**Ledger:** +1, strict N 428,555. Forward paper is not yet approved.


### 24 Nov 2026, 08:48 AEST: owner lifts "no hold to the close"; money gate for option trades; OPT-1 Amendment 2

- **Owner decisions (about 08:25 AEST, by voice).** (1) "Sounds good" to the improvement summary, which asked one thing: for option
  trades the gate is money, not the 0.60 score (top fifth above zero before costs, 95% interval above zero, at least 6 of 8 positive
  years; a money result needs the same after costs; 0.60 stays for pure direction tests). (2) Holding a single call or put to the end of
  the day is allowed while the day's trend continues; the owner's practice is to keep holding on a clear-direction day when there is no
  reversal sign, and to get out when time decay bites or momentum stops.
- **Hold-to-the-close measurement** (`diag_L5O_hold_to_close_v1.py`, descriptive, v1's 30-minute rows; detail in the v1 pre-registration,
  DIAGNOSTIC 2). With the move since the open and a strong move so far, at-the-money single held to the 15:55 quote: +6.2% before costs
  [-3.7%, +16.0%], -1.1% after [-10.5%, +8.3%], 4 of 8 years; against the trend -15.5% before costs. Median trade -52%; 19% at least
  double. Trend continuation shows in the ranking, but buy-and-hold to the close is break-even after costs: the exit decision matters.
- **OPT-1 Amendment 2** (written and tested before OPT-1 started; v3 at 159 of 208): targets `CALL_close`, `PUT_close`, `SPYUP_close`
  (exit at the quote stamped 15:55) added; the money check also reports the top fifth BEFORE costs; the registered "good improvement"
  rule keeps the 8 original option targets. Smoke test passed; the real-file check caught one bug (quote store already released), fixed,
  re-run, passed. Queued script and pre-registration replaced on train2 at 08:47 AEST.
- **Next test to write (L5-O v4), while OPT-1 runs:** predict the price move (mid to mid) and subtract the known cost; training rows
  spaced one hold apart; inputs from OPT-1's selection; the model decides each minute whether to keep holding, to 15:55 at the latest.


### 24 Nov 2026, 08:52 AEST: owner pauses the every-minute run; OPT-1 started

- **Owner, 08:50 AEST:** "Optimisation study is more important, pause minute by minute, no point."
- **v3 PAUSED at 08:52 AEST** (processes stopped in place with SIGSTOP on train2: parent 737830, workers 739288-739294; continue with
  `kill -CONT` on those pids, or end them to free about 9 GB of memory). State: 160 of 208 trade types scored, none pass the bar, all 96
  single call / put trade types done; no policy result and no like-for-like 69-against-970 comparison. Partial scores stay in
  `~/mm/out/L5O_ALL/L5OA.log`. A server restart would lose the paused run.
- **Queue:** chain 5 stopped; `~/mm/l5o_chain6.sh` runs OPT-1 only (started 08:52 AEST, 22:51:58 UTC). v2 (every minute, 69 inputs) is
  not queued any more.
- **OPT-1 Amendment 3** records the changed run condition (stamped 08:53; written at 08:52, just before the start). Design unchanged.
- **Also this morning (descriptive, v1's own trade lists):** `diag_L5O_trade_durations_v1.py` and the readable list
  `L5O_single_option_trades_readable_v1.csv` (5,638 single-option backtest trades). Held to its own exit: median hold 120 minutes (the
  longest allowed; chosen for 85% of trades), mean 92; can change its mind: median 30, mean 50, 61% closed early.

## B / E ownership (24 Nov 2026): this session ("where the folder" fork) covers Playbooks B and E (owner, relayed by the L5-O / OPT-1 session)
**Done today, before any new data:**
- `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md`: B_base, E_base and E_highVIX (prior VIX >= 25), frozen for the single
  lockbox score.
- `PREREG_2026-11-24_E-highVIX-options-study_v1.md`: an OTM option on E nights, 1-3% x VIX bands, 2016-23.

**Waiting:**
- The owner's Databento key, set inside tmux `dl` on train2, for the 2016-23 overnight quotes (planned: 106 nights).
- The owner's choice of exit times for the option study.
- The owner's go for forward paper of B / E.

**Conflict to resolve:** the owner's option money gate (24 Nov morning) requires >= 6 of 8 positive years, but E's high-VIX nights
fall in only 5-6 years (none in 2017), so that gate cannot be met as written. Asked the owner.

**Running jobs:** this session's jobs on train2 are niced with low workers while OPT-1 runs. The paused L5-O v3 pids are left
alone.


### 24 Nov 2026, 10:03 AEST: L5-O v4 pre-registered and built; B and E with the second session

- **L5-O v4** (`PREREG_STAGE5_L5O_v4_hold-while-it-runs.md`, lodged 09:53 AEST before any OPT-1 result; script `stage5_L5O_v4_hold_while_it_runs.py`, generated from the OPT-1 loader): single call / put, at the money or 1-2 dollars in the money; the model predicts the mid-to-mid move over 30 minutes and to the 15:55 quote, the known cost is subtracted; buy when the edge is above zero, keep holding while the predicted move is above zero, latest exit 15:55. Leave-one-year-out, 64 fits. Smoke test passed (47 s). Amendment 1 (10:02 AEST): the Step 1 gate ranks within each strike distance, because pooled over strikes it scored on shuffled outcomes.
- **To run after OPT-1 ends** (memory: OPT-1 Step B plus the paused v3 leave about 5 GB free): check mode on the real files first, then the full run with `~/mm/out/OPT1/OPT1_selection_v1.csv` as the fifth argument, output `~/mm/out/L5O_V4/`.
- **Playbooks B and E:** the owner assigned them to the second session (09:35 AEST); it is running an E high-VIX options study. The owner's instruction to cover B as well was relayed to it. No B / E work in this session.
- 24 Nov: owner authorised up to $10 of Databento credit for the E overnight option quotes: "Theres 10 dollar for you to use". The download cap is set to $10.


### 24 Nov 2026, 10:23 AEST: OPT-1 RESULT (no good improvement; call held to 15:55 is the closest thing to money); v4 started

- OPT-1 finished 10:20 AEST. Full result in `PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md` (RESULT). The 69 inputs beat every larger set (primary -0.006, all 970 -0.045 against the 69). No option target at 0.60. Map: 15 minutes is the best timeframe for most families; Bollinger works at all; candlesticks alone are weakest; exploratory when-map: high-VIX third and a fresh 1-hour downturn.
- Money check: three cells pass the gate before costs; none after. Closest: call held to 15:55 with the 69 inputs, top fifth +18.9% before costs [+6.0%, +31.7%], +10.6% after [-1.9%, +22.9%], 5 of 8 years; other input sets about zero or negative for the same target.
- L5-O v4 (pre-registered 09:53 AEST, before this result) started 10:22 AEST through `~/mm/l5o_chain7.sh`: check mode on the real files, then the full run with OPT-1's selection file. Output `~/mm/out/L5O_V4/`.
- Files copied to this folder: `OPT1_map_v1.csv`, `OPT1_when_v1.csv`, `OPT1_selection_v1.csv`, `OPT1_summary_v1.json`, `PROMPT_CLAUDE_after_OPT1.md` (the prompt is written by the run; by the owner's condition it is only due after a good improvement, which this is not).


### 24 Nov 2026, 10:43 AEST: L5-O v4 RESULT (no edge shown; the exit rule adds nothing); exploration of the call held to 15:55

- **L5-O v4** finished 10:28 AEST. Policy (primary inputs): 3,415 trades, -1.72% a trade after costs [-2.83%, -0.52%], -$9,869, 2 of 8 years; not better than random entries. The model's minute-by-minute exit (median hold 14 minutes) is no better than selling after 120 minutes or holding to 15:55. Step 1 gate passed for calls (to 15:55: +12.2% before costs [+3.4%, +22.0%], +5.8% after [-2.5%, +15.0%]); not for puts. Full text in `PREREG_STAGE5_L5O_v4_hold-while-it-runs.md` (RESULT).
- **Exploration X1 / X1b / X2** (not pre-registered; full text in the OPT-1 pre-registration, EXPLORATION section): the call model marks about 70 days a year on which SPY tends to rise into the close: one trade a day at the first signal, SPY +9.6 bp to 15:55 [+2.9, +16.4], 8 of 8 years, against +2.2 bp on an ordinary day. As one at-the-money call a day it is about break-even after costs (+0.8% / +8.7% at the two thresholds, intervals through zero); the large option figures (top tenth +20% to +25%) come from a few very large days (without each year's two best days: negative). X3 (200 placebo runs) is running.


### 24 Nov 2026, 11:07 AEST: placebo test, out-of-the-money check, lockbox candidate CD frozen (owner "Go")

- **X3, 200 placebo runs:** the one-a-day SPY figure (+9.6 bp) is reached by 1 of 200 placebo runs (p = 0.010; not adjusted for the search). **X4:** v1 leaned to out-of-the-money options on days that turned out big (75% of picks, against 59%) and made +$12,583 there, but lost $27,737 on ordinary days; on the call signal's days the best strike is 1-2 dollars in the money (about +2%, break-even), out-of-the-money strikes lose (-4% / -13% / -29%). Text in the OPT-1 pre-registration (EXPLORATION).
- **Lockbox candidate CD frozen** (owner "Go", about 10:47 AEST, read as: freeze the rule and prepare, NOT open the lockbox): `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`; bundle `CD57_frozen_v1.joblib` sha256 fb884c60...58831 (57 inputs, threshold 0.553630, first signal of the day); primary = SPY move to 15:55 on signal days minus the other days, one-sided 95% bound above zero. Secondary: 90th-percentile threshold, `CD45_frozen_v1.joblib` (no order flow), the call if 2024-25 quotes are bought. Nothing sealed was read. Still to build before any opening: the scorer, tested on 2023 as a pretend holdout.
- Correction to an earlier message: the signal fires on about 44% of days. "About 70 days a year" was the 2016-23 average, when same-day options existed only on some weekdays; with daily expiries it is about 100-110 days a year.


### 24 Nov 2026, 11:15 AEST: X5, limiting ordinary days (owner's idea)

- The model can raise the rate of "move bigger than the straddle price" from about 15% to about 25% in its top tenth (AUC 0.577 up and down, 8 of 8 years). Buying out-of-the-money calls only then lifts them from -26% / -34% / -39% to about zero (one a day) or to positive figures with very wide intervals (every signal: +5.6% / +15.8% / +42.2%), all negative without each year's two best days. Puts stay negative. Text in the OPT-1 pre-registration (EXPLORATION, X5).
- The CD scorer (candidate document, section 4) is not written yet; it is only needed if the owner opens the lockbox.


### 24 Nov 2026, 11:24 AEST: CD scorer written, self-test on 2023 PASS (owner "go")

- `lockbox_CD_scorer_v1.py` reproduces the frozen CD57 and CD45 scores on 2023 (pretend holdout) to 5.6e-17 on all 14,810 reference rows; refuses without the token. Status section added to `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`. Nothing sealed was read.
- Waiting for: the owner's explicit word to open the 2024-25 lockbox (one opening for B_base, E_base, E_highVIX and CD).


## Standing findings from the optimisation study (owner, 24 Nov 2026, 11:26 AEST: "should be applied where possible as it's a finding")

Source: OPT-1 (`PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md`, RESULT and EXPLORATION). Every later SPY design, rule, dashboard
or playbook study starts from these and says so where it departs from one.

| # | Finding | Apply as | Strength |
|---|---|---|---|
| 1 | The 69 inputs beat every larger set (69 + selected -0.006; all 970 -0.045) | Default inputs = the 69 (57 without option quotes). No indicator group is added unless it beats the 69 in a nested test | pre-registered result |
| 2 | 15 minutes is the best timeframe for swing structure, swing levels, momentum (RSI / MACD / VWAP), candlesticks and volume sequences | Read these at 15 minutes first | map, 143 of 330 direction cells reliable |
| 3 | Bollinger works at every timeframe (0.51-0.53 for direction), best at 1 hour | Bollinger may be used at any timeframe; prefer 1 hour for direction | map |
| 4 | Candlesticks alone are the weakest family; below 0.50 on 1-minute and daily charts for intraday direction | Never use candlesticks alone; not on 1-minute or daily charts for intraday direction; 15 minutes with context | map |
| 5 | Indicators tell direction when VIX rank is in its top third (0.54-0.56) and when the 1-hour structure has just turned down; about 0.50 in calm markets and in a confirmed 1-hour uptrend; order flow still works in calm markets; time of day does not matter | Weigh indicator readings by that state; no time-of-day rule | exploratory when-map, to be confirmed |
| 6 | Direction into the close is the most predictable target (0.554, 7 of 8 years); daily context, order flow and volume-profile levels lead | Aim direction work at the close, not at 15-60 minutes | pre-registered run, target added before it ran |
| 7 | Costs are fixed at about $3.70 a contract; only the hold to 15:55 was positive after costs for the top-ranked calls | Prefer long holds; do not design 15-60 minute option trades | money check |
| 8 | A score is not money (80 trade types passed 0.60 and lost; three cells passed before costs, none after) | Money check, "without each year's 2 best days" and a placebo beside every score | L5-O v1, OPT-1 |

From the follow-up tests of the same day (L5-O v4, X1-X5), lower certainty: calls only (puts fail every filter); at the money or 1-2
dollars in the money, not out of the money; a minute-by-minute model exit adds nothing over holding to the close; the model lifts the
rate of "move bigger than the straddle price" from about 15% to about 25%, which helps but does not make out-of-the-money options pay.


### 24 Nov 2026, 11:36 AEST: owner approves the lockbox opening ("Stick to recommendation"); opening waits for the B / E scorer

- Read as: open 2024-25 once, one shared opening for B_base, E_base, E_highVIX and CD, after `lockbox_BE_scorer_v1.py` passes its self-test (the other session will message). Nothing sealed read yet.
- CD scorer fixed for the real run (the market-data loader refuses cuts after 2023; the scorer lifts that only after the token check), re-tested PASS, sha256 99e3cd9f...605bb8. `lockbox_flow_extract_v1.py` written, self-test PASS. Procedure in `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`, section 7.

## B / E lockbox scorer ready (24 Nov 2026): `lockbox_BE_scorer_v1.py`, sha256 aae842a65f50d502b3d433959acef88f23c5047b428cbc6710ab8dc34fd629bd
**Method:** it runs the v2.1 playbook code itself (everything in `playbook_B_v1.py` / `playbook_E_v1.py` above `W = World()`),
with only the paths, the data cut and the scored start date set.

**Self-test** (2023 as a pretend holdout, on train2, from the input copies cut at 2023): PASS. The 2023 trades equal the v2.1 unit
blotters exactly:
- B_base 11 / 11;
- E_base 24 / 24;
- E_highVIX 1 / 1;
- price difference 0.00, return difference 0.0.

**Guard:** lockbox mode refuses (exit 2) without both `--token lockbox_2024_25` and `OWNER_OPENED_HOLDOUT=lockbox_2024_25`; tested.

**At the opening:** it scores from the combined panel `panel_lockbox_2024_25.parquet` (written by `minute_matrix_holdout_v1.py`),
with the daily file, VIX and dividends cut at the panel's last date.

**Owner's word to open:** relayed by the L5-O session ("Stick to recommendation"). This session asks the owner directly before
running lockbox mode.
- OWNER CONFIRMED in this session (24 Nov 2026): "Yes, open it once now". The 2024-25 lockbox is opened ONCE for B_base,
  E_base, E_highVIX (this session) and CD (the L5-O session). Results are reported as they fall; nothing is changed afterwards.


### 24 Nov 2026, 11:42 AEST: LOCKBOX 2024-25 OPENED on the owner's word (one opening: B_base, E_base, E_highVIX, CD)

- Owner: "Stick to recommendation" (about 11:30, to "I recommend opening"), then "Ok" (about 11:42) to "I took your stick to recommendation as the yes; a plain yes in either conversation starts it". Both scorers had passed their 2023 self-tests before this (CD sha256 99e3cd9f...605bb8; B / E sha256 aae842a6...29bd).
- From this line on, 2024-01-02 .. 2025-10-31 is no longer untouched for these four frozen candidates. The Massive holdout (from 2025-11-03) stays sealed.
- Steps follow section 7 of `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`.

- **11:48 AEST, deviation from the written procedure (file source only; no rule changed):** the zip's `spy_1m_lockbox.parquet` holds prices only (the A100 export dropped volume), and the matrix builder needs volume. The first build attempt stopped at its first step (`build_attempt1_no_volume.log`); nothing was built. `lockbox_panel_with_volume_v1.py` (token-guarded) rebuilt the lockbox rows with volume from the export's own source, `hf_spy_stock_1m_pre20251103.parquet`: 2023 equals the frozen panel exactly (prices and volume, 97,138 rows); the lockbox period equals the zip's file exactly at its float32 precision (179,074 rows, 461 sessions, 2024-01-02 .. 2025-10-31). The build was restarted at 11:48 AEST with `spy_1m_lockbox_with_volume.parquet`. The preparation of 22 Nov had assumed the zip's file carried volume; its self-test used 2023 from the frozen panel and could not show this.
- The B / E session was told the combined panel exists and scores from it.

## LOCKBOX RESULT - B / E (24 Nov 2026, scored once, scorer sha256 aae842a6...)
**Results:**
- **B_base: PASS.** 16 trades, 75% wins, +0.88% a trade, +15.0% unit; $100k -> $110,519. +0.68% a trade without the 2 best.
  Both years positive.
- **E_base: PASS, marginal.** 54 trades, 54% wins, +0.15% a trade (+0.05% without the 2 best); 2024 +9.8%, 2025 -1.8%.
- **E_highVIX: PASS by the rule only.** 8 trades, +0.03% a trade, -0.34% without the 2 best. The VIX >= 25 idea is not supported.

Details: `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md` RESULT. Nothing re-chosen; the Massive holdout stays sealed.

- **11:51 AEST, second deviation, logged before scoring:** the builder refused to write (392 mismatched 2016-23 cells: `L4_B_supdist_prev` on 2016-10-14, 0 against 1.3e-14; `L3c_STx_daily_pend` at 15:59 on 2023-12-29). CD reads neither; every column CD reads reproduces 2016-2023 exactly (`lockbox_CD_matrix_extract_v1.py`), so its 2024-25 inputs were taken from the build. Detail: section 8 of the CD candidate document. **For the B / E and Stage 2 work: the full 2024-25 matrix has NOT been written by the builder; the two mismatches need a decision before any model that reads L3c or `L4_B_supdist_prev` is scored on the lockbox.**


### 24 Nov 2026, 11:53 AEST: LOCKBOX RESULT for CD: FAIL (final)

- Primary (CD57, first signal of the day at or above 0.553630): 72 signal days of 457; SPY to 15:55 +9.1 bp on signal days (rises on 61.1%) against +0.3 bp on the others; difference +8.8 bp, one-sided 95% bound -16.6 bp. The rule needed the bound above zero. Secondary lines also fail (CD57 90th: +5.3 bp; CD45: +6.9 bp and +15.7 bp).
- Same direction as 2016-2023 in every line, about half the size, not distinguishable from zero. The signal fired on 16% of days (44% in 2016-2023), so the test had little power. Big up days 15.3% of signal days against 3.6%.
- Full table: section 9 of `PREREG_2026-11-24_lockbox-candidate-CD-close-drift_v1.md`. 2024-25 is now used for CD; the Massive holdout stays sealed. B / E results are the other session's to post.

- **11:54 AEST:** the B / E session reports the owner's explicit confirmation in its conversation: "Yes, open it once now". (Its message crossed with the opening; it is the second confirmation of the same single opening.)
- Builder fixes PENDING (to be made AFTER the lockbox opening, logged as such):
  1. L3c `_pend` end-of-data artifact.
  2. `L4_B_supdist_prev` float noise.

  Rule for the fix:
  - the prefix check stays EXACT for every column except a named tolerance on `L4_B_supdist_prev`;
  - the change is shown to alter no delivered 2016-23 cell except the `_pend` artifact cells on the last bars of 2023-12-29.


### 24 Nov 2026, 12:11 AEST: owner on the lockbox results: "Percentage too low was expecting more"; "Go" to testing B with multi-day calls

- Context given to the owner: B_base on 2024-25 was in the market 40 of 461 sessions (9%), +0.35% per day held against SPY's +0.08% a session; +15% unit total against SPY +44% buy-and-hold.
- Owner "Go" to: test Playbook B with multi-day calls instead of shares (B's own entries and exits; at the money or slightly in the money; real bid / ask and commission; judged on money). Passed to the B / E session, which owns it; the L5-O session does not start B / E work.

## OWNER (24 Nov 2026, this session): open the Massive holdout ONCE for B / E
- Owner's word: "Score Massive holdout once, then track". The question explained that forward paper tracking of B needs the 200-day
  average, and so would read the sealed Nov 2025 - Jul 2026 prices.
- Scored: the frozen B_base, E_base and E_highVIX from `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md`, on 2025-11-03 ..
  2026-07-09, once.
- Scorer: the lockbox scorer's own functions, through a thin wrapper that only changes the start date and the token. The wrapper is
  verified to reproduce the lockbox result exactly before it reads the Massive data.
- After that: daily forward paper tracking of B (primary), E and E_highVIX.


### 24 Nov 2026, 12:20 AEST: CD is NOT part of the Massive-holdout opening

- The B / E session reports the owner's direct instruction to it to open the Massive holdout (2025-11-03 .. 2026-07-09) once for B_base / E_base / E_highVIX. The L5-O session scores nothing in it and will not read that panel or its results.
- CD stays as frozen and hashed (CD57 fb884c60...58831, CD45 7a843e0e...dc3c; FAIL on 2024-25, final). It is not scored on the Massive period: no owner request, and its inputs cannot be built there today (builder refusal unresolved, the vendor's volume scale undecided, order flow ends 2025-10-31). If the owner ever asks, it is the same rule and pass rule, once.
- Consequence: after that opening no untouched price history remains; later ideas (B with calls included) can be checked only on seen dates and on forward paper.

## MASSIVE HOLDOUT RESULT - B / E (24 Nov 2026, scored once; wrapper parity PASS against the lockbox)
- **B_base: PASS.** 8 trades, 75% wins, +0.55% a trade, +4.4% unit; $100k -> $103,654. +0.34% a trade without the 2 best.
- **E_base: FAIL.** -0.10% a trade.
- **E_highVIX: FAIL.** 2 trades.

B has now passed 2016-23 (v2.1), the lockbox 2024-25 and the Massive holdout 2025-26, with a 72-75% win rate each time.

The Massive holdout is no longer sealed. Details: `PREREG_2026-11-24_lockbox-candidates-B-E_v1.md` RESULT 2.

## Forward paper tracking of Playbook B STARTED (24 Nov 2026; owner "Gi" = go)
**Setup:**
- Script: `fwd_B_tracker_v1.py`, train2 `~/fwdB/`. Cron weekdays 21:20 / 22:20 / 23:20 UTC; it acts once per session after
  16:05 ET.
- Data: Yahoo's free chart API (daily OHLCV, dividends, ^VIX), the same source as the existing fwd6040 tracker. No key, no AI.
  It matched the official daily file exactly on the overlap.
- Rule: the v2.1 B code itself (via `lockbox_BE_scorer_v1.load_defs`).
- Book: starts 2026-07-10, the day after the Massive holdout. Trades entered before 2026-11-25 are "catch-up" (unseen data);
  later ones are "forward".
- Outputs: `out/paper_B_trades.csv`, `out/paper_B_daily.csv`, `out/paper_B_summary.json`.

**Catch-up 2026-07-10 .. 2026-11-23:** 5 trades, 4 wins, +0.68% a trade, +3.4% unit; $100k -> $103,568. The latest, bought
2026-11-17 at 732.44, rode the 19-20 Nov sell-off down to 689.81 and was sold at the close on 23 Nov at 722.29 (-1.4%).
E_base / E_highVIX are not tracked: both failed the Massive holdout.


### 24 Nov 2026, 12:26 AEST: owner: "We will keep finding new playbooks to cater for different situations"; coverage map

- `diag_playbook_coverage_v1.py` (descriptive; daily data 2016-01-04 .. 2026-07-09, 2,643 days; situation known at the previous close). Playbook B (base, 91 trades incl. both holdouts) holds a position on 10.5% of days.

| Situation | Share of days | Typical day range | Big days (open to close 0.95% or more) | B trades | B per trade |
|---|---|---|---|---|---|
| Above the 200-day average, VIX rank low third | 39% | 0.63% | 7% | 22 | +0.53% |
| Above, VIX middle third | 24% | 0.83% | 11% | 19 | +0.68% |
| Above, VIX high third | 18% | 1.15% | 22% | 50 | +0.38% |
| Below the 200-day average, VIX low third | 2% | 1.28% | 27% | 0 | n/a |
| Below, VIX middle third | 3% | 1.25% | 30% | 0 | n/a |
| Below, VIX high third | 14% | 1.88% | 47% | 0 | n/a |

- Largest gap: markets below the 200-day average (487 days, 18%; 84% of 2022), where moves are largest and no playbook trades.
- Method for any new playbook: a simple rule with a stated reason and a named situation, written before testing; 2016-23 test, 2024-26 check without re-tuning, then forward paper (no untouched history is left); every rule tried is counted.


### 24 Nov 2026, 12:31 AEST: Playbook F (below the 200-day average) pre-registered before any test

- Owner: "Built there and you focus for first one": playbooks live with the B / E session; this session takes the first new one.
- `PREREG_2026-11-24_playbook-F-below-200-day_v1.md`: F1 rally fade (B's mirror, short), F2 dip-buy below the average (B's trigger), F3 trend day (with a strong morning move to 15:55). Test 2016-23, check 2024-01 .. 2026-07 without re-tuning, pass rule fixed; +3 rules in the ledger. The engine must first reproduce B's own trades.


### 24 Nov 2026, 12:33 AEST: Playbook F RESULT: none of the three candidates passes

- Engine reproduces B's 91 trades exactly. Test 2016-23 / check 2024-01 .. 2026-07: F1 rally fade (short) 25 trades +0.81% a trade, fails on the 30-trade minimum, both check trades lost (-9.6%); F2 dip-buy below the average 33 trades +0.53%, bound -0.37% (one -10.8% trade in March 2020), check 5 of 5 winners (+15.2%); F3 trend day 163 trades -0.01%, nothing.
- No new playbook. F2 is a forward-paper observation at most. Full table: `PREREG_2026-11-24_playbook-F-below-200-day_v1.md` (RESULT).


### 24 Nov 2026, 12:37 AEST: owner "Keep trying"; three more candidates pre-registered before any test

- `PREREG_2026-11-24_playbook-G-three-situations_v1.md`: G1 turn of the month (month end to the 3rd trading day), G2 volatility-spike bounce in an uptrend (VIX 20% above its 10-day average), G3 overnight in an uptrend (close to next open). Engine, costs, periods and pass rule as Playbook F. Six rules tried today in total; +3 in the ledger.


### 24 Nov 2026, 12:39 AEST: Playbook G RESULT: G3 (overnight in an uptrend) passes the test and holds up on the check

- G3: buy the close, sell the next 09:30 open whenever SPY is above its 200-day average. Test 2016-23: 1,616 nights, +0.038% a night (bound +0.017%), +82% compounded; check 2024-01 .. 2026-07: 576 nights, +0.061% (bound +0.026%), +40.7%. Less than holding SPY (+172.5% / +63.8%), overnight exposure only; sensitive to execution cost.
- G1 turn of the month: passed the test (+0.36% a trade on 95), flat on the check (+0.03% on 30). G2 volatility-spike bounce: fails the test bound, positive in both periods.
- Six rules tried today; one candidate (G3) for forward paper beside B. Full table: `PREREG_2026-11-24_playbook-G-three-situations_v1.md` (RESULT).
- 24 Nov: **G3 (overnight in an uptrend) was added to the forward paper tracker beside B**, as the L5-O session asked, after the
  owner's "Keep trying".
  - Rule exactly as in `PREREG_2026-11-24_playbook-G-three-situations_v1.md`. It uses the same adjusted series as B (`W.ac`,
    `W.sma200`); the next open is the daily open; $0.009; dividends.
  - Output: `~/fwdB/out/paper_G3_trades.csv`, and `G3_overnight` in `paper_B_summary.json`.
  - Catch-up 2026-07-10 .. 11-19: 93 nights, 59% wins, +0.064% a night, +6.0%.
  - Since the 19-20 Nov drop SPY is below SMA(200), so G3 is FLAT.


### 24 Nov 2026, 12:42 AEST: owner "Keep trying until we can find one"; third batch pre-registered before any test

- `PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md`: a definition of FOUND (test pass, bound above zero at 5% / N for all rules tried, check-period bound above zero), under which G3 already counts; H1 noise-band intraday momentum (Zarattini, Aziz, Barbon 2024, my implementation from secondary summaries), H2 overnight below the 200-day average; plus G3 on QQQ / IWM / DIA as a robustness check. +2 rules (8 today).


### 24 Nov 2026, 12:44 AEST: Playbook H RESULT; G3 counts as FOUND and replicates on QQQ and IWM

- H1 noise-band intraday momentum (published rule): test +0.033% a traded day, +5.1% a year at 1 x SPY, 5 of 8 years positive: FAIL; check +1.5% a year: does not hold. H2 overnight below the 200-day average: nothing.
- G3 (overnight in an uptrend) on other funds: QQQ +0.055% a night (test) and +0.122% (2024-25), IWM +0.057% and +0.105%, DIA +0.041% and +0.021%.
- Under the definition fixed before this batch (test pass, bound above zero at 5% / 8, check bound above zero) G3 is found. Eight rules tried today; one found. Full table: `PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md` (RESULT).
- 24 Nov: G3 observation lines for QQQ / IWM were added to the forward tracker. They are not registered. Unadjusted Yahoo close vs
  SMA(200); close -> next open; $0.009; no dividends. Files `paper_G3obs_<sym>.csv`.

## E OTM-option study RESULT (24 Nov 2026): FAILS the money gate
- Frozen map: VIX 25-30 -> 3% OTM sold at 09:31; VIX 30+ -> 1% OTM sold at 15:59 the next day; nothing below 25.
- The map on 2016-23: 59 trades, mean +148% of premium, median -45%, best +7,243%, 98% from 2020; 95% interval includes zero;
  4 / 6 years.
- Below VIX 25, OTM options lost on every cell.
- Not continued. Details: `PREREG_2026-11-24_E-highVIX-options-study_v1.md` RESULT.

## Playbook batches four and five (24 Nov 2026, 16:27 and 16:31 AEST) - owner: "Need more than 1 strategy keep trying"

- Batch four, `PREREG_2026-11-24_playbook-I-close-fed-gap-gold_v1.md` (`playbook_I_close_fed_gap_gold_v1.py`, `playbook_I_out_v1\`): I1 last-half-hour momentum every day, I2 the same on days that moved 1% or more, I3 the 24 hours before a scheduled Fed decision, I4 weak open in an uptrend, I5 gold (GLD) overnight above its own 200-day average. NONE found. I1 / I2 zero in 2016-23 and negative since 2024 (the close now goes against the day's move, -0.028% a day). I3 positive in both periods (+0.18% and +0.12% a meeting) but 8 trades a year cannot prove it. I4 nothing. I5 fails the test (gold's overnight return does not depend on its trend) though 2024-26 was strongly positive.
- Batch five, `PREREG_2026-11-24_playbook-J-weak-close_v1.md` (`playbook_J_weak_close_v1.py`, `playbook_J_out_v1\`): J1 weak close in an uptrend (IBS < 0.20 at 15:50, close to next close), J2 its day session alone. J1 passes the plain test (+0.112% a trade, 251 trades) and holds on the check (+0.279%, 88 trades) but is NOT above zero at the stricter level (5% / 15), is mostly the night G3 already holds, and drops to +0.015% with the textbook daily-bar signal. J2 fails. Not found.
- LEDGER: 15 rules tried on 24 Nov, ONE FOUND (G3 overnight in an uptrend). With Playbook B (confirmed on two unseen periods by the other session) the set is two. Positive in both periods but unproven: G2, I3, J1 (forward observation lines only).
- PATTERN: what works is held overnight or for several days in an uptrend (B, G3). Every intraday share rule (F3, H1, I1, I2, I4, J2, and the CD model) is at or below zero after costs; calendar rules are weak; nothing for markets below the 200-day average, and only 54 such days since 2024 exist to check one on.
- FOMC statement days 2016-2026 were fetched from the Federal Reserve's calendar pages and are listed in the batch-four pre-registration.

## 24 Nov 2026 - B on QQQ / IWM / DIA (PREREG_2026-11-24_B-other-etfs_v1.md, ledger +3)
Suggested by the L5-O session. Same v2.1 rule, own Yahoo prices + dividends. SPY parity exact (67/67). Mean per trade 2016-23 / 2024-26: QQQ +0.255%/+1.026%, IWM -0.012%/+0.110%, DIA +0.534%/+0.195%. Reading: general large-cap dip-buying, not small caps.
Also today: E_WKND2 pre-registered (AMENDMENT 1); its VIX 20-25 check FAILED (6/6 lost). Crisis-Friday study pre-registered (PREREG_2026-11-24_crisis-friday-options_v1.md), data downloading.

## Playbook K - selling option premium (24 Nov 2026, 17:25 AEST; owner "Go")

- `PREREG_2026-11-24_playbook-K-selling-option-premium_v1.md` (`playbook_K_same_day_premium_v1.py` on train2, `playbook_K_out_v1\`). Same-day SPY iron butterfly ($2 wings) sold at 10:00 and closed at 15:55, OPRA quotes 2016-23: K1 quiet uptrend days 529 trades, -$9.91 a butterfly after costs (+$1.52 before, costs $11.43), 0 of 8 years; K2 every expiry day 1,196 trades, -$10.93 (+$2.15 before, costs $13.07), 1 of 8 years. BOTH FAIL. The plain straddle seller earns +4.2% to +4.5% of the straddle price before costs (mid to mid); the wings give most of it back and costs do the rest.
- K3 (overnight premium, the version the research notes support: `research\books\BOOKS_INDEX.md` item 17) was written down but NOT run and no data bought: a four-leg one-lot round trip costs $11-13 against a published overnight premium of about $2.50-4 on a one-day straddle. Dropped unless the owner asks.
- LEDGER: 17 rules tried by this session on 24 Nov, ONE found (G3). Set: B + G3. Option selling at one-lot retail size is a cost problem, like option buying (L5-O v1: about $3.70 a contract round trip).
- DISCLOSURE: the 22 Nov v2 structural sleeves had already tried an FOMC rule, the turn of the month, option-expiry week and VIX gates on the same years (none passed); today's G1 and I3 were second looks with the same outcome.

## 24 Nov 2026 - option results
- B with calls (PREREG_2026-11-24_B-calls_v1.md RESULT): FAILS the money gate; calls earn less than delta-matched shares in every period; B stays shares.
- Frozen E option map on 2024-26 (RESULT 2 in PREREG_2026-11-24_E-highVIX-options-study_v1.md): FAILS (mean -0.73, 0/7 >= 3x). E_WKND2 look: 2 nights, -100% and +326%.

## Sizing and overlay arithmetic on B + G3 (24 Nov 2026, 19:11 AEST; owner "how can we improve"; DESCRIPTIVE, no new rule, used data)

- `diag_playbook_sizing_overlay_v1.py`, log `playbook_sizing_out_v1.log`. Same engine as `diag_playbook_B_plus_G3_combined_v1.py` (its 1 x rows reproduce: +107.0% / +43.1%). Borrowing on the part above 1 x for every calendar night held, shown at 0% and 6% a year; no interest on idle cash; $0.0045 a share on every share traded.
- A year, 2016-23 then 2024-01..2026-07, borrowing at 6% (largest drop in brackets):
  - SPY held all the time: +13.4% (33.7%) / +21.7% (19.9%).
  - Both rules 1 x: +9.5% (18.9%) / +15.3% (10.0%). 1.5 x: +11.5% (27.8%) / +20.1% (15.1%). 2 x: +13.3% (35.8%) / +24.8% (20.0%); at 0% borrowing 2 x is +19.0% / +31.9%.
  - SPY always + dip-buy on top (2 x on B days, about 40 borrowed nights a year): +15.6% (36.9%) / +29.6% (20.5%); worst year -20.9% against -18.2%; 2018 -11.6% against -4.6%.
  - SPY always + overnight on top (2 x on uptrend nights, about 295-333 borrowed nights a year): +15.9% (38.7%) / +31.1% (24.8%); at 0% borrowing +21.6% / +38.5%; worst year -26.3%.
  - SPY always + both on top: +17.3% (41.0%) / +31.7% (25.8%).
- Reading: at 1 x nothing beats holding SPY. At the same largest drop as SPY (2 x), the rules match SPY in 2016-23 at 6% borrowing and beat it modestly in 2024-26; the result depends on the borrowing rate because the overnight rule is on borrowed money about 300 nights a year. The dip-buy on top of SPY is the least rate-sensitive (about 40 borrowed nights a year) and adds about 2 points a year in 2016-23 and 8 in 2024-26, with a larger drop and a clearly worse 2018.
- Also noted: the overnight rule's cash is in SPY on about 80% of nights, so idle-cash interest would add little to it; it would add to the dip-buy alone. At $10,000 a broker's minimum fee per order matters for the overnight rule (about 400 orders a year), not for the dip-buy (about 17).
- Added 19:13 AEST (owner: "up to 50% permitted", read as borrowing up to half the account, 1.5 x in SPY at most; same script, three HALF rows). A year at 6% borrowing, 2016-23 / 2024-01..2026-07 (largest drop): SPY + dip-buy on top at half size +14.5% (35.3%) / +25.6% (20.2%); SPY + overnight on top at half size +14.7% (36.2%) / +26.4% (22.2%), at 0% borrowing +17.5% / +29.9%; SPY + both on top at half size +15.4% (37.3%) / +26.7% (22.7%); both rules alone at 1.5 x +11.5% (27.8%) / +20.1% (15.1%). On $10,000: SPY $27,223 / $16,384; both on top at half size $31,464 / $18,154. Descriptive, used data, no 2000-02 or 2008 in it.

## Option size as a share of the account (24 Nov 2026, 19:17 AEST; owner: "no 50% of the amount can be spent on options at one go"; DESCRIPTIVE, used data, no new rule)

- Owner's ceiling: up to half the account may be spent on option premium in one trade (corrects the reading "borrow up to half" two lines above). Path arithmetic: account x (1 + f x r) at each trade, r = return on premium after spread and commission.
- **Dip-buy (Playbook B) with 3-week ITM1 calls** (other session's `B_calls_out_v1/B_calls_trades_v1.csv`, 91 usable trades incl. catch-up; 70% winners, mean +5.8%, 10 trades lost over half the premium, worst -86%). $10,000 ends at (largest drop at trade ends):
  - 2016-23 (65 trades): 5% $10,718 (9%) | 10% $11,193 (18%) | 15% $11,379 (27%) | 25% $10,794 (43%) | 50% $5,259 (78%). Shares with the whole account on the same trades: $12,683 (5%).
  - 2024 - Jul 2026 (23 trades): 10% $13,334 (3%) | 25% $20,114 (8%) | 50% $37,904 (16%). Shares: $12,121.
  - Whole run: 10% $15,932 | 25% $25,491 | 40% $29,947 (66%) | 50% $27,240 (78%). Shares: $15,811.
  - 2018 alone had four trades at -64% to -86% of premium. The growth-best size was about 15% in 2016-23 and about 40% over the whole run (hindsight; the difference is 2024-26).
- **Same-day call signal** (X4's 395 days, one call held to 15:55; `explore_X6_sizing_call_signal_v1.py` on train2, `explore_X6_out_v1.log`, trades `~/mm/out/X1/X6_call_signal_trades_v1.csv`): at 25% or 50% of the account a trade the account ends at about $0 for every strike. Best strike (2 dollars in the money, mean +2.0%, 16% of days lose over 90% of premium, 9 losers in a row): 2% a trade $11,174 (drop 29%), 5% $11,071 (61%), 10% $6,895 (88%).
- Reading: 50% a trade is past the size at which more size made less money on every option trade we hold data for; sizes of 2-5% (same-day) and 10-15% (dip-buy calls) were the peaks on 2016-23, and at those sizes shares made more.
- 19:24 AEST: owner asked for the precise strategy, full specification and the top 10 trades as a page. Published (private): https://claude.ai/artifact/BxHpAU8Jy2KvDrVGhrzsRx ("SPY Dip-Buy Specification"): B's rule checked against `playbook_F_below200_v1.py` (World, simulate) and `PREREG_2026-11-22_v2-1-playbook-B_v1.md`; all 96 trades (67 + 16 + 8 + 5 paper catch-up) with the matching ITM1 call (strike, expiry read from the OPRA files, ask in, bid out); ten best and ten worst; the size table above; G3's rule and its ten best / worst nights. No new test.

## Long-history check of B and G3, 1994-2015 (24 Nov 2026, 19:45 AEST; owner "Yes" to the download at 19:40; a CHECK of rules already counted, no new rule)

- `PREREG_2026-11-24_long-history-1994-2015_v1.md` (written 19:42, before the data was seen), `longhist_B_G3_1994_2015_v1.py` on train2, outputs in the folder `longhist_out_v1`. Data: one Yahoo Finance request, SPY daily + dividends 1993-01-29 .. 2014-12-31 (533 KB, 5,522 rows, 89 dividends) in `train2:~/mm/in/long_hist/`, stitched to the project's own file from 2015. Engine check: B's 67 trades of 2016-23 identical, G3 1,616 nights +0.038% / +82.0%. Data: no open outside the day's range; open = previous close on 33 / 24 / 12 days in 1993-95 (some early opens filled in).
- **B dip-buy:** 1994-2015 173 trades, 76.3% winners, +0.583% a trade, bound +0.389%, 17 of 19 years: HOLDS. Authors' sample 1994-2007 +0.682% (holds). **After publication 2008-2015: 56 trades, 71.4%, +0.378%, bound -0.071%: DOES NOT HOLD.** 2010-15 +0.183% a trade (48 trades). Worst trade -10.17% (27 Jul - 11 Aug 2011). At $0.05 a share it still holds on the full period.
- **G3 overnight:** 1994-2015 4,115 nights, +0.044% a night, bound +0.032%, 17 of 20 years: HOLDS. **After publication 2008-2015: 1,451 nights, +0.022%, bound -0.000%: DOES NOT HOLD.** At $0.05 a share it fails in every period (+0.005% a night). 1994-99 is +190.7% of the +477.4% and rests on partly filled-in opens.
- **Sizing 1994-2015, borrowing 6%, $10,000 ends at (largest drop; worst year):** SPY $65,680 (55.4%; -36.8%). Both rules 1 x $73,935 (22.7%; -14.7% in 2011; drop in 2000-02 8.2%, in 2007-09 5.7%). Both rules 2 x $171,991 (44.1%; 2011 -31.2%). SPY + dip-buy on top $140,813 (55.1%), half $97,284. SPY + overnight on top $130,074 (56.7%), half $93,484. SPY + both on top $152,789 (56.0%), half $102,274.
- **By sub-period (compounded from the yearly figures):** 1994-2007 SPY +298.8%, both rules 1 x +453.4%. 2008-15 SPY +65.0%, both rules 1 x +33.8%, SPY + dip-buy on top +87.1% (half +76.4%), SPY + overnight on top +51.4%, SPY + both on top +46.5%.
- **Reading (rule fixed beforehand):** both rules hold on the full 22 years but NOT on the after-publication half (positive, about half the size, bound at or just under zero). The "on top" lines did not deepen 2000-02 or 2008, because the rules stop buying below the 200-day average: the largest drop is SPY's own 55%. The rules' own bad year is 2011 (a fall that began above the average). Since 2008 the rules at 1 x have earned less than SPY in every period, with far smaller drops; of the "on top" lines only the dip-buy beat SPY in 2008-15. G3's edge does not survive wider costs; 1994-99 opens and costs are indicative only. No option data for these years. Nothing added to the ledger.

## OPT-B: the dip-buy rule's parts scrutinised and optimised (24 Nov 2026, 20:03 AEST; owner "optimise those things everything should be scrutinised")

- `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md` (written 19:58 before any variant ran; RESULT section filled). Design 1994-2015 (two halves), validation 2016-23 and 2024 - Jul 2026. 2,855 variants.
- **Joint search (2,835): THE BOOK VALUES STAY.** The plateau choice (2-day RSI, 3 days below 90, no trend filter, 5-day exit) beats the book rule's edge a year in all four periods (+7.5 / +7.3 / +2.6 / +12.1 against +3.9 / +1.3 / +1.6 / +5.3) but fails the risk gate: worst trade -10.8% against -4.1%, largest drop 27.5% against 8.3%. All ten best plateaus have no trend filter: the 200-day filter is protection, not the edge. No single part (RSI length, days, level, trend length, exit) beats its book value in all four periods.
- **Mechanics:** next-open entry worse in all four; stops and time limits no better; adding in parts no better; full-size adds (3 x, borrowing) larger with a -29.4% worst sequence; costs barely matter.
- **Our layers as filters:** none better in all four. Layer 1 UP lifts the mean a trade in 2008-15 and 2016-23 only and halves the trades; Layer 2 support lowers the edge in all four; Layer 3 volume changes nothing.
- **Deciding 10 minutes before the close:** keeps 84% of trades and 72% of the total (2016-23 +20.4% against +27.6%; 2024-26 +14.4% against +20.1%). The published figures overstate the rule by about a quarter.
- Owner, same evening: "i would stick to tier 1 to tier 9 if strategy works tier 1 tier 9 check should not hinder it what you say?" Answer given: keep the layers as the structure every rule is described and measured in; use a layer as a gate only where it has shown it separates that rule's trades, because a gate that carries no information removes trades and lowers the total (Layers 2 and 3 here).

## Crisis-Friday options (24 Nov 2026; `PREREG_2026-11-24_crisis-friday-options_v1.md` RESULT)
- 80 sessions 2016-26 with a weekend or holiday ahead and the prior VIX >= 25; 79 with real OPRA quotes (about $0.08). 68 not seen before.
- **CF1 (fade the day with a 1%-out option, held to the next 15:59) on the unseen nights: 61 nights, mean -0.57 of the premium (interval
  -0.84 .. -0.23), 0/8 years positive, -29.7% at 1% of the account a night. FAILS.** Placebo +0.01, calls -0.07, puts -0.48, both -0.36,
  at the money -0.32. The 12 nights E_WKND was built on gave CF1 +1.22: an in-sample artefact.
- 1993-2014 modelled (IV = 0.62 x VIX calls, 0.71 x VIX puts, fitted to the real asks): CF1 -0.10 over 242 nights; no arm passes.
- Together with the frozen E option map on 2024-26 (-0.73) and E_WKND2's out-of-band check (VIX 20-25 weekends 6/6 lost), the high-VIX
  tail-option idea is closed. B and E stay shares playbooks.
- OPT-B Part E (20:15 AEST; owner "test layer 1 as size and what did layer 1 reject thats bad"; not a blind test, disclosed): Layer 1 as size on the dip-buy rule's 264 trades: NO CHANGE. Per 100% of average size the tilt (130 / 60 or 100 / 50) beats flat in 2008-15 and 2016-23 and loses in 1994-2007 and 2024-26; the 2008-15 gain is the single 2011 trade. The no-borrowing tilt (100 / 50) lowers the largest drop (14.6% -> 7.4% in 2008-15) and the profit (+119% -> +86% in 1994-2007). Layer 1 rejects the two worst trades (2011, Feb 2020) and 6 of the 10 worst, but also 10 of the 20 best; the rejected group still averages +0.43% a trade. Large rejected losers are SHAKING, not DOWN.
- OPT-B Part F (20:27 AEST; owner "run full state layer 1"): the FULL frozen Layer 1 (rule A + break of structure, four states) on the dip-buy rule: NO CHANGE. The two worst trades (Jul 2011, Feb 2020) are "new UP" in the full Layer 1 and would be KEPT; only rule A alone rejected them. By state, all 264 trades: confirmed UP +0.68% (82% winners), new UP +0.23%, new DOWN +0.57%, confirmed DOWN +0.76%. Gate confirmed UP only: E +2.05 / +1.43 / +0.85 / +1.21 against +3.88 / +1.32 / +1.55 / +5.33. Break of structure is down on 42% of the trades because the dip itself breaks the last swing low: Layer 1 was built to name a trend, and a dip-buy enters exactly when the short-term trend has turned down.
- 20:37 AEST, owner: "we dont hold we are doing options fast in fast out". Descriptive check: SPY 09:30 open -> 15:55 on the day AFTER a dip-buy signal: 2016-23 +0.036% (67 days, 58% up; every day +0.025%), 2024 - Jul 2026 -0.229% (24 days, 38% up; every day +0.020%). The dip-buy's gain is overnight, not in the next day session, so a same-day call on the next day would not capture it (38 of the 67 days have same-day quotes in our store; not run). Both confirmed rules need an overnight hold; neither fits fast in / fast out.
- OPT-B Part G (20:47 AEST; owner "Optimisation on the parameters immediately ... all those needs to optimised"): 20,412 wider configurations (RSI 2-14, 1-3 days, levels 5-45, trend none / 50-300, 12 exits). THE BOOK VALUES STAY: the design choice (RSI 5 below 30, no filter, 10-day hold) and the filtered choice (RSI 4, 3 days below 105, 200-day, RSI2 > 75 exit) both fail the 2016 - Jul 2026 gates (worst trades -15% and -24%). Versions best on 1994-2015 mostly collapse in 2016-23. Ledger: 23,267 variants of the dip-buy rule on 24 Nov.
- OPT-B Part H (20:55 AEST; owner "Indepednetly verify and lower drawdown"): 3% / 5% close stops, volatility sizing, VIX sizing and combinations on the dip-buy rule: NOTHING WORTH IT by the fixed reading (filing note: the plan was drafted before the run but filed after it, see the PREREG). VIX sizing (100 / 50 / 25%) lowers the largest drop in 3 of 4 periods (14.6% -> 9.8% in 2008-15) and the CAGR about as much. Close stops raise the drop in 1994-2007 and 2016-23. Independent re-check of the numbers is running in `verify_2026-11-24\`.
- OPT-B Part I (21:04 AEST; owner "Need many version tested"): 26,412 more versions scored by return per unit of drawdown (MAR) on 1994-2015, checked on 2016 - Jul 2026. Neither pre-stated choice passes. I-a's choice (RSI 8, 150-day filter) had a 29% drop in 2016-23; I-b's (1-ATR stop, 20% volatility target, skip 2%+ down days) cut the drop to 5.1% but the CAGR to +1.97% (book +4.14%, 8.3%, MAR 0.50). Six of I-b's top ten (all with the 1-ATR stop) pass every gate with MAR 0.52-0.57: drawdown about 5% for about two-thirds of the profit. Ledger for the dip-buy rule on 24 Nov: 49,679 versions.
- 21:06 AEST INDEPENDENT VERIFICATION (owner "Indepednetly verify"): a separate agent rebuilt the dip-buy rule from its written definition without seeing our code or results (`verify_2026-11-24\VERIFY_REPORT.md`). Every checked number matches: book rule trades / winners / mean / worst / compounded / edge a year in all four periods (e.g. P3 67 trades, +0.3753%, E 1.5492; P2 worst -10.1677% on 27 Jul - 11 Aug 2011); 166 signal days, 91 trades, 75 ignored (2016-26); largest drops 7.2 / 14.6 / 8.3 / 2.9%; the four search variants (D1-D4) to two decimals; SPY 2024-26 +63.83%. Only difference: SPY 2016-23 total +172.45% against our +172.2% (our day / night engine reinvests the dividend at the next open). Truncation tests at four dates: no look-ahead. Its notes: same-close fill is an idealisation (known); the fixed-hold variants (sell after 5 or 10 days) flip sign with a one-day change in the hold or the exit-day buy rule (D4 2016-23 E -3.3 -> +2.0), so those search picks are fragile; 29 stale opens in the project file 2015-2017 (known); the project daily file runs to 2026-11-20 but the dividend files stop at 2026-06-18.
- 21:10 AEST, owner: "i dont want to cut profit ... analyse why we failed so mid night dip is just buy call". Descriptive split of the dip-buy's trades (minute 09:30 opens): 2016-23 the 67 trades returned +25.1 points over 214 days held; SPY's ordinary drift over the same days would have given +12.1, so the dip's own edge is about +13.0 points (52%); 2024-26 +18.4 points, drift +5.3, edge +13.2 (72%). The FIRST night after a buy averages +0.060% (2016-23) and +0.086% (2024-26) against +0.041% / +0.062% for an ordinary uptrend night; the first day session is ordinary or negative; later nights carry most of it (all nights 62% / 91% of the trades' return). An overnight-only ITM call (median premium 2.2% of SPY, about 27 x leverage on premium) would make about +1.6% / +2.3% of premium on the first night before costs, against about 1.1% round-trip spread and commission plus a night of decay: about break-even, and only about +0.5% of premium more than any uptrend night. The dip's option form that works is the call held for the whole trade (tested: about +5% of premium a trade after costs).
- 21:11 AEST INDEPENDENT VERIFICATION, part 2 (`verify_2026-11-24\VERIFY_REPORT.md` section H): the lower-drawdown versions match our Part I figures to two decimals in every period (2016-26: book CAGR 4.14%, drop 8.28%; 1-ATR stop + 20% volatility size + skip 4%+ days 2.90% / 5.09%; with VIX size 2.70% / 5.22%; with skip 2%+ (the pre-stated pick) 1.97% / 5.09%). Sensitivity: ending ATR14 the day before the signal moves 1994-2007's drop up by about 2 points, little elsewhere. Owner does not want profit cut (21:09), so these stay recorded, not adopted.
- 21:12 AEST, verifier's added note (section H): the "skip 4%+ down days" filter never fires (only 2 book signal days in 1994 - Jul 2026 fell 4%+, both while a position was open) and the 20% volatility size averages 0.99, so the lower-drawdown versions are in effect the book rule plus a stop 1 x ATR below the signal day's low. That stop caps the worst trade near -3% and lowers the CAGR in every period except 2008-15.
- OPT-B Part J (21:22 AEST; owner "this strategy is missing the long term trend ... continuous dip it just falls prey"): eight stronger long-term trend checks (200-day rising, 50 above 200, close above 50-day, 12-month return, combinations, a sell-below-200-day exit, skip after a 5% fall in 5 days): none better. All ten worst trades were bought in a full long-term uptrend (2-10% above the 200-day, 50 > 200, 200 rising, 12-month +5% to +23%). Only "close above the 50-day" avoided 7 of the 10, at half the trades and a lower edge in 3 of 4 periods. Selling below the 200-day helped 2011 and hurt Feb 2020 and Oct 2018.
- OPT-B Parts K and L (21:29 AEST). K (crash-stress gauges at the buy, 2011 - Jan 2026): none useful; VIX >= VIX3M flagged the three worst trades and lost on average in 2011-15 and 2016-23 but fails 2024-26 on one winning trade. L (owner's EMA120 / candlestick idea): selling on a close below EMA120 saves 2011 and Feb 2020 but cuts more winners than it saves (edge lower in all four periods); skipping gap-down red signal days avoids five of the ten worst but those days average +0.53%; skipping bearish-engulfing signal days passes the fixed reading on a small change (16 trades). Owner says the tests were not done right: definitions to be confirmed.
- OPT-B Part M (21:32 AEST; owner "ema levels act as support and resistance"): EMAs 8 / 20 / 60 / 120 / 250 tested as moving support and resistance on SPY daily 1994 - Jul 2026 against nearby non-EMA levels: no EMA does better than those levels in any period. On the dip-buy: dips that closed through the 60 / 120 / 250 EMA are weaker (+0.29% against +0.61% to +0.73%) and include the worst trades, but still positive on average; skipping them or selling when the nearest EMA support fails lowers profit (support exits saved on 14, cost on 52). Owner asked to see the data: page being built.
- 21:37 AEST, owner: "2011 too far back 2020 till now". Part M re-cut to 2020-01-01 .. 2026-11-20 (descriptive, same definitions; prices extended with ext\spy_daily.csv, dividend of 18 Sep 2026 from the tracker's dividends_current; `optB_partM_recent_v1.py`, `optB_out_v1\optB_partM_recent_run.log`). EMAs still no better than nearby levels as support or resistance (0 of 10). Book 62 trades, +0.66%, edge +4.02 a year, CAGR +5.99%, drop 8.1%, worst -4.14%. Dips that closed through the 60 / 120 / 250 EMA: 10 trades, 60% winners, -0.00% (Feb 2020, Jan 2022, Sep 2023 among them); skipping them (M1): 58 trades, +0.69%, edge +4.14, CAGR +5.96%, drop 5.8%, worst -2.32%. On 1994-2019 the same skip lowered profit, and this window was chosen after the trades were seen: a forward-paper candidate at most. Support-failure exit (M4) since 2020: 12 exits, saved 5, cost 7, edge +2.75.
- OPT-B Part N (21:43 AEST; owner: EMAs as support / rejection judged by candle bodies): the EMA60 behaves as the owner describes in both 2020-now and 1994-2019: support held (wick to the EMA60, body above) -> 5-day +0.62% (1994-2019) against +0.20% for same-side days, +0.32% against +0.28% since 2020; rejection (rally into the EMA60 from below, body stays below) -> 5-day -0.25% against +0.23% (1994-2019), +0.08% against +0.33% since 2020; with a weak close -0.05% / -0.03%. EMA8 / 20 / 120 / 250 do not. Next (not run): the EMA60 hold / rejection as a dip-buy filter or exit, and as a short call / put trade.
- OPT-B Parts O-Q (22:00 AEST; owner "you do those two + street smart"): books read tonight - Nison ch. 13 (extract), Grimes ch. 7 / app. B (EPUB), Street Smarts ch. 10 Holy Grail pp. 58-62 (PDF rendered with Windows' built-in PDF component; the attempt to install pypdf on train2 and copy the book there was refused by the permission system and not pursued). Results: Nison's bullish reversal candle at the 65-day average holds in both periods (5-day +0.72% / +0.73% against +0.19% / +0.26% for same-side days and +0.39% / +0.54% for a plain touch). Holy Grail and Grimes's pullback longs worked before 2020 (+0.40%, +0.15% a trade) and lost since (-0.65%, -0.39%); rejection shorts lose in 1994-2019. Elder is with Antigravity (PROMPT_ANTIGRAVITY_2026-11-24_elder-ema-extraction_v1.md).
- OPT-B Part R (22:04 AEST; owner "go"): the 65-day candle support as a 5-day SPY call (ITM ~1%, >= 21 days, end-of-day ask in / bid out, end-of-day quotes from spy_oi_by_strike_kaggle.parquet checked against OPRA 15:59: median difference +$0.02). 19 trades 2016-2025: +23.8% of premium a trade (median +38.4%, 68% winners, worst -88.5%); above plain touches and same-side days in both 2016-2019 (7 trades) and 2020-2025 (12). Fails the pre-set minimum of 10 trades per period. Forward-paper candidate; about two trades a year.
- OPT-B Part S (22:06 AEST; owner on the 27 Oct 2020 and 4 Feb 2026 charts: "there wasnt rejection based on reading candles"): candle-reading exits on the dip-buy. The owner's version (X4: hold through a close below the support EMA, sell only on a rejection candle at the broken EMA or when the next EMA down is lost) keeps both trades he marked, fires 27 times (saved 5, cost 22), and is near profit-neutral: 2020-now edge +4.13 vs +4.02, CAGR +6.05% vs +5.99%, drop 6.2% vs 8.1%, worst -3.39% vs -4.14%; 1994-2023 slightly worse (edge +3.67 / +1.18 / +1.14 vs +3.88 / +1.32 / +1.55). Not better in all four periods. The mechanical close-through exit (X1 = M4) is the one that costs money.
- OPT-B Part T (22:10 AEST; owner "apply similar strategy always on look of multiple ema conditions, not just one"): the whole stack 8 / 20 / 60 / 120 / 250 read with the candles. Skipping a dip that closed through two or more of the 20 / 60 / 120 / 250 EMAs on the same day is better than the book in 1994-2007, 2008-15 and 2016-23 and identical in 2024-26 (no trade affected), never a worse worst trade; 2020-now CAGR +6.47% vs +5.99%, drop 6.2% vs 8.1%, worst -3.19% vs -4.14%; it removes Jul 2011, Feb 2020 and May 2012. Fails the fixed "above in all four" wording only on the 2024-26 tie. Strongest forward-paper candidate of the evening; the bull-stack filter and the stack-read exit do not help.
- OPT-B Part U (22:13 AEST): Elder's EMA rules from Antigravity's extraction (research\books2\BOOKS2_ELDER_ema_v1.md, 23 methods; citation spot-checked at p.163 = PDF 181). Support-hold buys at a rising EMA22 / 26 and pullbacks into rising value worked in 1994-2019 and not since 2020; a rally into FALLING value (EMA13 / EMA26 zone, EMA26 falling) is followed by weaker returns in both periods (2020-now -0.00% 5-day against +0.47% same-side); the Impulse system as a dip-buy filter lowers profit. T2 (skip a dip that breaks two EMAs at once) stays the best dip-buy filter.
- OPT-B Part V (22:19 AEST; owner's reversal rule + Bollinger on the dip-buy; owner's Trading Strategy V1.docx read, confidential): the band / owner's rule picks better dips (mean a trade about double, worst trade much smaller, e.g. 2008-15 worst -1.6% vs -10.2%) but about a third as many, so the edge a year is lower in most periods; the owner's 15m signal on the signal day doubles the 2016-23 edge (+2.85 vs +1.55) and halves 2024-26. Using it to time the entry, or requiring 15m + 1h + 4h agreement, is worse. NEW0's exact formula is not known (stand-in used).
- OPT-B Part W (22:23 AEST): NEW0 coded from the owner's moomoo formula (short = SMA(SMA(RSV8,3,1),3,1), mid = SMA(RSV21,5,1), long = SMA(RSV55,5,1); bottom mid<20; golden pit all <15). The Part V stand-in equals the mid line exactly. Daily NEW0 bottoms coincide with only 21 of 501 dip signals (golden pit 1), too few; a 15-minute golden pit on the signal day lifts the 2016-23 trade mean (+0.65% vs +0.38%) but cuts trades and total profit.

## 0DTE price map, SPY same-day expiries 2016-2023 (25 Nov 2026, 14:29 AEST; session of the crypto red-team, owner: "how can we then find a 0dte strategy for spx", "Both accepted no margin")

- Plan and result: `PREREG_2026-11-25_0dte-price-map_v1.md`; script `zdte_price_map_v1.py` (train2 `~/mm/out/zdte_map_v1`), outputs `zdte_map_out_v1\`.
  Owner's rule recorded: long options AND defined-risk spreads are acceptable, nothing borrowed (no naked short option).
- 1,204 expiry days, 9 times of day, long straddle / short and long $2 butterfly, held to the close and settled at intrinsic (the SPX
  stand-in), three fill prices, SPX-sized commission. 27 primary cells = 27 tries.
- **Buying same-day volatility loses at every hour** (long straddle -6.6% to -18.9% of the premium, 0-1 of 8 years; long butterfly
  negative at every hour). The short $2 butterfly is about break-even 11:00-14:00.
- **15:00 and 15:30 short $2 butterfly pass the pre-set lead rule** (+$6.19 and +$4.09 a SPY-sized unit with the spread crossed,
  7 and 6 of 8 years, 99.8% bound above zero) **and are NOT trusted.** A check made afterwards (`zdte_late_check_v1.py`,
  `zdte_late_check2_v1.py`): a SPY same-day straddle still holds $0.33 of time value at the 16:00 bell (SPY options trade to 16:15 and
  can be exercised on news until 17:30; SPX options settle on the close). Settling SPY-priced options at intrinsic credits the seller
  with that value. Closed in the market at the 15:59 book the 15:00 butterfly makes -$3.05 (spread crossed) and the 15:30 one -$5.88.
- **Lesson for every SPX stand-in test: never settle SPY-priced same-day options at intrinsic.** Either close them at the last quotes
  (a SPY result) or use SPX's own quotes.
- Next, owner's decision: SPX's own same-day quotes for the last hour (Databento; free estimate first; the owner runs the pull).
  Ledger: 27 tries, 0 found.

## SPX same-day quotes for the last hour: pull prepared, not yet bought (25 Nov 2026, 15:56 AEST; session of the crypto red-team; owner: "Prepare it")

- Script `databento_opra_spx_0dte_lasthour_v1.py` (laptop: `--build-plan`; train2 `~/mm`: `--estimate-only`, `--download --confirm-spend --max-usd N`).
  Plan `zdte_spx_out_v1\spx_0dte_lasthour_plan_v1.json`: every trading day 4 Jan 2016 - 9 Jul 2026 (2,632), root SPXW expiring that day,
  calls and puts, 5-point strikes from 40 under the last hour's low to 40 over its high (about 42 contracts a day), `cbbo-1m`, 14:55-16:05 New York.
- Free estimate (train2, 15:50 AEST, log `zdte_spx_out_v1\spx_0dte_lasthour_estimate_v1.log`): **about US$0.99** (2016-23 $0.67, 2024-Jul 2026 $0.32),
  about $0.0005 an expiry day. Every contract asked for exists on the sampled expiry days. Days without a same-day SPXW expiry cost nothing
  (seen: no SPXW same-day expiry on the third Friday 16 Sep 2016; the Thursday before Good Friday 2019 has one).
- Test plan written before any SPX row exists: `PREREG_2026-11-25_spx-0dte-lasthour_v1.md`. 2024-Jul 2026 is saved apart and stays sealed
  unless a cell passes on 2016-23.
- Waiting for the owner's OK on the amount. Nothing downloaded, nothing spent.
- 16:02 AEST: the owner approved the amount ("ok"). Download started on train2 with a hard cap of $1.45 (launcher
  `~/mm/in/spx_0dte_lasthour/run_download.sh`, log `download.log`, 4 workers). Analysis script written before any result:
  `zdte_spx_lasthour_v1.py` (group A only by default; group B opens only with `--open-b`, for a cell that passed A).

## Owner's Databento SPY option chain copied to the training server (25 Nov 2026, 19:15 AEST)

Owner: "download that to training so we are ready". The owner's own Databento batch download of 31 Oct 2026 (laptop
`D:\0dte\databento`: the WHOLE SPY option chain, 1-minute bid / ask, 3 Nov 2025 - 30 Oct 2026, 24 GB raw) is now on train2 in
`~/mm/in/owner_spy_chain_20251103_20261030/`: `options/YYYY-MM-DD.parquet` (every row and all 16 columns, sorted by contract then
minute; 250 files, 1,253,907,187 rows, 6.5 GB; every file checked against the sha256 and row count in `manifest.csv`), `raw/` (SPY
stock quotes every second, contract lists, the download requests), `README.txt`. The raw files did not fit (23 GB free), so each
day was repacked on the laptop first (`spy_chain_to_train_v1.py`) and sent (`spy_chain_to_train_upload_v1.sh`); the originals are
untouched. 30 Oct 2026 is a partial day (ends 09:26 New York): 249 usable days. Not copied: the three laptop databases (cuts of the
same quotes) and the 2022-25 trade bars. No price was read for any test. Not a fresh sample: the old 0DTE bot was tested on these
quotes, and SPY minute prices of Nov 2025 - Jul 2026 were opened on 24 Nov. Train2 disk after the copy: 16 GB free (90% used).

## SPX same-day quotes, last hour: RESULT (25 Nov 2026, 19:25 AEST): the late-day short butterfly FAILS on SPX's own prices

Download finished (1,356 expiry days 2016-2023, 625 days 2024-Jul 2026 kept sealed, about US$1.01). The pre-registered reading
(`PREREG_2026-11-25_spx-0dte-lasthour_v1.md`, section 6): gate passed (SPX level from the options within 0.48 points of the
official close); short 20-point iron butterfly held to the close, full spread crossed: 15:00 -$24.9 a butterfly (2 of 8 years
positive), 15:30 -$45.7 (1 of 8). On the days both have, SPX gives -2.72 / -4.83 per SPY-sized unit where the SPY map gave
+6.20 / +4.15: the lead was the SPY stand-in error. No structure, time or wing width is positive at the full spread. Group B was
not opened and stays an untouched sample (625 days) for one later SPX same-day question. Files: `zdte_spx_out_v1\`.
