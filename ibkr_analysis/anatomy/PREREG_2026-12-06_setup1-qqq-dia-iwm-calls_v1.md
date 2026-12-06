# PREREG 6 Dec 2026: setup 1 priced as QQQ / DIA / IWM calls (owner: "go; if it adds only 0.6 still count, good for testing as well")

Written and committed before any quote is requested.

## Signal and trade (setup 1 frozen; the trade as Model V1's setup-1 part, on each fund's own options)
- Signal days: each fund's OWN setup-1 days 2018 - 18 Nov 2025 (`rss/setup1_newdays_v1.json` lists them; same code as the scoreboard). All of them are priced; the
  days that are NEW to Model V1 (not an SPY setup-1 or F1 day, nor one session either side) are reported as their own line.
- Trade: the fund's call of the first listed expiry after D, at the money by put-call parity, bought at the 16:01 ask on D (first of 16:01-16:03 with a valid call
  and put at one strike); sold at the bid of the first row 10:30-10:33 on the next session X. Missing / NaN / <= 0 bid = $0; $1.40 a contract round trip.
  P1 = trades whose expiry is X; P2 = all (expiry may be later; still sold at 10:30 on X). PRIMARY = P2 (DIA lists fewer expiries).
- Control: the same trade on a seeded sample of 60 other sessions per fund, 2018 - 2025.
- Reserved: 23 Dec 2020 - 7 Jan 2022 and from 20 Nov 2025 are never requested (asserted).

## Paid data (owner's "go")
- Databento OPRA cbbo-1m via the friend2 key (never printed), the F1 session's reviewed pull pattern (`f1qd_v1.py`): free plan and cost steps first; nothing is
  bought unless the whole set fits the cap; every request reserved in the script's spend file and the shared friend2 ledger before the paid call.
- Cap US$0.10 a fund, US$0.30 in all (expected about US$0.02-0.05 in all).

## Reading (fixed now)
- Per fund, PRIMARY: mean > 0 and above the control mean, without the best 3 > 0 (only when n >= 8), shown with its new-days line.
- A fund joins Model V1's forward record only if it passes AND its new days are positive on average. Small samples (31 / 47 / 38 signal days; 4 / 15 / 7 new):
  this is a description of direction and size, not proof.

## Expected, written first
- DIA and QQQ positive at 10:30 (as SPX's +48%, smaller), IWM weaker; new days noisy. Two of three pass, roughly.

## Amendment 1 (6 Dec 2026, before any quote is requested; fills gaps only, no rule above changed)
- Data source: moomoo OpenD was tried first (owner's ask). It serves only contracts listed today: a past-expiry option chain comes back empty and every
  expired contract is "Unknown stock" (kline and snapshot). So the paid Databento route above is used. Script: `s1qdi_v1.py` (steps signals / plan / cost / pull / score).
- Signal days: recomputed by the scoreboard code and checked equal to `rss/setup1_newdays_v1.json` (QQQ 31 / 4 new, DIA 47 / 15, IWM 38 / 7). None is in a
  reserved window and none is a 13:00 close, so all are priced.
- "First listed expiry after D": the first expiry, within 7 calendar days, that has any contract on the $0.50 grid within $4 of D's raw close (moomoo unadjusted daily).
- Control: 60 sessions drawn once (numpy seed 20261206, no replacement) from 2018 - 19 Nov 2025 sessions that are not signal days, not a 13:00 close, and whose
  day and next session are both outside the reserved windows.
- Exit gaps (as f1qd_v1.py): if no call of that expiry has any row at 10:30-10:33 on X, the trade is a data gap, dropped and counted; if other calls have rows
  but the bought strike has none, the exit is $0 as written above. An expiry that falls before X (a closed day) is dropped and counted.
- Caps enforced in the script: US$0.10 a fund (spend.json) and US$0.30 summed over the three funds' spend files, checked before each paid request.

## RESULT (6 Dec 2026): all three FAIL; none joins Model V1
Bought: 590 requests, US$0.0290 (QQQ $0.0095, DIA $0.0087, IWM $0.0108; matches the friend2 ledger), owner's "Yes, buy US$0.029"; no request failed, no reserved day
requested. Script `s1qdi_v1.py` (review by an independent agent before the paid step; its three fixes went in before any request). One more fix after the pull and
before any number was printed: rows with no event timestamp crashed the score step; they now carry event minute -1 (only the stale-book check uses it).
Per trade, after $1.40 a contract; PRIMARY = P2.
- QQQ (31 signal days): P2 +12.2% (55% winners, median +9.9%, t 0.86), without the best 3 -6.0%; control +3.5% (59). FAIL (without the best 3 below 0).
  P1 (expiry is X, 17): +11.4%, without the best 3 -25.2%; control -12.2% (29). New days (4): P2 +39.8%, without the best 3 -60.7%.
- DIA (47): P2 -4.4% (38% winners, median -9.1%), without the best 3 -11.4%; control -6.3% (60). FAIL (mean below 0). P1 (12): +2.0%, without the best 3 -28.1%;
  control -11.3% (11). New days (15): P2 -10.8% (33% winners).
- IWM (38): P2 -8.7% (39% winners, median -8.4%), without the best 3 -17.8%; control -10.8% (59). FAIL (mean below 0). P1 (22): -14.6%; control -15.2% (28).
  New days (7): P2 -26.4%.
- Joins Model V1's forward record: none (needs a pass and positive new days; QQQ's new days are positive but QQQ fails).
- Drops: QQQ 1 control day with no listed expiry (28 Dec 2023); IWM 1 day with no exit quote for any call of the expiry. Checks: forward more than $1 from the close
  on 2 / 1 / 1 days; no strike at the edge of the grid; every exit had a row for the bought strike.
- Against what was written first ("DIA and QQQ positive, IWM weaker; two of three pass"): wrong. Only QQQ is positive and it rests on its best 3 days.
- Description only, not part of the reading: by period, QQQ +10% (2018-20, 16) and +14% (2022-25, 15); DIA -4% / -5%; IWM -18% / -1%. Median entry spread 1.6% (QQQ),
  7.1% (DIA), 2.1% (IWM) of the ask. The 10:30 exit was picked on SPX 2022-25 after the fact (+48% there); on three other funds over 2018-2025 it does not carry over.
- Why it failed, as far as the data shows: the bounce the stock-level split counted (DIA 67% on new days) does not reach the 10:30 bid often enough to pay an
  at-the-money call's premium; winners are 38-55%, not SPX's 76%.
- Next test: the same frozen trade on SPY options for SPY's own setup-1 days 2018 - Sep 2022 (before the SPX period, 2021 excluded). That is the direct
  out-of-period check of Model V1's setup-1 leg, which this result puts in doubt.
