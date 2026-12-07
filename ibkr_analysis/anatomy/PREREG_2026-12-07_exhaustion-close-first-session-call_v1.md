# PREREG 7 Dec 2026: what a next-day call gets from the exhaustion close signals (first session only)

Owner, 7 Dec 2026: "Go". Written and committed before any number. Free. Own files only; no finalised Model V1 part and no reviewed script is edited.

Why: the share rule holds up to five sessions and its losses sit in the long holds (day 4, day 5 and the time exit). A next-day call holds one session
and cannot lose more than its price. The share figures therefore do not say what the option gets. This test measures the first session alone.

## Signals (no new selection)
The entry days of the daily-form trades already built in `PREREG_2026-12-07_exhaustion-close-daily-1993-2015_v1.md`: 319 trades with signal days 1993-2015
and 96 with signal days 2016 - Nov 2025 (usual reserved-day filter, no event veto). The script must rebuild exactly 319 and 96. Legs as before: ordinary
(above the 200-day average) and VIX > 28.

## Measured for each signal night D
- Share moves, dividends added: close of D to the next open; close of D to the next close.
- **A modelled one-day at-the-money call, held to the next close:** pay-off = the rise to the next close if positive, else zero; cost = k x 0.3989 x
  VIX(D) / sqrt(252), in % of price. Result = pay-off / cost - 1, in % of the price paid.
- **k is taken from real quotes, not assumed.** `cycle38_sessions_v1.csv` holds the real 16:01 ask of the at-the-money SPX call expiring next session for
  every session 2 May 2022 - 19 Nov 2025 (later rows are reserved and are dropped unread). k = the median of real ask / plain formula. It is computed on
  all those sessions and again on the signal nights among them; **the dearer of the two is used** (if fewer than 15 signal nights have quotes, the
  all-sessions k is used and that is said).
- Control: the same modelled call on every eligible night of the same era.

## Honest limits, stated now
- This is a model for 1993 - Apr 2022: one-day index options did not trade then, and VIX is a 30-day reading. It answers "what would today's pricing have
  charged for these nights", no more. Real quotes exist only from May 2022 and are shown beside the model for those nights.
- Held to the close only. The 09:36 exit that part 3 reports cannot be modelled from daily bars; it is shown from real quotes for 2022-2025.
- VIX(D) is the 16:15 close, a few minutes after the entry; it sets the modelled cost only, never the choice of night.
- Model check, reported: on the real-quote sessions, the modelled result against the real one (bought at the ask, sold at the 15:55 bid, $2.60 a
  contract): the two means and their correlation. If the correlation is under 0.8 the model is called unreliable in the result.

## Reading, fixed now (modelled call, unrounded values)
- **PAYS:** mean at least +10% of the price paid, t at least 2, and above the every-night control with Welch t at least 2.
- **LEAN:** mean above zero and above the control.
- **DOES NOT PAY:** anything else. Fewer than 10 nights: "too few".
- **Verdict cells:** (1) ordinary leg, signal years 2008 - 2025, the era that matters for trading; (2) VIX > 28 leg, all years together.
- Information: both legs in 1993-1999, 2000-2007, 2008-2015, 2016-2025 and 1993-2007; the share moves; winners share; the real-quote figures.
- No "without the best N" figure.

## Expected, written first
- k between 0.9 and 1.2. Every-night control: about -5% to -15% (options usually cost more than the move delivers).
- Ordinary leg 2008-2025: next-close move about +10 to +20 bp against a cost near 0.45% of price; modelled call 0% to +10%: LEAN.
- VIX > 28 leg: large moves both ways against a cost near 0.9% of price; mean +10% to +30% with a wide error; LEAN or PAYS about evenly.

## What follows
- Model V1 does not change on this file. The forward paper record is the judge of part 3.
- A leg that DOES NOT PAY in its verdict cell: my registered advice is that its option trades should not be sized up on the share evidence.
- A leg that PAYS: the same nights go to the real quotes we hold (2022-2025) as the confirming read, already partly in the part 3 option figures.
- The next test is named in the result.

