# PREREG 6 Dec 2026: on CPI / jobs-report mornings, buy one option in the direction of the release's move

Owner, 6 Dec 2026: "forget directions, it's about planning volatility"; "no straddle"; "buy options". Written and committed before any number of this test is computed.

## Idea
- The days with a scheduled 08:30 shock (CPI, jobs report) are planned high-volatility days; nobody forecasts the side. So the side is not forecast: it is the side the
  release has already moved the market to by 09:36 (prior close to 09:36). The bet is that release-day moves keep going, and that the same-day option bought after the
  news (when the event premium has left the price) is cheap against the rest of the move.
- Nearest earlier tests: early morning, no confirmation (all days, SPY, direction since 09:31: -6.4% a trade on 2022-23); fast-morning continuation; cycle 41 (release
  eves, direction only). Release days and the gap-inclusive direction were never priced as an option.

## Trade (one form, fixed now)
- X = a CPI or NFP release date (`~/mm/gex/cal/macro_2021_2026.json`); D = the session before X.
- Index level from the options themselves: put-call parity, median of the 5 strikes whose call and put mids are closest (valid books only), options expiring on X.
  Close = that level at 15:59 on D; morning = at 09:36 on X. Up -> call, down -> put, equal -> no trade (counted).
- Contract: SPXW expiring on X (same day), strike nearest the 09:36 level among strikes with a valid book on that side at 09:36.
- Entry: the ask of the first valid row of that contract at 09:37-09:39 (at least one minute after the direction is known). Exit: the bid of the first row within
  3 minutes after 10:06 (PRIMARY, 30 minutes); information only: 10:36 and 15:55. Missing / NaN / <= 0 bid = $0; no exit row: dropped and counted, and shown at $0.
- Cost $2.60 a contract round trip. Return = (bid - ask - 0.026) / ask, % of premium. Half days as X left out.
- Control: the same trade on every other session (direction = prior close to 09:36 on that day).
- Data: SPXW 1-minute books, train2 `~/mm/gex/friend_spx` / `friend2_spx`, 2 May 2022 - 1 Dec 2025 (about 80 releases). Reserved, never read: calendar 2021 and
  2 Dec 2025 - 2 Dec 2026; files after 1 Dec 2025 are never opened.

## Reading rule
- PASS: release days, 10:06 exit: mean > 0, t >= 2, Welch t >= 2 against the control, and the yearly mean positive in at least 3 of the 4 years (2022-2025).
- Information only: CPI and NFP apart; 10:36 and 15:55 exits; calls vs puts; by year; the $0 bound.
- PASS -> forward paper record on the next releases (no money). FAIL -> following the release's move with a same-day option is closed.

## Expected, written first
- Release days -5% to +5% a trade, the control about -6% (as the SPY morning test); PASS about one time in six (about 80 trades, so only about +15% a trade or
  more reaches t of 2).

## Review
- In-session reviewer agent reads this file and `rdf_train2_v1.py` before the run; fixes go in as amendments before any number is read.

## Amendment 1 (6 Dec 2026, after the in-session review, before any number of this test was computed)
- Must-fix: the data window ends 19 Nov 2025, not 1 Dec (the reserved-window guard keeps a margin from 20 Nov 2025); the NFP of 20 Nov 2025 is lost. Files before
  2 May 2022 are not opened.
- Half days as D or X are left out (NFP 5 Jul 2024 had a 13:00 close on D). A pair with a missing session between D and X is left out and counted (NYSE closures
  listed in the script). Release dates without a file are counted. An index level needs at least 3 strikes, else "no level" (counted).
- PASS also needs the mean without the 3 best release days above 0 (same-day option returns are skewed). This only makes a pass harder.

## RESULT (6 Dec 2026, after Amendment 1; train2 `rdf/rdf_result_v1.json`): FAIL
- 80 release days (42 CPI, 38 NFP), 796 control days; drops: 1 NFP date without a file, 2 NFP half days (D or X), 12 control half days, 2 control days with no level;
  no exit row was missing (the $0 bound equals the result).
- Release days, 10:06 exit: -3.9% of premium a trade (t -0.67), winners 41%, without the 3 best -8.5%; control -2.4% (Welch -0.24); by year 2022 -7%, 2023 -17%,
  2024 +5%, 2025 +5% (2 of 4 positive). CPI -5.8%, NFP -1.8%. 10:36 -4.9%, 15:55 -6.4%.
- Release mornings did move twice as much (median 0.61% from the prior close to 09:36 against 0.30% on other days), but the same-day option after the release cost
  more ($1,525 against $1,310) and the move did not carry on enough to pay for it.
- Reading: following the release's move with a same-day option is closed. The volatility of release days is real and already in the price.
