# PREREG 7 Dec 2026: the card's up signal as a single SPY call on 2017-2018, an open period never used for this trade

Owner, 7 Dec 2026: "do not open the years up ... maybe we'll open 2018 or 2017 up"; later "go" to this check; "no call spread just single options".
Written and committed before any 2017-2018 number. Free. Own files only; no Model V1 part and no reviewed script is edited.
**No reserved year is a step of this plan or of what follows it.** Calendar 2021 is never read: every read of the 2016-2023 minute file is filtered
to days up to 22 Dec 2020, and only the 2017-2018 option files are opened.
(Said for the record: on 7 Dec I opened that minute file once whole to see its layout and printed its first three rows, of January 2016. No 2021
value was shown or used.)

Why: the up signal's single in-the-money call made +10% a trade on SPX 2022-25 (+17% on SPY 2022-23), and about nothing on SPY 2019-20. In both seen
periods it made nothing when the VIX closed under 15 the day before and paid when it was over 20. That pattern was found after looking. 2017 was the
calmest year on record; 2018 had two volatile stretches. Neither year has been used for this trade.

## Step 1: rebuild the votes, and prove the rebuild on years where the answer is known
- The scorecard's inputs come from a feature file that starts on 20 Dec 2018 (built from moomoo SPY minute bars, which start in November 2018).
  For 2017-2018 the same feature code (`ag_a12_prep_train2_v1.py`, unchanged: read, four replacements for the bar folder, the months, the target days
  and the output file, as the forward and sealed preps did) is run on the 2016-2023 SPY minute file, relabelled to the end of each minute.
- Measured before this plan (bars only, no outcome): on November 2018 - 22 Dec 2020 the two bar sources agree to the cent on 99.7% of bars and the
  volumes match (median ratio 1.000); 0.014% of highs differ by more than 5 basis points (the known bad wicks).
- **Gate E (QQQ and IWM agree) cannot be built before November 2018** (no minute bars on file for them). The 2017-2018 trade is therefore the frozen
  trade that qualifies WITHOUT gate E: at least 2 of gates A, C, D. This is a subset of the frozen trade, not a new rule. On the seen years it is 68%
  / 65% of the up trades and its in-the-money call made the same as all of them on SPX (+10.6% against +10.4%) and +6.1% against +1.9% on SPY 2019-20.
- **Overlap check, fixed now:** the whole chain (bars, features, votes, trade of the day, gates A, C, D) is rebuilt from the 2016-2023 file for
  2 Jan 2019 - 22 Dec 2020 and compared with the reviewed chain on the same days. **PASS: at least 95% of the reviewed frozen-without-E trades are
  reproduced exactly (same day, same decision minute, same side, still frozen without E) and the rebuilt list has at most 5% extra trades.**
  If it fails, the 2017-2018 read is not run and the result says why.

## Step 2: the read (`sfz_train2_v1.py read`, one run, reviewed by an independent agent first; refuses to run unless step 1 passed)
- **Trades:** the first 2+ signal of each day, 3 Jan 2017 - 31 Dec 2018, frozen without gate E, on days with an SPY same-day quote file (Monday,
  Wednesday, Friday expiries; about 250 days), half days left out. Card UP = calls (the verdict). Card DOWN = puts (shown only).
- **Options and fills: as the 2019-20 and 2022-23 runs.** ATM = the strike of the card's type nearest the put-call parity level with a valid quote at
  the decision minute; in-the-money = 2 strikes inside it; range guard (ATM strike within $1 of the level). Buy at the first valid ask in stamps
  t0+1..t0+3; sell at the 15:55-15:58 bid (<= 0 or missing = $0); $1.30 round trip; % of the price paid and dollars a contract; a missing exit is
  costed at $0 in a second figure and the harsher label is the verdict.
