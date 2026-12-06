# Replay Fifteen, graded by the owner's exits (6 Dec 2026)

Owner: "measuring whether it made money isnt fix time after entry ... this is so wrong". The first two gradings (15-minute move on the page,
then first touch at +-1 U) ignored his exits. Re-graded with his confirmed exit rules, applied identically to his side and the bot's side
(entry at the open after the decision minute):
- In profit: out when the 1m bar reaches the outer Bollinger band (20, 2) in the trade's favour, or on two opposing 1m candles in a row, or a
  big engulfing against (body >= 2 x the previous, covering it).
- Not in profit: hold; out on three solid opposing candles in a row (wick toward the trade smaller than the body), a big engulfing against,
  or a 5m close past the last confirmed 5m swing low (call) / high (put) known at the decision; else at the last bar.
Result (SPY %, exit at the next open after the exit bar):
- His 16 calls: 13 up, 3 down; total +0.64%, mean +0.040% a trade. Losers: r01 -0.21, r06 -0.09, r07 -0.19.
- Bot on the same 16 moments, same exits: 11 up; total -0.33%. Bot on all 20: -0.21%.
- Where he and the bot disagreed (r01, r03, r11, r14, r15, r19): his +0.53% vs the bot's -0.43%.
- 4 skips (r04, r12, r13, r20): the bot's side made -0.085, +0.048, +0.028, +0.127 with the same exits.
Caveats: 16 trades; the exits are Claude's coding of his rules; the cases are bot losers (with the bot's own exits) drawn at random from
2022-2025; +0.04% of SPY a trade is about break-even on a same-day option after spreads.
Per-case detail: `fr_out_local/rp_hisexit.json`.

## Against random sides with the same exits (Fable's day-1 check, 6 Dec evening)
10,000 shuffles of call / put across his 16 moments, same exits: mean 12.5 winners and +0.27% total. His 13 winners: 50% of shuffles do as
well or better. His +0.64% total: 23% of shuffles do as well or better. "Call every time" on the same 16: +0.81%. So the replay does not show a
direction edge: the exit shape wins most trades for any side, and his total is within what random sides produce.
