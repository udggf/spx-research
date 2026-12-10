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

## RESULT (8 Dec 2026, 19:35 AEST, one run, `vsl_result_v1.json`). Seen years, busy hours, next hour's excess move signed the vote's way.

**1. Does a vote last? Some do, two never had a score, one broke once.**
- LASTING by the rule: daily Bollinger turns low, down (7 of 7 years); 1-hour RSI turns low, down (6 of 7; 2023 -19c); breakout, down side (6 of 7, small: +20c).
- Right in every year that had 10 or more hits, but too few years to earn the tag: breakout up (5 of 5, +73c), solid candle up (5 of 5, +36c; 2024 -94c on 8 hits), NEW0 turns high (4 of 4, +59c).
  Short stretch up: 31 hits in eight years, cannot be judged by year.
- FLIPS: hourly candle turn up (4 of 7, +11c) and heavy-volume candle, both sides (3 of 6, 2 of 7): these swing year to year around zero. They never had a score to lose.
- **One real break:** hourly candle turn DOWN worked in 2018 (+93c) and 2020 (+107c), then failed in every year from 2022 (-48 / -144 / -35 / -92c). One change, and it stayed changed.

**2. Does last year tell next year? SCORES CARRY OVER by the written comparison.**
- Sides that were above zero last year: +30.9c the next year (1,678 hits). Sides that were below zero: +4.1c (754). Difference 26.8c (needed 20), FOLLOW ahead in 5 of the 6 pairs that had both
  (2017 is too thin to start a pair, so 6 pairs, not 7; the written bar of 5 is met).
- Two-year look-back: +33.9c against -10.6c, 5 of 6. Rank correlation across sides is modest (0.22 and 0.26): it tells good from bad, not best from second best.
- The one pair that went the other way is 2018>2019 (after a fear year into a calm one).
- Caution: these votes were picked because they worked over these years, so "good stays good" is partly built in. The cleaner half is the other one: a side that was bad last year
  was near zero the next year, and nothing punished dropping it.

**3. When do they change? Not with the VIX level.** No side meets the REGIME VOTE tag. RSI-down is stronger above VIX 20 (+104 / +81c against +56 / +26c) but right in both halves.
Solid candle up flips with VIX in opposite directions in the two blocks (noise, 15 hits a cell). 2023, the steady grind up, was the weak year for all down votes at once.

**Answer in one line:** a score that is real lasts for years; it does not drift with the regime; when one breaks it breaks once and stays broken, and a yearly look catches it a year late.

**Next:** walk-forward upkeep rule on the yes / no card: each year use only the sides whose last two years in busy hours were above zero, weight 1; compare with the frozen form year by year,
2019-2025. Rule first. Then the split by what the busy hour itself did.
