# Does the big-tech vote sort the option trades already priced? (written 8 Dec 2026, 20:17 AEST, before any run)

Owner, 8 Dec 2026 evening: "Keep trying". Step (1) named in `PREREG_2026-12-08_small-weight-votes-pool8_v1.md`.
Label: IDEA, FITTED (the vote was found tonight on these years). No new pricing, no pull, nothing frozen edited.

## Rule (`btp_train2_v1.py`, one run)
- Trades: `bho_trades_v1.csv`: the 327 busy-hour buy calls and the 335 RSI-down puts, real quotes, in the money (as filed) and at the money beside.
- small at the signal minute, exactly as pool 8: +0.5 biggest 7 leading SPY over the last hour, -0.25 biggest 7 lagging, -0.25 QQQ lagging (cuts as filed 7 Dec). 2017-18 trades have no stock bars: small = 0.
- Calls split by small above zero / zero / below zero; puts the same. % return a trade, winners, day-unit score, 2019-20 / 2022-23 / 2024-25.
- Written reading: CARRIES INTO OPTIONS if calls with small at or above zero beat calls with small below zero by 3 points or more of return a trade, AND puts with small at or below zero beat
  puts with small above zero by 3 points or more. One side only = ONE SIDE. Neither = SHARES ONLY.
- Also printed: what the filtered rule would have been (calls small >= 0; puts small <= 0): trades a year, return, score.
