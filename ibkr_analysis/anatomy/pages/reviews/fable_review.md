# Fable (max effort): was the testing wrong?

## 1. Verdict

**The measuring is honest, but what was measured is not his read.**

- I found no look-ahead, no sign or index error, and no asymmetry in the label. Samples are large: the judged top third is 21,760 picks (±0.9 points), and arm A is about 2,900 trades (my estimate, ±0.6 bp). A broad edge of 2+ points in the coded lines would have shown, so "no 1-15 minute direction edge in the coded read" is fair. For scale, one point of first-touch share is about 0.2 bp of SPY, and his "60%" would be about 2 bp a trade.
- It does not follow that his read has no edge. The code fires its setup on nearly every minute, enters late, and gives trend no weight in the his-weights arm. An edge in a few real setups a day, or in entering at the level, was never isolated.
- The only evidence about him rather than the code is the ~900 fills and 7-16 blind cases. The fills are the strongest item but were not attached, so I could not audit them. The blind cases are too few, and the seven average a 28 bp move in 15 minutes, which I'd put at 2-3 times normal, so the moments were probably not drawn at random.
- Not seen: `lw_common`, `holdout_2021` (so I cannot confirm the bars are end-labelled), the layer and exit scripts, the fidelity output.

## 2. Defects

**a. Candidates fire on almost every minute** (engine `candidates_at`). "Recovery" needs only a level nearby, which is nearly always true, plus a last close above the previous close, or a wick.
- The frozen means show it: recovery/rejection flag on 97.4% of rows, level score mean 0.89, zones "tested" about 3.5 times on average, 66.7 candidates a day against a ceiling of 74.
- Effect: the scorecard sample is a 10-11 minute clock on both sides, and "all = 50%" by construction. It tested whether 21 lines can rank ordinary minutes, not whether his setups work.

**b. Levels are everywhere** (engine `Day.levels`, `zones_at`). A "test" is any candle followed within two candles by a higher close; price need not have come down to it. Hence the 17-32 zones a day.
- An untested day low or last swing scores 1.0, while a twice-tested floor scores 0.75.
- The candle that confirms a floor is usually the same candle that triggers the recovery.
- Effect: the level line cannot discriminate, and "third visit to a twice-tested floor" was never tested. If that edge exists, it is fully hidden.

**c. De-clustering keeps the first candidate, not the best** (`fr_score_v2.job`). A junk candidate fires about a minute after each 10-minute lock ends. By my estimate 80-90% of rare strong events are discarded; only about 3.4 massive engulfings a day survive. This adds no bias, but the "top tenth" is the top tenth of a clock sample.

**d. Entries are late by design** (engine `scores_for`, clarity). The score rises with a follow-through candle and mid-band or EMA reclaims.
- Entry comes 2+ minutes after a 1m turn and 6-14 minutes after a 5m one. The measured +7 bp run is most of one barrier if U is 8-12 bp.
- If his edge is the bounce at the level, it is spent before entry. Entry at the level ("1m still dropping") is untested; the 1-second reclaim test is still a confirmation entry.
- The next-open fill itself costs under a minute, which is small and neutral.

**e. "Clarity" is mostly a momentum score** (`scores_for`).
- `s_bb` counts every consecutive close beyond the mid band with no cap, so 50 candles above it score the same as a fresh two-candle reclaim.
- `s_big` has no direction: a big red candle on volume scores for a call.
- `s_key` fires on any 1m EMA 9 cross.

**f. Trend rule** (engine `Day.trend`, `background`). The suspicion is half right.
- A clear squeeze (lows up and highs down, both by more than half a U) returns 0, because `up` and `dn` are both true.
- A mild one (higher low, high flat or slightly lower) reads up, and the mirror reads down. My guess is a fifth to a third of non-zero labels.

The same function has larger faults:
- Only confirmed swings count. A break of the last swing low still reads "up" until a 1 U bounce confirms a new low, and then it reads 0, not down.
- Swings restart each day. The 5m label is 0 on about 31% of rows and the 15m label on about 46%.
- The 15m zigzag uses the 5m-size threshold, so it flips on nearly every candle.

Effect by line:
- **t5_ok and trend15:** these carry -0.09 and -0.06 (about -2 points, with-trend slightly worse). For the strict rule to turn that into +2, the OR-only rows would have to run near -15 points, which is not plausible.
- **Pullback-hold and continuation:** these are 4.6% and 3.8% of candidates, and continuation is also allowed at trend 0.
- **band_ok:** it fires on 0.5% of rows.

I expect a change of tenths of a point. A 3x3 table (strict label by current label, first-touch share) on 2019-2020 would settle it in an hour.

