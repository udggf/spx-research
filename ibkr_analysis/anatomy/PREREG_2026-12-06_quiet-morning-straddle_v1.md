# PREREG 6 Dec 2026: is the same-day option mispriced on a day that starts quiet? ATM straddle (call + put) for 5x, and single sides (written before any result)

Owner, 6 Dec 2026: "has anything been mispriced, is there arbitrage in volatility, can I buy a single call / put during a volatile day that started with little
movement?" and "or can I get both call and put betting momentum is big enough, even with one side losing I will make 5x or more".

## Data
OPRA `cbbo-1m` same-day SPY books (`~/mm/in/opra_0dte`, the book at the END of each minute = ts_recv; strikes around the day's range), 2016-2023; SPY 1-minute
bars (panel to 19 Nov 2018, moomoo after; END-labelled); FOMC decision days (official calendar). Build 2016 - 22 Dec 2020; check 10 Jan 2022 - 29 Dec 2023 (no 2021).
Only days with a same-day expiry (Mon / Wed / Fri before Nov 2022, daily after).
## State at T (known at T), T = 11:00 or 12:30
Movement so far = root of summed squared 1-minute log returns from the 09:31 close to T, against its median at the same T over the previous 20 sessions:
QUIET <= 0.7x, NORMAL, FAST >= 1.5x. Also FOMC (decision day, 14:00 announcement) and QUIET_FOMC.
## Trades (fixed now)
- Strike: the one with a valid call AND put book at minute T nearest SPY's close at T. Bought at the asks of the NEXT minute's books (T+1), call and put together.
- STRADDLE: a sell order at 5x the combined cost (both asks): decided at a minute's close when the summed bids reach it, sold at the next minute's bids;
  otherwise both sold at the bids of the session's last book (15:59, or 12:59 on a 13:00 close). Missing or zero bid = $0; a missing or crossed book at the exit
  minute = trade dropped and counted (as modules 1-3).
- CALL alone and PUT alone, each with a 5x sell order on its own premium, same rules (the owner's single call / put).
- Commission $0.65 a contract a side. Dollars = 100 x (sales - costs) - commissions.
- Reported beside: realised remaining move |SPY close - SPY at T| against the straddle's mid at T (the market's price of the move).
## Choice and read (fixed now)
- Cells: 2 times x 5 states x 3 trades = 30. On BUILD the cell with the highest return per dollar among those with at least 30 days is chosen.
- PASS: on CHECK (read once) return per dollar above 0 with a day-clustered 95% bound above 0. FAIL otherwise.
- Expectation written now: low. On average same-day options are a little overpriced; CS1 found quiet markets the dearest relative to the move; the lottery test
  found Fed afternoons the least overpriced. The QUIET_FOMC cell is the owner's case in its sharpest form (quiet morning, scheduled 14:00 shock).
## Checks
Independent code review before the run; look-ahead test (state and strike from data up to T only; entry from T+1).

## Amendment 1 (6 Dec 2026, after the independent code review: no look-ahead found; a first run's output is unread and not used; script now `qms_train2_v2.py`)
1. Exits use the last uncrossed book at or before the minute, up to 15 minutes old (as modules 1-3); a trade with no such book is dropped and counted (split by hit),
   with its $0 bound reported; skipped decision minutes and exits on a book older than 3 minutes are counted.
2. FOMC = scheduled 14:00 decisions only (unscheduled 2019-10-11, 2020-03-23, 2020-03-31, 2020-08-27 and Jackson Hole 2025-08-22 removed; 8 a year, 7 in 2020).
3. The movement reference needs its 20 sessions within 40 calendar days (no reference across the reserved gap; early 2022 days get no state, counted); a day needs
   SPY bars at the open and at T. FOMC days keep their row (state "NA") when the movement state is missing.
4. Look-ahead tests rebuilt: the state is recomputed from raw prices with everything after T randomised (that day and all later days); the strike pick is re-run with
   fake nearer strikes added after T; the entry book must be stamped T+1 and sales come from books after the decision minute.
5. The owner's case QUIET_FOMC cannot reach 30 days, so it cannot be chosen; it is reported on build and check as a description only.
