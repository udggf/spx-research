# The frozen tree, opened up: its rules in plain words, for inspection line by line

**Written:** Claude, 2 Dec 2026, about 20:10 AEST. **Owner:** "take out all the trades that the frozen tree has conducted ... formulate the rules that frozen tree is taking, and we inspect them line by line ... to help us understand the right rules. Then we'll test them if they actually work, which I think it may not work under certain circumstances."
**What this is:** a description. Script `tree_open_train2_v1.py`, numbers in `tree_open_results_v1.json`. It designs nothing and changes no book. Everything in sections 3 and 4 is after the fact on data already spent, so it says where to look, not what works.
**The trades used:** 1,181 walk-forward trades from 2022 to April 2026 (capped at two a day, as scored in A16) and the 179 trades of the sealed months (no cap, no gap). 1,360 in all: 495 calls, 865 puts.

## 1. What the tree does, in one paragraph
**It chases short-term strength.** It buys a call when price is already high in its 5-minute band, above its 1-minute middle line, with the 5-minute RSI high; it buys a put in the mirror case. In 1,336 of 1,360 trades (98%) it entered INTO a 5-minute stretch in the trade's direction. It then takes a quick profit at about one 15-minute range and leaves a wider stop. It is a "the push continues for a few more minutes" bet, sized up or down by how volatile the market has been.

**Against the owner's method this is nearly the opposite on entry:** his read R12 is "never enter into a stretch; wait for a pullback". The tree enters into the stretch almost every time.

## 2. The inputs it leans on (the lines to inspect)
Share = how much of the tree's decisions rest on the input. "High pushes to" = which side a high value moves it toward. The right-hand column is for the owner.

| # | Input | Share (calls / puts) | High value pushes to | Owner: makes sense? |
|---|---|---|---|---|
| 1 | Price against the 1-minute middle line | 11.3% / 8.5% | calls (the strongest push of all) | |
| 2 | Price against the 5-minute band | 9.3% / 10.9% | calls (second strongest) | |
| 3 | VIX, change over 5 days | 10.0% / 9.3% | calls, weakly | |
| 4 | VIX, prior day | 7.4% / 7.0% | almost no side: it sets how much it trades | |
| 5 | 5-minute band width against normal | 6.4% / 4.0% | puts, weakly | |
| 6 | Opening gap | 3.4% / 3.7% | calls (gap up -> calls) | |
| 7 | Time of day | 4.0% / 5.9% | early / late pattern | |
| 8 | Day's push from the open | 3.6% / 2.2% | calls (day up -> calls) | |
| 9 | 5-minute RSI | 0.9% / 4.5% | calls (high RSI -> calls, not a fade) | |
| 10 | 15-minute band position | 2.1% / 2.8% | calls | |
| 11 | 4-hour band position | 2.5% / 1.9% | calls | |
| 12 | 1-hour RSI | 1.1% / 2.9% | PUTS (high hourly RSI -> puts: a fade on the hour) | |
| 13 | Daily RSI | 2.5% / 1.4% | PUTS (a fade on the day) | |
| 14 | 1-minute RSI | 2.3% / 1.6% | calls | |
| 15 | 4-hour NEW0 | 2.1% / 1.6% | puts, weakly | |
| 16 | Daily EMA stack | 2.0% / 1.5% | puts, weakly | |
| 17 | Price against VWAP | 1.6% / 1.7% | no side | |
| 18 | Daily band position | 1.0% / 2.0% | calls | |

**By family:** where price sits in its bands 26%; volatility, VIX, gap and band width 26%; slopes, momentum, RSI, MACD 18%; levels (support, resistance, VWAP, middle lines) 13%; daily / 4-hour / 1-hour candle and trend 11%; time of day 5%; **candle and bar shape on 1 and 5 minutes 2%.**

**Three things to notice before going through the lines:**
- **It almost ignores candles.** The 1-minute and 5-minute body and wick inputs and the candle scores on 1m, 15m and 1h together carry 2% of its decisions. The owner's method leans on them heavily.
- **Short frames: with the move. Hour and day: against it.** It follows strength on 1 and 5 minutes, and leans the other way when the hourly or daily RSI is high. That is "buy the short-term push unless the bigger picture is overbought", which is close to how the owner describes a pullback entry, but entered late, into the push.
- **A quarter of it is about volatility, not direction.** VIX and its change decide when it trades more than which way.

