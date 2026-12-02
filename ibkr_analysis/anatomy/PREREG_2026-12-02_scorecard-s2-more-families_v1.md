# PREREG S2: the additive scorecard with more families, from material already on file

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 23:25 AEST. Equal points, nothing fitted, no model. No book touched. Both reserved years excluded (`holdout_2021`); no 2021 price except the few margin days used as lookback for the daily range.
**Owner:** "We can start without those three, no?" (the three books not on file: Morris, Murphy, the Almanac). Yes.

## What has already been tried on combining (so this is not presented as new)
- **26 Nov, lean model + four rules + overnight inputs:** direction accuracy 0.51 to 0.52. NO PASS.
- **26-27 Nov, the 12-sleeve toolkit, equal split:** final out-of-sample replay +0.22% in a year. FAIL.
- **2 Dec, cycle 32 (0DTE session), the day scale:** stacking three or more end-of-day leads gave +0.117% of price (t 2.58), but the leads were one family (weakness bought and held overnight), and as next-day calls only the dip-buy days paid.
- **2 Dec, S1 (this session), the 5-minute scale:** three surviving factors; two agreeing +13.3 cents against +4.4 for one on 2024 to Nov 2025; t 0.86. Right shape, short of factors.
- **What S2 adds to those:** S1's test with up to eight votes from six families, each new vote taken from a rule that an earlier, separate test already found positive in every period, or from a lean seen in three separate codings.

## The candidate votes (+1 up, -1 down, 0), all from bars up to the decision
| # | Family | Vote | Where its evidence comes from |
|---|---|---|---|
| F1 | Hourly candle | The hourly turn flag (as S1) | Batch B: +12 cents, t 2.5 |
| F3 | 1-minute candle | Solid candle through the mid band toward the reversal, a higher frame stretched (as S1) | NB-D: +5.5 cents, t 1.7 |
| F4 | Daily location | 1m and 5m bands stretched one way with the daily band on the far side (as S1) | Batch C: +11 cents, t 1.15 |
| G1 | Session VWAP | Between 10:00 and 11:30, the first cross of the session VWAP from the side price had been on in the first half hour: vote with the cross, until 15:40 or until price closes back across VWAP | Trader's Toolkit rule TK2, 26 Nov: +0.3 / +1.9 / +5.5 bp in 2016-19 / 2020-23 / 2024-25 |
| G2 | Daily contraction | After a contraction day (yesterday the narrowest range of 4 or of 7 days, or the 2-day or 3-day range the lowest of 20): once price is 0.3% beyond today's open, vote that way until 15:40 or until the opposite 0.3% level is touched | Crabel rule CR1, 26 Nov: +5.5 / +3.1 / +4.2 bp |
| G3 | Volume (1) | WITH the largest-bodied candle of the last 5 bars when it traded at least twice the median volume | Three leans the same way: S1's F6 (the fade lost, t -2.1 on the gate), the 26 Nov sweep's standout, NB-E's loud wide bar |
| G4 | Volume (2) | AGAINST a decision bar at least 1.5 times the 1m range on 0.7 of the median volume or less | NB-E E5: -30 cents against a loud one, t -1.85, both periods |
| G5 | Calendar | Up, from 13:45 on the session before a scheduled FOMC statement day until 13:45 on the day | Round 3, 26 Nov: +6.9 / +34.6 / +17.8 bp, positive in every period |
- **Selection stated plainly:** every one of these was chosen because it leaned the right way somewhere, and for G3 and G4 part of that lean was seen on the gate period itself. That is why the gate is not the last word (see below).

## Build, gate and what is judged (as S1)
- **Build** (to 31 Dec 2023): a vote is kept if its own mean (vote times the next 60-minute move) is above zero there. Dropped otherwise; none is reversed.
- **Score** = the sum of the kept votes. Side = its sign; size = its absolute value.
- **Threshold, fixed on the build period:** the smallest size whose build-period mean at 60 minutes is at least 18 cents (twice the cost) on at least 300 moments. If no size qualifies, there is no threshold and that is reported.
- **Gate** (2 Jan 2024 to 19 Nov 2025; its SECOND use for a scorecard, so a pass here is weaker than it looks). **S2 passes step 1 if both hold:** (1) the high group (the largest size L with at least 300 gate moments on 60 days) minus size 1 is above zero with a day-clustered t of at least 2; (2) the means do not fall as the size rises.
- **Reported beside it:** at the threshold: the gate-period mean, its t against the 9-cent cost, and trades a day with one position at a time (a new trade only after 60 minutes); each vote's own lean in both periods; how the votes move together.

