# Exit when the trend breaks: R1 / R2 / R3 with trend-break exits on 1m, 5m and 15m bars (plan fixed before results)

Filed 2026-11-26 17:10 AEST (clock-read: 07:09 UTC), BEFORE any exit was scored. Owner, 26 Nov 2026: "Go keep improving adding more or
cut if necessary try in timeframes". Research, not advice. Rules R1 / R2 / R3: `PREREG_2026-11-26_ta-time-rules_v1.md` (entries unchanged).

## Why
R1-R3 raise the hit rate but lose on a few large reversals (median trade positive, mean about zero or negative). An exit that closes the
trade when the trend breaks should cut those losers while letting trend days run.

## Exits (fixed; checked at every completed bar of the named timeframe after entry; exit price = SPY at that minute; otherwise the
rule's normal exit: 15:55 for R1 / R3, 60 minutes for R2)
- **X0** none (the rule as filed; the baseline).
- **XS-1m / XS-5m / XS-15m**: the EMA stack (8 / 20 / 60 / 120 / 250) of that timeframe's completed bars is no longer fully in the trade's
  direction (+4 for a long, -4 for a short).
- **XE-1m / XE-5m / XE-15m**: a completed bar of that timeframe closes on the wrong side of its EMA 20 (below for a long, above for a short).
- **XP-25 / XP-50**: plain stop, SPY 0.25% / 0.50% against the entry on a minute close.
8 exits x 3 rules = 24 tries, all reported. Same exits also applied to each rule's no-condition comparison.

## Reading (fixed)
An exit **improves** a rule only if its mean bp per trade is above the X0 mean in ALL three periods (2016-19, 2020-23, 2024-25) AND its
overall mean is above zero with the 90% trade bootstrap lower bound above zero. These years chose the rules, so even an improvement is a
candidate: it goes into the forward recorder beside X0, and only forward days can confirm it. Rules or exits that do not improve are cut
from further work (the recorder keeps logging X0 as filed).

---

## RESULT (26 Nov 2026 17:11 AEST, clock-read 07:10 UTC; train2 `~/fwdTT`, `trend_exits_v1.py` -> `optB_out_v1\trend_exits_v1.json`): NO EXIT IMPROVES ANY RULE
(First 200 days of 2016 skipped for the 200-day EMA, so X0 differs slightly from the earlier tables.) Mean bp per trade, before costs:
| Rule | X0 (as filed) | Best exit | Its 2016-19 / 2020-23 / 2024-25 | All, 90% low |
|---|---|---|---|---|
| R1 | +0.1 (-19.3 / +2.1 / +5.6) | XS-15m | +6.3 / +0.3 / +0.6 | +1.1, -4.2 |
| R2 | **+2.0 (+1.0 / +3.4 / +0.7), low +0.6** | XS-15m | +1.0 / +3.2 / +1.9 | +2.2, +0.8 (not better in 2020-23) |
| R3 | -3.5 (+5.9 / -3.7 / -14.1) | XE-15m | +3.1 / +1.1 / +2.1 | +1.5, -3.9 (not better in 2016-19) |
- The exits do what they should on R3: the big stressed-day reversals are cut (-3.5 -> +1.5 bp, positive in all three periods with the
  15m EMA20 exit), but the result is far from clear of zero and fails the "better in all three periods" rule.
- Exits on 1m bars are too twitchy: hit rates fall to 30-40% and the trade is out within 8-16 minutes; every 1m exit ends within about 1 bp of zero.
- Plain stops (0.25% / 0.50%) do not help any rule.
- R2's X0 is the only line with a positive lower bound (+0.6), but that bound treats its up-to-4 trades a day as independent; by day it
  was -0.2 bp. After SPY share costs (~1-2 bp a round trip) everything here is about zero.
**Cut (per the reading rule):** R1 (nothing improves it; it rests on 38 trades in 2016-19 that lost 19 bp each) and all exit variants.
The forward recorder keeps logging R1-R3 as filed (X0), at no cost; their readings stand as planned.
