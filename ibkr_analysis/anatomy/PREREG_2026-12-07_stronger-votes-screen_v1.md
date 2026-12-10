# Stronger votes for the scorecard: a screen of the TA / trend measures already built (7 Dec 2026, written before any number)

Owner, 7 Dec 2026, after the 2017-2018 read: "we will have to look for stronger votes. we tested so many ta trend, time to use them".

**What is screened.** The 46 context measures and 12 one-minute measures the feature builder (`ag_a12_prep_train2_v1.py`, unchanged) already computes
at every 5-minute decision (09:45-15:40): Bollinger position on 15m / 30m / 1h / 4h / daily and the count of bigger charts stretched low / high;
slopes 1 / 5 / 15 / 30 min; RSI 15m / 1h / daily; MACD 15m / 1h; speed and acceleration; reversal-candle scores 1m / 15m / 1h; failed pushes;
mid-band holds; daily EMA stack 8/20/60/120/250; hourly average slope and price against it; the day's and the 4-hour push and tails; hourly turn;
NEW0 1h / 4h; distance to support / resistance; band width; VIX and its 5-day change; gap; and per 1-minute bar: body, wicks, body size, volume,
1-min and 100-min Bollinger position, RSI(6), MACD, price against VWAP and the 20-min average, range. Time of day is not a candidate. The eight
votes of the 2 Dec scorecard and its first 2+ signal are put through the same measure for comparison.

**States (no tuning).** A measure with more than 6 distinct values gets two states: HIGH = top third, LOW = bottom third, the cut-offs taken from
the 2022-2025 rows and used unchanged on the other periods. A measure with 6 or fewer values: HIGH = above zero, LOW = below zero.

**How a state is judged: as it would be traded.** One trade a day: the FIRST decision of the day at which the state holds; in at the close of the next
minute; out at the 15:55 close; SPY shares, in cents per $680 (the units of every earlier test). The figure is the EXCESS: the move minus the average
move from that same minute over all days of that period, so a state gets no credit for the market's own drift or for the time of day.

