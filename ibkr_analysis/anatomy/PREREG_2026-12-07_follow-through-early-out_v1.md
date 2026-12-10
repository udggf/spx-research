# PREREG 7 Dec 2026: an early way out for the follow-through trade, in real option prices

Owner, 7 Dec 2026, on the 2024 losses: "we'll have to look at why it lost ... We can tackle it in those situations." Written and committed before any
number. Free. Own files only; no Model V1 part and no reviewed script is edited. Calendar 2021 and everything from 20 Nov 2025 stay closed.

Why: on real same-day SPX quotes the frozen trade makes +3.3% of the price paid, with 63% of trades losing and a median of -74%
(`PREREG_2026-12-07_follow-through-option-quotes_v1.md`). The 2024 diagnosis says the large losers went wrong almost at once (16 of 21 never got 100
cents up), and one of the two worst days was a Fed decision day. A clock exit for every trade adds nothing (+2.0% at 60 minutes). The question here is
whether a CONDITION can tell the trade that is not working, early enough to sell the option while it still has a price.

## What is run (`sfe_train2_v1.py`, one run, reviewed by an independent agent first)
- The same trades, days, strike, entry and costs as the option-quote test (FROZEN, ATM option on the card's side, first valid ask in stamps
  t0+1..t0+3, $2.60 round trip, % of the price paid). Self-check: the HOLD figure of `sfo_result_v1.json` is reproduced (asserted).
  Seen days (May 2022 - 19 Nov 2025): this is a design step, not a judge.
- **Arms, all fixed now. Each is compared with HOLD (sold at the 15:55 bid) on the same trades:**
  - **E30 / E60:** 30 / 60 minutes after the SPY entry bar (t0+1), if SPY's close is not beyond the entry price in the trade's direction (call: at or
    below it; put: at or above it), sell at the bid of the first quote row in the next 3 stamps. Otherwise hold to 15:55.
  - **STOP50:** from the stamp after the buy, the first stamp at which the option's bid is at or below half the price paid triggers a sale at the bid
    of the first row in the next 3 stamps (not at the triggering bid). No trigger before 15:52: hold to 15:55.
  - **FED:** on a Fed decision day (14:00 ET, calendar file `macro_2021_2026.json`) a trade entered before 13:50 is sold at the bid of the first row in
    stamps 13:55-13:58. Every other day: HOLD. Few trades (about 14); shown, not judged alone.
  - Controls already known: X60 for every trade (+2.0%), HOLD (+3.3%). X30 for every trade is added as the control of E30.
- A bid missing or <= 0 = $0; no quote row in the sale window = that arm falls back to HOLD for the trade and is counted.
- Shown for each arm: FROZEN all, calls, puts, by year, by VIX band of the day before; the share of trades sold early; what the sold trades would have
  made if held (were they the losers?); winners %, median.

## Reading, fixed now
- An arm is **KEPT** if its paired difference from HOLD on the FROZEN trades (arm minus HOLD, trade by trade) has mean > 0 with t >= 2.0, is positive
  in at least 3 of the 4 years, and is positive for calls and for puts taken apart. E30 must also beat X30 and E60 beat X60 on the mean (the condition,
  not the clock, must do the work).
- If more than one arm is kept, the one with the largest paired t is the form carried forward. If none is kept, the form stays HOLD.
- FED is carried forward only if its trades did better sold at 13:55 than held AND an arm above is kept or not: it is a rule with a reason (a known
  2:00 pm event), so it is noted either way but never counted as evidence.
- No "without the best N" figure.

## Expected, written first
- A time-and-price condition on a price that is close to a random walk should not add much on average: it sells some trades that would have come back.
  In option terms it also saves the time value that a dead trade bleeds to zero, which is real money on a -74% median.
- E30: 45-50% of trades sold; paired gain +0 to +6 points, t under 2. E60: about the same share; +0 to +5. STOP50: 55-65% of trades stopped; paired
  gain between -5 and +3 (same-day options swing through -50% and come back).
- KEPT: 1 in 4 for E30 or E60; 1 in 8 for STOP50. Most likely outcome: no arm kept, the losers are cut and so are the winners.
- FED: sold at 13:55 beats held on the 2024 day by construction (it is one of the days that prompted the rule); over about 14 trades the difference is
  small and noisy.

