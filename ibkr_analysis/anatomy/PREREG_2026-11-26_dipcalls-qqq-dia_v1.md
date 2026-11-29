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