## What I expect, said before the run
- **A pass is unlikely: about one chance in five.** The new votes' own leans are a few cents at most; S1's step was +8.9 cents with an error near 10.
- **Could a pass reach the goal?** Only if the threshold comes out at three or more agreeing votes with a mean near 20 cents after cost AND that happens about once a day. With votes this sparse that is improbable; a more likely good outcome is a real but rare signal (a few trades a week).
- **If it passes:** the frozen scorecard is the candidate for the one read of the two reserved years (unused, since the tree failed its gate), on the owner's go. **If it does not:** the 5-minute additive line is closed on the written rule, and the write-up says which votes held on the gate.

## RESULT (2 Dec 2026, about 23:40 AEST): NO PASS by the written rule. Two votes agreeing is worth about 12 cents in both periods; it does not grow beyond two, and no threshold reaches 18 cents
Build 72,144 decisions on 1,002 days; gate 34,128 on 474 days. Cents, 60 minutes.

| Vote | Votes | Build (t) | Gate (t) | Kept |
|---|---|---|---|---|
| F1 hourly candle turn | 33.1% | +8.5 (2.3) | +4.3 (1.0) | yes |
| F3 solid candle through mid | 7.0% | +2.9 (0.5) | +3.0 (0.5) | yes |
| F4 short stretch, daily far side | 2.5% | +8.0 (0.8) | +21.5 (1.2) | yes |
| G1 VWAP reclaim | 6.1% | -1.7 (-0.2) | +18.2 (1.9) | no (build below zero) |
| G2 contraction-day breakout | 21.7% | +9.0 (1.8) | +9.3 (1.6) | yes |
| G3 with a heavy-volume candle | 17.0% | +0.8 (0.3) | +6.7 (2.1) | yes |
| G4 against a quiet wide bar | 0.2% | +34.5 (1.7; 132) | +6.4 (0.3; 56) | yes |
| G5 pre-FOMC | 3.1% | +2.3 (0.2) | -3.2 (-0.3) | yes |

Seven votes kept; they move almost independently (largest correlation 0.16).

| Agreeing votes (net) | Share of moments | Build (t; moments) | Gate (t; moments) |
|---|---|---|---|
| 1 | 44.4% | +6.7 (2.5; 28,270) | +5.7 (2.0; 13,019) |
| 2 | 9.3% | +12.3 (2.8; 5,959) | +12.2 (2.1; 2,590) |
| 3 | 1.1% | +3.3 (0.3; 699) | +13.5 (1.0; 308) |
| 4 or more | 0.06% | 36 moments | 16 moments |

- **Judged (gate): three or more against one = +6.3 cents, t 0.48.** NO PASS. The means do not fall on the gate, but the step from two to three is nil.
- **No threshold:** no size reaches a build-period mean of 18 cents on 300 moments. The best, two or more, is +11.5 on the build period and +12.2 on the gate: about 3 cents above the 9-cent cost.
- **What repeats, now in two scorecards with different votes:** one vote is worth about 6 cents and a second agreeing vote about 6 more, in both periods (S1: +4.4 then +13.3; S2: +5.7 then +12.2). The owner's additive idea is right in sign and in shape up to two votes.
- **Why it is not a trade:** two agreeing votes move SPY about 12 cents in an hour, which is under 2 hundredths of a percent. The earlier option work (round 1, 21 Nov) found that moves of 5 to 9 hundredths of a percent do not clear a same-day option's time decay and spread. Everything positive found at the 5-minute scale tonight is three to five times too small for an option, however many votes are added, because three independent votes agree in only 1% of moments.
- **A pattern across the votes, noted and not tested:** several effects are present only in recent years (the hourly turn: zero in 2019-2020, +18 cents from 2022; the VWAP reclaim: +0.3 / +1.9 / +5.5 bp by period and +18 cents on the gate; the plain 15-minute fade: 2025 only). That would fit a change in how the market trades within the day since same-day options grew in 2022. It is a hypothesis formed after seeing the numbers.
- **By the plan's rule the 5-minute additive line is closed.** The reserved years are not read for it.