## What follows
- The option form is then frozen (HOLD or the kept arm; all trades and calls only, both named now) and read ONCE on the only unread option quotes
  outside the reserved years: SPY same-day options of 2019-2020 (`~/mm/in/opra_0dte`, Monday / Wednesday / Friday expiries, about 310 days; strikes held
  from the day's low - 2 to high + 2, so only the at-the-money strike is used). That read gets its own plan and review. About 65 call trades: low power,
  said in that plan.
- Calendar 2021 stays closed on the owner's word. Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfe_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found no look-ahead under either reading of the quote stamp, HOLD equivalent to the option-quote test, and the KEPT rule as written.
Changes before any number:
1. Guards: the SPY entry bar must exist and the bar index must be unique (otherwise every conditional arm would silently fall back to HOLD and read as
   "no difference").
2. Counters added: a trade too late in the day for an arm; a missing quote row and a missing SPY bar apart; a stop triggered by a missing (zero) bid.
3. The clock control (X30 / X60) no longer depends on the SPY bar.
Said here, not changed: the clock controls sell in the 3 stamps AFTER the mark, one stamp later than the 60-minute exit of the option-quote test, so X60
here need not equal the +2.0% quoted above; E60 against this X60 is the like-for-like comparison. A missing bid counts as 0 for the stop trigger (the
plan's words); the sale is at the next row's bid.
Owner, 7 Dec 2026, after this plan was written: "We will have 2021 and this year to backtest. I don't really care about looking at those years." The
2019-2020 option read named under "What follows" is therefore optional, not a required step; the judges are calendar 2021 and the reserved year, each on
his word.

## RESULT (7 Dec 2026): no arm is kept. The form stays HOLD. The early-out finds the losers, but too late: the loss is already in the price.
Script at the amendment 1 commit (`99b76b6`, md5 c55707e1...), run once (`sfe_result_v1.json`, md5 cb8bfcbb..., read-only on train2; `sfe_trades_v1.csv`).
HOLD of the option-quote test reproduced (asserted): 452 trades, +3.3%. Seen days: a design step. % of the price paid; arm minus HOLD trade by trade.

- **E30** (out after 30 minutes if SPY is not the trade's way): 44% of trades sold. Arm +0.8%; paired difference **-2.6** (t -0.61); 2 of 4 years
  positive; calls -3.3, puts -2.0. Worse than the clock control (X30 +1.4%). NOT KEPT.
- **E60:** 45% sold. Arm -0.4%; paired difference **-3.7** (t -0.88); 2 of 4 years; calls -3.6, puts -3.8. Worse than X60 (+2.2%). NOT KEPT.
- **STOP50:** 69% of trades stopped (calls 59%, puts 78%). Arm +3.5%; paired difference **+0.2** (t 0.05); calls +3.2, puts -2.2. NOT KEPT.
- **FED** (13 trades on Fed decision days): sold at 13:55 -22.2%, held -14.9%. Not better. Not carried.
- Counters: 4 / 5 trades too late in the day for E30 / E60; no missing quote row, no missing bar, no stop triggered by a missing bid.

**Why it does not work, from the split:**
- The condition does find the losers. Trades sold by E30 would have made -31.6% if held (t -3.3); trades it kept made +30.8% (t 3.2). E60: -40.3% against
  +38.5% (t 4.0).
- But at the moment the condition is known, the sold options have already lost 37% (E30) or 49% (E60). What is left is fairly priced: from the mark to
  the close the unsold remainder returns +14% / +18% on what it is then worth (t under 1), so selling it gains nothing and pays the spread.
- The stop is the same story: stopped trades end at -53% whether stopped or held.
- So the "went wrong almost at once" pattern is true and cannot be traded out of: the first minutes ARE the loss.

**What the split shows beyond the plan (description from the filed trades, seen days, no rule chosen):**
- After the 30-minute mark the trade as a whole makes nothing more (in favour -0.4%, not in favour +14%, both t under 1). The whole direction edge of the
  card is paid in the first 30-60 minutes.
- Calls and puts differ after the mark. A call that is ahead at 30 minutes makes a further +16% to the close (t 1.5); a put that is ahead gives back 15%
  (t -1.5; 70% of them fall). Morning falls get bought back; morning rises run on.
- Calls by year, held: 2022 +29.9%, 2023 +41.3%, 2024 **+7.6%**, 2025 +1.4%. Puts: -3.0, +3.8, -25.3, -11.2. In 2024 the call lost 73 cents a trade in
  SPY terms but made +7.6% as an option: the two crash days cost only the price paid. The option form does help the calls; it does not help the puts.
- Calls by VIX: under 15 -0.6%; 15-20 +24.7%; 20-28 +20.9%; over 28 +43.0%. Calls by entry: 09:45-10:00 +38.8% (t 2.2); 10:05-10:30 -16.5%;
  10:35-12:00 +40.5% (t 2.0); later -2.3%.

**Against what was written first:** E30 sold 45-50% (came 44%), gain +0 to +6 (came -2.6, below the range); E60 +0 to +5 (came -3.7, below); STOP50 55-65%
stopped (69%), gain -5 to +3 (+0.2). "Most likely no arm kept": came. FED "small and noisy": came, and the wrong sign.

**What follows:**
- The option form carried forward is HOLD to 15:55. Two forms are named for any later judge: ALL trades, and CALLS only (the card's up side).
- Owner's word (amendment 1): the judges are calendar 2021 and the reserved year, on his word. The 2019-2020 SPY option read is optional.
- Next step on the same lead, named now: the put side. Half the trades are puts and they lose 10%; the split says the fall is bought back after the
  first half hour. Test, plan first: on card-DOWN days, do nothing for the put, and instead look at whether the buy-back is itself a trade (a call
  bought 30-60 minutes after a card-DOWN signal that has gone the card's way) on these same quote days. If it is, the card has a use on both kinds of day.
