**Bottom line:** the evidence that he has a signal edge is thin, and every mechanical version so far says about zero. Before choosing a model route, run two cheap tests on his 450 entries (1b and 1d below). They decide the route, and may show there is nothing to model.

## 1. Why it "works for him" but not in the coded signs

Most likely first:

- **a. The edge may not exist.** 6 of 7 is p ≈ 0.06 against a coin flip, on cases chosen for clear stories. "87% of shuffles" is p ≈ 0.13. "Short holds made money" is circular if he cuts winners fast and sits on losers. The code's 6 of 7 is in-sample, since the parameters were tuned on those cases.
- **b. Wrong horizon.** His 87% was measured at 5 minutes and the ridge label is 15. *Test:* signed SPY move from his entry at 1, 2, 3, 5, 10 and 15 minutes, against controls on the same day, side and time of day, and against his own entries shifted ±3, ±5 and ±10 minutes. If his real entry does not beat the shifted ones, there is no timing edge.
- **c. Timing inside the minute.** He enters "while the 1m is still moving into the level", while the code waits for bar closes. *Test:* with 1-second data, measure how much of the 5-minute move is finished before the coded sign fires.
- **d. The code does not capture his read.** *Test:* do the seven scores separate his entry minutes from control minutes? An AUC near 0.5 means the code is not his read. An AUC above 0.65 with no return information means the read is captured and has no mechanical edge.
- **e. Interactions.** His read is a conjunction (trend × level × story × 1m clarity) and ridge is linear. *Test:* a depth-3 boosted tree on 2019-2020, checking the top decile. The third-test result of +0.05 bp makes a rescue unlikely.
- **f. Possible bug.** If the scores are unsigned 0-1 and the label is the signed move, zero weights are guaranteed. Check that the features are bull minus bear, or that the label is side-adjusted.
- **g. Regime and scaling.** A raw-bp label on 2019-2020 is dominated by March 2020. Rerun in volatility units, excluding February to April 2020.
- **h. Selectivity.** He makes about 4 entries a day, while the third-test rule alone fires 7.8. Compare the full coded read's fire rate with his.

The pending judged run is already decided, because zero weights leave nothing to judge. Record it as null.

## 2. Route

**Primary: (d) gate plus (a) inputs, with market labels.** His read picks the moments and the side; a small model learns from market outcomes which of them pay.

- **Events:** minutes where the coded read gives a side (not "wait"), with one event per zone visit.
- **Model:** boosted trees, depth 3 or less, heavily regularised.
- **Inputs:** signed sign scores, trend type per timeframe, distance to the zone in tolerance units, test count, time of day, trailing volatility and relative volume.
- **Label:** the one in section 4.
- **Years:** train on 2018-2020 with walk-forward folds by month and a one-day gap. Treat 2022-2025 as validation, not test, since it has been read several times. Count those reads.
- **Leakage:** 2021 and the period after 20 Nov 2025 stay sealed. Drop June to October 2025 and the seven case days from any judged run.
- **Kill test:** on 2019-2020 out-of-fold, the top decile must show at least 3 bp mean signed move, with a day-clustered t of at least 3, in both years. Costs are roughly 1-2 bp of SPY move per option round trip before decay (my estimate; check it against your option bars). If it fails, stop without touching 2022-2025.

**Fallback: (b) an entry recogniser.** Use the same features in a logistic model or small tree: his entries against control minutes, trained on June to August 2025 and checked on September to October. Kill it if out-of-sample AUC is below 0.6, or if high-score minutes in 2019-2020 show under 3 bp.

**Reject (c).** Self-supervised pretraining encodes none of his read, needs data you do not hold, and cannot be killed cheaply. Your bottleneck is signal, not representation.

## 3. Using the 450 entries

- **Label by the market, not his P&L.** Use the SPY move at fixed horizons from his fill time; his P&L mixes in size, strike and exits.
- **Controls:** only minutes when he was demonstrably watching, for example within 60 minutes of another of his trades that day. This is the best available fix for "we don't see what he passed on".
- **Dependence:** collapse re-entries within 15 minutes into one episode and bootstrap by day. Expect about 250 independent episodes.
- **Power:** the smallest detectable edge is roughly 1-2 bp at 5 minutes. A smaller edge is invisible in this record, and you should say so up front.
- **Checks:** confirm timestamps are fill times in New York time. Report calls and puts separately, since June to October 2025 was a steady rally.

## 4. Label

The 15-minute move is the wrong target. Noise grows with the horizon while his claimed edge sits in the first 1-5 minutes, and an option buyer pays spread and decay.

- **Training label:** first-touch outcome in volatility units, starting from the entry second plus a few seconds of delay. Use a target of +1σ, a stop of -1σ (or his 5m close beyond the level) and a time limit of 15 minutes, where σ is the trailing 5-minute volatility.
- **Secondary label:** the signed 5-minute move in volatility units.
- **Economic judgement:** net P&L of one at-the-money same-day option, bought at the ask and sold at the bid, with fees. Trade bars have no quotes, so assume a conservative spread.

## 5. What is missing

- **Look-ahead audit.** "Then it holds" and "rebounds next candle" sit inside the sign definitions. The 58-73% against 24-31% result looks like the outcome is in the condition.
- **Free labels going forward.** Run the code live beside him and log agreement at his real trades. A one-tap tag per trade is not a replay round.
- **Rules his record does support.** Re-simulate his real entries with a fixed 15-minute exit, fixed size and a cap of two failed calls a day. This may be worth more than any signal.
- **A realistic end state.** The likely product is an alert and exit-discipline tool with him deciding, not an autonomous model.
- **A stopping rule.** Write down now which result ends the project.
- **Dates.** The write-up is dated December 2026, but the data ends November 2025. If the date is right, the unseen year is your best test.