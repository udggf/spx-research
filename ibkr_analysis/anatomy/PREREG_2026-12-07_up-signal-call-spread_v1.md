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

## RESULT (7 Dec 2026): DOES NOT PAY. The direction is there at mid-prices in both periods (+6.9% / +11.7% of debit); crossing two legs each way cost 7 points on SPX and 18 on SPY 2019-20.
Script at the amendment 1 commit (`29fc570`, md5 d7c2f9b5...), run once (`sfs_result_v1.json`, md5 604b6f08..., read-only on train2; `sfs_trades_v1.csv`).
203 SPX and 71 SPY card-UP trades, level and ATM strike rebuilt identically (asserted); every trade has both legs at entry and exit on arms A, B and
the mirror (no missing fill, so the second figure equals the main one); no SPY trade left out by the range guard. Seen days: a design step. % of debit.

**Arm A (buy about 0.65% in the money, sell the ATM strike), card UP: the verdict.**
- SPX 2022-25: **+0.0% a trade (t 0.01)**, 70% winners, median +20%, -$3 a spread on a median debit of $2,360 (width $30, debit 73% of width). Money
  figure (total profit / total debit) -0.1%. By year +3.1 / +3.5 / -13.1 / +3.1.
- SPY 2019-20: **-6.5% (t -1.58)**, 49% winners, -$9 a spread on $152. Money figure -5.9%. 2019 -1.8%, 2020 -11.6%.
- Pooled -1.7% (t -0.62); 3 of 6 years above 0. Mean above 0 in neither period: DOES NOT PAY.

**Why (where it won and lost):**
- **At mid-prices the same spreads made +6.9% on SPX (t 1.93) and +11.7% on SPY (t 2.47); pooled +8.1% (t 2.78).** By year at the mid: 2019 +14.6,
  2020 +8.4, 2022 +14.8, 2023 +9.8, 2024 -8.5, 2025 +8.5. That is the size written first (share drift x net delta, about +9% of debit).
- **Cost took all of it: 6.9 points of debit on SPX, 18.2 points on SPY 2019-20** (written first: 4-5). Two legs are crossed twice, and at 15:55 a day
  that closed just past the sold strike still has the sold call carrying time value: on SPY the trades that closed beyond K made +9% (69% winners)
  where the payoff at expiry would be about +30%; on SPX +29% (all winners).
- **The day closed beyond the sold strike 63% of the time in BOTH periods** (between the strikes 25% / 30%; below the bought strike 12% / 7%). On
  down-signal days the put version closed beyond its strike 44% / 46% of the time.
- **Direction with the structure taken out (A minus the mirror put spread, same trades): +18.2 points on SPX (t 2.88), +13.4 on SPY (t 1.71), pooled
  +16.9 (t 3.33).** The mirror lost 18.1% / 19.9%.
- 2024 lost at the mid as well (-8.5%): the card had no direction that year, as every earlier test found.

**Arm B (sell about 0.65% out of the money instead):** SPX +7.8% (t 1.80), 60% winners, +$241 a spread on $3,240, money figure +7.2%; by year +15.6 /
+13.1 / -5.9 / +6.0. SPY 2019-20 +0.0% (t 0.01). Pooled +5.8% (t 1.65). Cost 3.7 points on SPX, 10.7 on SPY. It behaves like the single in-the-money
call (+10.4% / +1.9% on the same trades).

**Entry time (SPX, arm A / arm B):** 09:45-10:00 +6.1 / +19.7 (t 2.37, 63 trades); 10:05-10:30 -6.7 / -4.9; 10:35-12:00 +0.2 / +9.6; later -2.3 / -0.7.
SPY 2019-20 does not repeat it (09:45-10:00 -14.7 / -8.3 on 18 trades; 10:05-10:30 best). Not a rule.

**Down side (put spread on card-DOWN days, shown only):** SPX -3.2% (t -1.16), SPY -11.9% (t -2.77); against the mirror call spread +0.4 / -2.3
points: no direction, as before.

**Against what was written first:** arm A on SPX "+1% to +6%": came 0.0 (just under). SPY "-4% to +5%": came -6.5 (under). "DOES NOT PAY 55%": came.
A minus mirror above 0 in both: came. The structure's own premium "above 0 in 2019-20": wrong at quotes (-13.2; costs), about +5 at the mid. Arm B
"SPX +5 to +10, SPY about 0": came. Down side "-5 to 0": SPX yes, SPY worse. My cost guess (4-5 points) was the error: real two-leg cost is 7 and 18.

**Description on seen days, not reviewed (`sfs_diag_train2_v1.py`): the up trades by gate.** Every frozen up trade already has gate A (with the day's
move). Gate C (above VWAP, at most 2 crosses) leans the same way in both periods (SPX 48 trades: shares +116 cents, in-the-money call +14.6%, arm B
+14.3%; SPY 16 trades: +116 cents, +13.6%, +10.6%), and so do the trades with all four gates (26 / 8 trades: in-the-money call +19.7% / +21.4%). 64
and 34 trades over five and a half years: too few to act on, and chosen after seeing both periods. Recorded, not used.

**Where the lead stands, plainly:**
- The up signal's direction is the same in both open periods: shares +0.11-0.13% a trade, +8% of a spread's debit at the mid (t 2.8 pooled), call
  spread over put spread by 17 points (t 3.3), the day closing past the entry level 63% of the time.
- Four option forms are now costed on both periods (ATM call, in-the-money call, narrow spread, wide spread). None passes both. On present-market
  quotes (SPX 2022-25) the single in-the-money call (+10.4%, t 2.0) and the wide spread (+7.8%) carry it; the narrow spread does not. On 2019-20 costs
  nothing does.
- The wall is now measured: it is the cost of getting in and out, against an edge of about a tenth of a percent of the index a trade.

**What follows (no reserved year):**
- **Next test, named now: take the exit cost away.** SPX options settle in cash at the close, so the in-the-money call and the spreads can be left to
  expire instead of being sold at 15:55: no exit quote to cross and no exit commission. Same trades, SPX 2022-25, real entry quotes, payoff from the
  index's own close. It cannot be checked on 2019-20 (SPY options settle in shares, which a small account cannot take), so it is a design step on the
  present-market files and its judge is the forward tally. Plan and review first.
- The forward tally on new days carries the in-the-money call and the wide spread beside the plain ATM call (free).
- Model V1 does not change on this file.
