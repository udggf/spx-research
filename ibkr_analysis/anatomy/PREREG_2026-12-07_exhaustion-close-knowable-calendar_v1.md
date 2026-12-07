# PREREG 7 Dec 2026: the exhaustion close rule with the event calendar a trader could really have had

Written before any number. Free, data already on train2. This is a check of part 3's evidence, not a new idea: whatever it shows is reported to the owner, and any
change to Trading Model V1 is his decision.

## Why
Two gaps between the tested rule and the rule the forward recorder applies, both found by reviewers on 7 Dec:
1. The Fed list used by the backtest's veto (`official_calendar_2016_2025.json`) holds dates nobody could know the evening before: unscheduled meetings and notation
   votes (for example 23 and 31 Mar 2020, 27 Aug 2020). The backtest skipped the nights before them; a trader, and the forward recorder, would not.
2. The CPI / jobs veto started in 2021 only (stated at the time). In 2016-2020 the backtest traded the eves of CPI and jobs reports; the playbook and the forward
   recorder do not.
One of the 5 event-eve trades of the removed-nights test (20 Mar 2020, +606 bp) was the eve of an unscheduled date, so that cell was read on a wrong label.

## Calendar K (fixed now)
- Fed: the last day of each SCHEDULED meeting. 2016-2020 from the Fed's historical pages (read 7 Dec 2026; 8 a year, 2020 has 7 because the 17-18 March meeting was
  cancelled on Sunday 15 March, so on the evening of 17 March no decision was due). 2021-2025 from `macro_2021_2026.json` (built from the Fed calendar page with
  unscheduled meetings and notation votes left out).
- CPI and jobs reports: 2016-2020 from the BLS archive pages (release dates, read 7 Dec 2026: 60 each); 2021-2025 from `macro_2021_2026.json` as before. A release
  date was public at least the day before in every case, including the releases delayed in late 2025.
- Everything else is the frozen rule, the frozen exit and the same data (SPY 4 Jan 2016 - 19 Nov 2025 less the reserved year).

## Cells and reading (unrounded)
1. **Frozen rule under K (the verdict of this check).** Bars = the rule's own prereg: winners >= 65%, mean >= +20 bp, t >= 2, positive in >= 60% of the years with
   3 or more trades. Reading: STANDS or DOES NOT STAND. Reported beside it: the trades that leave and the trades that enter, each with its return.
2. **Event eve under K** (the frozen regime, the next session a Fed / CPI / jobs day under K; blocks as in the removed-nights test). Bars = that test's own: at least
   10 trades, winners >= 65%, mean >= +20 bp, t >= 2, year bar as its Amendment 1. Reading: PASS / FAIL / too few.
3. Information: the calm-downtrend cell under K (its veto changes too); the Fed dates dropped from the old list; SPX call figures are NOT rerun (the option sample
   starts in 2022, where the calendar does not change).

## Expectation, written first
- Frozen rule: about 5 to 9 trades leave (2016-2020 CPI / jobs eves) and 1 to 3 enter (nights before unscheduled Fed dates, 20 Mar 2020 among them if no trade was
  open). Mean stays between +40 and +65 bp; STANDS, about 9 in 10.
- Event eve: 7 to 11 trades once 2016-2020 has its CPI / jobs eves and 20 Mar 2020 has left; mean well under the +181 bp first shown. PASS about 1 in 5; "too few"
  about 1 in 2.

## What happens next
- Frozen rule STANDS: the figures under K replace the old ones in the record as the evidence for part 3 (old ones kept, labelled). Nothing else changes.
- DOES NOT STAND: reported to the owner at once with both sets of figures; the forward record keeps running; whether part 3 stays in Model V1 is his decision.
- Event eve: a PASS is a lead for the forward tags already running (no rule change); a FAIL or "too few" changes nothing.