**Periods, each judged alone:** 10 Jan 2022 - 19 Nov 2025; 2 Jan 2019 - 22 Dec 2020; 3 Jan 2017 - 31 Dec 2018 (inputs rebuilt from the other
vendor's bars, `sfz/`). All three are seen years for the present scorecard; none has been looked at for these candidate states.

**Pass rule (fixed now).** A state PASSES as an up vote if its mean excess is above zero in each of the three periods, it has at least 40 trades in
each, and the pooled t is 3.3 or more (about 105 states are tried; 3.3 keeps the expected number of chance passes near 0.1). As a down vote: the
mirror. Pooled t between 2.5 and 3.3 with the same sign in all three periods is written LEAN: recorded, not used.

**What a pass is and is not.** A pass is a candidate vote that showed the same thing in three separate periods. It is still chosen on the past: a
new card built from passes is judged only on new days (paper recorder), and its option result is costed on real quotes before anyone calls it a
trade. No reserved day is read (`holdout_2021` guards). Expected: 0 to 3 passes; most single measures have failed before in this project.

Script `svs_train2_v1.py` (not reviewed: a screen; a card built from it is reviewed before it is frozen). Result `svs_result_v1.json`.

## RESULT of the single-measure screen (7 Dec 2026, `svs_result_v1.json`): 122 states tried, 0 PASS, 0 LEAN

The largest pooled t is -1.94 (needed 3.3; LEAN from 2.5). Nothing keeps one sign in all three periods with any strength.
- Trend measures pointing up (daily EMA stack bullish, hourly average rising, 30-min slope, hourly MACD, RSI 15-min high): the rest of the day was
  slightly WORSE than an average day in 2022-25 and 2019-20 (-8 to -58 cents) and slightly better in 2017-18 (+3 to +18). Chasing strength does not pay.
- The weak side (daily RSI low, EMA stack bearish) was better than average in 2022-25 and 2019-20 (+41 to +257 cents) and worse in 2017-18.
- The present card's first up signal, same measure, no gates: +24 / +30 / -8 cents over the average (pooled t 1.3). No single measure beats it.

## Addition, written before any number: ten confluence states (owner's standing view: confluence of trend + several TA + a pattern, not single indicators)

Same trade, same excess measure, same three periods, cut-offs as above (thirds from 2022-25). Building blocks:
- TREND (6): daily EMA stack, hourly average slope, price against hourly average, 30-min slope, MACD 1-hour, RSI 1-hour. Up = HIGH, down = LOW.
- BIG TREND (2): daily EMA stack and hourly average slope.
- DIP (4): 15-min Bollinger position, RSI 15-min, 100-min Bollinger position, price against VWAP, each LOW (for a down trade: HIGH = a rally).
- TRIGGER (4): 1-min reversal candle, 15-min reversal candle, hourly turn, holds the 1-min mid band, each in the trade's direction.

States (each also mirrored for down):
K1 trend aligned: 5 or 6 of TREND. K2 = K1 + any TRIGGER. K3 pullback in an uptrend: both BIG TREND + at least 2 DIP. K4 = K3 + any TRIGGER.
K5 dip with a trigger, no trend asked: at least 3 DIP + any TRIGGER. K6 washed out with a trigger: at least 2 bigger charts stretched low + any
TRIGGER. K7 trend day so far: at least 4 TREND + price against VWAP HIGH + day push HIGH. K8 = K7 + the card's up signal. K9 both BIG TREND + the
card's up signal. K10 at least 4 TREND + the card's up signal.

Pass rule: mean excess of one sign in all three periods, at least 30 trades in each, pooled t of 3.0 or more (20 states). LEAN: 2.3 to 3.0, recorded,
not used. Expected: 0 or 1 pass. Script `svs2_train2_v1.py`, result `svs2_result_v1.json`.

## RESULT of the confluence screen (7 Dec 2026, `svs2_result_v2.json`): 20 states, 0 PASS, 0 LEAN

`svs2_result_v1.json` is a bugged first run and is not used: it cut the daily EMA stack at its top value instead of at zero (the plan's rule for a
measure with 6 or fewer values), so no up state that needs the stack could hold. Fixed in one line, rerun as v2; the down side is unchanged.

- Trend aligned (5-6 of 6), with or without a trigger: -4 / -30 / +34 cents over the average day. Nothing.
- **Pullback in an uptrend** (with or without a trigger): -34 / -38 / +7, pooled t -2.1. Buying the intraday dip in an uptrend did worse than average.
- Dip + trigger, washed out + trigger: about zero, signs mixed.
- **The card's signal on a day that is already a trend day** (4+ trend measures, beyond VWAP, pushed from the open) is the only state with one sign in
  all three periods on both sides: up +17 / +12 / +27 cents (t 1.1), down +18 / +14 / +85 (t 1.3). Too weak for LEAN (2.3). Recorded only.

## Addition 2, written before any number: the same 58 measures as EVENTS (the moment a state turns on)

The first screen asked "is the measure high / low". TA is normally used at the turn: a cross, a flip, a re-entry. Event = the state holds at this
5-minute decision and did not hold at the decision 5 minutes earlier on the same day (the first decision of a day is never an event). One trade a
day at the first event; same in / out, same excess measure, same three periods, same cut-offs, same pass rule as the first screen (one sign in all
three periods, at least 40 trades in each, pooled t 3.3 or more; LEAN 2.5 to 3.3). Script `svs3_train2_v1.py`, result `svs3_result_v1.json`.
Expected: 0 to 2 passes.

## RESULT of the event screen (7 Dec 2026, `svs3_result_v1.json`): 109 events, 0 PASS, 0 LEAN

- Closest: **NEW0 1-hour turns high** (rises into its top third): +47 / +53 / +19 cents over the average day, one sign in all three periods, pooled
  t +2.42 on 109 / 65 / 65 trades. LEAN starts at 2.5, PASS at 3.3; with 109 events tried, one t of 2.4 is what chance alone gives.
- Three "turns weak" events also keep one sign in all three periods, as DOWN leans: daily Bollinger position falls into its low third (-61 / -90 / -48,
  t -2.0), RSI 1-hour turns low (-41 / -103 / -6, t -2.0), a bigger chart becomes stretched low (-26 / -39 / -10, t -2.0).
- Common thread of the four: a turn on the HOURLY scale tends to carry on for the rest of the day (momentum, not reversal). It is the same family as
  the card's own hourly-turn vote. None is strong enough to add as a vote.

## Whole screen: 251 states / combinations / events of the built TA and trend measures; none passes; the largest pooled t is 2.4

What this says: on SPY's own chart, at a 5-minute decision held to 15:55, none of the built measures tells the rest of the day's direction better than
the present card does (its first up signal: +24 / +30 / -8 cents over the average day). Trend-following states do slightly worse than an average day
in 2019-2025; dip-buying inside an uptrend does worse (t -2.1); the only repeated lean is hourly momentum carrying on. Part of the card's "right 56-62%
of the time" is the market's own upward drift: measured against the average move from the same minute its edge is about +25 cents, not +80.
Not reviewed (a screen). Every period used is a seen period.

## Addition 3, written before any number: card v2 = the five votes PLUS the high-score events (owner, 7 Dec: "add the high score ones")

The owner pointed out that none of the card's five votes clears the screen's bar alone either (scores 0.0 to 1.4; the whole card 1.3), so holding the
new events to 3.3 while keeping the old votes was inconsistent. He asked for the high-score ones to be added.

**Which.** Every event of the event screen with one sign in all three periods and a pooled score of 1.9 or more (fixed now, from the filed result):
- up vote: **NEW0 1-hour turns high** (+2.42);
- down votes: **RSI 1-hour turns low** (-2.04), **a bigger chart becomes stretched low** (-2.00), **daily Bollinger position turns low** (-1.96).

**How an event votes.** The vote is on from the decision at which the state turns on until the state stops holding (a state already on at the day's
first decision is not a turn and does not vote). One point each, like the five votes.

**Card v2.** Net count of the nine votes; signal when one side leads by 2 or more; side = the sign. Nothing else changes.

**Measured two ways, v1 beside v2, three periods (2022-25, 2019-20, 2017-18):**
1. As in the screen: the first 2+ signal of the day, no gates, in at the next minute's close, out at 15:55, cents a share over the average move from
   the same minute.
2. As traded: the reviewed trade chain (`sft_train2_v1.trades()`, its vote function extended in memory, no file changed), gates as for 2017-2018
   (at least 2 of A, C, D), shares after the 9-cent cost and over the average move.

**Reading (up side, the side we buy calls on).** v2 is CLEARLY BETTER if its excess is above v1's in each of the three periods on both measures
and its pooled score on measure 1 is 2.0 or more; BETTER IN PART if above v1 in each period on one measure; else NO CLEAR GAIN. Down side shown.
Expected: NO CLEAR GAIN 55%, BETTER IN PART 30%, CLEARLY BETTER 15% (one added up vote that fires on about one day in nine moves few signals).
Whatever the word: the votes were picked on these same three periods, so this is a build step; the judge is new days, and the call is costed on
real quotes only if v2 is at least BETTER IN PART. Script `svs4_train2_v1.py` (not reviewed), result `svs4_result_v1.json`.

## RESULT of addition 3 (7 Dec 2026, `svs4_result_v1.json`): card v2 is BETTER IN PART

Up side, cents a share over the average move from the same minute, 2022-25 / 2019-20 / 2017-18:
- **Measure 1, first signal of the day, no gates:** v1 +24 / +30 / -8 (score 1.3, right 55 / 55 / 53%); **v2 +48 / +53 / +3 (score 2.8, right
  59 / 56 / 53%)**. Above v1 in each period. Most of the gain is from the three DOWN votes cancelling weak up signals (up signals dropped on
  105 / 52 / 59 days, added on 32 / 10 / 9): do not buy when the hourly picture has just turned weak.
- **Measure 2, as traded (gates A, C, D):** v1 +88 / +89 / +41 (score 2.8, 147 / 82 / 71 trades, right 63 / 65 / 51%); v2 +95 / +82 / +55
  (score 2.8, 131 / 80 / 65 trades). Above v1 in two periods, below in one: the gates were already removing most of the same weak signals.
- Down side: measure 1 v2 slightly above v1 (score 1.7 against 1.2); measure 2 v2 below v1 (2.3 against 2.8).

**Correction of an earlier statement.** "The card's up signal is only about +25 cents over the average day" is true of the UNGATED first signal. The
card as traded (with the gates) is +88 / +89 / +41 cents over the average day in the three periods (pooled score 2.8 on 300 trades). The gates were
chosen on 2022-25 only, so 2019-20 and 2017-18 are outside their selection.

## Addition 4, written before any number: card v2's up trades as single SPY calls, beside v1

As addition 3 says (v2 is at least BETTER IN PART). The up trades of measure 2 (gates A, C, D) of v1 and v2, priced as the SPY in-the-money call ($2
in) and the at-the-money call with the reviewed fills (`sfy_train2_v1.one`), on the SPY same-day quote days of 2022-2023, 2019-2020 and 2017-2018
(half days dropped). Reading: v2's call is BETTER if its in-the-money mean is above v1's in each of the three periods; else NO GAIN ON THE CALL.
Expected: NO GAIN (70%): nine trades in ten are the same trade. Script `svs5_train2_v1.py`, result `svs5_result_v1.json`.

## RESULT of addition 4 (7 Dec 2026, `svs5_result_v1.json`): NO GAIN ON THE CALL

SPY in-the-money call ($2 in), up trades with gates A, C, D, v1 against v2:
- 2022-2023: v1 +15.5% on 62 trades; v2 +17.5% on 55 (at the money +18.5% / +21.4%).
- 2019-2020: v1 +6.1% on 46; v2 +4.5% on 48.
- 2017-2018: v1 -4.4% on 32; v2 +0.3% on 29.
Above v1 in two periods, below in one: not the written "better". 121 of the priced trades are the same trade in both cards. The trades v2 removes
were losers in all three periods (-14.5% / -8.2% / -14.6% on 10 / 3 / 7 trades); the trades it adds were mixed (-46.9% / -18.8% / +11.4% on 3 / 5 / 4).

**Where the card stands after today.** In shares the card as traded beats the average day in all three periods (+88 / +89 / +41 cents, v2
+95 / +82 / +55): the direction is real and small, about 0.12% of the index a trade. The call turns that into money only when days are large
(2022-2023). Extra votes from SPY's own chart do not change that: the nine-vote card trades nine in ten of the same trades.

## Addition 5, written before any number: score-weighted card and a higher bar (owner, 7 Dec: "i think this is good practice maybe we try for 6
points to clear for a trade to be initiated")

**Weights = each vote's own filed score, one decimal** (state screen for the five original votes, event screen for the four added ones).
Up points: hourly turn 0.3, solid candle 0.0, push from the far side of the daily band 1.4, quiet-day breakout 1.1, heavy-volume candle 0.4, NEW0
1-hour turns high 2.4. Down points: hourly turn 0.2, solid candle 0.1, push 0.4, quiet-day breakout 1.3, heavy-volume candle 0.4, RSI 1-hour turns
low 2.0, a bigger chart turns stretched low 2.0, daily Bollinger turns low 2.0. Net = up points minus down points at each 5-minute decision.

**The bar.** With these votes the up side can reach 5.6 points at most (every up vote on at once), so 6 cannot be reached on the side we trade. The
owner's idea is therefore tested as a ladder: an up trade at the first decision of the day with net of at least 1, 2, 3, 4 and 5 points. If asking
for more points is good practice, the result per trade should rise up the ladder.

**Measured** as before in the three periods: (1) first signal, no gates, cents over the average day; (2) as traded with gates A, C, D (reviewed
chain, votes scaled in memory), shares over the average day and after the 9-cent cost; (3) the gated up trades as the SPY in-the-money call on the
quote days (reviewed fills). **Reading:** A HIGHER BAR HELPS if the excess of measure 2 rises from 2 to 3 to 4 points in each of the three periods;
HELPS IN PART if it rises from 2 to 3 in each; else NO STEADY GAIN. Rungs with fewer than 15 trades in a period are shown and not judged.
**Caution written first:** the weights come from these same days, so every rung looks better here than it will on new days; the ladder shows the
shape, not the size. Expected: trades fall fast up the ladder (few at 4+); HELPS IN PART 40%, NO STEADY GAIN 45%. Script `svs6_train2_v1.py`
(not reviewed), result `svs6_result_v1.json`.

## RESULT of addition 5 (7 Dec 2026, `svs6_result_v1.json`): NO STEADY GAIN from a higher bar; the 2-point rung is the best

The most points ever reached on the up side is 5.3 in each period: a 6-point bar would never trade. The ladder, up trades with gates A, C, D,
cents a share over the average day, 2022-25 / 2019-20 / 2017-18 (trades in brackets):
- **1 point:** -0 / +78 / +66 (139 / 73 / 48). Pooled +34, score 1.1. Call +7.2% / +5.8% / +2.5%.
- **2 points:** **+134 / +112 / +90 (38 / 38 / 19), right 76 / 58 / 74%. Pooled +116, score 3.5.** Call +26.6% / +11.9% / +2.0% (20 / 23 / 9 trades).
- **3 points:** +68 / +67 / +101 (23 / 27 / 16). Pooled +76, score 2.7. Call -1.3% / +14.3% / +9.0% (13 / 17 / 6).
- **4 points:** -46 / +1 / +102 (9 / 11 / 8; too few to judge). Pooled +15. Call -38.8% / -12.8% / none.
- **5 points:** 3 trades in all.

**Why more points is not better.** To get past 3 points the NEW0 hourly turn has to coincide with the push to the top of the short bands and a
breakout: by then the move has already been made. The extra points mark a later, more stretched entry, not a surer one.

**The 2-point weighted card against the equal-point card v2 (same gates):** shares +134 / +112 / +90 against +95 / +82 / +55; call +26.6% / +11.9% /
+2.0% against +17.5% / +4.5% / +0.3%; on a third of the trades (95 against 276). It is the first form today whose call is above zero in all three
periods. **Caution, as written before the run:** the weights are these same days' scores and 2 points is the best of five rungs, so this is the most
fitted figure of the day; 9 to 23 priced calls a period cannot carry it. In effect the 2-point weighted card is "the NEW0 hourly turn, or the push +
the breakout, with the gates".

## Addition 6, written before any number: one more rung at 2.5 points (owner, 8 Dec: "2.5?")

Same weighted card, same measures, bar = 2.5 points. At 2.5 the NEW0 hourly turn (2.4) no longer trades alone: it needs one more vote, or the push
(1.4) with the quiet-day breakout (1.1). Shown beside the 2- and 3-point rungs; no new reading rule. It is a sixth rung looked at on the same days,
so it adds to the fitting caution rather than removing it. Script `svs7_train2_v1.py`, result `svs7_result_v1.json`.

## RESULT of addition 6 (8 Dec 2026, `svs7_result_v1.json`): 2.5 points is about the same as 2 points

Up trades, 2022-25 / 2019-20 / 2017-18:
- With gates A, C, D, cents over the average day: 2.5 points +105 / +112 / +92 (40 / 38 / 18 trades, right 70 / 58 / 67%), pooled +105, score 3.3.
  2 points was +134 / +112 / +90 (38 / 38 / 19), pooled +116, score 3.5.
- Call: 2.5 points +19.5% / +12.5% / +8.2% (21 / 24 / 7 trades). 2 points was +26.6% / +11.9% / +2.0% (20 / 23 / 9).
- No gates: 2.5 points +78 / +77 / +31 (105 / 67 / 62 trades); 2 points +61 / +58 / +18 (147 / 84 / 86). The higher bar is cleaner before the gates.
The two rungs differ by less than their noise; most trades are the same trade. Anything from 2 to 2.5 is one card.

## Addition 7, written before any number: the card traded EVERY HOUR (owner, 8 Dec: "so why not do hourly")

**Trade.** Five decisions a day, five minutes after each full hour of the session: 10:35, 11:35, 12:35, 13:35, 14:35. In at the close of the next
minute, out 60 minutes later. Holds do not overlap; up to five trades a day. SPY shares, cents per $680, cost 9 cents a trade.
**Measure.** The move over the 60 minutes minus the average 60-minute move from that same decision time in that period. Trades of one day are not
independent, so every score is computed with the day as the unit.
**Step 1, scores.** Each of the nine votes, up side and down side, scored on the hourly trade (the vote is on at the decision). Hourly weights =
these scores, one decimal, negative scores = 0.
**Step 2, a new screen at the hourly hold.** The 58 measures as states (HIGH / LOW, cut-offs from the 2022-25 hourly rows) and as hourly turns (on
now, off at the decision an hour earlier). Pass as before: one sign in all three periods, 40 trades in each, pooled score 3.3; LEAN from 2.5.
**Step 3, the hourly card.** Net hourly points at each decision; an up trade when the net reaches the bar. Ladder 1, 1.5, 2, 2.5, 3, 4, shown with
and without a day filter known at the decision (price above the open and above VWAP).
**Reading.** HOURLY WINS if, at the 2.5-point bar with the day filter, the money a year after cost (cents a share a year) is above the hold-to-close
card's (2.5 points, gates: 1,097 / 2,286 / 646 in 2022-25 / 2019-20 / 2017-18) in each of the three periods. Else HOLD-TO-CLOSE STAYS; the ladder is
shown either way. **Caution:** weights and bars again come from the same days. **Expected:** HOLD-TO-CLOSE STAYS 70% (the filed one-hour hold of
the old card made +16 / +43 cents against +46 / +63 to the close; an hour's typical move is small against a 9-cent cost). As an option the hourly
trade also pays the spread up to five times a day; not costed here. Script `svs8_train2_v1.py` (not reviewed), result `svs8_result_v1.json`.

### RESULT of addition 7 (8 Dec ~01:45 AEST; one run, `svs8_result_v1.json`, script not reviewed): HOLD-TO-CLOSE STAYS

Hourly rows 4,850 / 2,495 / 2,506 (2022-25 / 2019-20 / 2017-18). Typical one-hour move 95 / 85 / 57 cents per $680.

**Step 1, the nine votes on a one-hour hold (score, day as the unit; mean over the slot's average, cents; trades).**
- NEW0 1-hour turns high (up): **+3.30**; +22 / +20 / +9; 248 / 173 / 149.
- RSI 1-hour turns low (down): **+3.27**; +22 / +56 / -4; 630 / 290 / 329 (wrong sign in 2017-18).
- Short stretch, daily far side (up): +2.98; +84 / +130 / +68; only 40 / 13 / 12 trades.
- Contraction-day breakout: up +2.57 (+9 / +18 / +15; 501 / 280 / 192); down +1.81.
- Daily Bollinger turns low (down): +1.95; +28 / +43 / +12. Bigger chart turns stretched low (down): +1.47.
- Solid candle through mid: up +1.37, down -0.22. Hourly candle turn: up +1.15, down +0.71. Heavy-volume candle: up +0.46, down -0.81.
- Hourly weights = these scores (negative = 0).

**Step 2, the 58 measures as hourly states and hourly turns:** 197 tried, 0 PASS, 0 LEAN. Closest: 30-minute slope turns HIGH +2.08
(+19 / +13 / +11 cents). Nothing new clears the bar at the hourly hold either.

**Step 3, the hourly card, up trades, after the 9-cent cost (per trade; trades a year; money a year in cents a share).**
- Bar 2.5 with the day filter (the judged rung): 2022-25 +7.1c, 125 a year, right 62%, **881** a year; 2019-20 +3.1c, 152 a year, right 50%,
  **464**; 2017-18 +3.2c, 103 a year, right 60%, **326**. Hold-to-close card: **1,097 / 2,286 / 646**. Below it in all three periods.
- Bar 2.5 without the filter: 882 / 2,110 / 757 (still below in two of three).
- Bar 3, no filter: +14.1c (78 a year, right 67%, 1,096) / +9.6c (903) / +9.1c (785).
- Bar 4, no filter: +24.1c (22 a year, right 71%, 536) / +43.2c (1,514) / +16.7c (520).
- Bar 1, no filter: 1,321 / 4,722 / **-1,501** (2017-18 loses: the cost eats a 5-cent edge on 297 trades a year).
- The day filter (above the open and above VWAP) helps in 2022-25 only; it cuts 2019-20 from 2,110 to 464.

**Why (mechanism).** The direction shows on the hour as well: the card is right 60-70% of hours in 2022-25 and 2017-18. But an hour's typical move
is 57-95 cents, so the edge per trade is 3-25 cents before it meets a 9-cent cost; to the close the same signal has 300+ minutes of drift to
collect and pays the cost once. More trades do not make it up: money a year is below the hold-to-close card at the judged rung in every period.
As a bought option the hourly form is worse again: the spread is paid up to five times a day and an hour of a same-day option's time value is
spent each time (not costed here). Where hourly did best: the high bars (3-4 points), few trades, mostly the push vote and the NEW0 turn together.
**Caution:** the hourly weights and bars are again chosen on the same days. **Prediction (HOLD-TO-CLOSE STAYS 70%): held.**

## Addition 8, written before any number: the hourly card as a real SPY call (owner, 8 Dec: "maybe 3 point on hour")

**Why.** The result of addition 7 said the hourly trade "would be worse as an option" without pricing it. At 3 points the hourly card trades
78 / 94 / 86 times a year and is +14 / +10 / +9 cents a trade in shares, so it is priced here on real quotes.
**Trades.** The hourly card of addition 7 exactly as filed: decisions 10:35 .. 14:35, hourly weights read from `svs8_result_v1.json`, an up trade
when the net reaches the bar. Bars 2.5, 3 and 4, with and without the day filter. Days with a SPY same-day option file (2022-23, 2019-20,
2017-18 as in addition 4), half days out.
**Option.** One SPY same-day call per trade, the strike 2 in the money (ITM, the main figure) and at the money (ATM, shown): bought at the first
valid ask in the minutes t+1 .. t+3, sold at the bid of the first quote in t+61 .. t+64 (a bid of zero or less = $0), $1.30 a contract round trip.
A missing exit quote is left out of the main figure and costed at $0 beside it. Return = % of the price paid. Trades of one day are not
independent: scores use the day as the unit.
**Reading (judged rung: 3 points, no day filter, ITM call).** HOURLY CALL PAYS if the mean return per trade is above zero in each of the three
periods (at least 20 priced trades each); else DOES NOT PAY. Shown beside it: the sum of returns a year (per 252 quote days) against the
hold-to-close card's call at 2.5 points (21 / 24 / 7 trades at +19.5% / +12.5% / +8.2%), by entry hour and by year.
**Caution:** weights and bars come from the same days; the pricing function is new and not reviewed (it is the reviewed fill rule with the exit
moved from 15:55 to t+61). **Expected:** PAYS in all three 35%. Arithmetic: a 14-23 cent edge per $680 is about 9-15 cents of SPY at $450 and
5-9 cents at $260; times a delta near 0.75 that is $4-11 a contract before a $1-3 spread and $1.30 commission, on a call costing $250-350.
Script `svs9_train2_v1.py`, result `svs9_result_v1.json`.

### RESULT of addition 8 (8 Dec ~02:30 AEST; one run, `svs9_result_v1.json`, pricing function not reviewed): HOURLY CALL PAYS by the written rule, and it is thin

Quote days 412 / 306 / 248 (2022-23 / 2019-20 / 2017-18). Every trade found its strike, entry and exit quote (no misses). ITM call costs about
$210-235, spread about 2% of the price.

**Judged rung, 3 points, no day filter, ITM call, per trade after the spread and $1.30:**
- 2022-23: **+1.5%** (143 trades, 88 a year, win 61%, median +4.5%, score 0.6), +$3.3 a contract, $292 a contract a year.
- 2019-20: **+1.3%** (111 trades, 91 a year, win 50%, median -0.5%, score 0.7), +$3.9, $357 a year.
- 2017-18: **+1.5%** (78 trades, 79 a year, win 56%, median +1.9%, score 0.8), +$3.8, $304 a year.
- Above zero in each period = PAYS as written. Pooled about +1.4% on 332 trades; no single period has a score near 2, so this is a small plus,
  not a proven one. Prediction (PAYS 35%) was too low; the size is what the arithmetic said ($3-4 a contract).

**The rest of the ladder (ITM call, % a trade).**
- 2.5 points: -0.6 / +1.6 / -0.1 (277 / 193 / 121 trades). Not enough edge to pay the spread.
- 4 points: +2.5 / +8.0 / +4.2 (49 / 41 / 24 trades; 30 / 34 / 24 a year).
- The day filter does not help the call at any bar (3 points: +1.1 / +1.3 / -0.1). ATM call at 3 points: +0.5 / -3.8 / -2.3 (worse than ITM).
- Sum of returns a year (% of one stake): hourly 3 points 128 / 122 / 117; hold-to-close call at 2.5 points 250 / 247 / 58.

**Where it wins and loses (3 points).**
- SPY up over the hour (102 / 66 / 52 trades): call +16% / +16% / +11%. SPY down (41 / 45 / 26): -35% / -20% / -18%. A wrong hour costs
  about twice what a right hour pays, so being right 60-67% of the time leaves only 1-2%.
- By entry hour: 14:35 is the worst in two periods (-4.1% and -4.4%; +5.1% in 2019-20): the last hour's time value burns fastest. 10:35-13:35 are
  positive in 2022-23 and 2017-18, mixed in 2019-20.
- By year: 2022 -0.5, 2023 +2.8, 2019 -3.2, 2020 +6.0, 2017 +1.2, 2018 +1.7.
**Caution:** weights and bars were chosen on these same days; a 1.4% edge is inside what that choice alone could produce. New days are the judge.

### Description after addition 8 (owner: "Overlap with v1?"; `svs9_overlap_diag_train2_v1.py`, `svs9_overlap_diag_v1.json`; no verdict)

Hourly 3-point up trades against card v1's gated up trades (five equal votes, hold to close), 2022-25 / 2019-20 / 2017-18.
- Days: hourly 169 / 88 / 81; card v1 147 / 82 / 71; both 71 / 43 / 31 (about half of each).
- Hourly trades on a card-v1 day: 108 of 301 / 94 of 186 / 70 of 171; of those, at or after card v1's entry: 108 / 93 / 68 (nearly all).
- Hourly call on card-v1 days against other days: -0.6% vs +2.8% / +3.4% vs -0.4% / +1.7% vs +1.4% (no steady difference).
- Card v1 in shares after cost, on days the hourly card later reaches 3 points against days it does not: +169 vs +16 / +172 vs +31 / +118 vs -60
  cents (71 vs 76 / 43 vs 39 / 31 vs 40 trades). **This split uses hindsight**: the hourly signal comes after card v1's entry and fires because
  the price kept rising. It is not a filter; it says card v1's money is made on the days the move carries on.

### Description: overlap of the hourly 3-point trades with Trading Model V1 (owner: "Trading midel v1"; `svs9_overlap_modelv1_diag_train2_v1.py`; no verdict)

Model V1 buys a call at 16:01 on its signal day and sells in the next session; the hourly card trades 10:35-15:36. Signal days from `~/dipq/plan.json`
(F1, SPY), `setup1_call_result_v1.json` (2022-25 only) and `ecr_result_v1.json`. Windows: 2 May 2022 - 18 Nov 2025 / 2019-20 / 2017-18.
- Model V1 signal days 91 / 41 / 33; hourly-card days 152 / 88 / 81.
- Hourly card traded earlier on a signal day: 8 / 2 / 0 days. Those hourly trades lost (-197 / -66 cents a share): the day ended as a sell-off.
  Not avoidable: the signal is known only at the close.
- Hourly card traded in the next session, while Model V1's call is held: 7 / 5 / 3 days (7 / 9 / 3 trades; +18 / +21 / +52 cents).
- Hourly trades on days Model V1 is not involved at all: 259 of 274 (95%) / 176 of 186 (95%) / 168 of 171 (98%).
- They are different trades on different days: Model V1 buys dips overnight, the hourly card buys rising hours.

## Addition 9, written before any number: the hourly card's FIRST signal of the day, held to the close (owner, 8 Dec: "Back to hourly scorecard")

**Why.** Addition 8: the hourly call is right 60-67% of hours but a wrong hour costs twice a right one, and an hour is short against the spread.
The hindsight split after addition 8 says the money is on days the move carries on. So: one entry, more room.
**Trade.** The hourly card exactly as filed (weights of `svs8_result_v1.json`, decisions 10:35 .. 14:35). The first decision of the day whose net
reaches the bar is the day's only trade: SPY same-day call bought at the first valid ask in t+1 .. t+3, sold at the 15:55-15:58 bid (the reviewed
`sfy_train2_v1.one`: ITM = strike 2 in the money, the main figure; ATM shown), $1.30 round trip. Bars 2.5, 3, 4. Half days out. Shares shown
beside it (in at the next minute's close, out 15:55, 9 cents).
**Reading (3 points, ITM call).** FIRST-SIGNAL-TO-CLOSE IS BETTER if the mean return per trade is above zero in each of the three periods (at
least 20 priced trades each) AND the sum of returns a year is above the 60-minute form's (128 / 122 / 117 % of one stake) in each. Else NOT
BETTER. Shown: by entry hour, by year, against the hold-to-close card at 2.5 points (250 / 247 / 58).
**Caution:** same days as the weights. **Expected:** BETTER in all three 30%; about half the trades of the 60-minute form (one a day), so it needs
about +3% a trade to match it. Script `svs10_train2_v1.py` (not reviewed; the pricing function is the reviewed one), result `svs10_result_v1.json`.

### RESULT of addition 9 (8 Dec ~03:15 AEST; one run, `svs10_result_v1.json`, script not reviewed): NOT BETTER

**3 points, the first hourly signal of the day, ITM call held to 15:55 (2022-23 / 2019-20 / 2017-18):** -0.3% / -0.4% / +1.9% a trade on
77 / 50 / 36 trades (47 / 41 / 37 a year); sum of returns a year -15 / -16 / +71 against the 60-minute form's 128 / 122 / 117. ATM call
-8.1% / -24.0% / +11.0%. Bar 2.5: -1.7 / +4.4 / +1.6. Bar 4: -1.6 / +8.5 / -4.2 (32 / 22 / 15 trades). Prediction (BETTER 30%): held as NOT BETTER.

**Why (mechanism).**
- The direction is right: SPY is higher at the close on 64% / 62% / 67% of these days, shares after cost +12 / +52 / +46 cents.
- The call does not keep it. SPY up to the close: call +36% / +18% / +20%. SPY down: -64% / -30% / -35%. The loss on a wrong day is still
  about 1.7 times the gain on a right day; holding longer scaled both sides up and left the ratio where it was.
- In 2019-20 SPY was up on 62% of the days but the call won on only 40%: on small up days the time value and the spread are more than the gain.
- In 2022-23 the hourly signal's edge is in the hour after it (+20 cents over the average hour), not in the rest of the day (+12 cents over the
  average to the close). The hourly weights were scored on a one-hour hold and that is what they find.
- By entry hour and by year nothing is steady (cells of 6-18 trades).
So the 60-minute hold stays the form for the hourly card.

## Addition 10, written before any number: the 60-minute hourly call by the prior day's VIX

**Why.** Filed earlier for the hold-to-close card: prior-day VIX is the only measure that ranks the size of the move, and its calls lost under
VIX 15 in every period. The hourly call pays a fixed cost each trade (spread, commission, an hour of time value: about 5% of the price), so it
should need hours that move enough. Same band rule, no new cut-off.
**What.** The priced trades of addition 8 (`svs9_trades_*_v1.csv`, ITM call, 60-minute hold), split by the last VIX close before the trade day
(`~/mm/oos/VIX_yahoo_daily.csv`, as `sfz_train2_v1.py`): under 15 / 15 to 20 / 20 and over. Bars 2.5, 3, 4.
**Reading (3 points).** VIX SPLIT HOLDS if, in each period with at least 20 trades on both sides, the mean at VIX 15 and over is above the mean
under 15, and the mean at 15 and over is above zero in every period. Else DOES NOT HOLD. **Expected:** HOLDS 55%.
Script `svs11_train2_v1.py` (description on trades already priced; not reviewed), result `svs11_result_v1.json`.

### RESULT of addition 10 (8 Dec ~03:30 AEST; `svs11_result_v1.json`, not reviewed): DOES NOT HOLD

3 points, ITM call, 60-minute hold, by the prior day's VIX close (2022-23 / 2019-20 / 2017-18):
- Under 15: **+3.6%** (42 trades) / +0.2% (38) / +1.0% (54).
- 15 and over: **+0.6%** (101) / +1.9% (73) / +2.6% (24). Above zero in each period, but 2022-23 is the wrong way round.
- Inside 15 and over there is no order either: 2019-20 has -8.3% at 15-20 (21 trades) and +6.1% at 20 and over (52); 2022-23 has +2.1% and -0.4%.
- The typical hour does move more with VIX (33-54 cents under 15, 98-237 cents at 20 and over), but the card is not more often right there
  (2022-23: SPY up 69% of hours under 15, 72% above), and the call costs more when VIX is high, so the bigger move is already paid for.
The hourly call is not a high-VIX trade; the band that sorted the hold-to-close card does not sort it. Prediction (HOLDS 55%): wrong.

**Clock correction (7 Dec 2026, 22:25 AEST).** The time labels on additions 5-10 ("8 Dec ~01:15 ... ~03:30 AEST", "owner, 8 Dec") were written
without checking the clock and are wrong. The git commit times are the record: additions 7-10 were written and run on 7 Dec 2026 between 21:39
and 22:05 AEST, each rule committed before its run. Nothing else changes.

### Independent code review of additions 3, 7, 8 (7 Dec 2026, evening AEST; reviewer read-only, own recomputation): no blocking finding
- Checked and reproduced: timing (decision on the bar ending at t, entry close of t+1, exit close of t+61; option stamps line up with the bar
  closes), the added votes (independent loop, 0 differing rows), net points, the scores, the card rungs, and all 591 option trades repriced from
  the raw quote files (differences 0.0).
- **Finding 1 (matters).** The 3-point bar sits on the one-decimal rounding: the short-stretch vote alone (score 2.98 -> 3.0) and hourly turn +
  solid candle + heavy volume (1.1 + 1.4 + 0.5) trade only because of it. Calls without those trades: 2022-23 +0.64% on 130 (filed +1.47% on
  143; the 13 dropped trades averaged +9.8%), 2019-20 +1.18% (one trade), 2017-18 unchanged. Shares 2022-25 +8.7c against +14.1c (money a year
  about 631 against 1,096); 2019-20 +11.1c; 2017-18 +9.3c. The written reading (HOURLY CALL PAYS) holds either way; the 2022-23 figure is thinner.
- Finding 2 (small). Addition 7's shares rows include 13:00-close days, where later decisions were held on after-hours prints (8 / 0 / 2 rows
  at 3 points). The call test excluded those days.
- Finding 3 (small). Bars of 3-7 Jan 2022 were read as look-back (inherited bound). They change the contraction-day vote's score from 2.79 to
  2.57 (down 1.91 to 1.81) and two rows at 2.5 points; the 3-point rung is identical either way.
- Notes: the quote files' strike range follows the day's final high and low (no code uses it; no trade was lost to it); the three best days of
  each period sum to 206 / 211 / 153 points against period totals of 210 / 148 / 115; before spread and fee the call is +4.6 / +4.1 / +5.3%.

## Description (7 Dec 2026, after the freeze): trading days a year, Model V1 and the two cards

Owner's question: how many trading days a year do the daily and hourly cards add to Trading Model V1, and what is the total. Description only, no verdict,
nothing chosen from it. Script `svs12_days_diag_train2_v1.py`, result `svs12_days_diag_v1.json`. A trading day = a day a new trade is opened. Model V1 =
union of F1 (`~/dipq/plan.json`, SPY), setup 1 (`setup1_call_result_v1.json`, list covers Nov 2022 - Sep 2025 only) and the exhaustion close
(`ecr_result_v1.json`). Periods: 2 May 2022 - 18 Nov 2025 / 2019-20 / 2017-18. Days a year:

- Model V1 alone: 25.7 / 20.7 / 16.6 (the two earlier periods lack the setup 1 list, so they are low).
- Daily card, weighted 2.5 points, hold to close: 10.2 / 19.2 / 9.0 days, all new (0 on a V1 signal day). V1 + daily = 35.9 / 39.9 / 25.6.
- Daily card, five equal votes (v1): 39.0 / 41.4 / 35.6 days, new 36.7 / 39.9 / 34.1. V1 + daily = 62.4 / 60.6 / 50.7.
- Hourly card, 3 points: 42.9 / 44.4 / 40.7 days (77.4 / 93.9 / 85.8 trades), new 40.7 / 43.4 / 40.7. V1 + hourly = 66.4 / 64.1 / 57.2.
- V1 + weighted daily + hourly: 68.1 / 66.7 / 57.2. V1 + five-vote daily + hourly: 85.6 / 82.3 / 75.8.
- Daily and hourly card on the same day: weighted 8.5 / 16.7 / 9.0 a year (most of the weighted card's days); five-vote 18.9 / 21.7 / 15.6.

Reading: the hourly card is what adds days (about 41 a year beyond Model V1). The weighted daily card adds about 10-19 on its own but nearly all of
those are days the hourly card trades too, so on top of V1 + hourly it adds about 2. Days counted are not money: see additions 7-8 for what the trades paid.
