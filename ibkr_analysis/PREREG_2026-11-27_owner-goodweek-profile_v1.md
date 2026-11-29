# Can the owner's good-week trading be told apart AT ENTRY? Profile on moomoo, test on IBKR (filed 2026-11-27 00:15 AEST, clock-read, BEFORE it is run)
Owner 27 Nov: "I want to make sure we can also trade like what I did". Good weeks are chosen by their profit, so their trades look good by
construction; the fair question is whether something KNOWN AT ENTRY marks them. LOCAL ONLY.
Build set: moomoo SPX / SPY long options (good-run weeks = runs of >= 4 profitable weeks: from 29 Jan 2024 (8), 30 Dec 2024 (4),
23 Jun 2025 (8), 1 Sep 2025 (5)). Test set: IBKR SPX buys with a chart (Oct 2025 - Nov 2026), never used to build the profile.
Entry features: F1 fade (against the move AND trend, spy_chart rule); F2 with the move AND trend; F3 time (09:30-10:00, 10:00-11:00,
11:00-16:00, outside regular hours); F4 VIX prior close (< 15, 15-20, >= 20); F5 SPY prior close above / below its 20-day average in the
trade's direction; F6 owner's trade number that day (1st, 2nd, 3rd+); F7 day's move so far >= 0.5%; F8 Monday / Friday / mid-week.
Profile = every feature level whose share among good-week trades exceeds its share among other-week trades by >= 15 points, with >= 20
good-week trades. Profile trade = matches at least half of the profile levels (all, if there are 1 or 2).
Test on IBKR: profile vs other trades: $ per trade, % of premium, win rate, SPY move after the fill at 5 / 15 min; permutation p
(10,000 label shuffles) for the $ and % differences. The profile "works" if profile trades are better in $ AND % with p < 0.05.

## RESULT (2026-11-27 00:16 AEST, clock-read; `owner_goodweek_profile_v1.py`): THE PROFILE DOES NOT CARRY OVER
- Build (moomoo, 119 good-week vs 203 other trades): good-week trades were in calmer markets: VIX prior close 15-20 (87% vs 30%), VIX >= 20 (2% vs 63%), day not
  yet stretched 0.5% (98% vs 73%); also fewer 3rd+ trades of the day (31% vs 48%). Fade / with-trend, time of day, 20-day trend, weekday: no difference.
  Profile = VIX 15-20 AND day not stretched.
- Test (IBKR, never used to build it): profile trades 127, 57% winners, -$131 a trade, -5.6% of premium (-$16,626) vs others 183, 54%, -$167, -4.8%
  (-$30,539); p 0.43 ($) / 0.56 (%). SPY after the fill 15 min: -0.007% vs -0.022%. No difference that counts.
- Reading: the moomoo good runs coincide with calm-market periods (mid / late 2025 after the April high-VIX losses), but calm markets did not
  make the IBKR trades profitable. Nothing known at entry marks the good-week trades; what differed was the exits (winners +8% in ~5 min, losers
  cut at about -11%, worst 5% of trades -29% vs -60%), decided by the owner in real time. A mechanical copy has no entry signal to start from.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
