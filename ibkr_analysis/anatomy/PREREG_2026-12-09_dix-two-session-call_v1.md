# PREREG: HIGH dark-pool-index day as a two-session SPY call (v1)

Written 9 Dec 2026 07:55 AEST, before any option number and before any quote is pulled. Named next in the hand-over of 9 Dec 07:46
(`HANDOVER_2026-12-09_0dte-search-session_v1.md`, item 2). Seen before writing: every DIX share number (`dix_`, `dix2_`, `dxr_`, `dxv_`
results), and the same-day call result (`dxo_result_v1.json`: HIGH days -1.2% of premium, other days -7.9%, FAIL). The share figure this
test turns into an option: HIGH day, SPY open to the NEXT day's close, +0.137% (+93.4c per $680 share), score 2.34, periods +53 / +224 / +36c,
other days -3.4c, z 2.02 (`PREREG_2026-12-09_dark-pool-index-next-day_v1.md`). The middle period carries most of it.

## Instrument, in one plain line
Buy one SPY call that expires the next session or soon after, at 09:35 on the HIGH day; sell it at 15:55 the next session. Single call only.

## Data: what is held does not cover it (checked 07:50)
- `~/mm/in/opra_spy_01dte_cbbo1m`: 55 days, 3 Jan - 18 Mar 2022 only (about 10 usable HIGH days).
- `~/mm/in/opra_e_overnight(_extra)`: chosen event days only, and each starts 15:50 on day D: no 09:35 entry.
- `~/mm/in/opra_0dte`: same-day expiries only; the contract is not in day D's file.
So the test needs a small paid Databento pull (OPRA.PILLAR, cbbo-1m, the schema of the reviewed runs). **Nothing is pulled before the
owner says yes to a dollar figure.** The script's free `estimate` mode (symbology + `metadata.get_cost`, no data bought) gives that
figure first; hard cap in the script US$0.60 whatever the estimate; own ledger; cost reserved before each request; never paid twice.

## Days
Every session D from 4 Jan 2016 to 31 Dec 2020 and from 3 Jan 2022 with D+1 (the next session) on or before 28 Nov 2025, where:
yesterday's DIX rank exists (`dix2_train2_v1.ranks(250)`, shifted one row = yesterday's rank by today's date); D and D+1 are consecutive
sessions and both kept (`holdout_2021.keep`; `refuse` on every date; 2021 and 2 Dec 2025 on never touched); D+1 is not a half day
(`hss.EARLY`). HIGH = yesterday's rank >= 2/3. All days are priced, so HIGH can be set against the other days.

## Contract and fill (the reviewed rule `sfi.leg`, with the exit moved to D+1)
- Expiry: the first SPY expiry on or after D+1 that exists on day D (free symbology look-up, D+1 to D+7). Expiry later than D+1 is kept and
  counted (before Nov 2022 SPY had no expiry every day).
- Level at 09:35 on D from put-call parity (`sfo.level`, the five closest-to-parity strikes). ATM = whole-dollar strike nearest the level,
  must be within US$1. Second strike US$2 in the money (ATM - 2).
- Buy at the first valid ask in the rows stamped 09:36-09:38 on D (stamp = `ts_recv` minute in New York, as in `sfi.load`; level read on
  the 09:35 row). Sell at the bid of the first row stamped 15:55-15:58 on D+1 (955-958 in the reviewed numbering); bid missing or zero =
  US$0; no exit row = US$0. Commission `sfc.COMM` (US$0.013) once.
  Result = % of the price paid. No stop, no target, no other exit.
- Pull per day: calls and puts, whole-dollar strikes previous close +/-8, D 09:33-09:40 ET; the same calls D+1 15:53-16:00 ET. Days where the
  level falls outside the pulled strikes are dropped and counted.

## Tries and reading (bars copied from `dxo`, not set under known numbers)
2 tries: US$2 in the money (main) and ATM. Spans for "every span": 2016-18, 2019-20, 2022-23, 2024-25.
PASS: 60+ HIGH trades, mean above zero in every span, t of the mean 2.5+, AND HIGH above other days by z 2+.
LEAN: mean above zero overall and in at least two spans, t 1.5+, HIGH above other days. Otherwise FAIL.
Also shown: median, winners, other days, per year, US$ per contract, how many expiries were later than D+1 and their result beside.
Label if PASS: candidate (seen share data chose the trade; 1 try of 2 counted).

## Expectation, written first: FAIL, HIGH days above other days
An at-the-money call bought at 09:35 with about 1.3 sessions to run costs about 0.4 x daily move x sqrt(1.3), near 0.45% of SPY at a VIX
of 16. Half of the +0.137% share move (delta about 0.5) is about +0.07% of price, about +15% of the premium, before the spread and the usual
gap between priced and realised moves that cost 8-20% of premium on same-day calls. Near break-even at best.

