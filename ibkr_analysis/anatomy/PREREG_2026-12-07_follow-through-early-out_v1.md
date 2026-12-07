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
