# The owner's chart-reading process, as Claude understood it from the Replay Desk (27 Nov 2026)

Sources:
- 120 decisions;
- 37 written notes;
- reason chips on 55 decisions: candle pattern 42, Bollinger 31, RSI 9, support/resistance 9, NEW0 5;
- what the owner said in chat.

Script: `replay_desk_read120_v1.py`, output in `.out`. This is a description, not a tested rule.

## Structure

1. **Higher timeframes (D, 4h, 1h) set the context.** He reads:
   - where price sits in the Bollinger band: middle line reclaimed or rejected, near the lower or upper band;
   - overbought / oversold (RSI, NEW0 看底 / 看顶, best on 1h and above);
   - the trend direction.
2. **Lower timeframes (1m, 5m, 15m) give the trigger:**
   - turning up or down;
   - holding the middle band;
   - candle patterns (engulfing on 1m and 1h, a double top on 1m);
   - breaking a previous high or low.
3. **Two kinds of trade:**
   - **Reversal:** the higher frames are stretched (at the lower band or oversold on 15m / 1h / 4h / D) and 1m / 5m turn. Trade it for 60 minutes.
     - Examples: m098 +1.27%, m109 +0.40%, m115 +0.76%, m119 +0.42%. These are his best calls.
   - **Pullback in a trend:** the daily trend is up, there is a short dip, and the middle line holds. Buy.
     - Examples: m100, m101, m104, m114.
4. **Hold** when:
   - the trend is unclear;
   - price is testing a previous high;
   - there was a big gap;
   - 1m shows no reversal sign yet;
   - it would be chasing.
5. **Horizon:** "5 min to be safe" when only the short frames agree; 60 min when the higher frames agree.
6. **NEW0** is a confirmation, used on 1h and above, and only together with momentum and trend, because oversold and overbought can last.

## What the numbers say about each part

These are on this one sample, and many of them are post-hoc slices.

| Part | Result |
|---|---|
| 60-minute calls | 72% right, +0.106% |
| 5-minute "to be safe" calls | 42% right, losing. His weak spot |
| Buys with 1h 看底 | 6 / 7 right, +0.36% |
| Buys below the daily middle band | 13 / 19 right, +0.18% |
| Sells with 看顶 showing | 15 / 29 right |
| Sells without 看顶 | 8 / 10 right |
| Overall, with the 4h / D charts | 68% right. A random-direction placebo did this well 1.3% of the time |

## Not captured yet

- Exact definitions:
  - "turning up" on 1m;
  - "overbought on daily";
  - "momentum";
  - which candle patterns count.
- 83 of 120 decisions have no note.
- **Proposed check of the transfer (teach-back):** Claude calls new moments using this process and writes its reason. The owner grades Claude's call and reason as Right / Partly / Wrong. That tests whether Claude learned the process, not whether the owner can trade.

## Teach-back round 1 result (27 Nov 2026, 30 moments graded; answers in `teachback_answers\`)
Call graded Right 20 / Partly 7 / Wrong 3; reasons Right 19 / Partly 10 / Wrong 1; his own call matched mine on 23 of 30.
Claude's v1 trades: 10 / 21 right way at 60 min, average 0.00% (the fixed 60-minute hold does not work for the v1 rules).
Owner: "a lot of them are quite static and wait / go for 60m when I would not have". What the notes add to the process:
1. **Holding time is dynamic.** Start 5-30 min; extend only if the move breaks on (e.g. through the 10 / 15 trend); never a fixed 60 by default.
2. **Confirm before entering.** Wait one more 1m candle; for a sell, a lower low on 1m / the previous low broken / a close below the 1m middle
   band (mirror for a buy). "Turning" alone is too early (t012, t015, t025, t026, t028, t029).
3. **A range is not a trend.** If 1m / 5m have ranged for a while, a dip inside it is not a sell (t000).
4. **Higher-frame candles carry meaning:** a 1h engulfing, a closed 4h candle, one up candle on the daily can start a trend (t000, t005).
5. **A clear uptrend on the higher frames is a buy** even while short frames pull back (t024).
6. **Caution buying near the 1m / 5m upper band** (t010, t020); caution after a gap up (t001).

## Owner's clarifications (28 Nov 2026, in chat)
1. Stretched uptrend: "If all timeframes are overstretched I'd rather not enter." (So G25 was a buy because the short frames had pulled back
   while the higher frames trended up; when D / 4h / 1h AND 15m / 5m / 1m are all stretched, it is a hold.)
2. Turning down from a stretched top, what makes it a sell: "All of them can be confirming (1m lower low, 5m candle closing down, 1h candle
   changing colour), but usually if 1m loses the Bollinger middle line and can't recover it, or the 1h candle changes colour from a high."
   So: 1m close below its middle line followed by a failed attempt to get back above it; or the 1h candle flipping to a down candle after making a high.
3. Oversold and still breaking down: "Usually wait for a bounce signal before buying, but it probably needs to stop making lower lows."
   So he does not short an oversold breakdown; he waits, and buys only once the lower lows stop (a higher low / a bounce signal).
4. "10 15" was the 10:15 HIGH on that chart: a previous resistance. "Continue if it breaks 10 15" = stay in the buy if price breaks above that earlier
   intraday high (resistance); if it fails there, get out within the first 5-30 min. Holding longer: "I would trade longer if I see an
   overstretched Bollinger on a shorter timeframe like 5 minute or 1 minute, but the daily Bollinger might be very low."
   So: stay in past 30 min when 1m / 5m are stretched in the trade's direction (strong short-term momentum) while the daily is low in its band
   (plenty of room). Otherwise keep the hold short (5-30 min).
