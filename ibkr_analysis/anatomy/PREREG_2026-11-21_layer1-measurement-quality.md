# Layer 1 - does each regime measure do what it is meant to? Written 21 Nov 2026 BEFORE running. Owner: "go".

## In plain words
Layer 1's job is to answer two questions at any moment of the trading day:
1. What kind of market is this right now: going UP, going DOWN, or going SIDEWAYS (RANGE)?
2. How big are moves right now (volatility)?

To grade a measure we need the right answer to compare it with, like grading a weather forecast against the weather that
actually happened. For the trend question, the right answer uses hindsight (it looks at the price an hour before AND an hour
after the moment). Hindsight is used ONLY to grade. The measures being graded see only the past, as a live bot would.

## Part A - trend: up / down / sideways (hour-scale, for intraday trading)
Data: SPY 1-minute bars, 2022 (to choose settings) and 2023 (to confirm). Moments graded: every 5 minutes 10:00-15:00.

THE RIGHT ANSWER at moment t (fixed here, never tuned):
- Window = the two hours centred on t (t - 60 min to t + 60 min, within the day; moments are 10:30-15:00 so the window fits).
- Net move N = price(t + 60) - price(t - 60). Path length S = sum of the absolute 5-minute changes in the window.
- Straightness E = |N| / S (Kaufman efficiency ratio: 1 = a straight line, near 0 = back and forth).
- Size: |N| compared with the typical 2-hour move = median |N| over the previous 20 days at the same moments.
- TRUE UP: N > 0, E >= 0.30 and |N| >= the typical 2-hour move. TRUE DOWN: the same with N < 0. Otherwise TRUE SIDEWAYS.

THE MEASURES BEING GRADED (past data only), each with a small set of settings:
- M1 swing structure (higher highs + higher lows = up; lower highs + lower lows = down; else sideways). Swings confirmed when
  price reverses k x ATR(14) of the bar size. Bars 15-min or 1-hour; k in {0.5, 1.0, 1.5, 2.0}.
- M2 moving averages: up if close > fast MA > slow MA and the fast MA is rising; down mirror. Bars 15-min or 1-hour;
  (fast, slow) in {(10, 30), (20, 50)}.
- M3 ADX (Wilder): up if ADX(14) > a and +DI > -DI; down if ADX > a and -DI > +DI. Bars 15-min or 1-hour; a in {20, 25, 30}.
- M4 efficiency ratio over the PAST n 5-minute bars: up if ER >= e and the past move is up; down mirror.
  n in {12, 24} (1 or 2 hours); e in {0.2, 0.3, 0.4}.
- M5 past return in ATR units: up if the last n 5-min bars moved more than z x ATR(14, 5-min); down mirror.
  n in {12, 24}; z in {1, 2, 3}.
Total 46 versions.

THE GRADES:
- Balanced accuracy (MAIN GRADE): the average of "% of true-up moments labelled up", "% of true-down labelled down" and
  "% of true-sideways labelled sideways". A coin with three sides scores 33%. A measure that always says "sideways" also
  scores 33%, so it cannot win by guessing the most common answer.
- Plain accuracy (% of moments labelled correctly) beside it.
- Delay: when the right answer changes into UP or DOWN, how many minutes until the measure says the same (median; 120 if never).
- Switches per day of the measure vs switches per day of the right answer (too many = jittery).
- Opposite errors: % of true-up moments labelled DOWN and vice versa (the costly mistake).
Baseline: a random label with the same up / down / sideways shares as the measure (shuffled across days).

HOW WE CHOOSE: the version with the highest balanced accuracy on 2022 in each family, and the best overall. Then 2023 once:
the best must stay clearly above the baseline (difference >= 5 points and z >= 2, days as the unit).

## Part B - volatility: how big moves will be (next 60 minutes)
THE RIGHT ANSWER: the actual size of the next hour's move, |price(t + 60) / price(t) - 1| in bp, at every 5-minute moment
10:00-15:00.
THE MEASURES (each turned into a predicted move size):
- V1 prior-day VIX (the 60-minute share of its 1-year figure).
- V2 prior-day VIX1D (only exists from April 2023, so it is graded on 2023 as information, it cannot be chosen on 2022).
- V3 ATR(14) of 1-hour bars.
- V4 realized move of the last 60 minutes.
- V5 HAR model (Corsi 2009): yesterday's, last week's and last month's realized volatility combined, fitted on 2022 only.
- Each of V1, V3, V4, V5 also with a time-of-day adjustment (moves are bigger near the open and the close; the profile is
  measured on 2022 only).
THE GRADES: correlation between predicted and actual move size (MAIN GRADE), at moment level and at day level; and the
typical error (median absolute error) after scaling each measure on 2022. Choose the best on 2022, confirm on 2023.

## What this does NOT claim
These grades say how well each measure DESCRIBES the market. They do not say whether trading on them makes money; that is
for later layers and the final optimisation. 2024 onward is not used.
