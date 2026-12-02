# PREREG NB-A: the owner's reads, Batch A. Five model inputs nobody checked, each tested alone

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 18:55 AEST. Identification checks ("is the read right?"), no model, no rule, no book touched.
**Owner:** "Yes please test everything I have in the notes." Catalogue: `OWNER_NOTES_CATALOGUE_2026-12-02_v1.md` (reads R2, R3, R4, R19, R20; R16 needs new code and moves to Batch C).

## Data and statistic (the same for every read)
- SPY, every 5-minute decision 09:45-15:40, Dec 2018 to 30 Apr 2026; columns already in `ag_a12_dataset.npz`. May-Oct 2026 not loaded.
- Outcome: SPY move from the next minute's close to 30 and 60 minutes later, and to 15:55, in cents at $680, signed by the side the read gives.
- **Each read against a named base**, difference of means over ALL rows of both groups, day-clustered standard error (the statistic corrected in TF1; no pairing on days).
- **VALID READ:** pooled |t| at least 2 at 60 minutes and the same sign in 2019-2021 and 2022-Apr 2026. Otherwise NOT SHOWN. The size is reported beside the 5.7-cent cost: a valid read is not a profitable rule.
- No thresholds are revisited after the result.

## The five reads, as coded (his words in quotes)
- **R2. The forming daily / 4-hour candle's shape gives the side** ("squashed up with a very small body and a long tail either way; whether it opened lower pushing up or the other way").
  - Bullish shape: the lower tail is at least half of the candle's range so far. Bearish: the upper tail is at least half. Daily and 4-hour separately.
  - Read: the move in the shape's direction. Base: moments with neither tail that long.
- **R3. The hourly candle changes colour** ("the 1h candle changing colour from a high").
  - The flip flag the models carry (the last hour closed one way and the forming hour has moved at least 0.15 of an hourly range the other way).
  - Read: the move in the flip's direction. Base: no flip.
- **R4. NEW0 on the hour, only with momentum and trend** ("oversold and overbought can last").
  - Oversold with a turn: hourly NEW0 at or below 25 and the 1m and 5m both turning up (the TF1 short-timeframe state). Overbought with a turn is the mirror.
  - Read: the move in the turn's direction. Base: the same short-timeframe turn without the NEW0 condition. So it asks what NEW0 ADDS to the turn.
- **R19. A range is not a trend** ("if 1m / 5m have ranged for a while, a dip inside it is not a sell").
  - Range: the 15-minute and 30-minute midlines both flat (slope between -0.5 and +0.5) and the 5-minute band narrower than its own median.
  - Read: a short-timeframe turn inside a range should FAIL more than outside one. Measured as the move in the turn's direction, in a range against not in a range. His read is right if the difference is negative.
- **R20. Caution after a gap** ("caution after a gap up"; "big gap = hold").
  - Big gap: the open is at least 0.5% from the prior close. Window: decisions from 09:45 to 11:00.
  - Read: the move in the gap's direction. Base: the same window on days with a gap under 0.5%, signed by that day's gap. His caution is right if following the gap earns nothing or loses.

## RESULT (2 Dec 2026): of ten checks, R3 "hourly candle turns up" is a VALID READ (+8.0 cents over the base at 60 minutes, t 2.2, same sign in both periods); R19 reaches t 2.0 in the direction OPPOSITE to the read as coded (the script's label for it is wrong, and the coding may not match his words); the other eight are NOT SHOWN. Two hits in ten checks is about one-in-eleven by chance. Full table in `CYCLE_LOG_0dte_v1.md`, "NB-A RESULT".
