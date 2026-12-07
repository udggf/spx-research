# PREREG 7 Dec 2026: the exhaustion close rule on SPY daily bars 1993 - 2015, read by leg

Why: the read of the never-seen stretch (`PREREG_2026-12-07_exhaustion-close-2021-read_v1.md`) left one question open. On 23 new trades the ordinary leg
(SPY above its 200-day average) made -5 bp on 17 trades against +41 bp on 71 seen trades, while the VIX > 28 leg won 6 of 6 (11 of 11 over all data).
Is the ordinary leg's +41 bp a 2016-2025 figure, or a long-run one? And does the VIX > 28 leg hold on the crises before 2016, where it has many more nights?
Written and committed before any number. Free. Own files only; no finalised Model V1 part and no reviewed script is edited.

## Data
- SPY daily open / high / low / close, not adjusted: Yahoo file 29 Jan 1993 - 31 Dec 2014 (`~/mm/in/long_hist`), moomoo daily from 2015 with the usual
  reserved-day filter (`holdout_2021.keep`). The two sources are compared on their shared days 2010-2014 (closes within 1 cent on 98% of days, or stop).
- Dividends: Yahoo ex-dates to 2014, the current SPY file from 2015. VIX closes from 1990.
- No minute bars exist before 2016, so the rule is run in a **daily form**: every "15:56" reading becomes the day's own close / high / low, and entry and
  close exits are at the 16:00 close. Half days are ordinary sessions in this form. Everything else is the frozen rule: 200-day average of prior closes or
  yesterday's VIX > 28; IBS <= 0.15; stretch A or B; exit at the next open if it is +0.35% or more (dividends added), else at the first close above the
  previous day's high or with IBS > 0.75, at most 5 sessions; one trade at a time.
- Event veto: Fed / CPI / jobs dates before 2016 are not on file, so the 1993-2015 read has **no veto** (on 2016-2025 the veto removed about 1 trade in 20).

## Step 1, a gate: is the daily form the same rule? (2016 - Nov 2025, seen data)
The daily form with calendar K's veto is set beside the minute form's 76 trades. The 1993-2015 read is made only if all of:
- at least 60% of the minute form's entry days are daily-form entry days, and at least 60% the other way;
- the two means differ by no more than 20 bp, and the two winners shares by no more than 8 points.
If the gate fails, the daily form is a different rule, the script stops before the 1993-2015 trades are built, and the result is "NOT READ".

## Step 2, the read (signal days Nov 1993 - 31 Dec 2015), labels fixed now
Per leg, on unrounded values, the labels of the 2021 read: **CONFIRMS** (winners >= 65%, mean >= +20 bp, t >= 2), **IN LINE** (winners and mean met,
t under 2), **AGAINST** (mean <= 0 or winners < 50%), **MIXED** (anything else), fewer than 5 trades "too few".
- **Ordinary leg** (above the 200-day average): the label, and the same figures for 1993-1999, 2000-2007, 2008-2015.
- **VIX > 28 leg:** the label, and the same eras.
- Information: the rule's own year bar (positive in 60% of the years with 3 trades); the holding benchmark (mean close-to-close move of an eligible
  night times the mean hold); exit kinds; the daily form's own 2016-2025 figures by leg, without the veto.
- No "without the best N" figure.

## What is and is not new about this history
The rule itself has never been run on 1993-2015. But the history is not fresh: the dip-buy work (part 1) was built on it, cycle 32 read "close in the
bottom fifth of the day's range" on it in general form, and close-position reversal is a published effect that was strongest before about 2010. A pass
here is therefore expected and is weaker evidence than a forward pass. What the read can show is **the trend across eras**, which is the open question.

## Expected, written first
- Gate: passes (about 3 chances in 4). The last four minutes move the close-position reading on some days, so I expect 65-80% shared days.
- Ordinary leg 1993-2015: about 150-220 trades, 70-75% winners, +30 to +50 bp, CONFIRMS (4 chances in 5); smaller in 2008-2015 than in 1993-2007.
- VIX > 28 leg: about 40-70 trades, most in 1998-2003 and 2008-2011, 65-75% winners, +60 to +150 bp and wide; CONFIRMS about even odds.

