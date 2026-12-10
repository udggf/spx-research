# PREREG 6 Dec 2026: early morning, no confirmation (same-day ATM option with the opening move)

Owner, 6 Dec 2026: "if you think we will have the highest chance winning go morning ... no longer wait for confirmation, do".
Written and committed before any number of this test is computed.

## Why
- The fast-morning rule (`PREREG_2026-12-06_fast-morning-continuation_v1.md`) waited until 11:00 to confirm a fast morning; it made +11.1% on 2022-23 quotes but about
  break-even on 2024-25. The owner's own record puts his edge in the first minutes (`owner-strengths-weaknesses`); v3.2's skill was positive 09:40-10:00 in both periods.
- No test so far has priced a same-day option entered before 09:45 at real bid / ask (A4's cost map starts at 09:45; cycle 21 measured SPY moves only).
- Goal case: no day filter, so about 250 trades a year once daily expiries exist (2022 on); a mean of +5% of premium a trade at a fifth of the account would compound
  far past 10x. A small positive mean would matter, so the test is worth its cost.

## Rule (no confirmation: no state filter, no wait)
- Decision minute T in {09:35, 09:40, 09:45, 10:00} New York (SPY 1-minute bars are end-labelled; 571 = the 09:31 bar's close).
- Direction: SPY's move from the 09:31 close to the close of bar T. Up: buy the call; down: buy the put; no move: no trade (counted).
- Contract: same-day expiry, the strike nearest SPY at T among strikes quoted at T on that side.
- Entry: the ask of the book stamped T+1 (one minute's delay). No book at T+1: no trade, counted.
- Exit: the bid of the last uncrossed book at or before T+1+H, at most 15 minutes old, H in {15, 30, 60} minutes, never after the session's last book (15:59; 12:59 on half days).
  A missing bid is $0. A missing exit book: the trade is dropped and counted, and the result is also shown with it booked at -100%.
- Commission $0.65 a contract each way (none on a $0 sale). One contract; return = dollars / dollars paid.

## Data and periods (all real OPRA cbbo-1m same-day books, train2 `~/mm/in/opra_0dte`)
- Build: 2016 - 22 Dec 2020 (same-day expiries only on expiry days then). Check: 10 Jan 2022 - 29 Dec 2023.
- Reserved, never read: calendar 2021 and 2 Dec 2025 - 2 Dec 2026 (`holdout_2021.refuse`). 2024 - Nov 2025 has no quotes here; it is not used in this test.
- Code: the reviewed loader of `qms_train2_v2.py` run verbatim up to its trade loop, pinned by hash (as `fmc_train2_v1.py`).
- 2022-2023 has been read many times for other rules (not for this entry); it is partly seen. A pass here is a candidate for 2024-25 and forward checks, not a trading rule.

## Choice and reading rule (fixed now)
- 12 cells (4 T x 3 H). The cell with the highest build return per dollar among cells with at least 30 build days is chosen on build only.
- PASS: the chosen cell on the check period has return per dollar > 0, the day-clustered bootstrap 95% lower bound > 0 (4,000 draws), and both 2022 and 2023 > 0.
- Information only (cannot change the verdict): every cell on check; calls vs puts; by state at T (QUIET / NORMAL / FAST, the quiet-morning study's definition); the
  -100% bound for dropped trades.
- If PASS: next is the same cell on 2024 - Nov 2025 trade bars with the fill calibration measured first on 2022-23 for this cell. If FAIL: the opening entry without
  confirmation is closed for same-day ATM options on held data.

## Expected, written first
- Every build cell negative (about -3% to -8% of premium); check near -2%; PASS about one time in ten. Opening books are the widest of the day on cheap 2016-2019 options.

## Review
- In-session reviewer agent reads this file and `emnc_train2_v1.py` before the run; fixes go in as amendments before any number is read.

## Amendment 1 (6 Dec 2026, after the in-session review, before any number of this test was computed)
- Review verdict: nothing must be fixed. Wording made exact (no change to the code's rules): the exit is the bid of the last book at or before T+1+H; if that book is
  crossed or more than 15 minutes old the trade is dropped (it does not step back to an earlier book). A book with no bid sells at $0. Strike ties go to the lower
  strike. If bar T is missing, spot is the last earlier bar of the same day. "No entry book" also covers a crossed T+1 book or one with no ask.
- Code: the reused head's hash is now asserted equal to the one fmc ran with (not only recorded); an information-only flag says whether the -100% bound flips the sign.

## RESULT (6 Dec 2026, after Amendment 1; train2 `qms/emnc_result_v1.json`, head sha c4a62beb8d5ef423 = fmc's): FAIL
- 12,411 trade rows on 1,042 days, 8 dropped (exit gaps); look-ahead 0.
- Build 2016-2020: all 12 cells negative, -2.8% to -11.4% of premium a trade; winners 35-41%. Chosen 09:35 entry, 30-minute hold (-2.8%, 95% -6.5 to +1.0).
- Check 2022-2023, chosen cell: -6.4% a trade (95% -10.5 to -2.3), 406 days, winners 38%; 2022 -6.3%, 2023 -6.6%; calls -5.5%, puts -7.3%.
- Information only: every check cell -4.2% to -7.3%; by state at T, check FAST +1.8% (47 days, -13 to +18), NORMAL -8.2%, QUIET -4.1%.
- Reading: buying the opening move without waiting loses about 5-7% of premium a trade at real prices. Closed for same-day ATM options on held data. As written first
  (build -3% to -8%), except the check was worse than the -2% expected.
