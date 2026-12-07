# PREREG 7 Dec 2026: the follow-through trade as a real same-day option in 2019-2020 (calm year, COVID crash and recovery)

Owner, 7 Dec 2026: "2019, 2020 could be a good assessment still because that's when COVID started." Written and committed before any number. Free
(quotes already on train2). Own files only; no Model V1 part and no reviewed script is edited. Calendar 2021 and everything from 20 Nov 2025 stay closed.

Why: on SPX quotes of May 2022 - Nov 2025 the frozen trade as a same-day option made +3.3% a trade as a whole and +20.1% on the call side (t 2.06);
puts lost 10.4% (`PREREG_2026-12-07_follow-through-option-quotes_v1.md`). No early exit improved it (`..._early-out_v1.md`): the form is HOLD to 15:55.
Calls against puts was a split on seen days. 2019-2020 is the period the gates were NOT built on, and its option prices have never been read.

**Status of these years, said plainly:** they are not a clean judge. The five votes were not built free of them, and the SPY-cents result of the frozen
trade on them is known (265 trades, +63 cents; calls +79, puts +52). What is new here is the option price: nothing in option terms has been chosen or
seen on these years. One read.

## What is run (`sfc_train2_v1.py`, one run, reviewed by an independent agent first)
- **Trades:** the reviewed builder `sft_train2_v1.trades()` on its check span (2 Jan 2019 - 22 Dec 2020), unchanged. FROZEN = at least 2 of gates A, C,
  D, E. Self-check: the frozen SPY figures of `sft_result_v1.json` (check block) are reproduced (asserted) before any quote file is opened.
- **Quote days:** SPY same-day option quotes, 1-minute, `~/mm/in/opra_0dte` (Monday / Wednesday / Friday expiries; 2019: 155 files, 2020: 157). A trade
  day with no same-day expiry file is counted and left out (about 4 days in 10).
  These files hold $1 strikes from the day's final low - 2 to high + 2. Only the at-the-money strike at the decision minute is used: the price at that
  minute is inside the day's range by definition, so its nearest strike is always in the file and the range cannot leak. No ITM arm for that reason.
- **Instrument, identical in form to the SPX test:** the SPY option expiring that day, call if the card is up, put if down. Level = put-call parity at
  stamp t0 (median over the 5 strikes with the smallest call-put mid gap; at least 3 strikes). Strike = the listed strike nearest the level with a valid
  quote at t0. Buy at the first valid ask in stamps t0+1 .. t0+3 (valid: ask > 0, 0 <= bid <= ask; a missing bid is 0). Sell at the bid of the first
  row in stamps 15:55 .. 15:58 (missing or <= 0 = $0). Commission $1.30 a SPY contract round trip (0.013 a share; $0.65 a side, an assumption).
  Result = (bid - ask - 0.013) / ask, % of the price paid. A missing exit row: a second figure counts it as sold for $0; the harsher label is the verdict.
  The quote stamp marks the end of its minute in these files (seen in the layout: a 09:30:59 quote is stamped 09:31); the buy is after the decision either way.
- **Shown beside it (information):** the OTHER side at the same strike and the PAIR; mid to mid; UNGATED and REJECTED trades; FROZEN by year (2019,
  2020), the COVID window (20 Feb - 30 Apr 2020) apart from the rest, by VIX band of the day before, by entry time; the SPY-cents result of the same
  trades; dollars a contract and the median price paid.
- One trade a day: t = mean / standard error over trades. No "without the best N" figure.

## Reading, fixed now. Two forms, both named before this run: ALL (every frozen trade) and CALLS (card up only)
For each form:
- **HOLDS:** mean > 0 and t >= 1.5.
- **SAME SIGN:** mean > 0 and t under 1.5.
- **DOES NOT HOLD:** mean <= 0.
Power, said first: about 165 frozen trades have a quote file, about 70 of them calls. One same-day ATM option has a standard deviation near 150% of its
price, so the standard error is about 12 points for ALL and 18 for CALLS. A true +20% on calls would give t near 1.1: HOLDS is unlikely even if the
effect is real, and SAME SIGN is weak support, not proof. DOES NOT HOLD on calls would be a real warning.
One more fixed line, on the puts: "puts paid in the crash" if FROZEN puts in the COVID window are > 0; they are reported either way.

## Expected, written first
- SPY terms were strong on both sides here (calls +79, puts +52 cents), stronger than 2022-25 (+77 / +20). Vol was low in 2019 (cheap options, small
  moves) and very high in 2020 (dear options, large moves).
- ALL: +5% to +20%. SAME SIGN 1 in 2, HOLDS 1 in 4, DOES NOT HOLD 1 in 4.
- CALLS: +5% to +25%. SAME SIGN about 45%, HOLDS 25%, DOES NOT HOLD 30%.
- Puts: about zero in 2019 and positive in 2020; "puts paid in the crash": yes, 2 in 3.
- 2019 weaker than 2020 (VIX median 15; the SPX test made nothing under VIX 15).
- OTHER side clearly negative; PAIR near -5%.

## What follows
- CALLS HOLDS or SAME SIGN: the calls-only form has support on two separate periods in option terms; it goes to a forward tally (free), and it is the
  form I would put to the owner for the 2021 read when he is ready.
- CALLS DOES NOT HOLD: the +20% of 2022-25 is not supported outside its own years; the result is read by where it won and lost, and the next step on
  the lead is named in the result. Nothing is closed.
- ALL is reported beside it; the put side decides whether the trade is one-sided or two-sided.
- Model V1 does not change on this file. 2021 and the reserved year stay closed until the owner says.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfc_train2_v1.py`

## Amendment 1 (7 Dec 2026, after the independent review, before the run)
The reviewer found no fault that changes the verdict: no strike-range leak (the five strikes nearest the price are always inside the file, also at the
day's eventual low or high; the chosen strike is the true nearest $1 strike), timing right, labels and splits as written, reserved data safe.
One change before any number: the "puts in the crash" line is reported even with fewer than 5 trades, with its count. Said here: half days are dropped
by list as well (the builder already skips them); a $0 exit still pays both commission sides and the first row in 15:55-15:58 is taken even with a zero
bid (both a little harsh, as the plan's words). After the run `k_gap` is checked: every chosen strike should be within $0.50 of the level.
