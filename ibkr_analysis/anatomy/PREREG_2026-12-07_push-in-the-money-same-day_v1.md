# PREREG 7 Dec 2026: the once-a-day engine, test 1. The 5-minute push bought as a same-day SPY option about $2 IN THE MONEY, at real bid / ask.

Owner, 7 Dec 2026: "we still need to find a day / hourly if not minute model ... once a day is enough to give another 2x if possible"; "Go". Written before any
number. Target arithmetic: about 250 trades a year at 10% of the account a trade needs about +2.8% of premium a trade after costs for x2 (at 20%: +1.4%).

## Why this test
- The only frequent signal with a positive SPY result in every year tested is the plain push (go with a 5-minute move on above-normal volume; v2's selection and
  exits): before cost +6 c a trade 2016-18, +19 c 2019-20, +12 c 2022-25. As a same-day AT-THE-MONEY option it lost: -2.37% (2016-18), -1.41% (2019-20).
- An in-the-money option moves nearly one-for-one with SPY and holds less time value. One strike in the money was looked at in the 1 Dec cost map (no better on
  break-even move for random entries); two strikes on the push trades themselves has not been measured.
- This re-opens "continuation on volume as a same-day options book" (closed 6 Dec for the at-the-money form) for one contract form only. Stated.
## Trades (nothing re-selected; the saved lists of the earlier tests)
- 2016-2018: `v33_out/v33c5_trades.csv` (797 push trades). 2019-2020: `v33_out/v33p2_trades.csv` (525). 2022-2023: `v33_out/v33s0_baseline_trades.csv` up to
  29 Dec 2023 (entry / exit minutes from `ag_n1_dataset.npz`, as the other lists). 2021 is never read (`holdout_2021.refuse`).
- Quotes: `~/mm/in/opra_0dte` (cbbo-1m, timed by `ts_recv`), same-day expiry days only. Those files hold strikes from floor(day low) - 2 to ceil(day high) + 2.
  So a strike $2 in the money exists at every minute of every day (no look-ahead in availability); $3 in the money exists only when SPY is at least $1 inside
  the day's final range (availability depends on the rest of the day): $3 is INFORMATION with that bias stated, never the verdict.
## Pricing (the audited rules of `v33p2_train2_v1.py`, only the strike target changes)
- Strike: the listed strike nearest (SPY at entry - x) for a call, (SPY at entry + x) for a put, among that right's strikes quoted with an ask > 0 in the 3
  minutes up to the entry time; x = 0 (at the money, parity check against the saved results), 1, 2 (VERDICT), 3 (information). For x > 0 the strike must be
  within $0.50 of the target, else unpriced and counted.
- Buy at the ask of the last quote at or before the entry time (at most 3 minutes old; missing or zero ask = unpriced); sell at the bid of the last quote at or
  before the exit time and after the entry (at most 3 minutes old, else up to 15; missing or zero bid = $0). $1.40 a contract a round trip.
## Measures and reading (fixed now)
- Return on premium = sum of dollars / sum of premium, day-clustered bootstrap 95% (4,000 draws); by period (2016-18, 2019-20, 2022-23) and by year; without
  24 Feb - 30 Apr 2020; share of quote-day trades priced; mean premium; mean entry and exit spread; the SPY cents of the priced trades.
- Parity: the x = 0 dollars must equal the saved at-the-money dollars of the 2016-18 and 2019-20 lists (max difference under 1 cent a contract).
- PASS ($2 in the money): return on premium >= +1.5% with the 95% lower bound above 0; above 0 in at least 2 of the 3 periods and 5 of the 7 years; above 0
  without the Covid weeks; at least 95% of quote-day trades priced. A PASS opens a forward paper record (the honest test; the reserved year is not spent).
- FAIL otherwise: the contract form is not the fix; the next angle is a stronger once-a-day signal, named with the result.
- Expected, written first: -0.5% to +1.0%; PASS about one in five.

## Amendment 1 (reviewer, before any number)
- Parity is enforced: on 2016-18 and 2019-20 the at-the-money re-pricing must price exactly the same trades as the saved lists and match within 1 cent a contract,
  or the result is not a PASS.
