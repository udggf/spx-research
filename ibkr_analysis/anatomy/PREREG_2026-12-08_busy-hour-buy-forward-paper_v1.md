# PREREG: forward PAPER record of the busy-hour buy (written 8 Dec 2026 ~08:30 AEST, before any forward session is stored)

Owner, 8 Dec 2026: "Right do it". Paper only; no order is ever placed. The hourly card's frozen rule, recorder and record are not edited:
this record only READS `hc_fwd/hc_decisions.csv` (every hourly decision the frozen recorder stores) and the same forward bars.

## Rule, frozen in `hb_frozen_v1.json`
- Busy hour: rv60 at the decision minute (root of the sum of squared 1-minute log returns of the last 60 bars, closes carried forward at
  most 5 minutes) above the cutoff of that slot in `hbz_cuts_v1.json` (10:35 0.004377, 11:35 0.003432, 12:35 0.002906, 13:35 0.002721,
  14:35 0.002829; fixed from 2019-20 and 2022-23).
- MAIN form U2: busy hour AND the card's net score >= 2. Buy at the close of minute t+1, sell at the close of t+61, 9c cost per $680.
- Beside it, no verdict: U1 (busy AND net >= 1); the sell side in a calm uptrend is NOT recorded (it did not pay as puts).
- A signal whose exit falls after a 13:00 close, or with no entry / exit bar, is listed with its reason and not traded (as the card does).
- Counts from 8 Dec 2026 (New York). A stored session is never rescored.

## Option book
The in-the-money SPY call (parity level, strike $2 under, ask in t+1..t+3, bid out t+61..t+64), as tested. Trades that are also the card's
own trades (net >= 3) are already priced by the card's option book and are copied from it. Trades with net between 2 and 3 need their own
quote purchases (a fraction of a cent each): NOT bought until the owner names an amount. Until then the record is shares, plus the calls
the card's book already has.

## Reviews
- First look at 15 U2 trades (about 6 months at the past rate of about 28 a year); verdict at 45.
- Verdict bar (shares): after cost > 0 and day-unit score >= 1.5 at 45 trades; the call figure reported beside when priced.
- Past figures it is compared with: shares +75.7c (screening years) and +45.5c (kept-back years); call +7.14% a trade, 66% winners.

## Checks before the first session
- Parity on an open period (Oct - Dec 2023): this script's busy flags and net against the filed rows of `hbc_trades_v1.csv`.
- The author does not audit their own code: an independent read of `hb_fwd_record_train2_v1.py` is owed before the first look.

## Set up (8 Dec 2026 ~08:31 AEST)
- Parity on Oct - Dec 2023: PASS (9 filed busy rows, 9 matched, net / move / rv60 differences zero). Thin (9 rows) but exact.
- Rule frozen: `hb_frozen_v1.json` (checksums of this recorder, the cutoffs, the card's frozen rule and recorder; a change stops the run).
- Scheduled on train2: 22:50 and 23:50 UTC Mon-Fri, five minutes after the card's recorder. Log `hb_fwd_cron.log`, files `hb_fwd/`.
- State: 0 sessions, 0 trades. Independent read of the recorder still owed before the first look. Option quotes for net 2-3 trades wait
  for the owner's amount.
