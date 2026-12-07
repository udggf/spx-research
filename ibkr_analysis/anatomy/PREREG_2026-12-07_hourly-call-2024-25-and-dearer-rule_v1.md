# Hourly card: the call on unseen option days (2024 - 19 Nov 2025) and ONE rule, "options got dearer" (written 7 Dec 2026 ~23:25 AEST = 13:25 UTC, before any number)

Follows `PREREG_2026-12-07_hourly-option-hour-votes_v1.md` ("what follows"). Owner: "APPROVED" (the four steps), "Do that whej i sleep" (step 4: a
bigger edge per trade). The frozen forward paper record is NOT touched.

## What is unseen and what is not
- The hourly card's weights were fitted on SPY shares of 10 Jan 2022 - 19 Nov 2025, so its DIRECTION in 2024-25 is in-sample.
- The hourly CALL was priced only where SPY same-day quote files exist: 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023 (addition 8). No hourly trade
  of 2 Jan 2024 - 19 Nov 2025 has ever been priced as an option, and no option-hour measure has been computed there. Those are open years (not
  reserved); SPX same-day quotes are on file (`sfo_train2_v1.FILES`, friend / friend2 SPX files, 2 May 2022 - 19 Nov 2025). No paid pull.
- SPX stands in for SPY / XSP (same index, 10 times the size; the reviewed SPX fill code `sfo_train2_v1.one`: first valid ask in stamps t+1..t+3,
  bid of the first quote in t+61..t+64, $2.60 a contract round trip). In-the-money arm there = the strike nearest 0.5% in the money (SPY's rule
  was 2 strikes in, about 0.3-0.45%). A bridge shows how far the two agree on the same trades (below).

## Part A: does the hourly call hold on 2024 - 19 Nov 2025?
The frozen card's 3-point trades (addition 7) on days with an SPX file, half days left out, priced by `sfo_train2_v1.one` with the 60-minute exit.
- **HOLDS:** at least 20 priced trades and the mean in-the-money call return after cost above zero. Otherwise **DOES NOT HOLD**.
- Shown beside: at-the-money call, win rate, dollars a contract (SPX and the same divided by 10), by year, by hour, SPY up-hour against down-hour.

## Part B: ONE rule
**Buy the card's call only when options got dearer over the last hour.** Measure = implied move per sqrt-minute (pair at the level / level /
sqrt(minutes to 16:00)) at t over the same at t-60, minus 1, from the SPX chain (same construction as step 4b). "Dearer" = above the upper-third
cut for that decision slot; the cuts are fixed on SPX rows of 2 May 2022 - 29 Dec 2023 (all hourly rows, not only trades) BEFORE the 2024-25 rows
are read. Why this one: it was the only cell positive in all three seen periods (+3.6 / +2.9 / +3.4% against -2.5 / +2.1 / -0.8% when options got
cheaper); mechanism: the option market is pricing more movement into the rest of the day than an hour ago, so the card's signal has a move behind it.
- **RULE HOLDS** on 2024 - 19 Nov 2025: at least 20 priced "dearer" trades, their mean in-the-money call return above zero, and at least 2 points
  above the mean of the card's other trades. Otherwise **RULE DOES NOT HOLD**.
- Description only: the same split for skew change (puts cheapening against calls), and both together.

## Bridge and parity (before the 2024-25 rows are read)
- The 3-point trade count of the whole build period must equal the filed card (301).
- Trades of 2 May 2022 - 29 Dec 2023 priced on SPX beside their filed SPY price (`svs9_trades_build_v1.csv`): mean of each and their correlation;
  and the share of those trades whose "dearer / middle / cheaper" third is the same from the SPX chain as from the SPY chain (step 4b). These are
  seen days; they only say whether SPX is a fair stand-in.

## One run
`hox_train2_v1.py` on train2, result `hox_result_v1.json` (read-only; refuses a second run). Nothing is retuned after the result.

## Expected (written before the run)
Part A holds 50% (the daily card's call lost in 2024, "no direction that year"; the hourly card is a different trade). Part B holds 25%.

## Goal case and what follows
- Part A is the most recent option regime the hourly call can be read on without waiting four months for the forward record. A loss here is said
  plainly and lowers what the forward record is expected to show; the record still runs (it is the judge).
- Part B holding on unseen days would roughly double the edge per trade on a third of the trades (about 30 a year): still small money per contract,
  but the first option-side rule to survive unseen days; it would then be recorded forward BESIDE the frozen record (its own file, nothing frozen is
  edited), on the owner's word.
- Both failing: the hourly card stands as frozen with no option-side filter; next angle for edge per trade = the entry itself (the first minutes
  after the decision), written first.
