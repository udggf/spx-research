# Antigravity, pass 2 on your learned-wick design: what information should the model get?

Owner, 4 Dec 2026, after seeing your design (`AG_DESIGN_2026-12-04_learned-wick-and-reentry_v1.md`) explained on his own Worst-6 trade:
"it dont have to learn me i get things wrong but it needs those info" and "another pass to antigravity see what it thinks is beneficial for it to learn".
So the model must NOT imitate the owner; it should get the information an experienced chart reader looks at and learn from the data what (if anything) matters. Design only: do not fit or run anything; read-only on train2; same reserved dates and folders as before.

## Information the owner reads that your Block A-D do not carry (Claude's check)
1. **The FORMING daily and 4-hour candle.** He reads the day's candle as it forms (e.g. "opened lower and pushing up = bullish", small body with a long tail). Your design uses only CLOSED higher-timeframe bars plus 1h / daily wick zones. The day's candle so far (open to now: signed body, upper / lower wick, close location, range vs daily ATR) is known at the decision minute and is causal. The same for a forming 4-hour candle (define the grid, e.g. 09:30-13:30 and 13:30-16:00, or a rolling 4h window) and perhaps the forming 1h candle.
2. **The EMA stack 8 / 20 / 60 / 120 / 250** (memory: he reads EMAs as support / resistance with candle bodies: a wick to an EMA with the body staying above = support held; a close through = break; a rally into an EMA from below with the body staying below = rejection). Suggested: signed distance to each EMA in ATR on 5m and daily, the stack order, and for the last 1-3 candles whether a wick touched an EMA while the body held (continuous: how far the wick went past it, how far the body stayed from it).
3. **Earlier swing levels.** Significant earlier highs / lows (yesterday's high / low, the opening range, the day's high / low so far, a recent long-wick 15m swing low); unbroken support with all-bearish momentum = wait. Suggested: signed distance to prior-day high / low / close, opening-range high / low, day high / low so far, in ATR; whether the current push is testing one.

## Your task
1. Say for each of the three whether it belongs in the input set, and how to encode it causally (exact definitions), or why not.
2. Independently, list anything else you think is beneficial for the model to have that is still missing (any market-structure, volume, cross-market or option information on train2 that is causal and Yahoo-portable for forward days), and anything in your current Blocks that you would now drop to keep the model small enough for ~6 years of data.
3. Revise the input blocks, the parameter / feature count, the ladder (does M0 get the EMA / level / forming-candle context too, so the candle blocks must beat a fair momentum-plus-structure baseline?), and the pass rule if the changes require it.
4. Keep it under three pages, plain words, no tables.

Write `AG_DESIGN_2026-12-04_learned-wick-inputs-pass2_v1.md` in `~/mm/ag_work/n6_docs/`.
