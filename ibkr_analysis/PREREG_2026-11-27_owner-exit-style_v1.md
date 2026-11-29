# The owner's exit style as a mechanical rule, on real option quotes (filed 2026-11-27 00:24 AEST, clock-read, BEFORE it is run)
Owner 27 Nov: "2 allowed" (test the exit style mechanically on real option prices). Free first: the owner's own Databento SPY chain
(cbbo-1m, 3 Nov 2025 - 30 Oct 2026) as the stand-in for SPX (same index, 1/10 size). Paid SPX quotes only if the stand-in fails its
validity check below, and only with the owner's yes on the amount.
Privacy: train2 extracts SPY same-day-expiry calls and puts, strikes within +/- 2% of each day's 09:30 price, 09:30-16:00, for EVERY day
(no owner trade goes to train2); the file comes to the laptop, the test runs locally.
Entries: IBKR SPX buys, 3 Nov 2025 - 30 Oct 2026, opened 09:31-15:30 New York with dte 0 (same-day expiry). Mapped contract: SPY
same-day option of the same type, strike nearest to the SPX strike x (SPY / SPX), with SPY / SPX from the SPY price at entry and
SPX = 10.03 x SPY (fixed ratio; disclosed approximation). Buy at the ask of the first minute after the entry minute; every later
minute is marked at the bid (a sale at the bid).
Exit rules (fixed now): E1 take +8% / cut -11% / out at 5 min (the good-week medians); E2 same, out at 15 min; E3 +15% / -15% / 15 min;
E4 out at 5 min; E5 out at 15 min; E0 the owner's actual exit time (for the validity check). Out by 15:55 at the latest.
Validity: E0 on the stand-in vs the owner's real result per trade (% of premium): rank correlation >= 0.5 and same sign on >= 65% of
trades, else the stand-in is not good enough and the result is reported as indicative only.
Control: 200 random entries per trade, same day, same type, same moneyness, entry minute within +/- 60 min, same exit rule.
Edge = owner mean % of premium above the random control's 95th percentile. A rule is "worth paper trading" only if its mean is > 0
after the bid / ask AND above the control.

## RESULT (2026-11-27 00:43 AEST, clock-read; `owner_exit_style_v1.py`, mid-price sensitivity `owner_exit_style_v1_mid.py`)
- 75 owner SPX same-day buys (3 Nov 2025 - 30 Oct 2026, 09:31-15:30) mapped to SPY same-day options.
- VALIDITY FAILS: his own exit times on the stand-in vs his real results: rank corr 0.41, same sign 49% (stand-in mean -13.8% vs real -6.5%). Indicative only.
- Ask in / bid out, % of premium a trade (owner entries vs 200 random entries each):
  E1 +8 / -11 / 5 min: -9.2% (24% winners) vs random -8.1%; E2 15 min: -8.6% vs -8.2%; E3 +15 / -15 / 15 min: -12.4% vs -9.0%;
  E4 out at 5 min: -13.6% vs -8.9%; E5 out at 15 min: -16.7% vs -12.2%. No rule above random; every rule loses.
- Mid-price sensitivity (not filed; shows the spread): E1 -4.9% vs random -2.7%; E2 -2.8% vs -3.2%; E3 -3.6% vs -4.3%; E4 -8.6% vs -3.5%;
  E5 -11.6% vs -6.8%. Even at mid, nothing is positive; the owner entries are at or below random.
- Reading: a mechanical copy of the exit style loses: the bid / ask spread costs about 4-6% of premium a round trip on same-day options and
  the entries add nothing. Paid SPX quotes are NOT recommended (validity aside, random entries already lose under every rule).

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