- **VIX band:** the VIX close of the day before the trade (Yahoo daily): under 15; 15 to 20; 20 and over.
- Shown: n, mean, t, winners %, median, dollars a contract, price paid, entry spread; by year; by VIX band; the put at the same strike (direction);
  the result in SPY cents after the 9-cent cost.
- No "without the best N" figure.

## Reading, fixed now (card UP, in-the-money call; the ATM call beside it)
- **The prediction: under VIX 15 the call makes about nothing.** It is CONTRADICTED if the under-15 trades have mean > 0 with t >= 1.5 (calm markets
  pay after all). Otherwise it STANDS.
- The whole period: HOLDS (mean > 0, t >= 1.5) / SAME SIGN (mean > 0) / DOES NOT HOLD (mean <= 0).
- The 20-and-over group is shown and NOT judged (see power).
- Power, said first, from counts that need no outcome: 226 quote days to October 2018 (171 with the VIX under 15, 36 at 15-20, 19 at 20 or over)
  plus about 25 in November-December 2018 (volatile). At the seen rate (an up trade frozen without E on about 15% of days): about 38 up trades:
  about 26 under 15, 6 at 15-20, 6 at 20 or over. One call's result has a standard deviation near 70 points, so the under-15 mean has a standard
  error near 14 points and the over-20 mean near 30. **This run can contradict "calm markets pay nothing" only if they paid a lot; it cannot show that
  volatile markets pay.**

