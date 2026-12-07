# Hourly card, step 4b: votes from the option market's own hour (written 7 Dec 2026 ~23:20 AEST = 13:20 UTC, before any number)

Owner, 7 Dec 2026: "APPROVED" (the four steps), "Do that whej i sleep" (step 4). Step 4a (other markets, `PREREG_2026-12-07_hourly-outside-votes_v1.md`)
gave NO NEW VOTE. This is the second half named there. The frozen forward paper record is NOT touched, whatever this shows.

## Why
The same-day option chain prices the rest of the day every minute. If option buyers pay up (or stop paying) over the last hour, or put protection is
bid against calls, that is information SPY's own bars do not hold. Already tested and NOT repeated here: the implied move against the usual move
from that minute (the cheap / dear measure, NOT SUPPORTED on the daily card, 7 Dec).

## Data
- Decision rows and outcomes: as addition 7 (`svs8_train2_v1.load`): decisions 10:35 .. 14:35 NY, in at the close of t+1, out at the close of t+61,
  cents per $680. Only days with a SPY same-day quote file (`~/mm/in/opra_0dte`), half days left out, as addition 8: build 10 Jan 2022 - 29 Dec 2023,
  check 2019-2020, early 2017-2018 (three expiries a week before late 2022). "Excess" is recomputed on these days: the move minus the period's average
  for the same slot. Calendar 2021 and everything from 20 Nov 2025 stay closed (no file after 29 Dec 2023 is read).
- Quotes: the reviewed loader (`sfi_train2_v1.load`), stamps t and t-60 only. Level = the put-call-parity level (`sfo_train2_v1.level`). The pair =
  call mid + put mid at the strike nearest the level, both two-sided, read at the level (`sfi_train2_v1.atm_pair`).

## The four measures (all known at the decision minute t)
1. **Options dearer over the last hour.** Implied move per unit of time = pair / level / sqrt(minutes left to 16:00). Measure = its value at t over
   its value at t-60, minus 1.
2. **Options dear against the last hour's actual movement.** The same implied move per sqrt-minute at t, divided by the realised one over the last
   hour (root of the summed squared 1-minute SPY moves from t-60 to t, per sqrt-minute).
3. **Put protection against calls (skew).** d = the pair's price at t. Put mid at level - d and call mid at level + d, each by straight-line
   interpolation between the neighbouring strikes; measure = log(put / call).
4. **Skew change over the last hour:** measure 3 at t minus measure 3 at t-60.
A row has no value for a measure when a needed quote is missing or one-sided.

## Step 1: the screen
Each measure in two states (HIGH / LOW = beyond the upper / lower third cut; **cuts per decision slot** from the build period, because option prices
have a strong time-of-day shape) and two forms ("is"; "turns" = in the state now and not at the previous hourly decision of the same day): 16 tries.
A try needs 40 rows in each period. Score = pooled mean excess over its noise with the day as the unit (`svs8_train2_v1.score`).
- **PASS:** same sign in all three periods and score 3.3 or more in size. **LEAN:** same sign and 2.5 or more (a lead only).
- With 16 tries, about 0.02 false PASS and 0.2 false LEAN are expected by chance.

## Step 2: the card with the new votes (only if step 1 has a PASS)
Each PASS becomes a vote (up if its score is positive, down if negative; weight = score rounded to 0.1). Card v2 = the frozen card's net points plus
the new votes, read at the 3-point bar on the same quote days, shares, 9 cents cost.
- **BIGGER EDGE:** in all three periods the mean after cost per trade is at least 2 cents higher than the frozen card's and the money a year is not
  lower. Otherwise **VOTE PASSES, CARD NOT BETTER**. No PASS: **NO NEW VOTE**.
Weights chosen on the same days the card is read on (fitted); new days are the judge.

## Beside the verdict (description only, no rule comes from it)
The frozen card's own 3-point trades split by each measure's thirds: count, mean after cost in shares, and the filed return of the in-the-money call
(`svs9_trades_*_v1.csv`, addition 8). This is where an option-side measure could matter even if it does not predict SPY: whether the call was bought
dear or cheap for the hour it was held.

## Parity
Before anything new is read, the script must find the same 3-point trades on quote days as the filed option run (`svs9_result_v1.json`, "3 | all"
trade counts, three periods); otherwise it stops.

## One run
`hoo_train2_v1.py` on train2, result `hoo_result_v1.json` (read-only; refuses a second run). Nothing is retuned after the result.

## Expected (written before the run)
Any PASS 8%; BIGGER EDGE 4%. An option-side tilt in the call's own return by thirds (description) is more likely than a direction vote, about 30%.

## Goal case and what follows
- As step 4a: the hourly call is about +1.4% a trade, too thin alone; a vote that lifts the mean per trade is what would make it worth sizing.
- PASS with BIGGER EDGE: card v2 priced as a real call in its own addition; forward beside the frozen record only on the owner's word.
- No PASS but a repeated tilt in the call's return by thirds: that is a separate, pre-written test of one rule ("skip the call when ..."), on the
  three periods, before anything is used.
- Nothing: step 4 is closed for these two families; the hourly card stands as frozen and the forward record judges it. The next angle for a bigger
  edge per trade is then the entry itself (the first minutes after the decision), written first.
