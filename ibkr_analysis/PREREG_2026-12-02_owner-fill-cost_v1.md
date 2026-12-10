# PREREG: what the owner's real fills cost against the quote (calm trades first)

**Status:** plan only, written before any number exists. Nothing has been run. Claude, 2 Dec 2026. LOCAL ONLY: the trade record never leaves the laptop.
**Owner:** asked what he could give the model's context; Claude named his real fills; owner: "my real fills include emotional trade ones so you may want to filter first", then "Yes" to writing this plan. The run needs a separate "Go" (section 7).

## 1. The question
Every test in this programme assumes a trade pays the full quoted spread plus commission: about 5.7 cents of SPY move for a same-day option, about 9 cents for a next-day one. No test has checked that against real fills. The independent review lists it as the one untested assumption (D3, execution).
**Question:** on his calm trades, where between the bid and the ask did the owner actually get filled, and what does a round trip cost in percent of the premium?

## 2. Nearest earlier work, and why this differs
- `fills_report.txt` / `analyse_fills.py` (IBKR fills): profit and commissions by instrument. No quote comparison.
- `owner_exit_style_v1_mid.py`, `owner_entry_edge_v*` (27-29 Nov): used quotes to price what-if exits and entries, not to grade the real fill prices.
- Inventory row 61 (single-leg slippage gate, 2018-23 trade bars): a model of slippage on other contracts, not his fills.
- Searched before writing: cycle log, `ZDTE_INVENTORY_2026-11-26.md`, roadmap, independent review, the `ibkr_analysis` folder. No fill-against-quote study found.

## 3. Data (all already on the laptop)
- **Fills:** `moomoo_records\moomoo_deals_v2.csv` (contract code, side, quantity, price, time to the second, New York). Only SPY options expiring the same day are used, split into round trips by `moomoo_trips.split_trips` as in the 29 Nov studies.
- **Quotes:** `moomoo_records\spy0dte_atm2pct_v1.parquet` (SPY same-day options within 2% of the money, bid and ask at the END of each minute, Nov 2025 to Oct 2026).
- A fill is kept when its contract has a valid quote (bid > 0, ask >= bid) at the end of the minute before it and at the end of its own minute. Every dropped fill is counted and the reason shown.
- **Not covered:** his SPX trades (no minute quotes on file), trades outside Nov 2025 - Oct 2026, pre-market trades (no quotes).
- **The sealed months:** this reads his own fills and the quotes at those minutes in May-Oct 2026. It runs no model and tests no direction, so the A-line's sealed test is untouched. Stated here so the owner can object.

