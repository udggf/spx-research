# PREREG 6 Dec 2026: setup 1 priced as the overnight SPX call (F1's trade), real quotes May 2022 - Nov 2025

Owner, 6 Dec 2026: "go" (price setup 1 as options after its 2021 pass). Written and committed before any option is priced.

## Signal (frozen; `rss_train2_v1.py` S5 + C7 on SPY moomoo daily, same eligibility)
- Day D: three lower closes in a row ending on D, and D opened at least 0.5 x the 20-day sd of daily returns below the previous close.

## Trade (cycle 38's reviewed pricing, `~/mm/conf_v1/cycle38_exit_time_v1.py`, used unchanged)
- SPXW call expiring on the next session X (E1), at the money by put-call parity, bought at the 16:01 ask on D (first of 16:01-16:03 with a valid call and put at
  one strike). PRIMARY: sold at the bid of the first row within 3 minutes after 15:55 on X. Information: exits 09:36, 10:30, 12:00 on X; the E2 call (one session later).
- Missing / NaN / <= 0 bid = $0; $2.60 a contract round trip; half days as D or X left out; a missing exit row is dropped and counted.
- Return = (bid - ask - 0.026) / ask, % of premium. Control: the same trade on every other session D.
- Days: D from the first eligible signal day (about 25 Oct 2022) to 18 Nov 2025, so X <= 19 Nov 2025. Reserved days (from 20 Nov 2025) are never priced (asserted).
- These years were part of the scoreboard's 2018-2025 check, where setup 1 looked good; this test prices the frozen rule, it is not new evidence on direction.

## Reading rule (fixed now)
- PASS (to a forward paper record, no money): signal-day mean > 0, above the control mean, without its best 3 trades > 0, and positive in at least 2 of the years
  2022 (Oct-Dec), 2023, 2024, 2025. Reported: n, mean, median, t, win share, Welch t against the control, by year, all exits.
- About 15-20 signal days are expected, so t >= 2 is not required (it would need about +40% a trade).

## Expected, written first
- About +10% to +30% a trade with wide swings (F1's dip days made +43%); the control about -5%. PASS about 6 times in 10.

## Amendment 1 (review, before any pricing)
- Asserted that X is the next SPY session for every D (a missing SPX file would otherwise shift the expiry); signal days without an SPX file are listed; control
  days must be eligible under the scoreboard's rule (same as signal days), ineligible days counted; worker start method fixed to fork. No rule changed.

## RESULT (6 Dec 2026; `setup1_call_result_v1.json`): FAIL by the rule (primary 15:55 exit); morning exits strong but information only
- 17 signal days (25 Oct 2022 - 18 Nov 2025), 738 control days; drops: 14 control half days, 1 control ineligible; no signal day lacked an SPX file.
- PRIMARY E1 sold 15:55 next day: +7.9% a trade (t 0.27), 53% winners, median +5.1%, without the best 3 -34.8% (fails), years 2022 -25, 2023 +5, 2024 -13, 2025 +73
  (2 of 4 positive); control -1.9%. FAIL.
- Information only (cannot change the verdict; choosing the best exit after the fact): sold 09:36 +30.4% (t 1.83); 10:30 +48.3% (t 2.32, 76% winners, without best 3
  +17.8%, all four years positive, Welch 2.34 against the control -1.2%); 12:00 +33.8%. E2 10:30 +31.1% (t 2.52). The bounce comes the next morning and is often
  given back by the close. Caution: F1's own "10:30 exit is best" did not hold out of period (cycle 39), and these 2022-2025 days were part of the scoreboard check.
- Next: the morning exit is a lead for a forward paper record only (setup 1, 16:01 call, sold 10:30 next day), written down before the first new signal.
