# PREREG 7 Dec 2026: the card's up signal as a call spread (paid for direction, not size), both open periods, real quotes on both legs

Owner, 7 Dec 2026: "go" (after the cheap / dear result, where this test was named and he was told a spread has a covered sold leg and his account must
allow spreads). Written and committed before any spread number. Free. Own files only; no Model V1 part and no reviewed script is edited.
**No reserved year is a step of this plan or of what follows it.**

Why: the frozen follow-through trade's UP signal has direction on both open periods (shares +77 / +80 SPY cents a trade, 56-62% of trades up; the call
beats the put at the same strike by 43-45 points). An option that needs a large move (ATM call) paid in 2022 and 2023 only. Nothing known at entry tells
the big-move days from the slow climbs. So: an instrument whose payoff is the day closing up at all.

**Seen-data label:** the ATM and in-the-money call outcomes of every trade here are already known. This is a design step on seen days; its judge is the
forward tally on new days. The spread form below is fixed before any spread number is computed.

## What is run (`sfs_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** FROZEN trades of the two reviewed runs that have an ATM result. Card UP (the verdict): 203 on SPX quote days May 2022 - 19 Nov 2025 and 71
  on SPY same-day quote days 2019 - 22 Dec 2020 (counts asserted; level and ATM strike rebuilt and compared with the filed ones). Card DOWN (shown only,
  puts, calls and puts kept apart): the frozen down trades of the same runs.
