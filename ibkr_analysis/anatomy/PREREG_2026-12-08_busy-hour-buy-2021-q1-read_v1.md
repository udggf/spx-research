# PREREG: the busy-hour buy at 2 points on 4 Jan - 31 Mar 2021 (written 8 Dec 2026 ~09:38 AEST, before any number)

Owner, 8 Dec 2026, after the Fable audit: "Open up 2021 firsr 3month for 2point". This is his word for one read of the first three months
of the reserved year 2021, for this one rule. April - December 2021 and 20 Nov 2025 onward stay closed.

## Why these days are clean
2021 was hidden when the card's votes were chosen, when its weights were fitted (2017-18, 2019-20, 2022 - Nov 2025), when the busy cutoffs
were set (screening years) and when "2 points in a busy hour" was picked. Nothing in the rule has seen these days.

## The rule, unchanged (`hb_frozen_v1.json`, weights `svs8_result_v1.json`, cutoffs `hbz_cuts_v1.json`)
- Decisions 10:35 .. 14:35 on 4 Jan - 31 Mar 2021 (61 sessions, 305 decision rows in the dataset; counted by date only).
- MAIN (U2): the card's net score >= 2 AND the last hour's realised volatility above the slot's frozen cutoff -> buy, close t+1 to close
  t+61, minus 9c per $680.
- Look-back: 1-minute bars from 2 Nov 2020. The six sessions 23 - 31 Dec 2020 (a guard margin, not part of 2021) are loaded as look-back
  only; no outcome is computed on them. Said now because it goes one step past the owner's words.

## Bars (few trades are expected: the past rate is about 25 a year, so about 6 here; more if the quarter was busy)
- Under 10 trades: TOO FEW. The numbers are reported as description and decide nothing.
- 10 or more: HOLDS if the mean after cost is above zero AND the mean before cost is above the "buy every busy hour" mean on the same
  days. FAILS if the mean after cost is zero or below. NOT SEPARATED if positive but not above the every-busy-hour mean.
- The day-unit score is reported; with this many trades it cannot reach a significance bar and none is set.

## Beside it, same days (description; the audit's missing baselines)
U1 (net >= 1, busy); every busy hour bought; busy hours with net < 2; busy hours bought when the last hour rose and sold when it fell;
net >= 2 outside busy hours; counts by month and slot. Shares only: no option quotes are bought or read.

## What follows
HOLDS: the rule keeps its forward record and card v2 is built beside it. FAILS or NOT SEPARATED: "the card's direction in a busy hour" is
not shown to add to "busy hours move", and the next design starts from the baseline that did best here, tested on other years. TOO FEW:
nothing changes, the forward record decides. Either way this quarter is spent for this rule and is logged in the reads ledger.

## RESULT (8 Dec 2026 ~09:39 AEST; one run; `hb21_result_v1.json`)

**TOO FEW by the written rule: ONE trade. It decides nothing. The description beside it is against the rule.**
- 61 sessions, 305 decision rows, 80 busy hours on 29 days.
- MAIN (2 points, busy): 1 trade, 6 Jan 2021 at 14:35 (net 2.6), -297c before cost. Expected about 6; the card almost never reached
  2 points in a busy hour this quarter.
- 1 point, busy: 13 trades on 9 days, -81.0c before cost, right 31%.
- Every busy hour bought: 80 trades, +27.3c before cost (+18.3c after), right 56%. Busy hours with the card under 2 points: +31.4c.
- Busy hours, following the last hour's direction: -50.1c (right 41%). So fading the last hour made about +50c.
- 2 points outside busy hours: 47 rows, -8.9c. All hours: +11.8c.
- By month, every busy hour: January +2.6c (25), February +42.5c (19), March +36.4c (36).

**Mechanism.** In this quarter a busy hour was mostly a sell-off inside a rising market, and the next hour bounced: buying every busy hour
made money and following the last hour lost it. The card's up votes are continuation votes (an hourly turn up, a push, a breakout), so in
busy hours it was mostly silent or pointed down, and where it did say up (1 point) it was late: 31% right. The card's direction took
value away from "busy hours bounce" here; it did not add to it.

**What this does to the claim.** Formally nothing (one trade). In substance it matches the audit: the busy-hour edge may be "busy hours
move, and in a rising market they bounce", not the card's direction. That is the next test.

**Spent:** 4 Jan - 31 Mar 2021 for the busy-hour buy and these baselines. April - December 2021 and 20 Nov 2025 on stay closed.
