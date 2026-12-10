# Dip-buy calls v2.0 on QQQ and DIA, real option quotes (filed 26 Nov 2026 22:33 AEST, clock-read, BEFORE any QQQ / DIA option quote is requested or seen)

**Why:** owner 27 Nov ("Sure, do that" -> "Go"): more good trades a year toward "/goal 50k a year starting 5000". Dip-buy in SHARES on
QQQ / DIA was done 24 Nov (Parts AA / AB: works on QQQ and DIA, fails on IWM; SPY+QQQ+DIA one account +5.6% vs +4.6% a year). The option
form on QQQ / DIA was never tested. IWM is left out (failed in shares, Part AA). Owner approved a Databento pull up to US$0.50 (own key).

**Rule, unchanged from `STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`:** `fwd_v20_tracker_v1.signals()` on each fund's OWN prices and dividends
(train2 `~/fwdD/data/{QQQ,DIA,SPY}_daily_current.csv` + `_div_current.csv`); VIX (not VXN) for the fear split, as for SPY.
Triggers checked in order A fear (1.05 x strike, first Friday >= 30 days, sold 5 trading days later, 15% of the account),
B deep (1.02 x, first weekday >= 7 days, first close above the 5-day average, max 10 days, 10%), C ordinary (1.00 x, same as B, 5%).
One position at a time PER FUND.

**Contract and quotes (same as `dipcalls_oos_v1.py`):** nearest LISTED expiry on or after the target expiry (candidates: every weekday
from the target to target + 14 days), nearest listed strike to round(mult x close) (candidates: the $1 grid +/- 3). Listing is checked
with Databento's free symbol check. Quote: OPRA `cbbo-1m`, 15:45-15:56 New York (12:45-12:56 on early closes), the last row at or before
the 15:55 minute. Skip the trade if bid or ask <= 0 or the spread > 10% of the mid (card rule). If the exit has not fired by the expiry
day, sell at that day's quote. Two fills: mid, and ask in / bid out. SPY is run through the SAME engine as the reference line.

**Span:** entries 2016-01-04 .. 2026-11-20. Periods reported: 2016-19, 2020-23, 2024 - Nov 2026.

**Spend:** owner's key (`~/.databento_key`, never printed), free cost check before every paid request, hard cap US$0.50 for the whole pull.

**Reported:** per fund and period: trades, winners, mean return per trade (mid, ask/bid), per trigger. Book: $5,000, v2.0 sizes, one
position per fund (up to 3 open at once, each sized off current equity, cash never below 0), daily marked at the 15:55 quotes where held;
CAGR, worst drop, trades a year, for SPY alone and SPY + QQQ + DIA.

**Reading, fixed now:**
- A fund PASSES if its mean return per trade at ask / bid is > 0 in BOTH 2016-19 and 2020-23 (2024-26 reported, not a gate).
- The 3-fund book is PREFERRED over SPY alone if its yearly return at ask / bid is higher in both 2016-19 and 2020-23 and its worst drop
  over the whole span is no more than 1.25 x SPY alone's.
- Either way it goes to forward paper before any money; no setting is tuned on this result.
**Trial ledger:** +2 (QQQ, DIA).

## STOPPED (2026-11-26 22:37 AEST, clock-read)
Owner: "not really interested just now in expanding". Stopped during the free symbol checks; no plan written, no quote requested, US$0 spent.
Script kept (`dipcalls_qqq_dia_v1.py`, copy on train2 `~/dipq`) in case it is wanted later; no result exists.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.

## AMENDMENT 1 (2026-12-01 21:30 AEST = 11:30 UTC, clock-read with Node `Australia/Brisbane`)

Written BEFORE the v1.1 plan is run and before any QQQ / DIA option quote is requested.

**Restarted.** The owner re-approved this test on 1 Dec 2026 ("A, B and C all approved"; this test is direction A). The
approval was relayed by Claude's 0DTE session. The STOPPED note above is superseded.

**Account.**
- The second friend's Databento account replaces the owner's key. Its key is train2 `~/.databento_key_friend2`, passed
  only as `DATABENTO_API_KEY` and never printed. There is no fallback to the owner's `~/.databento_key`.
