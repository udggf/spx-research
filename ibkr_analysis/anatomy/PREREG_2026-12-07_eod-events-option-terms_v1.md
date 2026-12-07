# PREREG 7 Dec 2026: the cycle 32 end-of-day events, scored on a one-day option instead of the share move (SPY daily, 1993 - Nov 2025)

Written and committed before any number. Free. Own files only; no finalised Model V1 part and no reviewed script is edited.

## Why this test, and why it is not a repeat
- Trading Model V1 has about 22 trade days a year. The goal needs several times that many nights with an edge, so the open question is **more nights**.
- Cycle 32 screened 34 end-of-day events on SPY and ranked them by the **share move** to the next close. Its stage 2 then priced the share-chosen days as real
  next-day SPX calls on 3.5 years: -2.1% a trade, and -25% on the "stack" days outside the dip-buy signal. Closed in that form.
- Today's put-and-pair result showed that shares and one-day calls **do not rank nights the same way** (1993-99: the best share era for the exhaustion close,
  and a call that made nothing; 2016-25: half the share gain, a +22% call). A call is paid by large up days, not by the average move.
- Today's cost model (a one-day at-the-money option priced from that night's VIX, scaled to real SPX asks; correlation 0.95 with real results) can price an
  option on every night since 1993. No earlier screen could. So: the same fixed event list, ranked by the **option's own result**, on 32 years instead of 3.5.
- What is the same as cycle 32: the 34 events (copied, not changed), the walk-forward (60 months back, lead at t 1.5, at least 40 events), the shuffles.

## Data
- SPY daily, dividends and VIX as in `ecrd93_train2_v1.daily()` (Yahoo to 2014, moomoo from 2015, usual reserved-day filter: nothing from 20 Nov 2025 on; the
  stretch 23 Dec 2020 - 7 Jan 2022 is hidden by the standard filter, and Jan - Oct 2022 is warm-up for the 200-day average).
- Real one-session SPX call asks: `cycle38_sessions_v1.csv`, used for the cost scale only (never the outcome), rows before 20 Nov 2025.

## What is measured
- Night D is eligible as in cycle 32 (200-day average, 20-day swing and VIX known; a next session in the same stretch; not the last month of a stretch).
- Standard move z = (next close + dividend) / close - 1, divided by the plain cost 0.3989 x VIX(D) / sqrt(252).
- **Call** result = max(z, 0) / k - 1; **put** result = max(-z, 0) / k - 1; x 100 = % of the price paid. The put is priced like the call (assumption).
- **k, the cost scale, dearer of:** the all-session median of real ask / plain cost (0.774, must be reproduced); the same median on the event's own nights
  among the real-quote sessions (if 15 or more: an event night may be dearer than an ordinary night, and that must not flatter the event); and after a VIX
  close above 28 the high-VIX median (0.94). The every-night control uses the all-session scale (with the high-VIX rule).
- **Cells:** each of the 34 events x {call, put} = 68. Only buying: a cell is a **lead** for month M if, on the 60 months before M, it has at least 40 nights
  and its mean result is above the every-night result of the same instrument in those months with t >= 1.5. Month M is traded with those leads.
- **Lead book:** every (lead cell, night) of the traded months; figure = the result minus the every-night mean of that instrument; t clustered by night.
- **Tradeable book:** one trade a night: call if more call leads than put leads fire, put if fewer, nothing if equal; priced at the dearest k of the leads
  that fire. Shown for all nights and for **nights that are not daily-form exhaustion close signals** (the new nights; this is the verdict cell).
- **Shuffles:** 100 runs with z shuffled among nights of the same year x VIX range (under 16 / 16-22 / over 22) x side of the 200-day average.

## Reading, fixed now (unrounded)
- **PERSIST (option terms):** lead-book excess above 0 with night-clustered t >= 2.5, and that t above the 95th percentile of the 100 shuffles.
- **MONEY (modelled), on the new nights of the tradeable book:** mean at least +15% of the price paid (the +10% bar plus the 5 points the model is kind
  by), t >= 2, mean above 0 in each of 1998-2009, 2010-2019 and 2020-2025, and at least 20 nights a year.
- **Both met -> stage 2, the confirming read on real quotes**, written as its own addendum before any quote is read: the tradeable book's call nights after
  Oct 2022 that are not Model V1 days, real 16:01 ask to the 15:55 bid after $2.60. Only a pass there is put to the owner for a forward record.
- **Otherwise: CLOSED.** End-of-day events on SPY are then closed in option terms as well as in share terms.
- Information: leads by event and instrument; how many leads are puts; by period; nights a year; the full-sample table of each event (share move, call and
  put result) and the rank correlation between the share ranking and the call ranking of the 34 events. No "without the best N" figure.

## Honest limits, stated now
- A model before May 2022: one-day index options did not trade, VIX is a 30-day reading, and the cost scale of 2022-2025 is applied to 1993. It answers
  "what would today's pricing have charged", no more. Take 5 to 8 points off every modelled figure.
- This history is not fresh: cycle 32 read the same events on it in share terms, and the dip-buy and exhaustion work was built on it.
- The record is against it: the share-chosen days lost on real quotes. I am testing whether choosing by the option's own result finds different nights.

## Expected, written first
- Rank correlation between share ranking and call ranking of the events: about 0.6 to 0.8 (mostly the same, not identical).
- Leads: mostly calls after the weak-close events (2-day RSI low, three closes down, big down day, close under the lower band, close in the bottom fifth);
  few put leads. Lead-book excess +2 to +6 points, t between 1.5 and 2.5. **PERSIST: about 1 chance in 4.**
- Tradeable book on the new nights: +3% to +10%, under the +15% bar. **MONEY: about 1 chance in 8.**

## What follows
- Model V1 does not change on this file. The next test is named in the result either way.

Script: `eodo_train2_v1.py`, reviewed by an independent agent before the run. train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I eodo_train2_v1.py`.

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer read the script without running it: no look-ahead, no reserved-day leak, the 34 events are exact copies, no blocker. Changes before any number:
1. **"New nights" made stricter.** The verdict cell now leaves out every night the daily-form exhaustion rule signals, including the signals its
   one-trade-at-a-time rule skips (part 3 buys a one-day call on every signal). The looser definition (the 415 trade entries only) is shown as information.
2. The MONEY test uses unrounded values for nights a year and for each period's mean, as the plan says.
3. The one-trade-a-night book is priced at the dearest cost scale of every lead that fires that night, either side (was: the chosen side only).
4. Information added: the share of lead rows that come from events whose call AND put both lead in the same month.
**How a pass must be read (the reviewer's point, accepted):** the pay-off is one-sided, so an event can beat the control simply because the day after it is
larger relative to a 30-day VIX than a real one-day option would allow for; real one-day prices reprice more than VIX does, the event's own cost scale is one
number from 2022-2025, and the shuffles do not remove this. An event leading on both the call and the put is the sign of it. MONEY is an absolute bar with
no control of its own; the shuffles' 95th percentile for the new-nights mean is quoted beside it. A pass therefore only opens stage 2 (real quotes), nothing more.
Nights a year are per 252 eligible traded nights (hidden stretch and warm-up are not counted as time). For months traded in 2022-2025 the 60 calendar months
before hold about 38 months of data.