## 4. Calm and emotional, fixed before any number
Markers come from `REPORT_2026-11-30_owner-strengths-weaknesses_v1.md`; none is new. A round trip is **emotional** if any one holds:
1. **Oversize:** the money paid is more than twice his unit (2 x $2,305 = $4,610).
2. **Third call:** it is the third or later round trip of the day and the two before it both lost.
3. **Long hold:** held longer than 30 minutes.
4. **Chase:** opened within 5 minutes of closing a losing round trip (the report's "failed-call re-entry"; counted separately in the table because the report found quick re-entry is also where his best money is).
Everything else is **calm**. Both groups are reported side by side; the cost number is read on the calm group.

## 5. Measures
For each fill, with b / a the bid and ask and `mid = (b + a) / 2`:
- **Reference mid:** the mid at the end of the minute before and at the end of the fill's minute, joined by a straight line to the fill's second. Reported beside it: the same against the earlier quote only and the later quote only. (A buyer usually buys while the price is running his way, so the earlier quote flatters the market and the later one flatters him. The three figures bracket the truth.)
- **Cost of a fill** = (price - reference mid) for a buy, (reference mid - price) for a sell, in cents of premium a contract.
- **Share of the half-spread paid** = cost / ((a - b) / 2). 100% = he crossed the full spread; 0% = filled at mid; above 100% = filled through the quote.
- **Round-trip cost** = entry cost + exit cost, in percent of the entry premium, with commission shown separately (moomoo's actual fee where the record has it, else stated as missing).
Tables: calm / emotional (and each marker alone); entries / exits; 09:30-10:00, 10:00-15:00, 15:00-16:00; quoted spread 1 cent, 2 cents, 3 cents or more. Medians beside means, because a minute of price movement is larger than the spread.
Output: `owner_fill_cost_v1.out`, aggregates only. No account id, no dollar profit.

## 6. How it is read (fixed now)
- **Enough data:** at least 100 calm fills. Below that it is reported as a measurement with no conclusion.
- On calm fills, by the share of the half-spread paid (reference mid; the earlier-quote and later-quote figures must both fall in the same band, otherwise the answer is "between these two bands"):
  - **60% or less:** his real cost is clearly under the assumed one. The cost references used for reading forward books (5.7 and 9 cents) are restated beside the old ones, scaled by the measured share.
  - **Between 60% and 110%:** the assumption stands.
  - **Above 110%:** real fills are worse than the quote. The cost wall is higher than assumed, and that is reported as plainly as the other two.
- **What this does not change:** no backtest is re-scored (the freeze on 2022 to April 2026 stands), and the pass / fail numbers written in the A17 plans are not edited. A restated cost is shown beside them at each forward read.
- **Limits, stated now:** quotes are one a minute while the option moves several cents inside a minute, so one fill says little and only averages mean something. His fills are small retail orders in SPY same-day options; nothing here says what a next-day or an SPX order would pay.

## 6b. Amendment after scoping, before any cost number (2 Dec 2026; owner "Go" given on the plan above)
Looking at the files' layout (row counts and column names only, no price compared) showed two errors in section 3:
- **The moomoo record is mostly SPX, not SPY:** 1,349 SPX / SPXW option fills against 104 on SPY, 29 Jan 2024 to 17 Jun 2026. A SPY-only study would be under the 100-fill minimum.
- **SPX minute quotes do exist:** train2 `~/mm/gex/friend_spx` (SPXW, best bid / ask at the end of each minute, strikes within 5% of the 09:30 level, 3 Apr 2023 to 29 Oct 2026). Section 3's "not covered: his SPX trades" was wrong.
- **So SPX is added and is the main result.** The quotes were reduced on train2 (market data only; no trade information went there) to the same-day and next expiry within 2% of the 09:30 level, Jan 2024 to Jun 2026, and copied to the laptop (`exit_style_data\spx01dte_atm2pct_v1\`, 141 MB). SPY same-day fills use `exit_style_data\spy0dte_atm2pct_v1.parquet` (path corrected) and are reported separately.
- **SPX and SPY are never mixed:** each gets its own tables and its own band reading; each needs 100 calm fills.
- **Spread groups for SPX:** quoted spread up to $0.10, $0.10 to $0.20, above $0.20 (SPX quotes in 5 and 10 cent steps). SPY keeps 1 / 2 / 3+ cents.
- **Two readings fixed here because section 5 left them open:**
  - The share of the half-spread is the ratio of the averages (average cost / average half-spread), every fill counted once. The median of the per-fill shares is shown beside it. The band is read on the ratio of averages.
  - "Third call" uses only round trips that had already closed when the trade was opened (he could not know an open trade had lost).
- Fills in the SPX root (third-Friday morning-settled) and short-side fills (10 in the record) are dropped and counted.

## RESULT (2 Dec 2026, one local run; `owner_fill_cost_v1.out`, not in git): INCONCLUSIVE on the number; one-minute quotes are too coarse for it
- **Matched:** 1,230 of 1,439 SPX / SPXW option fills on 89 days (2 Aug 2024 to 19 Nov 2025; so no sealed month was read). Dropped: 108 contracts outside the quote band, 93 on days outside the files, 6 SPX-root, 2 outside hours. SPY: no matched fills. Round trips: 581 kept, 226 calm and 355 emotional (oversize 171, chase 221, third call 72, long hold 48).
- **The pre-set reading, calm fills (445):** cost against the reference mid -3.4 cents of premium a share (standard error 2.8) on a half-spread of 9.4 cents = -36% of the half-spread; against the earlier quote -33%, against the later quote +51%. All three are in the band "60% or less: real cost clearly under the assumed one".
- **Why Claude does not act on that reading.** The rule did not foresee a negative share, and the detail shows the measurement is mostly noise:
  - Inside the minute of a fill the option's mid moved a median 65 cents; the half-spread is 10 cents. The price moved about 7 times further than the thing being measured.
  - A third of calm fills are "through the quote" and half are "better than mid", which cannot both be execution facts.
  - By leg the two brackets disagree completely: entries 97% (earlier quote) against -8% (later quote); exits -166% against +112%.
  - In the 8% of calm fills where the minute was quiet (added after the first read, labelled as such in the script): 35 fills, -10.8 cents (standard error 6.3).
  - **So the cost references (5.7 and 9 cents) are NOT restated.** A departure from the pre-set rule, on the cautious side, stated here.
- **What does hold:**
  - Crossing the full quoted spread on these trades would cost a round trip 1.81% of the premium on average (median 1.47%). That matches the size assumed in the tests.
  - His calm fills are not worse than the quote on average: the reference figure's 95% range is about -9 to +2 cents on a 9.4-cent half-spread, and the less favourable bracket is +51% of the half-spread. He does not pay the full spread on a calm trade; how much less is not measurable here.
  - **Emotional trades are filled worse than calm ones:** +4.4 cents against -3.4 cents, a gap of 7.8 cents of premium a share (about $8 a contract), t about 1.5. In quiet minutes +5.7 against -10.8. Same direction in every cut, not statistically firm. The owner's instinct to filter first was right.
- **What would settle the number:** quotes by the second around each fill (Databento has them for part of the span). That would mean sending his trade times and contracts to a data vendor, so it is the owner's decision; or live quote logging on the paper books when OpenD is up (declined for now).

## 7. The run
- One script, `owner_fill_cost_v1.py`, in `D:\0dte\ibkr_analysis`, run once on the laptop (a few seconds; an exception to the rule that work runs on train2, because the record is local only).
- Nothing is uploaded. The script and this plan are committed; the output file and the trade record stay out of git, as the other owner studies do.
- **Waits for the owner's "Go".**
