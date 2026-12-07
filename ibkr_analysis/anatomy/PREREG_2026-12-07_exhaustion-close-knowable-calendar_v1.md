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

## Amendment 1 (7 Dec 2026, after the independent review, before the first run)
No blocker. The hard-coded Fed, CPI and jobs dates were checked one by one by the reviewer (all correct). Changes, none to the bars:
- Proof, not a count, that the 2021-2025 Fed days are scheduled-only: they must equal the old official list less the one notation vote (22 Aug 2025). The run stops
  unless the dates dropped from the old list are exactly 11 Oct 2019, 23 Mar 2020, 31 Mar 2020, 27 Aug 2020 and 22 Aug 2025, and none is new.
- **Convention, fixed now: a release on a market holiday does not veto**, because the veto looks at the next SESSION, exactly as the forward recorder does. Two CPI
  reports fell on Good Friday (14 Apr 2017, 10 Apr 2020). One known trade is touched: 13 Apr 2017 (+70.7 bp) stays in the rule.
- The loop and the rule are checked against each other under K; the removed-night cells keep the test's own consistency check.
- Trades a year are shown for old and new on the same basis (session-span years; the first result divided by 8.9 calendar years).
- A leaving trade with no event the next session is labelled "displaced" (a trade that enters under K was open).
- Disclosure: while checking, the reviewer read the stored trade list and saw that four old trades sit on 2016-2020 CPI / jobs eves (10 Aug 2017 +119.3, 10 Oct 2018
  -50.0, 1 Aug 2019 -240.1, 11 Aug 2020 +86.0; together -84.8 bp). So part of the answer was visible before the run, after the rules were fixed; it is fewer leavers
  than the 5 to 9 expected. The effective window is 18 Oct 2016 - 22 Dec 2020 and Oct 2022 - Nov 2025 (200-day warm-up), so the Jan - Oct 2016 dates do nothing.

## RESULT (7 Dec 2026, after Amendment 1; `ecrk_result_v1.json`, one run): the frozen rule STANDS; event eve "too few"
- Self-checks: the old calendars give 79 / 11 / 5 as on record; the Fed dates dropped are exactly the five named; the rule and the loop agree under K.
- **Frozen rule under K: 76 trades (10.5 a year on session-span years; the old 79 are 11.0 on the same basis), +64.0 bp a trade (bar +20), 78.9% winners (bar 65%),
  t 3.87 (bar 2), 7 of 8 years positive (bar 60%): STANDS.** Old figures: 79 trades, +52.8 bp, 77.2%, t 3.55.
  Years: 2016 +5.9 (4), 2017 +47.0 (5), 2018 -10.8 (8), 2019 +38.1 (8), 2020 +164.6 (14), 2023 +29.7 (19), 2024 +35.4 (10), 2025 +145.1 (8).
- What changed: four trades leave, all 2016-2020 CPI / jobs eves (10 Aug 2017 +119.3, 10 Oct 2018 -50.0, 1 Aug 2019 -240.1, 11 Aug 2020 +86.0: together -84.8 bp),
  and one enters (20 Mar 2020, +606.1 bp, the night before the unscheduled 23 Mar 2020 announcement). Most of the rise from +52.8 to +64.0 is that one trade
  entering (the other 75 trades average +56.7 bp). 2023-2025 is untouched, so the option figures on record do not change.
- **Event eve under K: 7 trades in 7.2 years (bar 10): too few.** +37.7 bp, 6 of 7 won, t 0.79; the one loser is the jobs eve of 1 Aug 2019 (-240.1).
  By event: CPI 3 trades +85.9, jobs 3 trades -8.6, Fed 1 trade +32.2. The +181 bp first shown for this cell came from the wrongly labelled 20 Mar 2020 night.
- Calm downtrend under K (information): unchanged, 11 trades, +33.6 bp, 82% winners, t 1.74.
- Against the expectation written first: fewer leavers than guessed (4, not 5 to 9); one entrant as guessed; the mean (+64.0) is at the top of the +40 to +65
  range; STANDS as expected. Event eve: 7 trades, "too few", the more likely outcome named.
- Reading: part 3's evidence holds with the calendar the forward recorder actually applies, and the veto earns its place a little (the vetoed eves average
  -21 bp on 4 trades in 2016-2020 and +38 bp on 7 over the whole sample, against +64 for the kept nights). Nothing changes in the rule or in Trading Model V1.
  The figures under K are now the evidence line for part 3; the old ones stay on file, labelled.
