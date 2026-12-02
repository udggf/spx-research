# The frozen tree: full autopsy

**Written:** Claude, 2 Dec 2026, about 20:40 AEST. **Owner:** "do whatever you can and document every single detail from that tree when you open, including the noises, because I'm interested to see what failed, what prompted to make the decisions, how are these decisions made, how can we mitigate them."
**What this is:** a description of the saved forward model, the exact model that traded the sealed months (May to October 2026). Script `tree_autopsy_train2_v1.py`; every number below is in `tree_autopsy_results_v1.json`. The script rebuilds the sealed read exactly (179 trades, +2.61 cents) before describing it. Nothing is designed and no book is changed. Companion: `TREE_OPENED_2026-12-02_v1.md` (the 1,360-trade breakdown by condition).

---

## 1. How a decision is made, step by step
1. **Every 5 minutes from 09:45 to 15:40** the tree is shown 70 numbers describing that moment (section 3 lists all of them).
2. **Thirty small models each give a number.** There are 6 possible actions (call or put, each with one of three exits: quick target, midline hold, runner) and 5 copies ("seeds") of the model for each. Each of the 30 is a stack of decision trees: 9,677 trees in all, 145,155 end-points ("leaves"), each leaf covering at least 200 training rows, the longest chain of questions 14 deep.
3. **Each number is a forecast** of how that action would do from this moment, in a risk-adjusted unit, after subtracting a 9-cent cost. For almost every moment all six forecasts are negative (average -20 to -31): the tree expects to lose after costs most of the time.
4. **The five copies are averaged; the best action is the candidate.** At least 70% of the copies must be on the same side (call or put).
5. **It trades only if the best forecast is in the top 3% of the last 60 days' forecasts** (the "0.97 quantile"). On the sealed months that bar sat between 34.7 and 47.7 (median 39.7), while the typical forecast was -15.
6. **Entry** at the close of the next minute. **Exit** by the fixed rule of the chosen action. One position at a time.

**What that looked like on the sealed months (127 days, 9,144 decisions):**
- 3.03% of decisions cleared the bar. On 37% of days none did, so no trade.
- 1.41 trades a day on average; the busiest day had 9. 98 signals were skipped because a trade was already open.
- Over ALL decisions it would most often have preferred "call, midline hold" (33%). But every trade it actually took used the **quick target** exit: only that action's forecast ever climbs high enough to clear the bar.

## 2. What actually triggers a trade
**One thing does most of it: price at the extreme of its 5-minute band.**
- At the 179 trades, "price against the 5-minute band" supplied **35.7%** of the score. With the 5-minute RSI (14.8%) and the same band measured on the 5-minute row (9.9%), three versions of one idea supply **60%**.
- At a typical call the price was at the 97th to 99th percentile of where it normally sits in the 5-minute band; at a typical put, the 1st to 3rd.
- Next: 15-minute band position (4.6%), price against the 1-minute middle line (4.1%), the rolling 15-minute band (3.9%). Everything else is under 2.5% each.

In plain words the rule it found is: **"when price is pushed to the edge of its 5-minute band, bet that it keeps going for a few more minutes."**

**Worked examples from the sealed months** (percentile = where that input sat against all moments since 2018):
| Trade | Side, score (bar) | What pushed the score | Result |
|---|---|---|---|
| 29 Jun, 09:45 (worst) | Call, 62.0 (35.7) | Price at the 99th percentile of the 5m band: +35.9. Same on the 5m row: +10.0. Above the 1m middle line: +5.0. Top of the 15m band: +4.3 and +3.4 | -465 cents in 26 minutes |
| 17 Jun, 14:05 | Put, 49.9 (38.6) | Price at the bottom of the 5m band: +27.9. 5m RSI at its lowest: +22.2. 5m row: +8.1. Bottom of the 15m band: +5.6 | -416 cents in 34 minutes |
| 16 Sep, 15:25 | Put, 91.8 (39.9) | Bottom of the 5m band: +32.9. 5m RSI: +23.9. Bottom of the 15m band: +13.0 and +11.3. Day down from the open: +6.1 | -390 cents in 29 minutes |
| 9 Jun, 10:50 (best) | Put, 91.2 (39.6) | Bottom of the 5m band: +38.4. 5m RSI: +25.2. Bottom of the 15m band: +11.0 | +292 cents in 38 minutes |
| 9 Jun, 12:00 | Put, 63.4 (39.6) | Bottom of the 5m band: +22.4. 5m RSI: +21.3. Bottom of the 15m band: +12.6 | +268 cents in 18 minutes |
| 13 Aug, 09:50 (typical winner) | Call, 42.8 (38.0) | Top of the 5m band: +32.1. 5m row: +8.9. Top of the 15m band: +4.8 | +64 cents in 9 minutes |