- **Strikes, all chosen at stamp t0 (the decision minute), nothing later:**
  - K = the ATM strike of the reviewed runs (listed strike of the card's type nearest the level with a valid quote at t0).
  - K_in = about 0.65% in the money: SPY the strike 2 inside K; SPX the listed strike of that type nearest level x 0.9935 (calls) / x 1.0065 (puts) with a
    valid quote at t0.
  - K_out = about 0.65% out of the money: SPY the strike 2 outside K; SPX nearest level x 1.0065 (calls) / x 0.9935 (puts), valid at t0.
  - SPY: K - 2 and K + 2 are always inside the range-limited 2019-20 files (K is never outside floor(low) .. ceil(high); the files reach 2 beyond).
- **Arm A (the verdict): buy the K_in option, sell the K option** (same type, same expiry). Pays its full width when the day closes at or beyond K.
- **Arm B (shown): buy K_in, sell K_out.** Twice the width; pays more on a bigger move.
- **MIRROR (shown):** arm A built with the opposite type on the same trades (on an up day: buy the put 0.65% in the money, sell the put at K). A minus
  MIRROR, trade by trade, is the signal's direction with the structure's own premium taken out; their average is what the structure earns or loses
  whatever the direction (it is short the middle: it gains on quiet days).
- **Fills:** entry at the first stamp in t0+1..t0+3 where BOTH legs have a valid quote (ask > 0, 0 <= bid <= ask; missing bid = 0): pay the bought leg's
  ask, receive the sold leg's bid. Debit = ask - bid; a debit <= 0 is dropped and counted. Exit at the first stamp in 955..958 (15:55-15:58) where both
  legs have a row and the sold leg has an ask > 0: receive the bought leg's bid (<= 0 or missing = $0), pay the sold leg's ask. The exit value is not
  floored at zero. Commissions on both legs both ways: $5.20 a spread on SPX, $2.60 on SPY (twice the single-option figure of the reviewed runs).
  Result = (exit value - debit - commissions) / debit, % of the price paid; also in dollars a spread.
- **Missing exit:** dropped from the main figure and counted; a second figure costs it as a total loss (exit value $0). The harsher of the two labels is
  the verdict. Missing entry: counted, no trade.
- Shown for each cell: n, mean % of debit, t, winners %, median; mid-to-mid (both legs at the mid, no commission); dollars a spread; median debit, width
  and debit / width; by year; by entry time (09:45-10:00, 10:05-10:30, 10:35-12:00, later); by where the day closed (below K_in, between, beyond K: from
  the put-call parity level at stamp 955); the in-the-money and ATM single calls of the earlier runs on the same trades.
- No "without the best N" figure.

## Reading, fixed now (arm A, card UP, % of debit)
- **PAYS:** mean > 0 in each period, AND the pooled t over all trades of both periods >= 2.0, AND the mean is above 0 in at least 4 of the 6 calendar
  years (2019, 2020, 2022, 2023, 2024, 2025).
- **SAME SIGN:** mean > 0 in each period but not PAYS.
- **DOES NOT PAY:** mean <= 0 in either period.
- Arm B, the mirror and the down side are description; they change no label.
- Power, said first: a spread that pays 60% of the time has a standard deviation near 60 points of its debit. 203 trades: standard error about 4 points;
  71 trades: about 7. A true +5% would reach pooled t 2.0 less than half the time. This run can fail the form clearly; it can only weakly pass it.

## Expected, written first
- From the leg results already known (in dollars a contract: in-the-money call +$360 on SPX and -$5 on SPY 2019-20; ATM call +$258 and -$4), arm A
  is roughly the in-the-money call minus the ATM call minus one more spread and commission: **about +1% to +6% of debit on SPX, about -4% to +5% on SPY
  2019-20.** The share drift (about 0.11% of the price a trade) times the spread's net delta (about 0.36) is about +9% of the debit before costs; two
  legs each way cost about 4-5%.
- Label: PAYS 10%, SAME SIGN 35%, DOES NOT PAY 55%. **I expect this not to PAY.** It is run because it measures the up signal's direction with the size
  dependence mostly removed, on both periods, at real two-leg cost: that says whether any option form can carry a direction edge of this size.
- A minus MIRROR above 0 in both periods: 80%. The structure's own premium (average of A and MIRROR): above 0 in 2019-20 (quiet days), near 0 or
  below in 2022-23.
- Arm B: nearer the single in-the-money call: SPX +5% to +10%, SPY 2019-20 about 0.
- Down side (put spread on card-DOWN days): no direction in the earlier runs; about -5% to 0.
- My expectations for 2019-20 have been wrong on the level three times today; the numbers above are arithmetic from seen results, not a forecast I trust.

## What a pass would mean for the goal, said first
Arm A's debit is about $2,500-3,000 a spread on SPX (about $170 on SPY in 2019-20; XSP is one tenth of SPX). About 58 up trades a year. At +5% of
debit a trade and a quarter of the account in each trade, that is about +1.25% of the account a trade: roughly doubling in a year before losing
streaks. Ten times in a year would need about +8% a trade with half the account in each trade, where one full loss halves the account. So a PASS here
is a lead toward the goal, not the goal.

## What follows (no reserved year anywhere)
- PAYS: the form is written down and goes to a forward tally on new days in real option prices, beside the plain ATM and in-the-money calls. Whether his
  account takes spreads is the owner's call. If he wants an earlier-years check, the votes are rebuilt for 2017-2018 first (own plan).
- SAME SIGN or DOES NOT PAY: the result says where it won and lost (by year, entry time, where the day closed, cost against mid) and names the next
  step on the same lead. The forward tally of the plain calls still runs.
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfs_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found nothing that changes a conclusion: every strike is chosen at stamp t0; the fills, signs and commissions ($5.20 / $2.60 a spread) are
as written; the bought leg is always the in-the-money one for calls, puts and the mirror; the labels implement the reading, on the main figure and on
the missing-exit-as-total-loss figure, and the harsher is the verdict; the reserved-data guard runs before any quote file is read.
Changes before any number:
1. **SPY range guard made explicit.** K - 2 and K + 2 are inside the range-limited 2019-20 files only when the ATM strike is one of the two $1 strikes
   either side of the level. A trade whose ATM strike is $1 or more from the level is now counted and left out (it could otherwise get a spread only
   on days that later moved the right way). The earlier run reported a largest gap of $0.50, so none is expected.
2. **A thin debit can make one trade enormous in % terms** (a stale bid on the sold leg). No filter is added (the plan had none). Shown beside the mean
   of %: the money figure (total profit / total debit paid), the smallest and largest single result, and the spread of debit / width (smallest, 5th,
   95th percentile, largest). If the mean of % and the money figure disagree in sign, the result says so and the money figure is the one I believe.
3. The single in-the-money and ATM calls are summarised on the trades where arm A has a result. Arm A and the mirror are also shown on the trades where
   both exist, so their difference can be read on the same trades.
4. Said here: a calendar year with fewer than 5 results counts as not positive in the "4 of 6 years" rule (the harsh direction). The "where the day
   closed" split uses the first stamp of 955..958 that has a put-call parity level. The depth of the bought strike (median, smallest, largest) is shown,
   because on SPX a shallower strike is taken when the 0.65% one has no valid quote at t0. On the down side only the level is checked against the
   earlier run (the SPX file of that run holds no strike column).
5. The trade file is written before the result file is locked.
