# PREREG 6 Dec 2026: the eve of a CPI or jobs report as a next-day SPX straddle (volatility, no direction)

Owner, 6 Dec 2026: "then forget directions, it's about planning volatility". Written and committed before any number of this test is computed.

## Why this and not another same-day volatility test
- Already measured (buyers' side): same-day ATM straddles get back 55-81% of their price in every intraday state (quiet-morning study); a delta-hedged 0DTE straddle
  loses 6-9% at mid every hour; the market's implied volatility forecasts the day better than our forecast (0.923 vs 0.897); 17 Greek / state features give AUC 0.564
  and the best fifth still loses for buyers (`greek-check-2026-11-26`). Selling is excluded by the owner's rules.
- Not yet measured: the overnight straddle across a scheduled 08:30 release. Cycle 41 read the CPI / jobs eves for DIRECTION only (nothing); the size of the move
  against the straddle's price was never read. A release is the one place a buyer can plausibly face a move larger than priced.

## Trade (fixed now)
- D = the session before X, X = a CPI or jobs-report (NFP) release date (`~/mm/gex/cal/macro_2021_2026.json`, BLS calendar; 2025 has 11 of each, as the file
  records). Only one-night pairs (X = D + 1 calendar day) are used, for events and control alike; events on other spacings are counted and left out.
- On D: SPXW options expiring on X (E1). Strike K0 = at the money by put-call parity (call and put mid closest), at the first of 16:01-16:03 New York with a valid
  call and put at one strike. Buy the call AND the put at their asks.
- On X: sell both at the bid of the first row within 3 minutes after 09:36 (PRIMARY). Information only: 10:30 and 15:55; and the E2 straddle (expiring one session after X).
- Missing / NaN / <= 0 bid = $0. A leg with no row at the exit stamp: the trade is dropped and counted, and also shown with that leg at $0.
- Cost $2.60 a contract round trip (0.026 index points each leg). Return = (bids - asks - costs) / asks, % of premium. Half days (as D or X) left out.
- Data: SPXW 1-minute books, train2 `~/mm/gex/friend_spx` and `friend2_spx` (friend_spx wins where both exist), 2 May 2022 - 1 Dec 2025. Reserved, never read:
  calendar 2021 and 2 Dec 2025 - 2 Dec 2026 (`holdout_2021.refuse` on every D and X; files after 1 Dec 2025 are never opened).
- Groups: EVENT = CPI or NFP on X; CONTROL = every other one-night pair. CPI and NFP shown apart (information).

## Reading rule (one form, no selection)
- PASS: EVENT, E1, 09:36 exit: mean > 0, t >= 2, Welch t >= 2 against CONTROL, and the yearly mean positive in at least 3 of the 4 years (2022-2025).
- Information only: realised / priced = |index at 09:36 on X - index at 16:01 on D| / straddle mid at entry (index from parity at the same strike); above 1 means the
  move beat the price. By year, CPI vs NFP, 10:30 / 15:55 exits, E2.
- PASS -> forward paper record on the next releases (no money). FAIL -> scheduled releases are not underpriced for a buyer; the overnight event straddle is closed.

## Expected, written first
- Event eves are dearer than other nights. I expect the event straddle at -5% to -15% of premium (2022 CPI the exception) and realised / priced around 0.8.
  PASS about one time in six. About 80 events, so only an effect of about +10% a trade or more can reach t of 2.
- Goal case: about 22 releases a year; even at +20% a trade it is a part of the goal (with F1), not the whole of it.

## Review
- In-session reviewer agent reads this file and `evs_train2_v1.py` before the run; fixes go in as amendments before any number is read.

## SUPERSEDED, never run (6 Dec 2026): owner "no straddle", "buy options". No number of this test was computed; the review was stopped. Replaced by
`PREREG_2026-12-06_release-day-follow-option_v1.md` (one option, bought after the release in the direction of its move).
