# PREREG 7 Dec 2026: the follow-through trade on real same-day SPX option quotes

Owner, 7 Dec 2026: "take this lead and keep developing it"; and on calendar 2021: "Don't open it yet. We do it until we feel comfortable, then we open it
up." Written and committed before any number. Free (quotes already on train2). Own files only; no Model V1 part and no reviewed script is edited.
Calendar 2021 and everything from 20 Nov 2025 stay closed.

Why: the frozen follow-through trade (`PREREG_2026-12-07_scorecard-follow-through-gate_v1.md`) makes +46 / +63 cents of SPY a trade in the build and check
years and loses 57 in 2024. The 2024 diagnosis (cycle log, `sft_diag_train2_v1.py`) says the direction was right two days in three and the moves were too
small. Two things are not known in option terms: whether +46 cents covers the price and spread of a same-day option, and whether the small-move year
loses less because its options were cheaper. This is step 1 of "what follows" in that plan.

## What is run (`sfo_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** the reviewed builder `sft_train2_v1.trades()` on its build span (10 Jan 2022 - 19 Nov 2025), unchanged: first 5-minute decision of the day
  with 2+ net votes, side = the card's side. FROZEN = at least 2 of gates A, C, D, E. Nothing is refitted. Self-check: the frozen SPY figures of
  `sft_result_v1.json` are reproduced (asserted) before any quote file is opened.
- **Quote days:** SPXW 1-minute quote files on train2 (`friend2_spx` 2 May 2022 on, `friend_spx` 3 Apr 2023 on; friend_spx wins where both exist), days
  up to 19 Nov 2025 only. About 920 sessions. A trade day without a file is counted and left out. Seen data: the gates were chosen on these years' SPY
  moves, so this is a costing of a seen result, not a new judge.
- **Instrument (verdict arm, ATM):** the SPXW option expiring that day, call if the card is up, put if down. Level = put-call parity at the decision
  stamp t0 (median over the 5 strikes with the smallest call-put mid gap; at least 3 strikes). Strike = the listed strike nearest the level with a valid
  quote at t0. Buy at the first valid ask in stamps t0+1 .. t0+3 (valid: ask > 0, 0 <= bid <= ask; a missing bid is 0). Sell at the bid of the first row
  in stamps 15:55 .. 15:58 (bid missing or <= 0 = $0). $2.60 a contract round trip. Result = (bid - ask - 0.026) / ask, in % of the price paid.
  No look-ahead under either reading of the quote stamp: the SPY decision is known at clock t0 and the option is bought at a stamp after it.
- **Shown beside it (information, no verdict):**
  - OTHER side (same strike, same stamps, the opposite type) and the PAIR (both): direction against size of move.
  - ITM arm: the strike nearest 0.5% in the money (call: level x 0.995; put: level x 1.005), same stamps. Less time value, closer to the share result.
  - Exits 60 / 120 / 180 minutes after t0+1 (never later than 15:55).
  - Mid-to-mid result (no spread, no commission), to show what the spread costs.
  - Groups: UNGATED (every first signal), QUIET-DAY ONLY (gate D), REJECTED (not frozen).
  - Splits of FROZEN: by year, by VIX band of the day before (< 15, 15-20, 20-28, > 28), calls and puts apart, by entry time (09:45-10:00, 10:05-10:30,
    10:35-12:00, later), and the SPY-cents result of the same trades on the same days.
- One trade a day, so the trade is the unit: t = mean / standard error over trades. No "without the best N" figure.

## Reading, fixed now (FROZEN, ATM, held to 15:55, all quote days)
- **PAYS:** mean > 0, t >= 2.0, and the mean is positive in at least 3 of the 4 calendar years 2022-2025.
- **LEAN:** mean > 0 and t >= 1.0.
- **DOES NOT PAY:** anything else.
- The quiet-year question gets its own fixed line: "the option form helps in quiet markets" if FROZEN ATM is >= 0 in the VIX < 15 band, "does not help"
  if it is below 0. 2024 is reported beside it in % and in SPY cents on the same trades.

## Expected, written first
- SPY terms on these days: about +20 to +35 cents a trade (2023 +78, 2024 -57, 2025 +40 in the earlier read; 2022 from May).
- A same-day ATM option bought near 10:15 costs roughly 0.25-0.40% of the index. An average drift of 0.03-0.05% the right way is worth about 5-8% of
  that price at half delta. Against it: the spread and commission (about 2-3%) and the usual shortfall of a bought same-day option (a few %).
- So FROZEN ATM: between -10% and +5% a trade, t under 1. Label: DOES NOT PAY 2 in 3, LEAN 1 in 4, PAYS 1 in 10.
- 2024: still negative, -15% to -40%. A cheap option does not help when the day's move on the winning side is half the usual: the price is cheap for a
  reason. VIX < 15 band: below 0 ("does not help").
- PAIR about -5% (ordinary cost of owning both). OTHER side clearly negative if the card has direction. ITM arm a little better than ATM in %.
- Calls better than puts, as in SPY terms.

## What follows
- **PAYS:** forward tally on new days in option terms (free); the 2021 read stays the owner's call.
- **LEAN:** forward tally; and one plan, written before its run, for the form the breakdown points to (strike, exit or a VIX floor), on these same days
  and labelled as seen data.
- **DOES NOT PAY:** the lead is not closed (owner's word). The result is read by where it won and lost (year, VIX band, side, entry time, ATM against
  ITM, exit) and the next step on the same lead is named in the result.
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfo_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found no look-ahead and no fault in the verdict rule, side mapping, strike rules, commission or reserved-data guards. Changes before any number:
1. **A missing exit row.** A trade whose option has no quote row at 15:55-15:58 was left out of the mean, which could be kind (a worthless option is the
   likeliest to have no row). Now a second figure counts such a trade as sold for $0. **The verdict is the harsher of the two labels.** Drops are counted
   for FROZEN apart.