**The best and the worst trades were prompted by the same things, with the same strength.** That is the central finding of this autopsy, and section 5 measures it.

## 3. Every input: how much it is used, and which way it pushes
"Gain" = share of the model's decisions resting on the input. "Splits" = share of all the questions the trees ask. "Seed spread" = how much its use varies between the five copies (near 0 = identical). "High pushes to" and the size come from 20,000 training moments.

| # | Input | Gain | Splits | Gain for calls / puts | Seed spread | High value pushes to (size) | Same all day |
|---|---|---|---|---|---|---|---|
| 1 | price vs 5m band | 10.11% | 2.97% | 9.28 / 10.94 | 0.09 | calls (12.20) |  |
| 2 | price vs 1m midline | 9.90% | 3.04% | 11.27 / 8.53 | 0.04 | calls (15.34) |  |
| 3 | VIX 5-day change | 9.63% | 11.08% | 9.95 / 9.30 | 0.02 | calls (1.57) | yes |
| 4 | VIX (prior day) | 7.19% | 9.30% | 7.36 / 7.02 | 0.02 | calls (0.33) | yes |
| 5 | 5m band width vs normal | 5.22% | 5.56% | 6.41 / 4.03 | 0.02 | puts (0.95) |  |
| 6 | opening gap | 3.51% | 4.98% | 3.36 / 3.66 | 0.03 | calls (1.78) | yes |
| 7 | time of day (cos) | 3.13% | 3.18% | 2.56 / 3.70 | 0.02 | puts (1.35) |  |
| 8 | price vs 1m band | 3.06% | 1.52% | 3.90 / 2.21 | 0.07 | calls (0.24) |  |
| 9 | price vs 5m band (5m row) | 2.98% | 0.84% | 2.70 / 3.25 | 0.25 | calls (3.53) |  |
| 10 | day push from the open | 2.88% | 3.99% | 3.56 / 2.19 | 0.03 | calls (4.67) |  |
| 11 | 5m RSI(6) | 2.70% | 1.73% | 0.92 / 4.48 | 0.06 | calls (4.35) |  |
| 12 | 15m band position | 2.44% | 2.03% | 2.11 / 2.77 | 0.04 | calls (1.93) |  |
| 13 | 4h band position | 2.21% | 2.22% | 2.51 / 1.90 | 0.03 | calls (2.58) |  |
| 14 | 1h RSI | 2.01% | 2.35% | 1.14 / 2.87 | 0.04 | puts (3.26) |  |
| 15 | daily RSI | 1.99% | 2.94% | 2.54 / 1.44 | 0.05 | puts (2.52) | yes |
| 16 | 1m RSI(6) | 1.96% | 1.27% | 2.29 / 1.62 | 0.07 | calls (2.55) |  |
| 17 | 4h NEW0 | 1.83% | 2.68% | 2.11 / 1.55 | 0.02 | puts (0.62) |  |
| 18 | time of day (sin) | 1.82% | 2.13% | 1.39 / 2.24 | 0.05 | calls (1.27) |  |
| 19 | price vs 15m band (rolling) | 1.74% | 1.79% | 1.37 / 2.12 | 0.13 | calls (1.29) |  |
| 20 | daily EMA stack | 1.74% | 2.08% | 2.00 / 1.48 | 0.01 | puts (0.64) |  |
| 21 | price vs VWAP | 1.63% | 2.35% | 1.58 / 1.68 | 0.06 | puts (0.01) |  |
| 22 | daily band position | 1.53% | 2.13% | 1.03 / 2.03 | 0.03 | calls (1.58) |  |
| 23 | 4h push | 1.42% | 2.08% | 1.54 / 1.30 | 0.02 | calls (1.83) |  |
| 24 | 30m midline slope | 1.22% | 1.75% | 1.33 / 1.11 | 0.05 | puts (1.17) |  |
| 25 | 1h MACD | 1.18% | 1.68% | 0.99 / 1.37 | 0.03 | puts (0.51) |  |
| 26 | 1h midline slope | 1.09% | 1.63% | 0.99 / 1.19 | 0.08 | calls (0.07) |  |
| 27 | 15m midline slope | 1.07% | 1.58% | 0.81 / 1.33 | 0.01 | puts (0.24) |  |
| 28 | 1h NEW0 | 0.98% | 1.45% | 0.96 / 1.00 | 0.05 | calls (0.17) |  |
| 29 | 1m MACD | 0.97% | 1.25% | 1.31 / 0.62 | 0.07 | calls (1.87) |  |
| 30 | 1h bullish candle score | 0.91% | 1.50% | 1.00 / 0.83 | 0.02 | puts (2.79) |  |
| 31 | 1h band position | 0.73% | 0.88% | 1.07 / 0.38 | 0.10 | calls (1.17) |  |
| 32 | 15m MACD | 0.71% | 1.11% | 0.61 / 0.82 | 0.06 | puts (0.37) |  |
| 33 | 5m MACD | 0.71% | 1.14% | 0.83 / 0.58 | 0.06 | puts (0.98) |  |
| 34 | 1h bearish candle score | 0.69% | 1.09% | 0.43 / 0.96 | 0.06 | calls (1.43) |  |
| 35 | day lower tail | 0.62% | 1.01% | 0.82 / 0.43 | 0.03 | puts (0.21) |  |
| 36 | 15m RSI | 0.58% | 0.88% | 0.42 / 0.73 | 0.04 | puts (0.91) |  |
| 37 | higher frames stretched down (count) | 0.57% | 0.42% | 0.55 / 0.60 | 0.12 | puts (0.69) |  |
| 38 | price vs 1h midline | 0.55% | 0.72% | 0.70 / 0.39 | 0.06 | calls (0.38) |  |
| 39 | 5m midline slope | 0.52% | 0.85% | 0.40 / 0.64 | 0.11 | puts (0.65) |  |
| 40 | day upper tail | 0.50% | 0.85% | 0.32 / 0.68 | 0.06 | puts (0.41) |  |
| 41 | 30m band position | 0.50% | 0.71% | 0.47 / 0.53 | 0.03 | puts (0.24) |  |
| 42 | price vs 30m band (rolling) | 0.49% | 0.68% | 0.46 / 0.51 | 0.09 | puts (0.21) |  |
| 43 | distance to resistance | 0.45% | 0.52% | 0.71 / 0.18 | 0.07 | puts (1.16) |  |
| 44 | 4h lower tail | 0.44% | 0.73% | 0.67 / 0.21 | 0.07 | puts (0.15) |  |
| 45 | 4h upper tail | 0.43% | 0.72% | 0.17 / 0.68 | 0.08 | calls (0.63) |  |
| 46 | 5m volume vs normal | 0.27% | 0.47% | 0.26 / 0.27 | 0.06 | calls (0.00) |  |
| 47 | distance to support | 0.21% | 0.40% | 0.12 / 0.30 | 0.05 | calls (0.99) |  |
| 48 | 1h candle flip | 0.18% | 0.27% | 0.09 / 0.26 | 0.05 | puts (0.00) |  |
| 49 | 1m midline hold | 0.16% | 0.23% | 0.10 / 0.22 | 0.05 | puts (1.27) |  |
| 50 | failed pushes up (15 bars) | 0.10% | 0.17% | 0.00 / 0.20 | 0.03 | calls (0.50) |  |
| 51 | 5-bar move | 0.08% | 0.14% | 0.05 / 0.11 | 0.13 | puts (0.41) |  |
| 52 | 1m midline slope | 0.07% | 0.11% | 0.03 / 0.11 | 0.55 | calls (0.04) |  |
| 53 | 5m body | 0.07% | 0.12% | 0.04 / 0.10 | 0.12 | puts (0.31) |  |
| 54 | failed pushes down (15 bars) | 0.06% | 0.11% | 0.12 / 0.00 | 0.23 | puts (0.18) |  |
| 55 | 15m bullish candle score | 0.05% | 0.10% | 0.05 / 0.05 | 0.31 | puts (0.05) |  |
| 56 | speed (3 bars) | 0.05% | 0.10% | 0.04 / 0.06 | 0.10 | puts (0.32) |  |
| 57 | higher frames stretched up (count) | 0.04% | 0.06% | 0.07 / 0.01 | 0.22 | calls (0.01) |  |
| 58 | 15m bearish candle score | 0.03% | 0.06% | 0.01 / 0.04 | 0.13 | calls (0.01) |  |
| 59 | 1m range vs normal | 0.02% | 0.04% | 0.04 / 0.01 | 0.28 | calls (0.01) |  |
| 60 | 5m lower wick | 0.02% | 0.06% | 0.00 / 0.04 | 0.19 | calls (0.16) |  |
| 61 | 5m midline hold | 0.02% | 0.04% | 0.03 / 0.02 | 0.16 | calls (0.04) |  |
| 62 | acceleration | 0.02% | 0.04% | 0.01 / 0.03 | 0.30 | puts (0.10) |  |
| 63 | 1m body | 0.01% | 0.02% | 0.01 / 0.01 | 0.39 | calls (0.02) |  |
| 64 | 1m lower wick | 0.01% | 0.02% | 0.00 / 0.01 | 0.62 | calls (0.00) |  |
| 65 | 5m upper wick | 0.01% | 0.01% | 0.00 / 0.01 | 0.48 | calls (0.01) |  |
| 66 | 1m bearish candle score | 0.00% | 0.01% | 0.00 / 0.00 | 1.05 | puts (0.01) |  |
| 67 | 1m bullish candle score | 0.00% | 0.01% | 0.00 / 0.00 | 0.55 | calls (0.01) |  |
| 68 | 1m upper wick | 0.00% | 0.01% | 0.00 / 0.00 | 0.75 | calls (0.00) |  |
| 69 | 1m body vs normal | 0.00% | 0.01% | 0.00 / 0.00 | 0.78 | puts (0.00) |  |
| 70 | 1m volume vs normal | 0.00% | 0.00% | 0.00 / 0.00 | 0.99 | puts (0.00) |  |

