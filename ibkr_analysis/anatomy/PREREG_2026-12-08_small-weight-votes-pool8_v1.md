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

## RESULT (8 Dec 2026, 19:44 AEST, one run, `sw8_result_v1.json`): three VALID small votes; by the written reading they EARN A PLACE, as a sorter of the card's signals, not as trades of their own. FITTED, seen years.

**Validity by year (busy hours).**
- VALID: biggest 7 stocks leading SPY over the last hour -> up, weight 0.5 (690 hits, +29c, score 1.87, right in 5 of 6 years);
  biggest 7 lagging -> down, 0.25 (849, +17.5c, 1.38, 5 of 6); QQQ lagging -> down, 0.25 (860, +14.9c, 1.29, 5 of 6). All three are one idea: is big tech ahead of or behind the index.
- NOT VALID: HYG down (4 of 6 years).
- **NOT VALID, and worth knowing: the three reads in card v2.** Gap up holds, long upper tail and the dip in a rising hour were each right in every year to 2022 and WRONG in each of 2023, 2024 and 2025
  (gap up holds -40 / -23 / -64c; long upper tail -35 / -35 / -60c; dip -27 / -32 / -104c). Same shape as the candle-turn break: worked, stopped, stayed stopped.
  Card v2's forward record carries them at weight 1 and is frozen; expectation written now: v2 does no better than v1 forward.

**What the small votes do (small = +0.5 big 7 leading, -0.25 big 7 lagging, -0.25 QQQ lagging).**
- v3 BUY, 268 trades at +76c: small above zero +138.9c (98; +180c in 2017-20, +116c in 2022-25) | zero +55.0c (92) | below zero +21.9c (78; score 0.63).
  Buy only when small is zero or above: 190 trades, +98.3c, score 3.90, +99c and +98c in the two blocks.
- v3 SELL, 398 at +65c: small below zero +95.5c (179; score 4.49, +110c and +87c) | zero +34.7c (138) | above zero +47.8c (81; 2022-25 -0.9c).
  The sell-side gap by the written measure is 21c against a bar of 20c: it passes narrowly.
- Alone they are nothing: hours with no card vote, small 0.5 or more +14.8c (440; 2017-20 negative), small -0.5 or less -26.0c as a sell (361).
- Mechanism: a card vote says SPY's own chart has turned; big tech leading says the heaviest part of the index is already going that way, so the turn is being carried, not resisted.
  When big tech lags a buy vote, the index is being held up by the rest and the next hour gives it back. It confirms; it does not predict by itself.

**Caveats.** Seven candidates, chosen from earlier near misses on these years; the stock files start Nov 2018 so 2017-18 rows all sit in "small = zero"; the buy-side split is large,
the sell-side split is thin. By the power screen this cannot be confirmed inside 24 months: it is a LEAD for the forward record.

**Next:** (1) the 244 busy-hour calls already priced, split by small (does the sort carry into option money; no new pricing); (2) a forward reading "card vote confirmed by big tech" in its own
files: nightly free minute bars of the seven stocks and QQQ, cut parity checked on a past month before the first session counts.