## What follows
- Model V1 does not change on this file; any change to a part is the owner's decision.
- Ordinary leg CONFIRMS with no downward step across eras: the 2021-22 figure reads as a small-sample dip in a long record.
- Ordinary leg weaker era by era, or not confirmed: my registered advice is that part 3's ordinary leg should be expected nearer the new-night figure than
  +41 bp, and judged on its forward record before any real money.
- VIX > 28 leg CONFIRMS on 30 or more trades: it is the leg with the large move; the next test is that leg's nights as options on the quotes we hold.
- The next test is named in the result either way.

Script: `ecrd93_train2_v1.py`, reviewed by an independent agent before the run. train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrd93_train2_v1.py`.

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer read the script without running it. No fault in the rule, no reserved-day leak. Fixes made before any number:
1. **The gate now compares like with like.** The minute form needs 200 days of minute bars, so it cannot trade before about 19 Oct 2016, and it is blind
   for about 9 sessions around each half day. The daily form can trade on those nights. Left as written, those extra daily trades would have counted
   against the gate for a reason that has nothing to do with the rule. The gate is therefore computed on the nights the minute form could trade (its
   eligible nights, from its first one). The daily form's trades on the other nights are reported beside it as information. Thresholds unchanged.
2. Dividend rows must be unique and four a year from 1993 (was checked from 1994); prices must have no blank and no zero.
3. The result file is written with exclusive-create (one read). The key holding the rule's four bars together is named `rules_own_bars_all_four`;
   the year bar on its own is read from the by-year figures.

## Amendment 2 (7 Dec 2026, after the first start stopped on a data check, before any number)
The run stopped at the source comparison: the two daily files share 1,234 days in 2010-2014, and I had required 1,250. Cause, checked: the moomoo daily
file has holes in 2010-2012 (24 sessions missing, three rows dated on market holidays). The Yahoo file is complete there (1,258 sessions, the right count
each year 1993-2014). The moomoo file is used here only from 2015, where its session counts are right (252 in 2015). The floor is set to 1,200 shared days;
the closes on the shared days must still agree within 1 cent on 98% of them. No trade and no gate figure had been computed.

## Amendment 3 (7 Dec 2026, after the second start stopped on the same data check, still before any number)
With the floor lowered the check itself stopped the run: closes within 1 cent on 95.1% of the shared 2010-2014 days, under the 98% required. Looked at by
year (data quality only; no trade or gate figure computed): the moomoo daily file is damaged in 2011 (rows near the July gap off by dollars) and differs by
about 5 cents on 47 closes in 2012; in 2013-2014, where it is whole, 496 of 504 closes agree within 1 cent (98.4%) and the rest are 2-10 cents apart.
Highs and lows differ by more than 3 cents on about 1 day in 10 in 2014 (the two vendors do not count the same prints).
- The source check is therefore made on 2013-2014 (the two years next to the join at 1 Jan 2015), same 98% bar; high / low agreement is reported.
- I am stating plainly that this window was chosen after seeing the comparison. It is a data check, not a result, and the moomoo years that fail it
  (2010-2012) are not used anywhere in this test.
- A caution that follows: the gate certifies the daily form on moomoo bars (2016-2025), while 1993-2014 uses Yahoo bars. A few cents of difference in a
  day's high or low can move a close-position reading across 0.15 on a borderline day. The pre-2016 read is of the rule on Yahoo's bars.

## Amendment 4 (7 Dec 2026, third stop on a data check, still before any number)
The dividend check stopped the run: 2004 has five SPY ex-dates, not four. The fifth (15 Nov 2004, $0.351) is real: the fund passed on Microsoft's one-off
$3 payout. The check now expects five in 2004 and four in every other year 1993-2025. Nothing else changed.