**Reading the table:**
- **Two inputs carry 20% and are what fire the trades:** price against the 5-minute band, and against the 1-minute middle line.
- **Four inputs that are the same all day carry 22% of the gain and 28% of all the questions asked:** yesterday's VIX, its 5-day change, the opening gap and the daily RSI. See section 6.
- **The owner's candle reads are effectively unused.** One-minute body, wicks, candle scores and volume: 0.00% to 0.02% each. The 15-minute candle scores: 0.03% to 0.05%. Midline holds: 0.02% and 0.16%. Failed pushes: 0.06% and 0.10%. The hourly candle flip: 0.18%. Their use also varies wildly between copies (seed spread 0.3 to 1.0), which is what an input the model is ignoring looks like.

**The shape of the main inputs** (their effect on "call minus put", from the lowest tenth of the input to the highest):
| Input | Lowest tenth ... highest tenth | What it means |
|---|---|---|
| Price vs 5m band | -11.1, -1.7, -0.2, 0.1, 0.0, 0.0, 0.1, 0.2, 2.4, **+9.2** | Does nothing in the middle 70%; acts only at the two extremes |
| Price vs 1m middle line | -8.8, -5.6, -2.9, -2.1, -0.6, 0.2, 1.0, 2.9, 6.6, +9.6 | A smooth lean: the further above, the more it favours calls |
| 5m RSI | **-5.8**, -0.1, 0.5, 0.6, 0.6, 0.6, 0.6, 0.6, 0.8, 2.0 | Only the very lowest tenth matters (deeply oversold on 5m -> puts) |
| Day's push from the open | -2.8, -2.1, -1.5, -0.1, 0.1, 0.5, 1.2, 1.6, 1.6, 2.9 | A smooth lean with the day |
| Opening gap | **-3.0**, 0.5, 0.7, 0.6, 0.4, 0.3, 0.2, 0.0, 0.3, 0.7 | Only a large gap down matters (-> puts) |
| 15m band position | -1.7, -0.2, 0.2, 0.1, 0.0, -0.1, -0.1, -0.1, 0.5, 1.5 | Extremes only, like the 5m band |
| VIX, prior day | 2.8, -1.0, -1.7, -2.0, -2.1, 0.6, 0.8, 0.5, -1.2, 3.5 | Jagged: no steady meaning (section 6) |
| VIX, 5-day change | -1.3, -1.5, 0.5, 1.2, 0.1, -2.1, 3.0, 0.8, 1.6, -1.3 | Jagged: no steady meaning (section 6) |

