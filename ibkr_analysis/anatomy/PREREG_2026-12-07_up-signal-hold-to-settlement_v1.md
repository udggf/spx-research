# PREREG 7 Dec 2026: the card's up signal on SPX, left to settle in cash at the close instead of sold at 15:55

Standing instruction (owner, 7 Dec 2026: "take this lead and keep developing it"); follows the call-spread result of the same day, where this test was
named. Written and committed before any number. Free. Own files only; no Model V1 part and no reviewed script is edited.
**No reserved year is a step of this plan or of what follows it.**

Why: the up signal's direction is the same in both open periods, and at mid-prices a spread on it made +7% / +12% of its debit. The measured wall is
the cost of getting in and out (7 points of debit for a narrow spread on SPX, 3.7 for a wide one). SPX same-day options (SPXW) are European and settle
in cash at the index's official close: a position left open at 16:00 pays its intrinsic value with no exit quote to cross. So the exit half of the
cost can be removed by doing nothing.

**Seen-data label:** every trade here is already seen with a 15:55 exit. This is a design step; its judge is the forward tally on new days. It cannot
be checked on 2019-20: SPY options settle in shares (a small account cannot take 100 shares a contract), so there the position must be sold.

## What is run (`sfx_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** the 203 card-UP FROZEN trades on SPX quote days May 2022 - 19 Nov 2025 (count asserted).
- **Entry: unchanged, taken from the filed trade files of the reviewed runs** (no new fill is computed): the ATM call's ask (`sfo_trades_v1.csv`), the
  in-the-money call's ask (`sfi_trades_v1.csv`), the debit of the narrow spread A and of the wide spread B and their strikes (`sfs_trades_v1.csv`).
- **Exit: the index's official close C** (S&P 500 daily close, Yahoo, fetched 7 Dec 2026 with an end date of 19 Nov 2025 so nothing reserved was
  fetched). Payoff at settlement: call max(C - strike, 0); spread min(max(C - K_in, 0), width).
- **Check of C:** on every trade day the put-call parity level at stamp 960 (the last minute) is computed from the quote file and compared with C;
  the largest gap and the count of gaps over $3 are shown. A trade day with no official close stops the run.
- **Cost:** the same commissions as the 15:55 figures ($2.60 a single option, $5.20 a spread) are kept although a cash settlement carries no exit
  commission at the owner's broker: harsher by about 0.05 points, and the figures stay comparable.
- **Arms:** ATM call, in-the-money call, spread A (buy in the money, sell ATM), spread B (buy in the money, sell 0.65% out), each as SETTLE beside its
  filed 15:55 figure on the same trades. Shown: n, mean % of price paid, t, winners %, median, dollars a contract or spread, by year, by entry time,
  and the paired difference SETTLE minus 15:55 with its t.
- No "without the best N" figure.

## Reading, fixed now
- For each arm: **SETTLE REPLACES 15:55** in the forward tally if the paired difference (SETTLE minus 15:55, same trades) is above 0 with t >= 2.0 and
  the arm's own SETTLE mean is above 0. Otherwise the arm keeps its 15:55 exit.
- This run does not pass or fail the lead. It fixes the exit of the forms that go to the forward tally.

## Expected, written first
- The saving is mechanical: about half the measured round-trip cost, plus whatever the 15:55 bid sat under intrinsic value. In-the-money call: +10.4%
  becomes about +12% to +14%. Spread A: 0.0% becomes about +3% to +5%. Spread B: +7.8% becomes about +9% to +11%.
- ATM call: at 15:55 it still holds time value that is given up by waiting; about no change (+20% either way), noisier.
- The last five minutes add noise in both directions (the index can move 0.1-0.3% into the close). The paired t reaches 2.0 for: spread A 60%,
  in-the-money call 50%, spread B 45%, ATM call 15%.
- Said first: this cannot turn the narrow spread into a trade by itself (+3% to +5% on 203 trades is t about 1), and it does nothing for 2024.

## What follows (no reserved year anywhere)
- The forward tally on new days carries the plain ATM call, the in-the-money call and the wide spread, each with the exit this run fixes.
- The result names the next step on the same lead.
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfx_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found nothing that changes a conclusion: the entry columns of the three trade files mean what the plan says (the call's ask at the ATM
strike; the ask of the 0.65% in-the-money call, not the 0.5% one of the first run; debits in price units for the right strikes), the payoffs, costs,
paired difference and reading rule match the plan, and the reserved-data guard runs before any file is read.
Changes before any number:
1. An official close that is present but empty stops the run (it would otherwise drop a trade from the settlement figures only).
2. **The close check can now stop the run before any figure:** a trade day with no stamp-960 level, any gap over $15 between that level and the
   official close, or more than 10 days with a gap over $3 (a wrong-day close file would show as many large gaps). Gaps within those limits are shown.
