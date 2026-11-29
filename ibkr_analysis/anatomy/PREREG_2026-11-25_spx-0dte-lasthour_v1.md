# PREREG: the late-day short butterfly on SPX's OWN same-day quotes (written 25 Nov 2026, 15:55 AEST, BEFORE any SPX row is downloaded)

Owner, 25 Nov 2026: "Prepare it" (the Databento pull of SPX same-day option quotes for the last hour). Follows
`PREREG_2026-11-25_0dte-price-map_v1.md`, whose result was: two cells pass the lead rule and are NOT TRUSTED, because SPY quotes
were settled the SPX way. Structures allowed by the owner: long options and defined-risk spreads, nothing borrowed.

## 0. What is already known (disclosed)

- SPY price map, 1,204 expiry days 2016-2023, full spread crossed, SPX-level commission, per SPY-sized unit: the short $2 iron
  butterfly held to the close made **+$6.19 at 15:00** (7 of 8 years) and **+$4.09 at 15:30** (6 of 8 years); every other hour was
  about zero or negative; buying a straddle lost $13 to $18 at every hour.
- The doubt: a SPY same-day straddle is still worth $0.16 (15:00) to $0.33 (16:00) more than its payoff at the close, because SPY
  options trade to 16:15 and can be exercised until 17:30. Closed at SPY's own 15:59 quotes the two trades lose (-$3.05, -$5.88).
- So group A below (2016-2023) is a second measurement of days already looked at, with the right instrument. It cannot confirm
  anything by itself. Group B (2024 to 9 Jul 2026) has never been read for any same-day option question. (SPY 1-minute prices of
  2024-26 were opened once on 24 Nov for playbooks B and E; they are used here only to choose which strikes to download.)

## 1. Data

- Databento OPRA `cbbo-1m` (1-minute consolidated bid / ask), root SPXW, expiry = the trading day, calls and puts, every 5-point
  strike from 40 points under the last hour's low to 40 points over its high, 14:55 to 16:05 New York. Script
  `databento_opra_spx_0dte_lasthour_v1.py`; plan `zdte_spx_out_v1\spx_0dte_lasthour_plan_v1.json` (2,632 trading days; days without a
  same-day SPXW expiry and early-close days cost nothing and return nothing).
- **Free estimate (run 25 Nov 15:50 AEST): about US$0.99** (A $0.67, B $0.32); on the sampled expiry days every contract asked for exists.
- Saved apart: A in `~/mm/in/spx_0dte_lasthour/a_2016_2023`, B in `.../b_2024_2026_sealed`. **B is not read until section 4 says so.**
- SPX level at a decision: from the options themselves, F = K + call middle - put middle at the strike where the two middles are
  closest. Settlement: the official SPX close of the day (`optB_out_v1\spx\GSPC.json`), as SPXW settles.

## 2. Trades (fixed now)

