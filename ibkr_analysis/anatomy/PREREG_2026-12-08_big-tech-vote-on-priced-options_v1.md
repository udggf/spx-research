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

## RESULT (8 Dec 2026, 20:18 AEST, one run, `btp_result_v1.json`): ONE SIDE by the letter (calls +4.4 points, puts +2.9 against a bar of 3). Read honestly: the put side is the steadier one, the call side flips.

- **Calls (327, +5.73% a trade).** Big tech leading +6.78% (117) | neutral +7.23% (115) | lagging +2.64% (95, score 0.54). Buying only when not lagging: 232 calls, +7.00%, score 2.08 (all calls 2.16).
  But by period the lagging calls made +13.7% (2019-20), -6.3% (2022-23), +14.3% (2024-25), and the leading calls -8.4 / +16.8 / +3.6%. The sort is 2022-23 only. Not a filter.
- **Puts (335, +5.87%).** Big tech lagging +8.54% (154, 53% winners, **score 2.60**; +3.9 / +6.9 / +15.7%, all three periods positive) | neutral +3.64% (112) | leading +3.54% (69, score 0.43).
  Lagging beats leading in 2 of 3 periods (2019-20 level: 3.9 against 4.1). The gap to the leading puts is 5.0 points; to "leading or neutral" (the written measure) 2.9.
- **Why the share sort (+139c against +22c) shrinks in options.** (1) These calls are the frozen 1-point buys, a wider set than card v3's buys where the sort was measured;
  (2) an option's result is carried by a few large hours, and big tech leading says the hour is more likely right, not that it will be large: winners rise 3 points, mean barely;
  (3) on the down side the vote does pick the larger hours: when big tech is already falling behind and RSI rolls over, the fall runs (+15.7% in 2024-25).
- Standing: put side = LEAD (RSI-down put with big tech lagging: 154 trades in seven years, about 22 a year, +8.5%). Call side = no filter. FITTED on seen years; nothing changes in Model V1.

**Next:** all-history upkeep variant (scores last, so judge on everything to date); then the forward reading for the put lead with free minute bars.
