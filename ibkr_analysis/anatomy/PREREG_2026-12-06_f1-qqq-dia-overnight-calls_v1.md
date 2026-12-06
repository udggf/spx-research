# PREREG 6 Dec 2026: F1 (the overnight next-day call after a dip-buy signal) on QQQ and DIA options, 2016 - Nov 2026 (written before any quote is requested)

Owner, 6 Dec 2026: "Go" to "the same rule on QQQ and DIA next-day calls at real quotes ... needs the small quote pull you parked on 27 Nov (capped at US$0.50)".
Why: F1 is the one lead that clears option cost (cycle 29 SPX 2022-26 +42.8% a trade; cycle 30 SPY 2016-Apr 2022 same direction at about half the size; pooled
118 trades +21.4%, t 2.16), but it fires rarely. The dip-buy v2.0 signal works on QQQ and DIA in shares (Parts AA / AB, 24 Nov) and its multi-day call form is
positive on both at real ask / bid (`~/dipq`, 2 Dec). The overnight form has never been priced on them. More funds = more F1 trades a year.

## Rule (F1, frozen, `cycle30_f1_older_spy_v1.py` unchanged except the fund)
Signal days: the QQQ and DIA rows of `~/dipq/plan.json` (dip-buy v2.0 triggers A / B / C on each fund's own prices), 4 Jan 2016 - 20 Nov 2026, unchanged.
On signal day D: buy the call of the first listed expiry after D, at the money by put-call parity, at the 16:01 New York ask; sell at the 15:55 bid of the next
session X. Missing / NaN / <= 0 exit bid = $0. $1.40 a contract round trip. Early-close days at 13:01 / 12:55 (2016-2026 listed in the script).
- P1 = trades whose expiry IS the next session; P2 = all trades (expiry 1-5 days away, still sold at X's 15:55). DIA listed mostly Friday weeklies for years, so
  P2 is primary here; P1 is reported.
- Lines reported: the 15:55 entry (comparison only) and the call about 1% in the money (cycle 33 line).
- Control: the same trade on a seeded random quarter of all other sessions (seed 20261206; a quarter so that both funds fit the US$0.50 cap), never chosen by result.
## Data and spend
OPRA `cbbo-1m`, 15:54-16:05 (12:54-13:05 early) on D and X; strikes on the $0.50 grid within $4 of D's close, calls and puts (puts only for parity at entry).
Steps per fund (train2 `~/mm/conf_v1/f1qd/<FUND>`): plan (free symbology), cost (free), pull (paid, the second friend's key via `friend2_db_key_v1`, never
printed; each request reserved in `spend.json` and the friend2 ledger first), score. Cap: US$0.25 a fund, US$0.50 in all (the owner's approval). Nothing is bought
if the free cost of a fund is above its cap.
## Reading (fixed now)
- SUPPORTS (QQQ and DIA join F1's forward record): pooled QQQ + DIA P2 signal mean > 0, pooled signal minus control Welch t >= 1, and each fund's P2 mean > 0.
- CONTRADICTS: pooled P2 mean <= 0, or signal no better than control (Welch t <= 0).
- Otherwise UNCLEAR. Pooled with SPY's F1 (cycles 29 + 30), F1 counts as a candidate leg only at t >= 2.5 (unchanged bar).
- No rescue variants; the 10:30 exit (cycle 38) is not used here, to keep the frozen rule.
## Checks
An independent reviewer reads the script before the cost and pull steps; unrounded figures decide.