2. OTHER and PAIR are computed only when both sides are at the same strike; the ITM arm has no OTHER / PAIR.
3. The SPY-cents figure beside each option figure is on exactly the same trades.
4. VIX file: rows before 2022 and after 19 Nov 2025 are not kept; sorted, no missing close.
5. Half days are left out by list as well (the builder already skips them).
6. The trades file is written after the one-read result file.
Kept as written, and said here: a missing bid counts as 0 in the validity rule (the plan's words), which can make an entry a little harsher; an exit
bid is taken as quoted. Outputs not in the plan and shown as extras only: dollars a contract, entry spread %, median premium, 2024 by VIX band.

## RESULT (7 Dec 2026): DOES NOT PAY as a whole. The direction is real; the put half and the cost eat it. Calls alone +20% a trade.
Script at the amendment 1 commit (`cae0f42`, md5 5c40e53b...), run once (`sfo_result_v1.json`, md5 0412ae56..., read-only on train2; `sfo_trades_v1.csv`).
Frozen SPY figures reproduced (asserted). 933 trade days; 57 without a quote file, 7 half days, 2 without a level; 867 costed, 452 of them FROZEN (of
484; no frozen trade lacked an entry or an exit row, so both verdict figures are the same). Seen data: a costing, not a judge. % of the price paid.

**Verdict cell (FROZEN, ATM, bought at the ask, sold at the 15:55 bid, $2.60): +3.3% a trade, t 0.47, 37% winners, median -74%. DOES NOT PAY.**
- Median price paid $1,120 a contract; +$36 a contract a trade. Entry spread 1.8% of the price.
- Mid to mid (no spread, no commission): +7.4% (t 1.02). So the spread and commission cost about 4 points.
- OTHER side, same strike: -22.1% (t -3.7). The card's side beats the opposite side by 25 points: the direction is real.
- PAIR: -8.1% (t -2.3). The days are not bigger than priced; owning both loses the usual amount.
- ITM arm: +3.1% (t 0.80), 47% winners, median -8%. Same mean, a much smoother ride. Exits: 60 min +2.0%, 120 +1.3%, 180 +1.6%: a clock exit adds nothing.
- The same 452 trades in SPY terms: +40.8 cents (t 1.92).
- By year: 2022 (from May) +14.2%, 2023 +21.1%, **2024 -14.2%**, 2025 -5.0%. Two of four positive. In SPY cents: +122, +78, -57, +41.
- By VIX the day before: under 15 **-8.0%** (117 trades); 15-20 +13.5% (t 1.19); 20-28 -1.5%; over 28 +8.7% (29).
  **Quiet-market line: "does not help".** The cheap option of a quiet day does not rescue the trade. 2024 under 15: -9.6%; 2024 at 15-20: -28.1%.
- 2024 OTHER side +12.0% (every other year -31 to -37): in 2024 the card had no direction at all.
- **Calls +20.1% (203 trades, t 2.06, 45% winners, +$258 a contract; ITM calls +12.6%, t 2.18, 56% winners). Puts -10.4% (249 trades, t -1.04).**
  Not just a rising market: a call on a day the card said DOWN lost 21.7%; a put on a day it said UP lost 22.7%.
- By entry time: 09:45-10:00 +23.2% (140, t 1.75); 10:05-10:30 **-24.7%** (120, t -2.6); 10:35-12:00 +18.7% (135); after 12:00 -23.0% (57).
- UNGATED -0.8% (867). QUIET DAY ONLY +3.9% (295; ITM +5.7%). REJECTED -5.3% (415): the gate separates by 9 points in option terms, t under 1.

**Against what was written first:** FROZEN ATM -10% to +5%, t under 1: came +3.3%, t 0.47. DOES NOT PAY (given 2 in 3): came. 2024 -15% to -40%: came
-14.2%, a little better. Under VIX 15 below zero: came -8.0%. PAIR about -5%: came -8.1%. OTHER clearly negative: -22.1%. Calls better than puts: yes,
by 30 points. ITM "a little better in %": the mean is the same; it is the winners' share and the median that improve.

**Why it does not pay, by where it won and lost:**
- The card picks the side (25 points over the opposite option). That part is real in option terms too.
- Half the trades are puts, and the puts lose 10%: a put after a morning fall is bought dear (the fall has raised its price) and the market more often
  takes the fall back. The calls make 20%.
- A same-day ATM option is a 37%-winners instrument (median -74%): +41 cents of SPY on average is small beside that swing, and 4 points go to the spread.
- 2024: the card had no direction that year (the opposite side made +12%), so no option form of the same trade could have helped.

**What follows (the DOES NOT PAY branch: the lead stays open; next step on the same lead):**
Seen-data warning first: calls / puts and the entry-time bands are splits read after the result. "Calls better than puts" was written before this run
and before it held in SPY terms in both periods (2019-20: +79 / +52; 2022-25: +77 / +20), so it is the one split with support outside these quotes.
1. **Next test, named now:** the losing trades in option terms. 63% of the trades lose and the median is -74%; the 2024 diagnosis says the large losers
   went wrong almost at once (16 of 21 were never 100 cents up). A written early-out (sell at the bid when SPY has not moved the trade's way a set time
   after entry) and no hold through a Fed decision, on these same quote days, calls and puts apart, with the unconditional clock exit above as the control
   (it adds nothing, so any gain must come from the condition). Plan and review first.
2. A forward tally of the frozen trade in option terms on new days, calls and puts apart (free).
3. Calendar 2021 stays closed on the owner's word.
Model V1 does not change on this file.