3. The close file's first date is checked (after 7 Jan 2022), so no calendar-2021 row is ever loaded.
4. The strike of the in-the-money call is cross-checked between the two runs that filed it (its depth in % of the level must agree).
5. The checks on the filed entries run before the quote files are opened.
Said here: the money figure (total profit / total price paid) is shown beside the mean of %, as in the call-spread run; no rule reads it.

## RESULT (7 Dec 2026): leaving the SPX position to settle adds 2-5 points. Wide spread +11.2% (t 2.49), in-the-money call +12.3% (t 2.39), narrow spread +5.2% (t 1.48). Seen days, SPX only.
Script at the amendment 1 commit (`8982e5d`, md5 f7b2c91a...), run once (`sfx_result_v1.json`, md5 34d0cadc..., read-only on train2; `sfx_trades_v1.csv`).
203 trades. Close check: the stamp-960 level exists on every trade day; largest gap to the official close $2.23, median $0.38, none over $3.
% of price paid; in brackets the 15:55 figure of the same trades.

- **Wide spread B (buy 0.65% in, sell 0.65% out): +11.2% (t 2.49)**, 60% winners, median +18%, +$351 a spread on about $3,240 [+7.8%, +$241]. Paired
  difference +3.5 points (t 3.81): **SETTLE REPLACES 15:55.** By year +18.8 / +17.4 / -1.6 / +8.4.
- **In-the-money call: +12.3% (t 2.39)**, 57% winners, +$419 a contract on about $3,580 [+10.4%, +$360]. Paired difference +1.9 points (t 1.99): by
  the written rule (t >= 2.0) it KEEPS 15:55. By year at settlement +20.9 / +23.2 / -2.0 / +5.3.
- **Narrow spread A: +5.2% (t 1.48)**, 71% winners, +$118 a spread on about $2,360 [0.0%, -$3]. Paired difference +5.2 points (t 6.48): SETTLE REPLACES
  15:55, and it is still not a trade by itself. By year +9.7 / +7.0 / -7.2 / +8.4.
- **ATM call: +23.0% (t 2.22)** [+20.1%]; paired difference +2.9 (t 1.20): KEEPS 15:55.
- Entry time (wide spread at settlement): 09:45-10:00 +22.4% (t 2.53, 63 trades); 10:05-10:30 -1.2%; 10:35-12:00 +13.9%; later +2.4%.
- 2024 stays the losing year in every form (-2% to -7%); 2025 is +5% to +8%.

**Against what was written first:** in-the-money call "+12% to +14%": came +12.3. Narrow spread "+3% to +5%": came +5.2. Wide spread "+9% to +11%":
came +11.2. ATM "about no change, noisier": came +2.9, not significant. Paired t of 2.0: narrow spread yes, wide spread yes (I gave 45%), in-the-money
call missed by a hair, ATM no. "Cannot turn the narrow spread into a trade by itself; does nothing for 2024": both held.

**What this is and is not:**
- It is a mechanical saving on seen days: the exit quote is not crossed. It is not new evidence that the signal works.
- It applies to SPX-style options only (cash-settled). The 2019-20 check period cannot see it.
- These are SPX prices: one wide spread is about $3,240, more than half of a $5,000 account. The small-account version is XSP (one tenth, cash
  settled; no quotes on file) or SPY (settles in shares, so it must be sold before the close; same-day quotes for 2022-2023 are on file).
- For the goal: +11% of the price paid a trade on about 58 trades a year is worth a forward tally; it is not $50k by itself. The trade is a total
  loss about one time in eight, so it cannot carry half the account each time. At 10-15% of the account a trade it is roughly a doubling a year if
  the +11% holds, and the last two years (2024 -2%, 2025 +8%) are well under it.

**What follows (no reserved year):**
- Forms for the forward tally, exits fixed: wide spread held to settlement; in-the-money call sold at 15:55 (settlement shown beside it); ATM call
  sold at 15:55. A recorder for new days in real option prices is the next piece of work on this lead (own plan; the existing forward recorders in
  `~/fwdQ` are the pattern).
- **Next test, named now: the instrument a $5,000 account can hold.** SPY same-day options on the 2022-2023 up trades (quotes on file; the same days
  on which the SPX version made +19% to +23%): in-the-money call and wide spread sold at 15:55, real quotes. It says whether the small-account
  version keeps what the SPX version shows, or loses it to SPY's exit cost. Plan and review first.
- Model V1 does not change on this file.
