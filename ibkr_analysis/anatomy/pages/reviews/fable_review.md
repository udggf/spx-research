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