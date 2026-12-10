Yes: every chart rule can be replaced by something learned, from his labels where the concept is his and from the tape where it is the market's. Two facts come first, because they decide what to build: hard-coding is probably not why it failed, and 13 of 16 is not evidence of high direction.

## What 13 of 16 does and does not show

- **The exits inflate the win count for anyone.** They take profit early and hold losers. His winners averaged +0.087% and his losers -0.163%; with that shape, a coin flip that averages zero wins about 65% of the time. The bot shows it: on the same moments with the same exits it was "up" on 11 of 16 and lost 0.33%. Against 65%, 13 of 16 happens by luck about 13% of the time.
- **The cases are bot losers.** On moments picked because the bot's side lost, disagreeing with the bot is favoured before any skill. All his margin is in the six disagreements (+0.53% vs -0.43%). On the ten where he agreed, he made +0.11% in total.
- **The exit rules were written after the r01 and r02 reveals**, then used to grade those same cases.
- **Size.** +4 bp a trade on 16 trades is roughly ±6 bp (my estimate), and the note itself calls it break-even on an option.

So it is a hint worth testing. His direction has not been shown to be high or low. What failed is the code, and the code was not his read.

## 1. A design with no hand-coded chart concepts

**Principle.** Three things are learned separately, because they need very different amounts of data:
- **What he sees** (trend, levels, story) is learned from his marks. This is low noise, so hundreds of examples are enough.
- **What he would do** (call, put, skip) is learned from his blind answers. This needs hundreds to a thousand.
- **What the market does next** is learned from the tape only. It is almost all noise, so it needs hundreds of thousands of minutes.

**Inputs: what is on his screen, as numbers, with no rules applied.**
- **Raw bars at four scales**, ending at the decision minute: 390 one-minute bars, 5 sessions of 5-minute bars, 20 sessions of 30-minute bars and 250 daily bars. These are placeholders until he says what his charts show.
- **Each bar** carries open, high, low and close as distance from the current price in volatility units, volume relative to the usual volume at that clock time, and the clock time.
- **His overlays as plain values:** Bollinger 20/2 lines, EMA 9/20/50 and VWAP. These are his chart settings, not thresholds we chose.
- **A price ladder:** for 64 price steps around the current price, plain counts of bar lows, bar highs and volume at each step, today and over the last 5 sessions. There is no "two tests" rule and no tolerance.

**Model.** One shared encoder: a small transformer of 4 layers, width 128, about 1 million weights. Three sizes are listed in advance and one is chosen on 2019-2020 only.
- It is trained to fill in hidden bars. The encoder that scores a day is trained only on earlier days, so it cannot have memorised that day's path.
- If other liquid tickers are free from the same source, about 50 of them from 2016-2020 are added for this step.
- Three heads sit on the frozen encoder. Heads B and C are penalised logistic models on the encoder's top 16-32 directions (about 100 weights), because his labels are few.

| Head | Learns | Label | Training data |
|---|---|---|---|
| A. Market | What happens next | First touch at three distances; moves at 1-30 minutes | Every minute of 2019-2020, both sides by mirroring |
| B. His eye | Trend per timeframe, where he would draw a level, story, stretched or not | His marks on blind charts | 150-300 charts |
| C. His decision | Call / put / skip, confidence | His blind answers | 300 to start, 1,000 to trust |

How each concept is replaced:

| Concept | Today | Replacement |
|---|---|---|
| Levels | Zigzag, 0.5 U, 2 tests, 3-candle spacing, 120 minutes | Head B: chance he would draw a line at each ladder step, from his clicks |
| Trend | Swing rule with 0.5 U and the OR clause | Head B: up / down / sideways per timeframe, from his arrows |
| Candle story | Wick ≥ body, engulfing ≥ 2x | No features; the raw candles are in the input |
| Clarity | Weighted sum of seven scores | His own confidence, learned by head C |
| Stretch | Bollinger z ≤ 1 gate | No gate; the model sees the distance |
| De-clustering | First candidate, 10-minute lock | Head C's strongest moments, at his own trades-per-day rate |
| Exits | 15 minutes, band, candle counts | "Ask again": each minute, would head C still take this side? Out when it would not |

For exits, a hold/exit model can also be trained on his real exits, on his laptop. But without an entry edge, no exit rule makes money; it only trades win rate against size. Entries come first.

**Constants that cannot be avoided, each set by a rule that never looks at outcomes:**

| Constant | Rule |
|---|---|
| Volatility unit | Spread of 1-minute moves at the same clock time over the prior 20 sessions |
| Window lengths, overlays | What his own charts show |
| Ladder step and span | Median 1-minute range and median day range, prior 20 sessions |
| First-touch distance | Median time to touch equals his median holding time, from his fills |
| Trades per day | His median, from his fills |
| Model size, penalty | Best loss on 2019-2020, training on earlier quarters and testing on the next |
| Pass marks | Fixed before each run |

**Validation is a chain of gates, each run only if the one before passes.**
1. He passes the blind test himself (section 2).
2. Head C copies him. Agreement on held-out answers must be near his own repeat consistency, above always-call, and above the current engine on the same charts.
3. The copy's picks across 2019-2020 are scored against the market. Head C never sees outcomes, so this is a clean test on 400-500 days. If he is truly 60% and the copy agrees with him 80% of the time, it should score about 56%, which 1,500 picks would show clearly.
4. The copy is frozen and run once on 2021.
5. Forward paper days follow.

