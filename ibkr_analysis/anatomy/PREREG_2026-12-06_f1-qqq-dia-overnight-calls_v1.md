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

## Amendment 1 (6 Dec 2026, after the independent code review; no quote requested, no cost step run)
The free listing step had started for QQQ (601 sessions to Sep 2024, including 85 in calendar 2021: contract listings only, no prices) when the review arrived;
it was stopped and those entries are dropped. Changes, all before any cost or quote:
1. Reserved windows: calendar 2021 and 2 Dec 2025 - 2 Dec 2026 are excluded (a session is used only if neither it nor its next session is reserved), in the plan,
   the score and the pooled lines.
2. One value per night: the pooled reading averages the trades of each signal date (QQQ, DIA, and SPY in the pooled-with-SPY line) before any t or Welch t, and
   control dates likewise; the number of distinct nights is reported. The reading rule is otherwise unchanged (pooled night mean > 0, night Welch t >= 1 vs control
   nights, each fund's P2 mean > 0 = SUPPORTS; mean <= 0 or Welch t <= 0 = CONTRADICTS; else UNCLEAR).
3. Pooled with SPY's F1: the F1 recheck's sources (cycle 47 r1601; cycle 30 r1601 all signal rows; cycle 33 grp == DIP column ATM, the 16:01 entry; the cycle 29 f1
   column was a 15:55 entry and is not used), reported with and without the 2022-26 leg; the 2.5 bar is read on both and both are reported.
4. The episode split counts sessions in the full calendar (the sampled plan had broken it). 5. The pull buys nothing unless the free cost covers every request and
   the total is within the fund's cap. 6. No 13:00 window on a normal day (early closes only on the named days). 7. P2 labelled primary; the per-fund line reads P2.
8. Free checks reported: strike at the edge of the requested range, forward more than $1 from the close (unadjusted closes), entry books not updated after the close.
- Owner, 6 Dec 2026 (during the cost step): "i dont want to expand just yet, but sure". The test runs; a SUPPORTS verdict does NOT add QQQ / DIA to F1's forward
  record or to any trading. It is reported, and adding them waits for the owner's word.

## Amendment 2 (6 Dec 2026, written while the QQQ pull was running; no QQQ / DIA result has been computed or seen)
Secondary read, added on the owner's question "is F1 deep dip dip buy?": on SPY, F1 by trigger (F1-RA pooled, all years, seen) is fear A +58.3% (37), deep B +33.3% (50),
ordinary C +15.2% (93; +2.6% in 2013-15 and +2.0% in 2016-Apr 2022, +38.9% in 2022-26). Written now as a test on QQQ / DIA, which this split has never seen:
SUPPORTED if, on QQQ + DIA P2 signal trades (one value per night, as Amendment 1), the A + B mean is above 0 and above the C mean with a Welch t of at least 1.
Reported beside: each trigger's mean and count per fund. It does not change the main verdict.
