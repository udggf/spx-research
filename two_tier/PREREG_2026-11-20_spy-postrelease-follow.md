# Pre-registration: SPY follows the first reaction to NFP, GDP and ISM releases (20 Nov 2026, before any result)

Owner 20 Nov 2026: "test A shd do after not befor", then chose "Follow the first move". New hypothesis (under-reaction:
the first move after a release continues for the rest of the day), tested on the same release days as Test A
(PREREG_2026-11-20_spy-premacro-overnight.md). Disclosed: Test A's PRE-release windows on these days were seen today; the
after-release windows were not. Literature (driver 1 digest): post-release direction at 1-15 minutes is priced within a
second; no verified 1-hour or rest-of-day post-NFP/ISM drift. So the prior expectation is no effect.

## Data
Same as Test A: SPY 1-minute regular-hours bars 2016-2023, release dates from `us_events_2018_2024.csv` (NFP,
GDP_ADVANCE), ISM = first trading day of the month at 10:00 ET.

## Rule
- NFP / GDP day D (08:30 release, before our data starts): first reaction = 09:30 open / previous 16:00 close - 1 (the gap,
  which contains the release). Trade in its sign from the 09:31 open to the 16:00 close.
- ISM day D (not also NFP/GDP): first reaction = price at 10:05 (close of the 10:04 bar) / price at 10:00 (close of the
  09:59 bar) - 1. Trade in its sign from 10:05 to the 16:00 close.
- A first reaction of exactly 0 = no trade. Trade return = sign x (exit / entry - 1). Dividends irrelevant (intraday).

## Test (one shot, no variants after the result)
- Period: 2018-06-01 .. 2023-12-29 (about 150 events).
- PRIMARY: mean trade return, one-sided t (sd / sqrt(n)).
- PASS only if all: (a) t >= 2.0; (b) mean > 0 in 2018-06..2020-12 and in 2021-01..2023-12.
- Beside, not judged: by event type; the same rule on non-release days (control: gap-follow 09:31 -> close, and
  10:00-10:05 follow 10:05 -> close) and the event-minus-control difference; the fade (= minus the mean); 1.5 bp costs.
- Power: rest-of-day sd ~80-100 bp, n ~150 -> a PASS needs about +13-16 bp a trade. Expected t from the literature: ~0.

Script: `two_tier/ml/spy_driver_tests.py --only C`. Run on train2 (`~/opt_lab/drivers`).

## RESULT (run once on train2, 20 Nov 2026; log two_tier/ml/spy_driver_tests_C_2026-11-20.log)
**FAIL.** Follow-first-move +4.4 bp a trade (n 149, sd 85.1), t +0.63; both halves small and positive (+5.8, +3.1 bp).
NFP/GDP +6.0 bp (t 0.70), ISM +2.1 bp (t 0.18); the same rule on non-release days +0.7 / +2.6 bp; event minus control
+2.9 bp (t 0.41). Fading is therefore also nothing. As the literature said: the release is priced at once, no rest-of-day
drift. Closed; no variants.
