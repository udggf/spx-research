# PREREG 6 Dec 2026: does the pre-market 1-hour candle colour set the day's direction (09:30-11:00)? (owner paste, measurement)

Owner pasted the "1-Hour Pre-Market Candlestick Trading Framework" (`research/OWNER_PASTE_2026-12-06_1h-premarket-candle-framework.md`). This measures its core bias
rule, free, before any entry sub-strategy. Written and committed before any number is computed. A short measurement script, not independently reviewed (as
cycle 41); a lead would be reviewed before anything is priced.

## Data
- SPY moomoo 1-minute bars with extended hours (`~/mm/in/moomoo/1m/SPY`, end-labelled: time_key 08:01 = the 08:00-08:01 bar), 2 Jan 2019 - 19 Nov 2025,
  `holdout_2021.keep` (drops 23 Dec 2020 - 7 Jan 2022 and from 20 Nov 2025); NYSE early-close days dropped; a day needs bars at 08:01, 09:00, 09:30, 09:31, 10:00, 11:00.

## Bias readings (colour = close of the last bar minus open of the first bar)
- B1: the 08:00-09:00 candle (readable at 09:00). B2: the 09:00-09:30 pre-market half (readable at 09:30). B3: the 09:00-10:00 candle as the paste names it
  (readable only at 10:00).
- Outcomes: for B1 and B2, the 09:30-11:00 window: sign of (11:00 close - 09:31 bar open), and an event outcome (first touch of +-0.25 x daily ATR20 from the
  09:31 open, within 09:31-11:00; untouched = no call). For B3, the same over 10:00-11:00 from the 10:00 close.
- Information: hourly colour persistence in the regular session (P(next 1h bar same colour as this one), 10:30-15:30 bars).

## Reading rule (fixed now)
- A bias "holds" when it calls the window's direction right on >= 55% of days in pooled 2019-2025 AND >= 53% in at least 5 of the 6 calendar years (2019, 2020,
  2022, 2023, 2024, 2025), AND the average signed 09:30-11:00 move in the bias direction is >= 10 bp (about the size a same-day option needs over 90 minutes).
- Holds -> the entry sub-strategies (first 5-minute range break and retest, PDH retest) get their own prereg, priced as options. Does not hold -> the bias rule is
  closed; the sub-strategies would then be ordinary morning entries, already tested in other forms.

## Expected, written first
- About 50-52% for B1 and B2 (the pre-market move is mostly in the opening price already); hourly persistence near 50%. Holds about one time in eight.

## RESULT (6 Dec 2026; `pmc_result_v1.json`): does NOT hold (all three readings a coin flip)
- 1,438 days (2019 - 19 Nov 2025, reserved window and early closes out).
- B1 08:00-09:00 candle: right 50.2% of days (2019 48.9, 2020 52.9, 2022 52.7, 2023 49.8, 2024 50.6, 2025 46.2); event outcome 50.1%; signed move -0.7 bp.
- B2 09:00-09:30: 49.9%; event 48.8%; +1.1 bp. B3 the paste's full 09:00-10:00 candle vs 10:00-11:00: 51.0%; -0.3 bp.
- Hourly colour persistence (regular session): the next hour has the same colour 51.5% of the time (7,253 pairs). The claimed momentum persistence is about nil.
- Reading: the pre-market candle colour does not set the morning's direction on SPY. The bias rule is closed; the entry sub-strategies without it are ordinary
  morning entries (first-5-minute breaks and opening moves were tested in other forms and lost as same-day options).
