# How the owner reads SPY: trend, levels, candle story (v2, 5 Dec 2026)

Supersedes v1 (same date). Written from his own words and drawings on 5 Dec 2026, made precise enough to code. Where he gave a rule, it is quoted. Where a number is needed and he did not give one, a proposal is marked **[proposed]**: he can change it. His drawings: `research/owner_drawings_2026-12-05/` (4.png case 4, 5.png case 3, 6.png case 5, 7.png case 6, 8.png case 7, 9.png his Bollinger settings). Times are New York.

His own summary: "1. assess trend on each time frame first; 2. then look at the candle: is it recovery? continuation of the trend? undetermined, sideways?"

---

## 0. The order of the read

1. Start of day: background trend on 1h, 4h, daily.
2. During the day: trend type on 15m, 5m and 1m.
3. Levels: floors and ceilings the day has built (previous lows and highs that were tested).
4. Where price is now against those levels, and the candle story there: recovery, rejection, continuation or undetermined.
5. 1m and 5m side by side: which one is clearer, and is there a clear first sign on 1m.
6. Decide: call, put, or wait.
7. Manage: stop, exit, re-entry.

---

## 1. Start-of-day assessment (1h, 4h, daily)

- Done once before the open; 1h is looked at again if he plans to hold longer.
- What to note: the trend type on each (section 2), and the obvious levels from the last few days (prior day high, low and close; recent swing highs and lows). His look-back windows: 1h and 4h over 2 days or more, daily over about a week.
- This is background: it tells which way trades are more likely to work, not when to enter.

---

## 2. Trend type on a timeframe (up, down, sideways)

He draws zigzag lines through the swings "to understand what trend it is, sideways, up or down". These lines are only for the trend type, not levels.

**Swing points [proposed]:** a swing low is a candle whose low is lower than the lows of the 2 candles before and the 2 after; a swing high the mirror. (Only completed swings count: the newest 2 candles cannot be confirmed yet.)

**Trend type [proposed]:**
- **Up:** the last two swing lows rise, and the last swing high is above the one before (rising lows and highs).
- **Down:** the last two swing highs fall, and the last swing low is below the one before.
- **Sideways:** anything else, or swings that stay inside one range.
- One swing slightly out of line does not change the type ("the miss of 1 candle slightly is not an issue"); judge the overall picture.

**Example, case 5 (1 Feb 2022, 5m):** morning low about 447.3 near 10:00, then lows about 449.2 (late morning) and about 448.9 (early afternoon), all well above the morning low, with highs near 450.9 to 451.0: overall **up** ("trend isn't actually bad, it's going up").

---

## 3. Levels: how to draw a floor (and a ceiling)

The flat lines he draws are different from the trend lines: they "show you if it break previous lows, to suggest if there is a potential support or resistance there". Levels come from the day's own chart: "levels should not be fixed".

### 3.1 Drawing a floor, step by step
1. **Look back** over today's 5m candles (the whole day; on 1m, roughly the last hour or two) for lows that sit at about the same price.
2. **Same price** means within a tolerance that grows with how fast the market is moving **[proposed]: half the day's average 5m candle range so far**. Examples: case 4 average range $0.65, tolerance about ±$0.32; case 6 $0.37, about ±$0.18; case 7 $0.80, about ±$0.40.
3. **A test** of that price: price comes down to it, does not close clearly below it (a 5m close no lower than the level minus the tolerance), and "rebounds up the next candle usually or 2". No wick rule for a test.
4. **Two tests make a floor**, with some time between them **[proposed]: at least 3 five-minute candles, so the two touches are separate visits, not one stay**. "The more the test, the better."
5. **The floor is a zone, not one exact price** (owner: "could be a zone, dont have to be exact price"): from the lowest test low up to the highest test low (case 4: 381.04-381.20).
6. **The third visit:** "usually the third bounces". This is the trade (section 6).
7. **If the third visit does not hold** (a 5m close below the floor minus the tolerance): "it will be downtrend". The floor is broken: no call; the trend trade is a put.

