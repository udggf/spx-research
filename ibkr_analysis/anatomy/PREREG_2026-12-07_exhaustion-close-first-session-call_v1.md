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
