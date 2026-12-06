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