## Expected, written first
- Step 1 passes (the bars are nearly identical): 90%.
- Under 15: in-the-money call between -10% and +5% (2017-18 quotes are wider than today's and the days are quiet). STANDS: 80%.
- Whole period: about -5% to +5%: DOES NOT HOLD 50%, SAME SIGN 40%, HOLDS 10%.
- Direction (call minus put on the same days) above 0: 75%. Shares after cost: above 0 (60%).

## What follows (no reserved year anywhere; single options only)
- STANDS: the form for new days is the SPY in-the-money call on an up signal ONLY when the VIX closed at 15 or more the day before (the level is
  taken from the seen bands, not tuned), recorded forward in real prices; the unfiltered call is recorded beside it.
- CONTRADICTED: the VIX filter is dropped; the unfiltered call goes forward and the weak years (2019-20, 2024-25) need another explanation, named in
  the result.
- Model V1 does not change on this file.

train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfz_train2_v1.py bars | prep overlap | prep early | check | read`

## Amendment 1 (7 Dec 2026, after the independent review of `sfz_train2_v1.py`, before the overlap check and before any 2017-2018 number)

Reviewer: an independent read-only agent (source and markdown only; nothing run, no data opened). Fixes made:

1. **VIX lookup guarded (blocker).** The run stops if the VIX file starts after a trade day or if the close used is more than 5 calendar days before
   the trade day. Without this a missing row would silently give a wrong band.
2. **Small under-15 group.** With fewer than 5 up trades under VIX 15 the prediction is written `NOT JUDGED`, not `STANDS` (the plan was silent; a
   group that small cannot support either word).
3. **The 2016-2023 file is read with the pyarrow engine named**, so the date filter removes rows before they are loaded (22 Dec 2020 is the last
   row read). The bars written before this amendment were read the same way (pyarrow 26 is the default engine on the server; last date printed
   2020-12-22).

Notes recorded, no change: the in-the-money option is $2 in the money as in every earlier run; its depth in percent of the index is written beside the
result (SPY was near 250 in 2017-2018, so $2 is deeper in percent than in 2022-2023). The "extra trades" share is counted against the reviewed count,
which is harsher than the plan needs. The 2017 option files have the same layout as the 2022 files (schema compared, no price read).

Run before this amendment (inputs only, no result): `bars` and `prep overlap` (2019-2020 inputs rebuilt, 37,235 decision rows).

## OVERLAP CHECK RESULT (7 Dec 2026): FAILED. The 2017-2018 read was NOT run; no 2017-2018 trade or price has been computed.

`sfz_check_v1.json` (md5 0c34a14f2a79..., locked on the server). Rule: at least 95% of the reviewed frozen-without-E trades of 2 Jan 2019 - 22 Dec 2020
reproduced exactly, at most 5% extra.

- Reviewed 177 trades, rebuilt 174. **Reproduced exactly 90.4% (160 of 177). Extra 7.9%.** Both miss the rule.
- Up trades alone: 82 reviewed, 91.5% reproduced, 3.7% extra. Down trades: 95, 89.5%, 11.6% extra.

**Why (description on the same seen years, `sfz_diag_train2_v1.py`, `sfz_diag2_train2_v1.py`; not reviewed):**

- The rebuild code works: the five votes differ on 0.03% to 1.4% of the 35,870 five-minute decisions (hourly turn 0.2%, solid candle 0.3%, short
  stretch 0.03%, quiet-day breakout 1.4%, heavy-volume candle 0.7%); gates A, C, D differ on under 0.5% of matched trades.
- The cause is the price feed, not the code. The two minute files are two vendors' bars: the open and the close of a minute differ by a cent on about
  6% of minutes, highs and lows on 0.5%, the volume is identical on only 67% of minutes (the day's volume is 2% lower in the 2016-2023 file), and the
  day's high differs on 7% of days. Votes are yes / no tests against a level, so a cent flips one now and then.
- The trade is the FIRST 2+ signal of the day, so one flipped vote moves the whole trade. Of the 17 trades not reproduced: 8 are the same day and side at
  another minute (5 to 85 minutes apart), 6 no longer pass the gates, 2 have no trade that day, 1 is on the other side.
- **The rebuilt trades give the same answer.** Up trades in shares after cost: +105 cents reviewed, +107 rebuilt. As single SPY in-the-money calls
  (same fills, 2019-2020 quote days): reviewed 46 trades +6.1% (median +7.0%, 54% winners); rebuilt 42 trades +7.2% (median +7.0%, 55% winners);
  40 trades are the same trade. At-the-money: +1.5% against +2.0%.

**What this says about the trade itself:** about one trade in ten depends on which price feed is used. A live feed will not match either file to the
cent, so the forward recorder must build its votes from the feed it trades on, and a back-test and a live record will differ by about that much.

**State:** the read stays closed under the written rule. Running 2017-2018 with this rebuild (the same frozen rule on another vendor's bars, 91% of
up trades identical, same call result on 2019-2020) needs the owner's word, because it replaces a rule that failed. If he says yes it is written as
Amendment 2 before the run, with nothing else changed (same trade, same fills, same prediction, same reading).

## Amendment 2 (7 Dec 2026, on the owner's word, before any 2017-2018 trade or price is computed)

The owner was told that the overlap check failed (90.4% reproduced against 95%, 7.9% extra against 5%), why (two price vendors; the first signal of the
day moves when one vote flips), and that the rebuilt trades give the same call result on 2019-2020 (+7.2% against +6.1%, 40 trades shared). He first
said "no not yet", asked to see the scorecard and whether a magnitude assessment could be added, was shown that the prior day's VIX is the one measure
that ranks the size of the later move in both seen periods, and then said: **"lets try it then"**.

1. **The 2017-2018 read is run with the rebuilt inputs although the overlap check failed.** It is recorded as: the same frozen rule on another
   vendor's price bars, about 91% of up trades identical to the reviewed chain where both exist. Nothing else changes: the trade (frozen without gate E),
   the fills, the prediction and the reading are as written above and in amendment 1.
2. **Code:** the read's guard accepts the run only with the argument `owner-word-amendment-2`, and the result file records that the check did not pass
   and on whose word the read ran. No line that computes a trade, a fill or a figure is changed (the diff is two lines: the guard and the record).
3. **One added reading, the magnitude lead (owner's question):** the up trades whose prior-day VIX close was 15 or over, in-the-money call, computed
   from `sfz_trades_v1.csv` after the run by this rule: HOLDS if the mean is above 0 with t of 1.5 or more on both fill figures; SAME SIGN if the mean
   is above 0 on both; DOES NOT HOLD otherwise; fewer than 5 trades: NOT JUDGED. **Expected:** about 12 trades, most of them in 2018; SAME SIGN is the
   likely word (60%), HOLDS 15%. With that few trades it can contradict the lead or lean with it; it cannot confirm it. The under-15 prediction stays
   the judged one (expected about 26 trades, STANDS 80%).

## RESULT (7 Dec 2026, one read on the owner's word, `sfz_result_v1.json` md5 6a9b185a49dc..., locked; `sfz_trades_v1.csv` on the server)

Run as amendment 2 says: the frozen rule without gate E on another vendor's bars (overlap check 90.4% / 7.9%, not passed). 499 days with a signal;
frozen without E: 71 up, 74 down. SPY same-day options existed on 33 of the 71 up days (Monday / Wednesday / Friday expiries only); 1 half day
dropped; 32 up trades priced. Call price about $204, $2 in the money = 0.77% of the index, entry spread 2.3% of the price.

**Whole period, up trades, in-the-money call: DOES NOT HOLD.** -4.4% a trade (t -0.42), 41% winners, median -18%, -$12 a contract.
At-the-money call -4.9% (median -79%). 2017: 12 trades -0.3%. 2018: 20 trades -6.8%. Both fill figures are identical.

**Prediction "under VIX 15 the call makes about nothing": STANDS.** 21 trades, -6.8% (t -0.84), 43% winners.

**Added reading, VIX 15 and over (amendment 2): SAME SIGN by the written rule, and in plain words zero.** 11 trades, +0.2% (t 0.01), 36% winners,
median -1%; one +177% (14 Feb 2018), one +124% (7 Nov 2018), two total losses (6 Apr, 14 Dec 2018).

**Why (description after the read, all 71 up trades in shares, not reviewed):**

- The direction was barely there: +17 cents a trade after cost (t 0.42), right 51% of the time. On the two earlier periods it was +77 / +80 cents
  and right 56-62%. The 33 days that happened to have option quotes were the weaker half (-13 cents against +44 on the other 38).
- Two thirds of the signals (49 of 71) came with VIX under 15: right 45%, -2 cents. With VIX 15 and over (22 trades): right 64%, +61 cents.
  So in the quiet regime the signal is a coin flip, and when VIX is up the direction is of the usual size.
- The days were small: the median move after entry was 0.24% of the index, and 17% of the days went 0.5% or more (24% / 23% in the other periods).
  A call that costs 0.77% in the money plus time value plus 2.3% spread needs more than that.
- The call beat the put on the same days by 5 points only (43-45 points on the other periods): the options say the same as the shares.

**Down side (shown, not judged):** in-the-money put 0.0% on 36 trades; under 15 -16.4% (t -2.2); VIX 15-20 +70% on 8 trades, all in the 2018
sell-offs. In shares, down trades with VIX 15 and over: 17 trades, right 76%. Seen once, on one year: not a trade.

**The in-the-money call on the up signal, all years now read:** 2017 -0, 2018 -7, 2019 +3, 2020 +1, 2022 +22, 2023 +19, 2024 -6, 2025 +5 (percent
a trade; 2017-2020 on SPY, without gate E in 2017-2018; 2022-2025 on SPX). It paid in 2022 and 2023 and nowhere else.

**What stands after three periods:** with the prior day's VIX under 15 the signal makes nothing (-2.7% / -1.6% / -6.8% as a call; -5 / +27 / -2 cents
in shares). With VIX 15 and over the direction shows in all three (shares), and the call made +14% on SPX 2022-25 (162 trades), +3% on SPY 2019-20
(52), 0% here (11).

Limits: 32 priced trades (the standard error of the mean is about 10 points); gate E could not be built; the bars are another vendor's.
