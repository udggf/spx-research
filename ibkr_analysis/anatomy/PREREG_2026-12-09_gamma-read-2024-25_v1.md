# PREREG: the one 2024-25 read of the 1H-GEX-GTBR direction rule, against a day-shuffle (v1)

Written 9 Dec 2026 ~22:30 AEST, before any 2024-25 row is loaded. Owner, 9 Dec: "Ok all" (open all of 2024-25 for this one read,
after the audit `AUDIT_2026-12-09_methodology_v1.md` showed the old five-gate bar could not pass an edge of this size; its test (a)).
This is the only use of 2024-25 for this rule. US$0, data on train2.

## Rows
Minute bars `lockbox_build/base` 2023 (history only: the 126-day GEX median and 20-day windows), 2024 and 2025; the build's 2025 file
ends 31 Oct 2025, so the read covers **2 Jan 2024 - 31 Oct 2025**. Every load through `holdout_2021.keep` / `refuse` (nothing from
20 Nov 2025 on). GEX from `squeezemetrics_dix_gex.csv`, VIX from `L4_vix_prev`, both as in `rb2`.

## Rule (unchanged from `rb2`, code reused: `rb2_train2_v1.py` logic via `gmt_train2_v1.signals`)
1-hour decisions 10:30-15:30 (half days to 12:30); LOW gamma = GEX(d-1) / ADV20$ at or below its 126-day median; |move since
yesterday's close| >= 0.75 x sqrt(f) x sigma_hyb; call the side of the move. Outcome R = close one hour later (cap 15:55) minus close now.

## Test (the audit's design, fixed now)
- **Primary:** hit rate of the calls (right if sign(R) = call; R = 0 wrong). **Baseline: day-shuffle**: 2,000 shuffles (seed 1209);
  within each year, whole days swap their R slot for slot (each call keeps its side and its hour, gets another day's outcome at that
  hour). p = share of shuffles with a hit rate >= the real one. **PASS: p <= 0.05** (one-sided). Otherwise **NOT RESOLVED** if the
  real hit rate is above the shuffle median, **FAIL** if at or below it.
- Shown, not judged: mean signed move per call in basis points (and its shuffle p), the same for the 4-hour hold (to 15:55), always-up
  on the same bars, by year, up / down calls. Half-day calls are shuffled only among half days.
- Power, written first: the audit estimates about 80% chance of PASS for about 520 calls if the true rate is the 55.8% seen on
  2016-2023; the window is 10 months shorter than its estimate assumed (to 31 Oct 2025), so expect somewhat fewer calls.

## Expectation, written first
Open. On 2016-2023 the rule was 55.8% right on both halves; same-day options became daily in late 2022 and the factor search showed
no change after May 2022. Honest prior: PASS about even odds.

## What follows
PASS: the money form with the larger move (hold to 15:55, deeper in the money), rules first, rehearsed on 2016-2023 quotes, judged on
the forward record. NOT RESOLVED or FAIL: the forward record decides (its rules file is revised first, per the audit).

## Files
`g25_train2_v1.py` (one run; refuses if `g25_result_v1.json` exists; result read-only).

## Rehearsal (before the run)
The same script with the window set to 2023 (open, seen) and 300 shuffles, in `train2:~/mm/ag_work/audit_20261209/g25_rehearsal.py`: ran cleanly, 202 calls in 2023, shuffle median 50.5%. At that rate 2 Jan 2024 - 31 Oct 2025 gives about 370 calls, so power is below the audit's 80% (about 65-70% if the true rate is 55.8%).

## RESULT (9 Dec 2026 ~22:45 AEST, one run, `g25_result_v1.json`): PASS by the written test; but no money in it, and only the up side held
2 Jan 2024 - 31 Oct 2025: 461 days, 515 calls on 127 days.
- **Primary:** right 55.5% vs the day-shuffle median 51.1% (95th 54.6%), **p 0.023 -> PASS**. Years 2024 56.8% (213), 2025 54.6% (302).
- Up calls 60.3% right (317); **down calls 48.0% (198), below a coin.** Always-up on the same bars 57.1%, i.e. above the rule's 55.5%.
- **Size of the move: next hour +0.34 bp a call (shuffle p 0.46); to 15:55 -2.63 bp (p 0.78), hit 52.6% (p 0.36).** No money signal.
**Reading (not tested).** The rule picks the right moments in one sense: the days and hours it fires on are up-hours far more often
than random days' same hours (57% vs 51%), which is why it beats the shuffle. But that is the up side only: a big move up on a
low-gamma day kept going more often than not (60%), a big move down did not (48%). And the moves it catches are no larger on average
than chance, so after an option's spread and decay nothing is left. On 2016-2023 both sides worked; in 2024-25 the down side did not,
which may be the daily same-day options changing how dealers' hedging shows up on falls, or plain noise on 198 calls.
**Verdict for use.** The written test passes, so the direction lead is confirmed in the sense it was asked; it is not a trading edge
as it stands (mean move ~0, down side failing). 2024-25 is now spent for this rule.
**Next.** Revise the forward record's rules before more data comes in (the audit's points: all hours, read by trade count, commission,
ex-dividend days, and the mean-move measure as primary), and add the up-side-only form as its own forward rule (seen here, so judged
forward only).
