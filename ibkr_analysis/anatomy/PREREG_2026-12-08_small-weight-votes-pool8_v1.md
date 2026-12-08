# Small-weight votes for the busy-hour card (pool 8) (written 8 Dec 2026, 19:43 AEST, before any run)

Owner, 8 Dec 2026 evening: if the proven votes' scores do not change, "can we potentially add more things that could be added as score as long as it's like valid ...
it could be things like 0.25 0.5 0.75 or 1".

Label: IDEA, seen years, FITTED: every candidate below is a near miss picked from earlier screens on these same years, so past figures flatter. Only the forward record judges.
Nothing frozen is edited; Model V1 is not changed.

## Candidates (fixed list, no new mining; seven)
From the owner's reads and the trend screen (coded in `cv3_reads_v1.py`, all years): 1. gap up holds -> up; 2. long upper tail -> down; 3. 5-minute dip in a rising hour -> up.
From the other-market screens (`hov_train2_v1.measures`, cuts as filed on 7 Dec; stock files start Nov 2018, so 2019 onward): 4. biggest 7 stocks lagging SPY over the last hour -> down;
5. credit (HYG) down over the last hour -> down; 6. QQQ lagging SPY over the last hour -> down; 7. biggest 7 leading SPY -> up.

## Validity rule (tonight's persistence result turned into a test), busy hours
Per candidate, the next hour's excess move signed its way, by calendar year (a year counts with 10 or more hits):
- VALID if 5 or more years count, all but at most one are the right way, and the pooled day-unit score is 1.0 or more.
- Weight from the pooled score: 1.0 to 1.5 = 0.25; 1.5 to 2.0 = 0.5; 2.0 to 2.5 = 0.75; 2.5 and over = 1. Not valid = 0.
- Chance, said first: a vote with no edge is right in all-but-one of 6 years about 11% of the time; with the score bar roughly 5%. Seven candidates: 0.3 to 0.5 false VALIDs expected.

## What the valid ones do to the card (one run, `sw8_train2_v1.py`; description)
small = the sum of the valid candidates' weights, up as plus and down as minus. Against card v3's yes / no signals (four up votes, three down votes):
- v3 BUY hours split by small above zero / zero / below zero: does it sort them? v3 SELL hours the same.
- Hours where v3 has no vote either way: small 0.5 or more (next hour up?) and -0.5 or less (next hour down?): trades it would add.
- Written reading: the small votes EARN A PLACE if v3 BUY with small at or above zero beats v3 BUY with small below zero by 20c or more AND the same holds mirrored on the sell side,
  or if the added hours make 20c or more after 9c on 60 or more trades with the same sign in 2017-20 and 2022-25. Otherwise VALID BUT IDLE (they agree with what the card already says).
- If any earn a place they go into a new forward reading beside the others, in its own file; card v2's record (three of these at weight 1) is untouched.
