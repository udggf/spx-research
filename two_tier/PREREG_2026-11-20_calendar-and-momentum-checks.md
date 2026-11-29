# Pre-registration: two calendar rules + two checks of the industry-momentum pass (20 Nov 2026, before any result)

Owner 20 Nov 2026: "Go all approved". Sources: driver 7 digest (research/RESEARCH_2026-11-20_spy-driver7-calendar_digest.md)
and PREREG_2026-11-20_sector-relative-momentum.md (R1a PASS). Four separate one-shot tests; no variants after any result.

## Data (train2, Yahoo public chart endpoint, downloaded at run time; nothing after 2025-10-31 used except C3)
SPY daily open / close / adjusted close and cash dividends 2012-12 .. 2025-10-31; 9 SPDR sector ETFs (XLB XLE XLF XLI XLK
XLP XLU XLV XLY) daily adjusted closes 1998-12 .. 2025-10-31. French 49 industries + F-F factors (CRSP 202609 file,
downloaded 20 Nov). 2024-25 SPY was used once (19 Nov) for a different rule (direction model); these rules never saw it.

## C1: option-expiry Friday spike and reversal (Baltussen-Terstegge-Whelan; their sample ends 2021-12)
- Expiry day E = 3rd Friday of each month (the trading day before it if that Friday is an NYSE holiday). P = previous trading day.
- Trade = overnight long (close of P -> open of E; dividend added back if E is an ex-date) + intraday short (open -> close of E).
  Trade return = overnight return - intraday return.
- Period 2022-01 .. 2025-10 (~46 events). PASS: mean > 0 with one-sided t >= 2.0 AND mean > 0 in 2022-2023 and in 2024-2025.
- Beside: overnight leg alone; intraday leg alone; the same two legs on non-expiry Fridays; 2013-2021 (inside their sample);
  net of 1.5 bp x 4 legs. Midday (12:00) exit not run (needs minute bars).
- Expected: at their +24 bp net (sd ~105 bp) t ~1.5; at the 2026 revision's smaller spike t ~0.7.

## C2: settlement-adjusted month-end "dash for cash" reversal, conditional (Etula et al. 2020; sample ends 2013-12)
- T = last trading day of the month. Settlement s = 3 for cutoff dates before 2017-09-05, s = 2 from 2017-09-05, s = 1 from
  2024-05-28. Cutoff day c = T - (s + 1) trading days (s taken at the date of T - 4).
- Condition: SPY adjusted-close return from close c-5 to close c < 0. Trade: long SPY close c -> close c+3.
- Excess = trade return - mean 3-day SPY return of all days of the same calendar year (drift control).
- Period 2014-01 .. 2025-10. PASS: mean excess > 0 with t >= 2.0 AND > 0 in 2014-2019 and in 2020-2025.
- Beside: unconditional (every month); raw returns; by settlement regime; net of 3 bp a round trip.
- Expected: ~70 conditional trades, sd ~190 bp; at +45 bp t ~1.9; at +25 bp t ~1.1.

## C3: R1a on new data (one shot, sign check)
- Exactly R1a (top 5 of 49 French industries by 12-month return, held 1 month, minus the market), 2024-01 .. 2026-09
  (33 months, last month in the file). Read as CONSISTENT if the mean excess > 0, INCONSISTENT otherwise. Expected t ~0.5.

## C4: tradable version of R1a on SPDR sector ETFs
- At each month end rank the 9 SPDR ETFs by their 12-month (252 trading days) total return; hold the top 3 equally weighted
  for the next month; excess = top-3 return - SPY return.
- Period 2000-01 .. 2023-12 (288 months). PASS: mean excess > 0 with t >= 2.0 AND > 0 in 2000-2011 and in 2012-2023.
- Beside: 2024-01 .. 2025-10; top 3 minus bottom 3; net of 2 bp a side x turnover.
- Expected: 9 broad sectors dilute industry momentum; my prior is about half of R1a's +0.73%/month, sd ~3% -> t ~1.4.
  Disclosed: SPDR returns were seen today with a 21-day signal (R2a, FAIL).

Script: `two_tier/ml/checks_2026_11_20.py`. Run on train2 (`~/opt_lab/sectors`).

## RESULTS (run once on train2, 20 Nov 2026; log two_tier/ml/checks_2026-11-20.log)
- **C1 option-expiry Friday: FAIL.** 2022-01..2025-10, 46 events: +4.4 bp (t 0.30); 2022-23 +9.7, 2024-25 -1.3; net of
  4 legs -1.6 bp. Inside the paper's sample (2013-2021) +18.9 bp (t 1.85), so it existed and faded after 2021 / publication.
- **C2 month-end dash for cash: FAIL.** 58 conditional trades 2014-2025: excess +26.3 bp (t 0.97); 2014-19 +56.4 bp (t 1.81),
  2020-25 -3.8 bp; T+1 regime (8 trades) -76.5 bp. Unconditional excess -2.3 bp.
- **C3 R1a on new data 2024-01..2026-09: INCONSISTENT.** -0.84%/month (t -0.98); 2024 -27.0%, 2025 +1.7%, 2026 to Sep -2.5%.
- **C4 R1a tradable on 9 SPDR ETFs: FAIL.** 2000-2023 +0.08%/month (t 0.52); 2012-23 -0.05%; 2024-25 -0.53%/month.
The R1a pass does not survive: it failed on new data and is not tradable through broad sector ETFs.