- **Decision times: 15:00 and 15:30 New York** (primary), 15:45 (secondary). The decision uses rows stamped at or before the
  time; the order fills at the row stamped one minute later, or the last valid row up to 5 minutes earlier (the price map's convention).
- **Structure: short iron butterfly, 20-point wings** (the SPX size of SPY's $2): sell the call and the put at the 5-point strike
  nearest F, buy the call 20 points above and the put 20 points below. Risk = 20 points less the credit. Secondary: 10- and
  30-point wings, the long straddle, the long butterfly; the short straddle as a reference line only (it needs margin).
- Held to the close, settled at intrinsic value from the official SPX close. No closing trade.
- **Fill: the full spread is crossed on all four legs (f = 1)** for the reading; f = 0.5 and f = 0 beside it.
- **Commission: $1.30 a contract a leg** ($5.20 a butterfly). Results in dollars per one SPX butterfly (multiplier 100), per
  SPY-sized unit (a tenth, to set beside the price map) and as a share of the 20-point width.
- A day and time is skipped, and counted, if any leg has no usable two-sided quote or the credit is under 0.50 points.

## 3. Checks before any reading

1. Which minute stamps exist (the last stamp of an expiring contract), on 5 days, before any result is computed.
2. F at the last stamp against the official close: the median absolute difference must be under 1.5 points, or nothing is read.
3. **The direct test of the doubt:** the at-the-money straddle's middle price at the last stamp less its payoff at the close.
   For SPY it was $0.21 to $0.33 (2.1 to 3.3 SPX points). Reported for SPX by year; no verdict.

**Clarifications, 25 Nov 2026 16:10 AEST, after seeing the layout of one downloaded file (stamps and columns only, no price of any
test computed):** rows run from the stamp 14:55:00 to 16:04:00, one a minute for every contract; a row stamped T is the best bid /
ask at T:00. So the decision at 15:00 uses the row stamped 15:00:00 and fills at the row stamped 15:01:00. "The last stamp" in
checks 2 and 3 is 16:00:00 (the bell; trading in an expiring SPXW contract stops then); the 15:59:00 stamp is shown beside it and
replaces it in the gate of check 2 only if fewer than 80% of days have an SPX level at 16:00:00. A usable quote: bid and ask
present, ask above zero, ask not under bid, bid not under zero (the price map's rule). A butterfly also needs its credit between
0.50 and 19.50 points. Only strikes on the 5-point grid are used. Script `zdte_spx_lasthour_v1.py`.

## 4. Reading (fixed now)

**Group A, 2016-2023 (second measurement).** The two primary cells, f = 1. A cell PASSES A only if all five conditions of the
price map hold on SPX quotes: at least 300 days; mean above zero in both 2016-19 and 2020-23; one-sided 99.8% day-bootstrap lower
bound (20,000 resamples) above zero; at least 6 of 8 years positive; mean above zero without each year's 2 best days.
Reported beside it: the same cells in the SPY map on the days both have, so the size of the stand-in error is a number.

**Group B, 2024 to 9 Jul 2026 (the only confirmation there is).** Opened ONLY for a cell that passed A, once, with the same
trade rules. **CONFIRMED** if all hold: at least 300 days; mean above zero at f = 1; one-sided day-bootstrap lower bound above
zero at 97.5% if two cells are opened, 95% if one; mean above zero in each of 2024, 2025 and 2026; mean above zero without each
year's 2 best days. Otherwise NOT CONFIRMED.

- If no cell passes A: B stays sealed, the late-day lead is closed as a stand-in artefact, and B remains an untouched sample for a
  later SPX same-day question.
- CONFIRMED means a candidate for forward paper on SPX, nothing more: the quotes are 1-minute consolidated top-of-book, and what
  a four-leg SPX order really fills at is not in the data. Risk as a share of the account is reported only for a CONFIRMED cell.
- Conditional splits (trend / VIX third, Fed days, weekday, the day's move so far) on A: descriptive, no verdicts.

## 5. Ledger

2 tries on A (the two primary cells), up to 2 on B. Secondary structures and times are descriptive.

## 6. RESULT (25 Nov 2026, 19:25 AEST): both primary cells FAIL group A. The late-day lead is closed as a stand-in artefact. Group B stays sealed.

Download: 2,632 trading days asked; 1,356 expiry days saved in A, 625 in B (not read), 651 days without a same-day SPXW expiry or
rows; 7 timeouts retried, 0 errors left. Spend about US$1.01 (estimate $0.99). Report `zdte_spx_out_v1\ZDTE_SPX_LASTHOUR_v1.md`
(train2 `~/mm/out/zdte_spx_lasthour_v1/`), run once, group A only.

- **Check 2 (gate): PASS.** SPX level from the options at 16:00 against the official close: median absolute difference 0.48 points
  (15:59: 1.16), 1,356 of 1,356 days.
- **Check 3:** the at-the-money SPX straddle's middle at 15:59 is 0.35 points above its payoff (16:00: 0.67, with a 2.5-point
  bid-ask), against 2.1 to 3.3 for SPY. So SPX options do not carry SPY's after-the-bell value.
- **The two tries (short iron butterfly, 20-point wings, full spread crossed, $1.30 a contract a leg, dollars per one SPX butterfly):**

  | Time | Days | Mean | 2016-19 | 2020-23 | Years positive | 99.8% bound | Without each year's 2 best | Middle-price fill | Passes A |
  |---|---|---|---|---|---|---|---|---|---|
  | 15:00 | 1,355 | -$24.9 | -31.1 | -20.4 | 2 of 8 | -65.4 | -35.4 | +18.7 | NO |
  | 15:30 | 1,355 | -$45.7 | -60.8 | -34.6 | 1 of 8 | -81.5 | -55.5 | -2.1 | NO |

  Each fails four of the five conditions (only the day count holds).
- **Size of the stand-in error:** on the days both have, per SPY-sized unit, the SPY map said +6.20 (15:00) and +4.15 (15:30); SPX
  quotes say -2.72 and -4.83. The SPY trades closed at SPY's own 15:59 quotes had given -3.05 and -5.88: the same answer.
- Descriptive only (no verdicts, nothing re-chosen): no structure, time or wing width is positive at the full spread; the long
  straddle and long butterfly lose too (-$35 to -$71). The spread on four legs costs $20 to $78 a butterfly by year; at the middle
  price the 15:00 butterfly is +$18.7 before that cost. 2022 (+$6) and 2023 (+$29) are the only positive years at 15:00, 2023 the
  only one at 15:30; Tuesday is positive only because Tuesday expiries exist only from 2022.
- Hand check of one trade (8 Jan 2016, 15:00): credit 3.4 + 3.3 - 0.15 - 0.25 = 6.30; close 1922.03 against strike 1935 = 12.97
  lost; 6.30 - 12.97 - 4 x 0.013 = -6.72 points, as in the rows file.

**Ledger: 2 of 2 tries on A used, 0 pass. B: 0 of 2 used; `b_2024_2026_sealed` (625 days) has not been read and stays an
untouched sample for one later, pre-registered SPX same-day question.**