## 4. What it was taught, and what it learned from that
**The six outcomes it was trained to forecast, on all training moments (not only its trades), in cents:**
| Action | Average | Winners | Average winner | Average loser | Share of rows worse than -150 |
|---|---|---|---|---|---|
| Call, quick target | +0.6 | 44.3% | +115 | -90 | 9.3% |
| Call, midline hold | -0.3 | 45.0% | +107 | -88 | 9.2% |
| Call, runner | +2.4 | 38.5% | +198 | -120 | 16.0% |
| Put, quick target | -1.0 | 41.5% | +117 | -85 | 8.6% |
| Put, midline hold | -1.2 | 42.9% | +107 | -83 | 8.5% |
| Put, runner | -1.8 | 34.2% | +207 | -110 | 14.6% |

- **At a random moment the quick-target exit is not lopsided:** it wins 44% of the time, and its winners (+115) are BIGGER than its losers (-90).
- **At the moments the tree chose, it is:** 67% winners, average winner +79, average loser -153.
- So the tree did not inherit the "small wins, big losses" shape from the exit rule alone. **It selected the moments where that shape is strongest:** price at the band's edge, where a little more push is likely (a quick small win) and a snap back is violent (a large loss).

**Why it selected them: the way it was scored in training (Claude's design, cycle A14).**
- No loss counted as worse than -150 (after scaling). **About 12% to 13% of quick-target training rows hit that floor**, against about 4% hitting the +250 ceiling on the win side. So large losses were muted three times as often as large wins.
- The fitting method (a "Huber" loss) also gives less weight to any miss larger than 75.
- Together these reward being right often and barely punish being very wrong. **The tree learned to forecast how OFTEN a trade wins, not how MUCH it makes.**

**The proof, on the sealed months, over all 9,144 decisions:**
| Tenth of the tree's score | Lowest | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Highest |
|---|---|---|---|---|---|---|---|---|---|---|
| Winners | 43.7% | 46.5% | 43.2% | 46.6% | 46.0% | 46.8% | 47.1% | 51.4% | 57.4% | **59.5%** |
| Average result (cents) | +0.5 | +4.3 | -2.8 | +1.9 | +3.3 | -4.7 | -6.1 | -2.1 | +5.3 | **-1.7** |

A higher score reliably means more winners (44% up to 60%). It means nothing for the money (flat, and negative at the top). The rank correlation between its score and the result is 0.04.

## 5. What failed: it cannot tell its winners from its losers
On the 179 sealed-month trades: 120 winners, 59 losers, 43 of them "big losers" (-100 cents or worse).
| What the tree saw at entry | Winners | Losers | Big losers |
|---|---|---|---|
| Score contributed by "price vs 5m band" | 32.2 | 32.5 | 32.4 |
| Score contributed by 5m RSI | 13.3 | 13.4 | 13.4 |
| Score contributed by the 5m band on the 5m row | 9.0 | 9.1 | 9.0 |
| Where price sat in the 5m band (percentile, in the trade's direction) | 97 | 97 | 97 |
| Price vs the 1m middle line (percentile) | 94 | 94 | 94 |
| 5m RSI (percentile) | 97 | 96 | 96 |
| 1m RSI (percentile) | 91 | 90 | 91 |
| 15m band position (percentile) | 95 | 91 | 91 |
| 1h band position (percentile) | 77 | 77 | 79 |
| 1h RSI (percentile) | 56 | 59 | 59 |
| Daily RSI (percentile) | 51 | 57 | 57 |
| Minutes held (median) | 11 | 31 | - |

**To the tree, a winner and a big loser are the same picture.** The only differences are faint: its losers sat slightly less far out in the 15-minute band (91st against 95th percentile) and slightly higher on the hourly and daily RSI. Nothing it was given separates them. That is why no filter on its own inputs, and no stop, rescues it.

## 6. The noise
**(a) Between the five copies: almost none. They are one model, five times.**
- Their scores correlate 0.996. Only 0.4% of the variation in the score is disagreement between copies.
- All five were on the same side at 100% of the trades (92% of all decisions), and their importance rankings match at 0.995.
- Each copy alone took 176 to 185 trades, 165 to 174 of them the same trades, and made +0.3 to +4.3 cents.
- **So the "70% of copies must agree" rule filtered nothing, and five copies gave no protection.** The neural networks differed a lot between copies (7 to 11 cents); the trees do not. Their weakness is elsewhere.

**(b) Inside the model: a quarter of its questions are about what kind of day it is.**
- VIX, its 5-day change, the opening gap and the daily RSI are the same number all day. They take 22.3% of the gain and 28.3% of every question the trees ask. The VIX change alone is asked about more often (11.1% of questions) than any other input.
- Their effect is jagged, not a slope (section 3): for example the VIX change runs -1.3, -1.5, +0.5, +1.2, +0.1, -2.1, +3.0, +0.8, +1.6, -1.3 from low to high. A real relationship would lean one way. A zig-zag is what a model produces when it uses these numbers to recognise particular stretches of the past ("the weeks when VIX was 23 and falling") and remember what worked then.
- That is memory of past periods, not a rule. It is why 2022 carried the results (+36.6 cents that year against -1.5, +9.0, +3.7, +5.3 after), and why the VIX pattern in its results reversed on the sealed months.

**(c) In the outcomes: large.** A single trade swings about 150 to 235 cents. Against that, an edge of a few cents is invisible in 179 trades.

**(d) In the training data: extreme rows.** The worst single outcomes in training are about -3,600 to -4,300 cents (a 5% to 6% move against the position inside one session). They are probably the crash days of 2020, but they could also be bad prints in the data. They were not checked, and they are the reason the -150 floor was added.

## 7. Everything that failed, and how each could be mitigated
| # | What failed | Evidence | Mitigation for a next design |
|---|---|---|---|
| 1 | **One trigger.** 60% of the score is "price at the edge of the 5-minute band" | Section 2 | Require a second, different kind of evidence before a trade (the owner's pullback and solid-candle confirmation is exactly that) |
| 2 | **It cannot tell winners from losers.** Same inputs, same strength | Section 5 | New information, not a new filter: reads presented as sequences and events (catalogue Batches B and C); test each alone first |
| 3 | **It learned win rate, not profit** | Section 4: winners rise 44% to 60% with the score, money stays flat | Score it in training on what it actually makes: no floor on losses (or a much lower one), and an extra penalty for large losses |
| 4 | **It enters into the stretch** (98% of trades), the opposite of the owner's rule | `TREE_OPENED` section 1 | Add "wait for the pullback, then enter" as an action it can choose, with its own outcome to learn from |
| 5 | **Near target, far stop** | 11 minutes for winners, 31 for losers; worst -465 | Offer exits with a stop no further than the target. An earlier cut does not raise the average (tested), but it cuts the worst trade from -465 to about -150 |
| 6 | **A quarter of it memorises kinds of days** | Section 6(b) | Give day-level numbers as a few coarse bands (low / normal / high) or leave them out; require every leaf to span many different days, not just 200 rows |
| 7 | **The owner's candle and volume reads go unused** | Section 3: 0.00% to 0.2% | They reach it as crude snapshot numbers. Rebuild the ones that pass their own test |
| 8 | **Five copies are one model** | Section 6(a) | Get variety from different data, not different random seeds: for example one model per era, and trade only when models trained on different years agree |
| 9 | **Results rest on 2022** | By year | In design, require the edge in each year separately; judge on new days |
| 10 | **Three of the six actions ran into the 400-tree limit** (medians 394 to 399 for call runner, put quick target, put runner) | Section 1 | Raise the limit and let the stopping rule decide, as was done for the sequence tree |
| 11 | **The entry bar was chosen on weak evidence** | The 0.97 quantile was picked with a t of 0.75; the alternatives scored -0.19, 0.38, -0.52 | Fix the bar in advance instead of picking it on a short window |
| 12 | **Extreme rows in the training data were never checked** | Section 6(d) | Inspect them; remove bad prints; keep real crash days |

**What is NOT wrong with it, so effort is not wasted there:**
- It does not look ahead (checked twice today).
- It is not unstable between copies.
- Its exits are not fixing or breaking it: replayed with ten different earlier cuts, the average stayed between -7 and +1 cents.
- More trees, more copies or a different model type would not change the picture: the limit is that its inputs do not separate good moments from bad ones.

## 8. In one paragraph
The tree found one real regularity: when price is pushed to the edge of its 5-minute band it usually goes a little further. It was scored in a way that rewards being right often and barely punishes being badly wrong, so it built its whole strategy on that regularity: many small quick wins, and a large loss whenever the push snaps back. It has no way of telling which pushes will snap back, because at the moment of entry they look identical. It also spent a quarter of its effort remembering what kinds of days worked in the past, which did not carry forward. The fixes are in what it is shown and how it is scored, not in its exits or its size.

---

## 9. Corrections after Antigravity's audit (2 Dec 2026, about 22:20 AEST)
Antigravity checked this write-up against the code and the numbers. All 70 input names match, and the three headline findings hold, each with a limit. What changes:
- **Section 4, the cause, is corrected.** The Huber loss (width 75) is what hides large losses, not the -150 floor: under it a -150 loss and a -450 loss push the fit equally, so removing the floor alone would change nothing. On a payoff of 67% at +70 and 33% at -162, a squared-error fit sees about -7 cents; Huber 75 sees about +33. This was never measured by re-fitting; it is arithmetic on the loss.
- **A second cause was missed, inside the exit rule.** The quick-target exit takes profit as soon as the 5-minute band is stretched 0.85 in the trade's favour with a profit of 0.30 of a 15-minute range and a stalling bar (prep script line 148). A trade entered at the band's edge has that shortcut armed from the first minute. So the small-winner, large-loser shape is partly built into the exit, and the tree then chose the entries that trigger it.
- **Section 5, "nothing it was given separates them", is too strong.** It holds for the tree's own score and its main inputs. Only 8 of the 70 raw inputs were compared between winners and losers; the other 62, their spreads and pairs were not.
- **Section 4's table by score tenth mixes actions.** Low scores are mostly midline-hold and runner, the top is all quick target, so part of the rise in winners is the change of action. The runner actions agreed with reality best (rank correlation 0.08 to 0.10) and never traded.
- **Section 6(b), "memory of past periods", is an inference.** The structural risk is real (288 rows a day against a 200-row minimum leaf, so one leaf can isolate one to three dates); the proof would be a count of distinct days per leaf, which has not been run.
- **Section 3:** two of the 70 inputs are exact duplicates (price vs the 5-minute band, ranks 1 and 9; the 30-minute band twice). During 09:45 to 10:25, where about half the trades are, "price vs the 5-minute band" partly measures the overnight gap, because its 100-minute average rolls across the close.
- **Section 7, the mitigation list, is replaced** by `PLAN_2026-12-02_next-design-mitigations_v1.md`: fix the scoring AND the exit shortcut together first; raising the tree limit, an ensemble by era and a tighter stop as a model fix are dropped; the pullback and second-evidence entries are built only if a read passes its own test.