Standing controls on every run:
- Rebuild inputs with later bars deleted; results must be identical.
- A cheat input must light up, and shuffled outcomes must give 50%.
- The benchmark is his answers shuffled across the same moments with the same exits, never same-day random minutes.
- Results are reported as mean bp, not win count.
- Every variant tried is counted.

2022-2025 can be shown once as secondary evidence, since nothing here is tuned on its outcomes.

## 2. Using his judgement directly

**What to ask him for:**
- **Blind picks first.** Call / put / skip plus confidence 1-3, about 20 seconds each. About 440 charts in five half-hour sittings: 360 normal, 40 hidden repeats, and 40 upside-down ones scored separately as a check on call bias. That leaves about 200 picks if he skips 40%.
- **Marks, only if the picks pass.** On 150 of the same charts, still unrevealed: a trend arrow for 1m, 5m and 15m, the one to three levels that matter, and the story. About a minute each.
- **Fills, on his laptop only.** He runs one script and only totals leave: first touch from the fill second, the result with his exits against shuffled sides, his median hold, and his trades per day.
- **His chart setup.** Bars visible per chart, and whether pre-market is shown.

**How many cases:**

| Purpose | Cases |
|---|---|
| Tell 60% from 50% | 200 picks (pass mark 57%: 3% by luck, 83% if truly 60%) |
| Tell 55% from 50% | 600-1,000 |
| See +4 bp with his exits, if real | 60-100 on paper; plan on 200, because losers are rare and large |
| Train head C | 300 to start, 1,000 to trust |
| Train head B | 150-300 marked charts |
| His own consistency | The 40 repeats |

**Keeping the labels honest:**
- **Draw:** moments come from a seeded draw on 2019-2020, one per session, before anyone looks at outcomes. No bot trades, losers or winners.
- **Mix:** half are random minutes and half are busy minutes chosen by a no-outcome rule (top fifth of trailing 5-minute range for that clock time).
- **Blinding:** the date is hidden, prices are rescaled, and the chart ends at the decision bar.
- **No reveals:** nothing is revealed until the batch is closed and its file hashed. Case-by-case reveals, as in Replay Fifteen, teach hindsight and invite rule changes.
- **Frozen code:** exit and grading code are frozen before unblinding. A later rule change is a new version and cannot grade cases already seen.
- **Everything counts:** every answer is scored, and skips are reported with what each side did on them.
- **Scoring:** mean bp with his frozen exits against his own answers shuffled across the same moments. The pass mark is 1-in-40 by luck or better and at least +3 bp. First touch (57%) and always-call are shown beside it.
- **Move size:** the same answers also show, at no extra cost, whether moves after his picks are bigger than after his skips.

## 3. Will it succeed where the learned attempts failed?

**Learning the market from bars (head A): probably not.** The boosted models, the N6 tree (52%) and the scorecard logistic (50.6%) already let data pick the weights. Removing the remaining thresholds adds flexibility, not information. I expect 50-52%. Head A is in the design as an encoder and a benchmark only.

**Learning him (heads B and C): only if he has a blind edge, which is unknown.** What is different this time:
- **Target:** it is his judgement, which is consistent enough to learn from hundreds of cases. The earlier models chased the market's next move.
- **Labels and scoring:** the transformer pilot copied real fills, which have no skips and showed no edge, and it was scored on how well it copied. This copy learns from blind answers with skips and is scored on outcomes it never saw.
- **Inputs:** they are raw. The scorecard's inputs were the saturated coded lines.
- **Order:** nothing is built until he passes himself.

**My odds.** The 900 fills showed no move his way and the replay hint is biased, so I think 50-54% blind is more likely than 57% or more. If that is the result, no architecture rescues it and hard-coding was never the problem. If he clears 57%, he was right about the testing, and the copy is how to scale it.

**Cheapest test, three to four days:** the blind picks (about two and a half hours of his time), the fills script, and Replay Fifteen re-graded against shuffled sides.

## 4. Next week, smallest steps first

**Day 1 (none of his time)**
1. Freeze the exit code as "his exits v1".
2. Re-grade Replay Fifteen: shuffle sides 10,000 times on the same moments with the same exits, and show where 13 of 16 and +0.64% fall. Re-grade Blind Forty the same way only if its moments were drawn without regard to outcome.
3. Build the blind tool: seeded sampler, his layout, write-once log, no reveal.
4. Check the pipeline: a cheat input must score 65-70% and shuffled outcomes 50%.

**Day 2**

5. He runs the fills script (about an hour). The totals come out and set two constants.
6. First sitting: 90 charts.

**Days 3-4**

7. Four more sittings: 350 charts.
8. In parallel, run a head A benchmark on 2019-2020. Treat anything above 53% as a leak until proven otherwise.

**Day 5**

9. Close and hash the batch, unblind, and score by the fixed rules.
10. Decide:
    - **Pass:** go on.
    - **54-56%:** collect 200 more picks.
    - **53% or below:** stop building direction models from the read. The better question is then where his under-15-minute option profits came from.

**Days 6-7 (only on a pass)**

11. He marks 150 charts (about two hours).
12. Build a first copy of him with a simple model on raw, unthresholded descriptors. Report its agreement against his repeats, always-call and the current engine.
13. Start encoder training and schedule the next 300 picks.