5. **His exit is "hold until it reverses", not a clock** (28 Nov 2026, SPX desk trade 35, s034): "would put and watch if reverse, if not keep
   holding put ... because you keep asking me 30m and 60m I lost." The 5 / 15 / 30 / 60 boxes on every desk are a forced stand-in; his real
   exit is open-ended: stay in while the trade keeps working, get out when the chart turns against it (by his clarification 2, mirrored: for
   a put, 1m closes back above its middle line and holds, or the 1h candle turns up from a low; for a call, 1m loses the middle line and can't
   recover it, or the 1h candle turns down from a high). Example: s034 put was +0.24% at 15 min (near the low) and -0.22% at the 60 he ticked.
   **For any bot or model:** treat the desk `horizon` labels as a rough guide to how long he expected the move to last, never as his exit rule;
   learn or code the exit as "until reversal".
6. **A call is a plan with branches, not one label** (28 Nov 2026): "even if they decide directions they plan for other contingencies and have
   multiple plans, like if it reverses it may mean confirmation on a 1m candle, or rejected by 2 or 3 on 1m, or if it's the other way."
   At entry he already holds: (a) the main side and what keeps him in; (b) what would confirm a reversal: one confirming 1m candle, or
   2-3 one-minute candles rejected at the same level; (c) what he does if the opposite happens (exit, or flip to the other side).
   **For any bot or model:** output a plan, not just Buy / Hold / Sell: side, what confirms it, what reverses it (with the 1m test), and the
   action in each branch. Judge the bot on whether its branches match his, not only on the first click.
7. **Notes outrank the button; waiting is a choice** (28 Nov 2026): "I have done quite some hold when trend is really unclear, or if it's a
   downtrend continuing with no sign of reversal (or vice versa) I'd rather wait than enter. Even though I may have selected buy or sell, the
   notes matter more as I can't enter 1m 5m here."
   - Hold = trend unclear, or a trend still running with no reversal sign yet: he waits rather than enter against it or chase it.
   - The desk can't record "enter after the next 1m / 5m confirmation". So a Buy / Sell whose note says "waiting for confirmation", "can also
     hold", "no clear sign yet" is a CONDITIONAL entry: only if 1m / 5m confirm.
   **For any bot or model:** read the typed note as the primary label; treat the button as secondary. Conditional calls are "enter only on
   1m / 5m confirmation", not a market entry at the moment.
8. **Never enter into a stretch; hold through it** (28 Nov 2026): "I would not try to enter a put or call when it's overbought [or oversold];
   it may continue, but yes I would hold, and unless a reversal happened in another time frame, hold as always."
   - Entry: no new call when 1m / 5m are already stretched up (at or beyond the upper band); no new put when stretched down. Wait for a pullback.
   - If already in the trade: a stretch in its favour is a reason to stay, and the exit is a reversal sign on ANOTHER timeframe, not the stretch.
   - His 8 must-haves (28 Nov, picked from a list): 4h / D sets the side; 1m / 5m middle line; a confirming candle; earlier high / low;
     not all stretched (now: not chasing a stretch); 1h candle flip; gap / open; clear trend or wait.
9. **The 4h / D side comes from the candle SHAPE, not just band position** (28 Nov 2026): "4h / daily sets the side isn't always true, it
   depends also on the candle shape ... even on the current candle: is it squashed up with a very small body and a long tail either way;
   whether it opened lower pushing up or the other way, those are what I read."
   - Today's forming 4h / D candle: small body + long lower tail, or opened lower and now pushing up = buyers in control (bullish);
     long upper tail, or opened higher and now pushing down = sellers (bearish).
   - His calls show it: on the 96 full-screen moments, a daily long lower tail went with 9 buys / 1 hold / 2 sells, a long upper tail with
     1 buy / 2 holds / 4 sells. But only about 1 moment in 4 has a clear shape; the rest need other reads.
10. **Which low counts, and when one up candle is not enough** (28 Nov 2026, on SPX desk moment 6 / s005, his circled 15m chart):
    "All bearish based on candles, all down trend consistently; 1m shot up an up candle from the low of the lower band but it doesn't confirm
    reversal as we need more [candles]; on 15m it didn't break the previous low it made" - the circled low is YESTERDAY's 15m swing low with a
    long lower wick (12:00, 434.87), below today's low (435.15); price 435.67 had not broken it.
    - The level that counts is a significant earlier swing low / high (here yesterday's long-wick low on 15m), not the most recent small pivot
      and not only today's low. Not broken = support still holding = no sell into it.
    - One up candle off the lower band is not a reversal; he wants more candles to confirm. All-bearish candles + unbroken support = WAIT.
11. **A confirming candle must be solid; short frames turning against long frames = reversal setup** (28 Nov 2026, on SPX desk moment 2 / s001):
    "1m and 15m are accumulating upward momentum but it's not clear enough; the last 1m candle was not a strong candle so it needs more
    confirmation; it looks like a star rather than a solid-bodied candle. ... I like to look for reversal when 1m / 5m differ from the longer
    timeframes like 4h, daily, 1h."
    - Confirmation = a SOLID-bodied candle in the trade's direction; a star / small body (doji-like) does not confirm, so he waits.
    - Reversal setup: when 1m / 5m turn against 1h / 4h / D (e.g. short frames turning up while the long frames are down and low in their
      bands), he looks to trade the turn in the short frames' direction, once confirmed. His notes: s011 ("daily lower band clear downtrend,
      4h same; seem to be bottoming on 1m ... buy 60m hoping for reversal"), s041, m119 ("1m up trend, down in d 4h 1h, reversal looking
      possible, 60m buy"). This fits the data: his buys sit lower in the 4h / D bands than his sells.