### 3.2 Drawing a ceiling
The same, upside down: highs at about the same price, price comes up to it, does not close clearly above, and drops back within 1 or 2 candles. Two tests make a ceiling; the third visit usually rejects; a 5m close above it means the ceiling is broken (uptrend). Confirmation of a ceiling or a floor usually needs 2 tests (owner, 5 Dec). In case 3 the high zone 386.98-387.16 was tested several times between 10:42 and 10:47 before the failed retest at 11:19.

### 3.3 Worked examples
- **Case 4 (16 Dec 2022, floor that held, call at 14:45):** 5m lows 381.04 (12:55-13:00), 381.07 / 381.08 (13:00-13:10, then up to 381.41), 381.16 / 381.08 (13:25-13:35, then up to 381.69). Floor about **381.04-381.20**, tested twice with rebounds. Third visit 14:30-14:35, low 381.20 (inside the zone), next candle green to 381.55. Call. Result +35 bp in 15 minutes.
- **Case 7 (14 Jan 2025, 1m floor that broke, put at 14:50):** 1m lows 582.96 (14:02), 582.85 (14:14), 582.91 (14:31), 582.87-582.88 (14:47-14:48): a 1m floor about **582.85-582.96**, tested four times. At 14:50 the low was 582.79 and the close 582.84, under the floor, with the 5m trend turning down. Put. Result -62 bp in 15 minutes.
- **Case 3 (19 Sep 2022, ceiling at the day's high, put at 11:20):** day high 387.16 at 10:46. At 11:15-11:20 a 5m candle went back up to 387.06 (inside the tolerance) and closed far below its high; on 1m the 11:19 candle spiked to 387.06 and closed near its open, then 11:20 closed at its low. Put. Result -37.5 bp in 15 minutes.

---

## 4. The candle story at the level

"As long as the story or the meaning conveyed is same", not exact textbook shapes; one candle slightly off is fine.

### 4.1 The four verdicts
- **Recovery (turn up):** sellers push to a floor or below the previous low and fail. Cues: the low holds (no close below the level), the candle closes in its upper part, a long lower wick, the next 1 or 2 candles rise; a bullish engulfing or rebound candle; in an uptrend, a pullback that does not break the previous swing low (case 5: last 5m lows 449.81, 449.97, then 450.14, each higher).
- **Rejection (turn down):** buyers push to a ceiling or the day's high and fail. Cues: the candle gives back most of its push ("closed higher but lost most of the gain"; upper wick about **1.5 to 2 times the body**), then a solid candle the other way; a bearish engulfing; a dark cloud cover (opens at or above the previous close, closes into the lower part of the previous green body, then a red follow-through; "close" is enough: case 3 missed the middle of the body by 5 cents and still told the story).
- **Continuation:** the trend carries on: a solid candle in the trend's direction and the previous low (downtrend) or high (uptrend) broken, or a floor / ceiling broken (case 7).
- **Undetermined:** no clear story, small mixed candles, or 1m and 5m pointing opposite ways in a sideways market: wait.

### 4.2 How clear is the story [proposed]
Score each verdict by how many cues line up and how strongly: a level that was tested several times, a wick much longer than the body, a solid follow-through candle, an engulfing that covers more than one candle, big volume. A near miss still scores well if the meaning is there.

**Example, case 6 (9 Jan 2024, put at 14:15):** day high 474.93 at 13:06; later highs 474.67 (13:50-13:55) and 474.55 (14:10-14:15): a lower high under the top. The 14:10-14:15 candle opened 474.52 and closed 473.99, covering the bodies of the two green candles before it (474.30-474.52): a big bearish engulfing; 1m rolling over, last 1m candle closed "really bearishly". Rejection. Result -8 bp in 15 minutes, never more than 5 cents against.

---

## 5. 1m and 5m together

- Use them side by side: "5m should be used adjacent to 1m".
- **1m usually shows first:** "1m usually shows quicker than 5m"; the first sign is often a large 1m candle completing a dark-cloud-type rejection, or "a candle with different wick look".
- **A 1m sign against the 5m story is not noise:** "1m reversal happens before appearing as 1 green bar on 5m charts". A clear 1m reversal can be the turn itself.
- **Order of checking candle patterns: shortest timeframe first, then the longer ones** (owner, 5 Dec: "always check short one first and then higher timeframe, cause longer timeframes take time to show effect"): 1m, then 5m, then 15m. A pattern that has appeared on 1m may not show on 5m or 15m until those candles finish. (Trend type, section 2, is still read on every timeframe; this order is for the candle story.)
- **Go with the clearer one:** "look which one is clearer". If they contradict in a sideways market, "maybe have to wait".

### 5.1 What makes a 1m sign clear
His words: "consecutive candles, 2 or more, that attempt reversal by claiming the mid band (Bollinger); reaching a key EMA that was lost; or significant candle size compared to surrounding candles with big volumes".
- **Bollinger:** 20 periods, 2 standard deviations (his chart). Two or more consecutive candles closing back across the middle band in the new direction.
- **Key EMA / VWAP (agreed 5 Dec):** the 9 (his 8) and 20 EMA, and VWAP; on 5m also the 50. "Reclaimed" = closes back above (for a turn up) a line price had fallen below. His notes list an EMA stack 8/20/60/120/250.
- **Big candle, big volume [proposed]:** body at least about twice the average body of the last 20 candles; volume scored from 1.5 times (counts a little) to 2 times or more (counts fully) the average of the last 20 candles.
- The more of these together, the clearer the sign. (Measured on 3 Dec: his "fast break of the 1m middle band, then it holds" was followed by a real reversal 58-73% of the time against 24-31% without it.)

---

## 6. The decision

- **Uptrend + recovery from a pullback** (the pullback holds above the previous low): call (case 5).
- **Floor tested twice + recovery on the third visit:** call (case 4). Ceiling mirror: put.
- **Lower high under the day's top / ceiling + rejection:** put, even if the bigger trend has not turned yet (cases 3 and 6).
- **Floor broken on a later visit** (5m close below it), trend turning down: put (case 7). Ceiling broken: call.
- **Undetermined, or 1m and 5m contradicting in a sideways market:** wait.
- **Entry timing:** often while the 1m is still moving into the level ("1m still dropping but 5m a clear engulfing or rebound candle"), or on the first clear 1m sign.

---

## 7. Managing the trade

- **Stop:** a 5-minute close beyond the level (below the floor for a call, above the ceiling for a put).
- **Exit:** after about 15 minutes; earlier when a reversal shows, read the same way as an entry; or "I am going bullish but I hit a roof rather than floor, or I think there will be one, I may exit if it fails to break": at a ceiling, give it one 5-minute candle and get out if it closes back below (agreed 5 Dec). (His own record: trades held under 15 minutes made +$34.6k, longer holds lost $22.7k.)
- **Re-entry:** allowed. "Sometimes I sold emotionally because of risk aversion, but after the trend became apparent, or held, or broke, I went back in." His record: quick re-entries after a failed call were his best money (+$12.2k); a third call after two failed calls on the same day lost.
- **Updated 6 Dec:** no fixed time exit. Exits depend on whether the trade is in profit and on why it was entered; see the 6 Dec addenda and section 11.
- **Time of day:** no exclusions.

---

## 8. His blind reads (Blind Forty, result 15 minutes after the decision)

- Case 1, put: wrong (+16.0 bp).
- Case 2, call: right (+8.9 bp).
- Case 3, put (ceiling at the day's high rejected): right (-37.5 bp).
- Case 4, call (floor tested, third visit held): right (+35.1 bp).
- Case 5, call (uptrend, pullback held above the previous low): right (+26.4 bp).
- Case 6, put (lower high, big 5m bearish engulfing, 1m rolling over): right (-8.2 bp).
- Case 7, put (1m floor broke, 5m turning down): right (-61.8 bp).
- 6 of 7 right. (Earlier Blind Ten on T's losing trades: 8 of 9 right, a sample tilted toward up moves.)

---

## 9. What is coded so far, and what is not

- **Status 6 Dec:** sections 1-7 were coded as one system (`fr_engine_train2_v1.py`) and judged once on 2022-2025: it failed (section 13). The 6 Dec addenda below are being built into three scorecards (entry, hold, exit; section 11).

## 10. Settled on 5 Dec (his answers)
1. Swing points: NOT a fixed candle count. Owner (5 Dec), after seeing the 2-candles-each-side rule on case 4 ("a bit too much"): "not two candle, but if the shape stays within range, not need as much". So small wiggles inside a range are not swings. [proposed] A swing is confirmed only when price moves away from it by at least 1x the day's average 5m candle range (twice the floor tolerance); smaller turns are ignored (a zigzag with a minimum reversal size). Drawn for him on case 4 (threshold = running average 5m range of the day so far; a swing is confirmed once price comes back from the running extreme by that amount): "yep perfect" (5 Dec). Agreed.
2. A floor or ceiling is a zone, not an exact price.
3. Confirmation of a floor or ceiling usually needs 2 tests.
4. Key lines: 8 or 9 EMA, 20 EMA and VWAP.
5. At a ceiling on a call: one 5-minute candle; out if it closes back below.

## Added 6 Dec 2026 (owner, after seeing the bot's lines on his seven cases: 17-32 zones each)
"Yes a lot of zones; I would keep the relevant ones only, but you may find use of it." So the read itself uses only the relevant zones: in practice the nearest tested floor below and ceiling above on 5m (and on 1m for the last hour), the strongest by test count, and the day's high / low. The other zones are kept as extra model inputs, not as part of his read. For the next version: rank zones by relevance (distance in tolerance units, test count, recency) and give the read only the top ones; let a learner decide whether the rest add anything.
Refined the same night (owner): the extra zones are not wrong. "In a hypothetical reversal trend, once it breaks a high, there were lows it had when it dropped down", so older levels from the way down (or up) become relevant again. Balance: keep **up to 5** zones, the most relevant by distance, test count and recency, on each side of price combined.

## Addendum 6 Dec 2026 (owner, morning): no calls into a stretch on the bigger charts
Owner's words: "with entry right, i dont prefer to enter call when say overstretched on 5m or 15m or hourly even though one m might show up trend i will enter but for short time".
- A call is not preferred when the 5m, 15m or hourly chart is overstretched upward, even if the 1m shows an uptrend; if he does enter, it is a short trade only. Puts mirror this (assumed, to confirm).
- Working definition (Claude's, to confirm with him): overstretched = the last completed candle's close at or beyond the outer Bollinger band (20, 2) on that timeframe.

## Addendum 6 Dec 2026 (owner, Replay Fifteen case r01, before seeing the outcome): the 1m mid band slope and an unbroken low
Owner's words (with his drawings on the 1m and 5m charts, decision 15:33): "to be honest with you, i may even call here as the 1m bollinger mid band is actually going up slowly and it hasnt broken the previous low".
- His drawing: 5m swings high 591.3 -> low 588.1 -> lower high 589.5 -> pullback; 1m: the last swing low (~587.4) marked as not broken.
- Read: a rising 1m Bollinger mid band plus a higher low (the previous swing low not broken) favours a call even while the 5m shows lower highs and a red pullback. The code took a put (rejection) here and did not use the slope of the mid band.
- Candidate input for the next version: slope of the 1m (and 5m) Bollinger mid band over the last few candles, and "previous swing low intact" for calls (mirror for puts).

## Addendum 6 Dec 2026 (owner, after the reveal of Replay Fifteen case r01): he withdrew his call
Owner's words: "in fact i was wrong after seeing it see how downtrend was still intact. it only rebounded minutes later because of excessive oversold and i got lucky if it werent there i would have been dead" and, on the bot's put: "this isnt [wrong] to put, just had to exit 4m or 5m when the big bullish engulfing came".
- Entry: with the 5m downtrend intact (lower highs, price under the mid band) the put was the right side; his call relied on the 1m mid band slope and was lucky.
- Exit rules he gives: (a) take profit when the move runs far beyond the outer Bollinger band in the trade's favour (oversold for a put, overbought for a call); (b) exit on a big 1m engulfing candle against the position (here 15:38, out at about 587.67 for +0.09% instead of -0.075%).
- This is the stretch rule from the other side: do not enter into a stretch; take profit when the trade runs into one.
- Owner, same morning: "i guess with exits right. i dont like taking chances, if i am already on profit and start heading to danger zone like more oversold or really bottom band i usually sell to be safe." So the profit-taking exit fires when the trade is in profit and price reaches the outer band in its favour (the lower band for a put, the upper band for a call); it does not wait for a close beyond it.
- Owner, same morning, refining the exit: "i like to sell as i head for take profit but i may hold other times say if no sign of more than 2 opposing action candle at a row and making lower low" and "two opposite candle or 1 big bullish engulfing for puts". So while the move continues (lower lows for a put, at most one opposing candle in a row) he may hold past the band; the exit is the first reversal sign on 1m: two opposing candles in a row, or one big engulfing against the position (mirror for calls).
- Owner, same morning (Replay Fifteen case r02, put at 14:57 that first rose +2 bp): "yes but thats for takeprofit, for entered in loss or similar maybe 3 check the wick of those as well cause after 3m it starts dropping". So the two-candle exit is for a trade in profit; a trade in loss or flat gets more room: about three opposing candles in a row, and their wicks are checked (opposing candles with long wicks back toward the trade are rejections, not a reversal). Working definition (Claude's, to confirm): an opposing candle counts only if its wick in the trade's favour (upper wick of a green candle for a put) is smaller than its body.
- Replay Fifteen case r04 (23 Feb 2023, 15:21, bot put at the prior-day high after a day-long rise): owner skipped, "i thought the trend was unclear here also at high level on 15m". SPY then rose +15.5 bp in 15 minutes; the bot's put lost 8.5 bp. Rule: no trade when the trend is unclear and price sits at a high level on the 15m chart (mirror: at a low level). Also: "zone exit isnt wrong, depends on scenario" (which scenario still to confirm).
- [Corrected in the next line] r04 follow-up, owner: "it was on lower band of an upper trend". First reading: in an uptrend the lower Bollinger band is support (no put there; a pullback to it is where a call is looked for); in a downtrend the upper band is resistance (no call there). The bot's put came off a 1m rejection candle at the lower band inside the afternoon uptrend.
- r04 correction, owner: "well not say call but the lower band holded and it went to mid band straight 2 candles so it never lost the momentum". Replace the line above: this is a VETO on the put, not a call signal. In an uptrend, a dip that holds the lower band (no break below it) and is back at the mid band within 2 candles means momentum is intact: no put. Mirror for calls in a downtrend.
- Replay Fifteen case r05 (decision 10:44, before the reveal), owner: "15m tells you gapped lower on open today and seem like its accumulating upwards. 1m is having that floor moment so call". Read: after a gap down, the 15m candles shrink and turn green near the lower band (base / accumulation) and the 1m shows a flat floor that keeps holding (his drawing: about 422.8 from 10:15 to 10:40) -> call.
- r05 reveal (19 Aug 2022): SPY +0.03% for ~5 min, then three red 1m candles broke the 422.8 floor at 10:51-10:53; -0.19% at 15 min, -0.34% at 30. Owner: "i guess this was risky though i made maybe 20 dollar in 3m then trend reversed down" and "partially 15m never reclaimed mid as well". Rule: after a gap down, a call needs the 15m to reclaim its Bollinger mid band; until then a 1m floor is a pause in the downtrend, good only for a quick trade. Exit by his rules: the 5m/1m close below the floor (about -0.09%).
- Owner on the bot's put of 8 Jul 2022 14:55 (1m rejection from a ceiling tested 10 times, with the 1m / 5m trend up and tested floors just below): "a rejection from a ceiling doesnt mean it wont ever come back again". Rule: a ceiling rejection is a reversal sign only when the bigger trend agrees; in an uptrend it is a pause / pullback and the ceiling tends to be retested and broken (many tests in a short time = buyers keep coming back, the ceiling weakens). Mirror for floors in a downtrend.
- Owner, 6 Dec afternoon: "massive bullish engulfing direct enter i said"; "well you look at that massive one almost 4 times the previous one" (7 Aug 2025 09:56: body 0.39 vs the previous candle's ~0.1). Settled later the same afternoon: "i think along the line of 2x and upper massive, shd give a good weight" and "well thats why we have scorecards". So a massive engulfing is a body at least 2x the previous candle's, and it is a heavily weighted scorecard line, not the only trigger ("the trigger aint massive engulfing, could be everything we discussed past two days").
- "i am not as good at put so i rarely chase bottom lows"; "when i mean chase i dont open entries when it already high"; "i tried to only open entries when reversal is predicted or trend same, no oversold overbought"; "if i already hold its a diff story". So new entries only (a) on a predicted reversal or (b) in the direction of the trend, and never when price is already stretched (overbought for a call, oversold for a put); calls are his main side. Holding an open position follows different (exit) rules.
- Owner, 6 Dec evening, on structure: "entry 1 scorecard combining all those inputs, another for exit and another for hold"; "exits need to be understood: it depends on is profit in? is there no profit? did you enter under what precondition? entry scorecard once fires an entry ... should automatically fire a preconfigured exit or profit take / loss if needed". So when the entry scorecard fires, the exit plan is set at that moment from the entry's precondition (the setup that fired: reversal at a floor, trend continuation, massive engulfing ...): its take-profit and stop come with it, and the hold / exit decisions afterwards depend on whether the trade is in profit and whether the entry's own reason still stands.

## 11. Decisions (5 and 6 Dec 2026)
**5 Dec**
- v3 is built on his own read as one full system. Cut the earlier self-imposed limits: the confirmation candle, the open module, the $5 / prior-close triggers, the 3-cent SPY stop, the 20-minute timer, the dead inputs, the tilt toward puts.
- Soft 0-1 sign scores, no AND gate; his weights (level 1.5, every other sign 1); a second arm where the model learns the weights. "Don't hard code where possible."
- Judge on the SPY move only (direction skill), not option money; no fixed 4 bp gate ("I would be judging by move; option selecting unknown, let alone making money").
- Bollinger 20, 2 (his settings); exit around 15 minutes or on a reversal sign (updated 6 Dec); re-entry allowed; up to 5 relevant zones; candle patterns read shortest timeframe first.
- Overnight plan: a pass leads to option-selection work (preregistered); a fail to a full report (worst-loss charts, entry time, call or put); any fix is a new version, never judged again on 2022-2025.
- AI help: Qwen and Kimi used heavily for audits; Fable for the final audit when they are too loose; Fable or Carbon when stuck on design; Qwen / Kimi never see the frozen tree's core code.
- Data: SPY 1-second bars from Alpaca (free) approved; no money for oil data (Brent low priority).

**6 Dec**
- Direction is judged by the whole path (first touch: does a normal 5-minute swing come his way before one against him?), not a fixed 15-minute clock ("it was you counting fixed exits when it never needed to be that way").
- Three scorecards: entry, hold, exit. When the entry scorecard fires, the exit plan (take-profit and stop) is set from the setup that fired; hold / exit then depend on whether the trade is in profit and whether the entry's reason still stands.
- Entry scorecard: any of his signs can open a candidate (floor rebound, ceiling rejection, pullback-hold, continuation break, massive engulfing); every line is scored; the weights are learned on 2019-2020, frozen, then judged once on 2022-2025; 2021 is held back for the final check.
- Massive engulfing = body at least 2x the previous candle's, with a heavy weight.
- No new entries when overbought / oversold; no chasing; calls are his main side (a scorecard line).
- Exits: nothing hard-coded; a scenario scorecard (situations fixed in advance; each exit must beat a random exit of the same speed; placebo exits on the card). Fable's review of Carbon's exit ideas and this plan: approved ("all approved").
- Replay Fifteen (20 cases, 5 on news days) to see where he finds an edge the bot missed; the reveal shows the whole path, not a 15-minute verdict.
- Declined (6 Dec evening): testing whether his signs predict the size of the move for a straddle (buying a call and a put together). Not pursued.

## 12. Answered by him (6 Dec evening) and still open
1. **Overstretched (answered):** the close at or beyond the outer Bollinger band (20, 2) on that timeframe; puts mirror it ("thats correct, mirrors it").
2. **Wick check on opposing candles (answered, after a drawing):** "yes, thats right, long upper wick means pushed down on three occasions". For a put held at a loss, a green candle counts toward cutting only when it is solid (upper wick smaller than its body); green candles with long upper wicks are buyers being pushed back down, so they do not count and the put is held while the direction is intact. Mirror for calls (red candles with long lower wicks do not count).
3. **Zone exit (answered):** "zone acts as rejections; it is when multiple rejections happen you know its unlikely to go up or down; think of these as support and resistance". So the exit at an opposing zone is right when that zone has already rejected price several times (a proven support / resistance); a zone touched once is not a reason to leave.
4. **What breaks the direction when holding a loss (answered):** "depends on the directionality assessment on timeframe during entry: did you enter because 1m looked reversed, or 5m, or 15m". So the hold condition is tied to the timeframe that drove the entry: an entry from a 1m reversal holds while the 1m direction holds; from 5m, the 5m; from 15m, the 15m. The trade is cut when the direction on that timeframe breaks.

## 13. Tested on 6 Dec (2019-2020 unless stated; direction on the SPY move)
- Full read, one judged run on 2022-2025: fail. His weights -0.05 bp a trade, learned weights +0.11; both no better than random minutes. Entries came after a 5-minute run of about +0.07% in their direction.
- Layer by layer (level, story, 1m clarity, trend; early vs late entry): every layer within half a basis point of zero.
- Entering at the second of a reclaim: about zero; cutting the moment it fails: cut on 93% of trades within about 6 seconds, about zero.
- His exits on the bot's trades: take profit at the band +0.65 bp (the best, not significant); the others about zero.
- His bigger-chart checks: the trades they keep are better than the ones they reject (not significant).
- First touch of the bot's entries: 48.4% his way vs 51.3% for random minutes.
- Massive engulfing (2x, not stretched): 50.3% vs 49.0% random (better than random); calls 51.6%, with a volume spike 52.8% (picked after looking; to be confirmed).
- Entry scorecard (every sign as a line, weights learned on 2019-2020, judged once on 2022-2025): fail. Top third 50.6% his way, top tenth 50.7% (he expected 60%+); top vs bottom third +1.1 points (not significant). The minutes where his signs fire beat random minutes by about 3 points, but the score does not rank them.
- 6 Dec evening, rebuilt read (reviewers' fixes, few zones, trend carried over, entry at the level, his exits): fail, -0.15 bp a trade on 5,529 trades (2019-2020); side skill -0.06 bp.
- Learned model (continuous inputs, out of fold by day, his exits as the label): top fifth side skill +0.37 bp, not significant; on his 75 blind calls it made +0.84 bp a trade vs his -2.7 bp (they agreed 67% of the time).
- Start-of-day 1h / 4h / daily trend read: nothing beyond SPY's drift (2019-2020).
- Blind 440 sitting 1 (88 charts): 34 of 75 winners with his exits, mean -0.03%; after knowing the target, about break-even.