**g. Random-minute controls are contaminated** (`fr_ft_v1.job`, `fr_score_v2.job`, engine `rand_job`). Control minutes come from the same day, including minutes before the decision. The pick's side was chosen from the path so far, so the control inherits that path.
- An unselected control must sit at 50%. It reads 51.3% for arm A (momentum picks), 49.0% for engulfings, and about 47.6% for the scorecard top third (contrarian picks).
- So "+2.9 points better than random" and "worse than random" are both artefacts. Arm A's bp control is probably inflated by 0.5-1 bp (my estimate).
- The benchmark is 50% and 0 bp. If a control is wanted, use the same clock time on other days.

**h. First-touch label** (`first_touch`). The lines are symmetric, so there is no bias.
- U is the running mean since the open. After lunch the lines sit at roughly 1.3-1.5 current 5m ranges, so the horizon stretches from about 10-15 minutes to 25 or more.
- The first 15 minutes use yesterday's full-day mean, which is too tight for the open.
- This dilutes a 1-3 minute edge but cannot hide 2+ points, and the fixed 5 and 15-minute moves are also zero. Unresolved rows (under 1%) and ties (0.1%) are negligible.

**i. Not-stretched gate** (`fr_score_v2.job`, `band_at`). It is coded as he defined it. Bands are regular-hours only and carried across the overnight gap, so after a large gap the 15m gate can block the gap side for up to the first hour. If his charts show pre-market, his bands and EMAs differ from the code every morning; ask him.

**j. Scorecard model** (`fr_score_v2` fit). It is additive only. Side-neutral lines (volume spike, s6, test count) cannot carry a main effect when calls and puts sit at the same minutes; he uses them as conjunctions. `is_meng` has no size floor, so twice a one-cent body counts as "massive".

**k. Statistics.** None of these hides an edge.
- CV log-loss 0.69358 is above ln 2 = 0.69315. The frozen model was already worse than a coin on 2019-2020, so the one look at 2022-2025 was spent on a known failure.
- C = 0.01 at 33,000 rows is nearly unpenalised; the grid had no strong penalty.
- "Largest weights per unit" are rare-flag artefacts.
- Top-minus-bottom counts mirrored call/put pairs twice.

**l. Look-ahead.** I found none in features, levels, U, volume medians or labels. The only leak is the control in (g).

## 3. Is the code a fair copy of his read?

No. The three biggest gaps:

1. **Rarity.** His read has a few relevant zones and setups a day. The code has a "tested floor plus recovery" on almost every minute. His section 6 setups were never tested as such, and his "up to 5 relevant zones" rule is not in the engine.
2. **Trend first.** This is step 1 of his read. Arm A's weights contain no trend term, so a ceiling rejection scores the same in an uptrend as in a downtrend. The label is laggy and same-day only. The 1h/4h/daily read is used only for report splits, and prior-day levels are not levels in the code.
3. **Timing.** He enters at the level or on the first 1m sign. The code waits for stacked confirmation and enters about 7 bp later.

Fidelity was checked on seven design cases only, and the replay cases show repeated disagreement (r01, r04, 8 Jul 2022). No agreement rate between him and the engine exists.

## 4. The one test: his own blind picks, scored the same way

Every test so far judged the code. Only this one separates "the code is not his read" from "the read has no edge". It costs about 10-15 hours of his time.

- **Years:** 2019-2020. Nothing is fitted and he has not seen them; 2021 stays sealed and 2022-2025 is not touched.
- **Moments (seeded, frozen first):** 300 sessions, one moment each. Half are at a frozen-engine arm A entry minute and half at a uniform random minute 09:45-15:30, shuffled with the type hidden.
- **Screen:** his 1m/5m/15m layout with Bollinger 20/2, EMA 9/20/50, VWAP, volume and two prior sessions. The date is hidden and prices are multiplied by a random factor per case.
- **Answer:** call, put or skip. He may step forward a minute at a time (up to 20) and answer at his own moment.
- **Logging:** each answer is written before the next case loads, with no outcomes until all are done.
- **Label:** the existing `first_touch` at 1 U from the next 1m open after his answer, with 1-second ties. Also shown: 0.5 U and the fixed 5 and 15-minute moves.
- **Benchmarks on the same moments:** the engine's side, always-call, and 50%.
- **Size:** at least 200 resolved picks; draw more sessions from the same seed if skips leave fewer.

Decision rule, fixed in advance:

- **57% or more, and 4+ points above always-call:** his eye has an edge the code did not capture, and he was right about the testing. That is 114 of 200, about a 3% chance by luck and an 83% chance if he is truly 60%. The next version is then built to match his picks, with agreement rate as the acceptance test, and judged once on 2021.
- **53% or less:** the measure agrees with the code tests and his fills. Stop recoding the read.
- **54-56%:** extend to 400.
- **Agreement with the engine:** report it on the 150 engine moments. Below about 70%, the engine was never his read, whatever his score.

Two free checks can run today:
- **Fills:** run the same `first_touch` on his ~900 real opening fills, entered at the fill second.
- **Cheat line:** add the sign of the next 3-minute move to the scorecard on 2019-2020. The top third should jump to about 65-70%, which shows the pipeline can register an edge.

---

# Fable (max effort): how to rebuild with nothing hard-coded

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