## 3. What is present when it trades
- **Calls (495):** 5-minute RSI high (2.0 standard deviations above normal), price well above the 1-minute middle line (1.8) and high in the 5-minute and 15-minute bands (1.7), far from resistance above (1.8), 5-minute MACD up (1.4).
- **Puts (865):** the mirror: 5-minute RSI low (2.1), price low in the 5-minute band (1.9), below the 1-minute middle line (1.9), far from support below (1.5), a sharp 5-bar fall (1.5).
- It trades puts almost twice as often as calls.

## 4. Where its trades won and lost, by what was known at entry
Cents a trade. 25 buckets were looked at, so one or two will look good or bad by chance alone.

| Condition | Trades | Winners | Mean | Average winner / loser |
|---|---|---|---|---|
| All walk-forward 2022 - Apr 2026 | 1,181 | 64.5% | +11.2 | +103 / -156 |
| Sealed months May - Oct 2026 | 179 | 67.0% | +2.6 | +79 / -153 |
| Calls | 495 | 67.1% | +14.4 | +94 / -148 |
| Puts | 865 | 63.6% | +7.6 | +103 / -159 |
| 09:45 - 10:25 | 663 | 66.7% | +6.6 | +96 / -172 |
| 10:30 - 11:55 | 301 | 63.5% | +11.7 | +103 / -146 |
| 12:00 - 13:55 | 219 | 60.7% | +25.7 | +125 / -127 |
| 14:00 - 15:40 | 177 | 65.5% | +1.2 | +81 / -150 |
| Hour flat | 657 | 65.6% | +15.2 | +102 / -151 |
| With the hourly trend | 456 | 64.3% | +3.2 | +98 / -167 |
| Against the hourly trend | 247 | 64.0% | +9.3 | +96 / -144 |
| Daily EMA stack mixed | 161 | 60.2% | -0.7 | +133 / -204 |
| VIX in the top third (above about 19) | 453 | 65.3% | +22.4 | +149 / -217 |
| VIX in the middle third | 453 | 65.6% | +9.6 | +89 / -142 |
| VIX in the bottom third (under about 16) | 454 | 63.7% | -1.7 | +60 / -109 |
| Weakest third of its own scores | 454 | 62.6% | +0.2 | +71 / -119 |
| Middle third of its scores | 453 | 64.9% | +18.4 | +105 / -143 |
| Strongest third of its scores | 453 | 67.1% | +11.7 | +121 / -211 |

By year: 2022 +36.6 cents (202 trades), 2023 -1.5, 2024 +9.0, 2025 +3.7, 2026 +5.3. **Most of what it earned came from 2022.**

## 5. The warning this table carries: a circumstance that "explains" the losses did not hold on new data
The clearest pattern in the walk-forward years is VIX: it made +23.3 cents when VIX was high and -4.9 when VIX was low. A filter written from that would say "do not trade in calm markets".
**On the sealed months the pattern reversed:** low VIX +17.5 cents (65 trades, 77% winners), middle -5.9 (99), high -5.7 (15). That filter would have removed the tree's best trades on the only unseen data there was.
That is the owner's point in his own words ("it may not work under certain circumstances"), and it is also the limit of "minus the losses": the circumstances that held the losses in one period were not the ones in the next.

## 6. What this suggests for a next design (to be judged on new days only)
1. **The entry is the thing to rethink, not the stop.** Entering into the stretch with a near target and a far stop gives 65% winners and almost no money. The owner's entry (wait for the pullback, then a solid candle) was the part of his method with positive evidence (about +5 cents against random moments).
2. **Give it the candle and sequence reads in a form it can use.** It leans 2% on candles because they reach it as crude numbers; the catalogue's Batch B and C and the re-presentation work address that.
3. **Remove the cap on how bad a loss counts in training** (it was -150 cents; real losers reached -465).
4. **Do not build a filter from the buckets in section 4.** The VIX reversal shows why. A filter is only worth building from conditions that hold in every year separately, and it is judged on new days.

## 7. Corrections after Antigravity's audit (2 Dec 2026)
- **Section 2, "candle and bar shape on 1 and 5 minutes 2%":** that family wrongly included the hourly candle scores, which are 1.6 of the 1.8. The one-, five- and fifteen-minute candle inputs carry about 0.2%. Volume (0.3%) was counted under volatility.
- **Section 4's table pools two things that are not alike:** 1,181 trades made under the two-a-day cap by five different fold models, and 179 made with no cap and no gap by the saved model. The thirds of VIX, band width and score are cut on the pooled set, and the fold models' scores are on different scales, so the "score" rows and the "2026" row should not be relied on. Section 5 (the VIX reversal) splits the two periods and stands.
- The fuller list is section 9 of `TREE_AUTOPSY_2026-12-02_v1.md`.