## What follows
FAIL: DIX is closed as an option entry in both forms (same-day and two-session); it stays a day label only. PASS or LEAN: step 2 on this
trade (125 / 500-value windows, top quarter, 12:30 entry), rules first; a forward record only if the power screen of the audit protocol
passes. No reserved-year read in any case.

## Files
`dxn_train2_v1.py`: modes `estimate` (free), `pull` (paid, needs the owner's yes; folder `~/mm/in/dxn_spy`), `price` (one run; refuses if
`dxn_result_v1.json` exists; result read-only). The script is read by an independent reviewer before `pull`.

## Amendment 1 (9 Dec 08:05 AEST, before any quote or number): independent read of the script
Reader's verdict FIX FIRST, all fixed: (1) `price` refuses unless every plan day has both quote files, so a pull cut short by the cap cannot
tilt the sample to early years; (2) a group under 20 trades reads FAIL instead of crashing; (3) the expiry look-up needs a non-empty mapping;
(4) entry misses (strike not pulled / no valid ask) are counted; (5) a paid download that breaks off is kept as `.part` and stops the run.
Reader's note: "kept" days end 19 Nov 2025 (the guard's own edge), so the last D+1 is 19 Nov, not 28 Nov. Rules otherwise unchanged.

## Owner approval
9 Dec 2026 (chat): estimate US$0.32 shown, owner: "Yes". Pull run with the hard cap US$0.60.

## Amendment 2 (9 Dec ~11:45 AEST, before any number): Databento server errors
The pull stopped twice on a Databento 502 for one request (2017-02-01 entry; 542 of 4,402 done, US$0.040). A server error is retried
twice (20 s, 60 s); if it still fails, that request is skipped and logged in `~/mm/in/dxn_spy/server_failed.json`, and the day is left out
of pricing and listed in the result. Server failures do not depend on prices, so this cannot tilt the sample; the reserved cost of a
failed request stays in the ledger (counted, never refunded). Reviewed by an independent reader before `price`.

## Free source checked (9 Dec ~11:55 AEST, owner: "Spy quote always try free moomoo opend first")
moomoo OpenD, read-only: expired SPY option codes (2017-02-03, 2024-01-05, 2025-11-21 expiries) return "Unknown stock". No free source for these past quotes; the paid pull continues as approved.
Amendment 2 review (same morning): FIX FIRST on two points, both fixed in the file: each retry reserves its cost again before the call; a logged skip is never re-requested (its day is dropped whole anyway). The pull already running uses the earlier code until it next restarts; on a server error there its ledger could under-count by at most two requests (about US$0.0002).

## Account (9 Dec ~14:40 AEST): owner "as long as it dont exceed what we have left on friend 2"
Found: the pull read the key through `fwd_realquotes.load_key`, which falls back to the OWNER's own Databento key. The first 955 requests
(US$0.0545) were charged to the owner's account, not friend2. Stopped (no broken download), switched to the friend2 key only
(`friend2_db_key_v1.load_key`, no fallback), resumed. friend2 by our ledgers: about US$29 spent of about US$120 credit.

## RESULT (9 Dec 2026 ~18:20 AEST, one run, `dxn_result_v1.json`): FAIL in both forms; DIX closed as an option entry
Pull complete 17:41 AEST: 4,410 requests (retries included), US$0.177 in all, 0 server-failed. 2,201 days planned, 2,177 priced
(22 with the level outside the strikes, 2 with no level), 804 HIGH-DIX days.
- ITM2 call (main): HIGH 781 trades, mean +0.17% of premium (median -8.3%, 46% winners, t 0.06) vs other days 1,367 at -3.32%;
  z 0.95. Spans 2016-18 -1.3%, 2019-20 +7.0%, 2022-23 -1.7%, 2024-25 -3.8%. FAIL.
- ATM call: HIGH 794 at -0.38% (median -34.5%, 40% winners) vs other -4.11%; z 0.74. Only 2019-20 positive (+9.0%). FAIL.
**Mechanism.** High dark-pool buying does tilt the next day and a half slightly up (HIGH beats other days by about 3.5-4 points of
premium), but that tilt is far smaller than what a call loses to time and to overnight swings over two sessions; it only paid in
2019-20, when nearly every two-day call paid. As the prereg said: DIX stays a day label only, closed as an option entry
(same-day and two-session).
**Next.** No further DIX option tests. The factor search by trend type (deep-research factors, floor, shuffle check, equal-vote
scorecard) takes DIX in as one input among many, not as an entry by itself.
