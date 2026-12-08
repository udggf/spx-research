# Do the votes' scores last, and when do they change? (written 8 Dec 2026, 19:34 AEST, before any run)

Owner, 8 Dec 2026 evening: "when do those scores change? Do they ever change, or do those scores last for this weight, or this specific indicator, or this specific pattern?"

Label: IDEA / description on seen years (2017-2020, 2022 - 19 Nov 2025; 2021 not touched). One written comparison. Nothing frozen is edited.

## Rule (`vsl_train2_v1.py`, one run)
Rows: busy hours, as tonight's weights test. Vote sides: every side of the nine card votes with 20 or more busy hits in all. Measure: the next hour's excess move in cents,
signed the vote's way, by calendar year (8 years). A year counts for a side with 10 or more hits.

1. **Does a vote last?** Per side: years right way / years counted. LASTING = right in all counted years but at most one, with 6 or more counted. FLIPS = wrong in 3 or more.
2. **Does last year tell next year?** Year pairs 2017>18, 18>19, 19>20, 20>22, 22>23, 23>24, 24>25.
   - Rank correlation, across sides, of year y's mean with year y+1's mean, averaged over pairs.
   - FOLLOW rule: next year, take only sides whose mean was above zero last year; AVOID = the sides below zero. Hit-weighted mean of each next year, pooled.
   - Written comparison: SCORES CARRY OVER if FOLLOW beats AVOID by 20c or more pooled and in at least 5 of 7 pairs. Otherwise LAST YEAR DOES NOT TELL.
   - The same with a 2-year look-back (both prior years pooled) beside it, description.
3. **When do they change?** Each side split by the prior day's VIX close: above 20 / 20 or below (known before the day). Per side: mean in each half, for 2017-20 and 2022-25 apart.
   REGIME VOTE = one half right way and the other half wrong way or under a third of it, in BOTH year blocks. Description: 20-odd sides, chance will give one or two.