- Stale quotes: the age of each entry and exit quote is stored; asks below intrinsic value and zero-bid exits are counted; the return on premium is also shown
  for trades whose entry quote is stamped at the entry minute itself (after a push an old ask is too cheap, more so in the money).
- The pass gates test unrounded numbers; the number of years judged (at least 10 priced trades) is printed.
- Reviewer's note on the $3 line: it is biased DOWN (it drops entries within about $1 of the day's final low / high, which are good entries), not up.

## RESULT (7 Dec 2026, after Amendment 1; train2 `v33_out/pitm_result.json`): FAIL
- 1,917 push trades, 1,123 on same-day quote days (2016-18 339, 2019-20 288, 2022-23 496); all priced at every strike (the $3 line 1,121). Parity: at the money
  reproduces the saved results exactly (627 rows, difference 0.0, no mismatch). Every entry quote is stamped at the entry minute; no zero-bid exit; no ask below
  intrinsic value. SPY move of these trades: +19 "cents" a trade in the dataset's unit (SPY scaled to $680, about 2.8 bp of price).
- Return on premium at real bid / ask after $1.40:
  at the money +0.41% (95% -2.79 to +3.51; premium $97; spread 2.2 c in, 2.6 c out);
  $1 in the money -0.23% (-2.68 to +2.23; $159; 3.8 / 4.9 c);
  $2 in the money (VERDICT) -1.02% (-2.92 to +0.84; $240; 6.9 / 8.2 c); by period 2016-18 -3.09%, 2019-20 -0.94%, 2022-23 +0.09%; years positive 1 of 7;
  $3 in the money -1.86% (-3.33 to -0.39; $329; 11.4 / 12.6 c).
- By the rule: FAIL. Going in the money makes it WORSE at every step: the spread widens (2 c -> 7 c -> 11 c) faster than the time value falls. The whole push
  move is about 2.8 bp of price; a $2-in-the-money round trip costs about 2.7 bp in spread and commission.
- Information: at the money in 2022-23 (daily expiries, tighter markets) +1.92% (2022 +3.31%, 2023 +0.05%); calls -0.17%, puts +0.91% over all years.
- Arithmetic worth keeping: at the money the trade loses about 2.4 c of spread on a 97 c premium, i.e. about 2.5% of premium a trade. Filled at the MID on both
  sides the same trades would show about +2.9% a trade, which is the x2-a-year target. So the gap between this signal and the goal is the fill, not the
  direction and not the strike. Whether a mid-price limit fills at a push without being picked off cannot be answered with 1-minute quotes.
- Next, named: a fill test on real option trade prints (would a limit at the mid have traded in the next 30-60 seconds, and what did those filled trades make).
  Needs a small paid pull of trade-level data around the entries and exits: cost to be quoted first, pulled only on the owner's yes to the amount.

## Correction to "Next, named" (7 Dec 2026, same day, after reading the record)
- The mid-fill test named above is WITHDRAWN: it repeats cycle 7 (1 Dec, `PREREG_2026-12-01_cycle7-nochase-midfill_v1.md`, FAIL on 2023 trade prints: 88-90% of
  at-the-money SPY same-day quotes are 1 cent wide, and on the wider ones the fills are the losers, the misses the fast winners). No pull is asked for.
- Also checked before naming anything else, all already on record: a longer expiry as the carrier (CS1 / cost map, 2 Dec: for a 15-minute hold the next-day option
  needs 56.8% right against 55.2% same-day on SPX; of the 5.2 points above 50%, 4.5 are spread and commission and only 0.7 is time decay, so a longer expiry saves
  little); selling strength below the 200-day average (26 Nov: next-session versions and every option form fail).
- Reading that stands: the push earns about the round-trip cost of the option (bid / ask plus commission, about 5 cents against a 5-cent edge). Strike (today),
  fill (cycle 7) and expiry (CS1) do not change that. The once-a-day search moves to a bigger move, not a cheaper carrier.
