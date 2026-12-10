# NOTE: sc6 60-minute long rows priced as real same-day calls, a LOOK on already-seen years (v1)

Written 10 Dec 2026 before any option price of these rows is read. Owner: "Go" (to "Shall I run the option-price check?").
**This is a look, not a test.** The judged years 2017, 2019, 2022 were already read by sc6 (`PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md`).
It answers one practical question: do the scorecard's 60-minute long calls come near paying for real options? Its only use is the decision
below. US$0; no new data; 2021 and everything from 20 Nov 2025 on stay closed.

## Rows
- sc6 form A and form B, H = 60, all days: the **long** rows on the judged years, from sc6's own fit (train years only, as in the run).
  Check: the counts must equal the run's (A 7,796; B 7,423) before any price is read; if not, stop.
- Only days with a same-day expiry in `~/mm/in/opra_0dte` (as gmt).
- **Trades, one at a time per cell:** the first long row of the day is entered; exit 60 minutes later; the next long row at or after the
  exit may enter. Also shown: every long row (overlapping), mean only.

## Pricing (as `gmt_train2_v1.py`)
- Same-day-expiry SPY calls: **ATM** (strike nearest the close at T) and **ITM1** (highest strike at least $1 below). Ask at entry, bid at
  exit, each the last quote in the 3 minutes up to the time. Commission $0.013 per share-equivalent round trip (v3).
- Return per trade = (bid_out - 0.013) / ask_in - 1.
- **Baseline, "always call":** on the same days, the same one-at-a-time rule applied to every decision row (enter at 09:35, then each
  exit), same forms and pricing.

## Readout and words (fixed now)
- Mean return per trade, day-clustered t, by year, win rate, median; long-call mean minus baseline mean with its day-clustered se.
- **CLEAR LOSS:** the 95% range of the mean return per trade is wholly below 0. **BREAK-EVEN OR BETTER:** point mean >= 0.
  **UNCLEAR:** otherwise. Given for each form (A, B) x strike (ATM, ITM1).
- **Decision fixed now:** if form A is CLEAR LOSS at both ATM and ITM1, the live build is not started; the next step is a stronger
  scorecard. Otherwise the live build goes to the owner with these numbers.

## RESULT (10 Dec 2026, `sc6_optlook_v1.py`, md5 ce25b727363713c439608f59287d62ec; `sc6_optlook_v1.json`, `sc6_optlook_v1.log`)
Run once on train2 (05:01-05:05 UTC, 245 s). sc6's build / prep / fit / scores / classify re-used unchanged (its `run` not called;
sc6_result_v1.json and its `.started` marker untouched, md5 26cc398f... before and after). **Count check passed: A 7,796, B 7,423 judged
long rows**, train thresholds (p80, p20) equal to the run's (A 7.755 / -5.075; B 7.769 / -4.965), so prices were read.
Same-day-expiry days among the judged rows: A 422 of 743 days (long rows on them 4,676 on 234 days); B 319 of 494 (4,922 on 187 days).
One-at-a-time trades scheduled: A 725, B 711; baseline (09:35, 10:35, ... 14:35, six a day) A 2,532, B 1,914.
Fills made explicit in the script: the trade schedule is fixed by the rows before any quote; "close at T" is sc6's own clock price
(the one its R_60 uses, checked to reproduce R_60); baseline "same days" = every judged same-day-expiry day of the form.
Return = (bid_out - 0.013) / ask_in - 1; percent per trade; t and se day-clustered.

| form | strike | n trades | days | mean % | t | median % | win % | 95% range % | baseline mean % (n) | long - baseline % (se) | by year mean % (n) | WORD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | ATM  | 725 | 234 | -5.97 | -2.89 | -12.37 | 40.6 | -10.02 .. -1.93 | -8.30 (2,532) | +2.32 (1.76) | 2017 -5.47 (110); 2019 -10.71 (284); 2022 -2.08 (331) | **CLEAR LOSS** |
| A | ITM1 | 725 | 234 | -2.19 | -1.86 | -2.39 | 46.3 | -4.50 .. +0.12 | -3.06 (2,532) | +0.87 (1.04) | 2017 -0.43 (110); 2019 -3.18 (284); 2022 -1.93 (331) | **UNCLEAR** |
| B | ATM  | 711 | 187 | -4.15 | -1.73 | -12.67 | 40.9 | -8.85 .. +0.55 | -7.24 (1,914) | +3.09 (1.83) | 2019 -6.83 (221); 2022 -2.94 (490) | **UNCLEAR** |
| B | ITM1 | 711 | 187 | -2.21 | -1.31 | -3.82 | 46.0 | -5.50 .. +1.09 | -3.43 (1,914) | +1.22 (1.27) | 2019 -1.36 (221); 2022 -2.58 (490) | **UNCLEAR** |

Baseline by year: A ATM 2017 -11.56, 2019 -10.24, 2022 -4.48; A ITM1 2017 -1.92, 2019 -2.93, 2022 -3.89; B ATM 2019 -10.24, 2022 -4.48;
B ITM1 2019 -2.93, 2022 -3.89. Median ask (long trades / baseline): A ATM 0.69 / 0.63, A ITM1 1.87 / 1.85, B ATM 1.16 / 0.86, B ITM1 2.16 / 1.96.

**Overlapping, every long row (mean only):** A ATM -6.17% (4,676), A ITM1 -1.98% (4,676), B ATM -1.94% (4,922), B ITM1 -0.95% (4,922).

**Missing quotes:** none. For every form x strike and every set (one-at-a-time long, overlapping long, baseline): no close 0, no strike 0,
no entry ask 0, no exit bid 0.

**Reading.** No cell has a point mean at or above 0: every form x strike loses money per trade after the spread and commission. The long
calls lose less than always-call in all four cells (+0.9 to +3.1 points), none of those differences beyond about 1.7 se. ITM1 loses about a
third as much as ATM. Form A ITM1 is UNCLEAR only because its 95% range reaches +0.12%.

**Decision (as fixed above):** form A is CLEAR LOSS at ATM but UNCLEAR at ITM1, so it is not CLEAR LOSS at both strikes: **the live build
goes to the owner with these numbers.** No cell is BREAK-EVEN OR BETTER.

**Owner (10 Dec), to the offer of a deeper in-the-money look ($3 / $5 ITM):** "No need". Not run. The live S6 build is not started;
the draft (`DRAFT_2026-12-10_forward-record-S6_v1.md`) stays a draft.