Script: `ecrfs_train2_v1.py`, reviewed by an independent agent before the run. train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrfs_train2_v1.py`.

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found no fault that would give a wrong result. Changes made before any number:
1. The real-quote rows are used only where the option's own exit session is the next session in the price file (a missing option day could otherwise
   pair a two-session option with a one-session move). Rows from 20 Nov 2025 are no longer even parsed.
2. **High-VIX nights pay a dearer cost.** One-day options may cost more against VIX when VIX is high, which would have flattered the VIX > 28 leg.
   A second k is taken from the real-quote sessions that follow a VIX close above 28 (if there are 15 or more); on every night after a VIX close above
   28, signal or control, the cost uses the dearer of the two k. Both k are reported.
3. The 0.8 bar on the model check is tested on the unrounded correlation. Signal nights dropped for a missing VIX close are counted in the result.

## RESULT (7 Dec 2026): ordinary leg LEAN (2008-2025); VIX > 28 leg PAYS (all years). Modelled for the years before May 2022.
Script at the amendment 1 commit, run once (`ecrfs_result_v1.json`, read-only on train2). 319 + 96 signals rebuilt; none dropped.

**The cost model against real quotes (876 sessions, May 2022 - Nov 2025):**
- A real one-day at-the-money SPX call costs 0.34% of price at the median: 0.77 of the plain VIX formula on all sessions, 0.82 on the 38 signal nights
  (used), 0.94 after a VIX close above 28 (63 sessions; used on those nights). I had expected 0.9 to 1.2: these options are cheaper against VIX than I assumed.
- Model check: correlation with the real result 0.949 (bar 0.8, reliable). The model is about 4.5 points kind (+2.7% against the real -1.7% on every
  session; +26.4% against +18.9% on the signal nights): it has no exit spread and no fee. Take 5 to 8 points off every modelled figure below.

**Verdict cell 1, ordinary leg, 2008-2025: LEAN.** 175 nights. Modelled call +17.6% of the price paid a trade, t 1.64, 41% winners; the same call on
every night -4.1%; difference +21.7 points, Welch t 1.99. PAYS needed t 2 on both and missed both narrowly.
- By era: 1993-99 +0.4% (80), 2000-07 +27.7% (86), 2008-15 +13.4% (89), 2016-25 +21.9% (86). All years: 341 nights, +16.1%, t 2.16, Welch 2.52.
- The share move does not explain it: to the next close +8.2 bp against +5.3 bp on any night. The call's gain comes from the day after a signal moving
  more, in either direction, than the option's price allowed for. The typical trade loses half its price (median -53%); the mean is made by the large wins.

**Verdict cell 2, VIX > 28 leg, all years: PAYS.** 74 nights. Modelled call +49.8% a trade, t 2.47, 50% winners; every-night control -3.1%; Welch t 2.61.
Cost 0.98% of price; move to the next close +72 bp.
- By era: 2000-07 +8.9% (25 nights), 2008-15 +76.2% (36, t 2.42), 2016-25 +60.8% (10). 1993-2007 together +11.8% (28); 2008-2025 +72.9% (46, t 2.66).
- Caution: the cost scale for these nights (0.94) comes from 63 sessions of 2022 and 2025 with VIX near 30. It is applied to 2008 nights with VIX at 45 to 80,
  where no such option existed. The 2008-2015 cell carries the verdict.

**Real quotes on the 38 signal nights that have them (both legs, May 2022 - Nov 2025, information):** sold at 09:36 +7.8% a trade (t 0.77, 47% winners);
sold at 15:55 +18.9% (t 0.78, 39% winners). Every session: -0.2% and -1.7%. Positive, the right side of the control, not significant on 38 nights.

**Against what was written first:** k was lower than expected (0.77-0.82, not 0.9-1.2) and the every-night control milder (-3% to -4%, not -5% to -15%).
Ordinary leg: LEAN as expected, larger than expected (+17.6% against 0% to +10%). VIX leg: PAYS, larger than expected (+50% against +10% to +30%).

**What it says, plainly:**
- The option form of these signals looks better than the share form suggested, in both legs, because a call's loss stops at its price and the long holds
  where the share rule loses are never reached.
- It is not mainly a bet on direction. In the ordinary leg the average rise is small; the call gains because the next day is bigger than priced.
- Winners are 40 to 50% of trades. This is a "many small losses, some large wins" trade; sizing has to assume runs of losses.
- It is a model before May 2022 and 38 nights of real quotes after. It does not replace the forward record.

**What follows, by the branches fixed above:** no leg DOES NOT PAY, so no advice against is registered. The VIX leg's confirming read on real quotes is the
handful of 2022 and 2025 nights already inside the 38. Model V1 is not changed by this file.

**Next test, named now:** direction or size of move? On the same nights, the modelled one-day PUT and the call + put pair, against every night, by leg
and era. If the put also gains, these nights are under-priced for movement (a both-sides trade); if only the call gains, the signal's direction is
earning it. Same cost model, same files, free; real put quotes for 2022-2025 exist on train2 and would be the confirming read.