- Spend is recorded in `~/dipq/spend.json` and in that account's ledger `~/mm/gex/friend2_spend.json`.
- The cap is unchanged: US$0.50 for the whole pull unless the owner says otherwise.
- The pull starts only after the owner says yes to the exact figure from the free cost check.

**Bug in v1, and its fix.**
- v1's `plan()` kept a candidate when `s in res`. But Databento's `symbology.resolve` returns every requested symbol in
  `result`: a symbol that is not found gets an empty list there, and is also named in `not_found`. So v1 counted every
  candidate as listed.
- A free check of v1's plan on 1 Dec found that 192 of its 479 chosen contracts did not exist. Most were DIA (in every
  year) and SPY / QQQ in 2016-2022, at Monday-Thursday expiries those funds did not list.
- v1.1 counts a candidate as listed only when it maps to an instrument on the signal day (`res.get(s)` is non-empty).
- This implements the rule as written above ("nearest LISTED expiry ... Listing is checked with Databento's free symbol
  check"). The rule itself is unchanged.

**Expiry window restored.** The candidates are every weekday from the target to target + 14 days, as written above. v1
searched to target + 35 days.

**Script.**
- v1.1 is `dipcalls_qqq_dia_v1_1.py` (train2 `~/dipq`, sha256 `f341b7c53ae8feb1...`).
- v1 (`dipcalls_qqq_dia_v1.py`, sha256 `41bd43d59ba3627d...`) is kept unchanged as the record, and its plan is saved as
  `plan_v1.json`.
- Other v1.1 changes. None of them changes the rule, the quote window, the fills or the reading:
  - `cost` also prices the 12:45-12:56 window wherever the 15:45-15:56 window has no data, because that is what `pull`
    then requests (early closes). It lists those days in `cost_early_days.json` and logs days it cannot price.
  - `pull` logs and skips a day that fails, and a rerun retries it. It refuses to start if the account ledger cannot be
    read.
  - `sim` also writes `out/contract_rule_check.csv`. It shows the one contract rule (TRIG mult and expiry target)
    applied unchanged to SPY, QQQ and DIA. SPY runs through the same engine as the reference line, as above.
- A mock test of v1.1 with a fake Databento module passed every check: the cap, both ledgers, reruns, early closes, a
  failing day, and the sim.

**Data end.** When this was written, Databento's OPRA data ended at 2026-11-30 14:30 UTC. A request for 30 Nov is
skipped until that day is published. The sim only uses days up to 25 Nov.

**No result exists yet.** Only free checks have run:
- the symbol check of v1's plan;
- a partial free cost check of v1's plan, which was stopped;
- the v1.1 mock test with fake data.

No option quote has been requested, and US$0 has been spent. The reading, the gates, the periods and the trial ledger
(+2) are unchanged.

## AMENDMENT 1b (2026-12-01 21:38 AEST = 11:38 UTC, clock-read with Node)

These changes come from Antigravity's audit of v1.1, relayed by the 0DTE session. They were made before any quote was
requested and before any result exists. v1.1 is now sha256 `1ab9e420fc13cdef...`; the plan run of 21:31 under the old
v1.1 was stopped at 200 of 479 signal days and nothing from it is used.

**Changes:**
1. **Strike candidates.** Strike candidates are the $1 grid +/- 5 (was +/- 3), so a $5 or $10 strike grid is always
   reached. This applies to SPY, QQQ and DIA alike.
2. **Valid quotes.** A quote counts only if bid > 0 and ask > 0. Before, a NaN bid made the whole account NaN.
3. **Missing exit quote.** A missing exit quote is valued at $0.00 on the exit day. Before, the code borrowed a price from
   up to 3 days later, which was look-ahead. This now matches `dipcalls_oos_v1.py`.
4. **Extra lines.** These are reported beside the pre-registered line (fractional, no commission), which stays the
   headline for the reading:
   - $1.40 a contract round trip;
   - whole contracts;
   - a one-third-size three-fund book (5% / 3.33% / 1.67%).
5. **Drop counts.** Drop counts are kept per run; before, they were summed across runs.
