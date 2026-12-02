# PREREG CS1: what a trade costs against the size of the move, by how fast the market is moving

**Status:** plan, written and committed before the run. Claude, 2 Dec 2026. A measurement, not a strategy. No model, no signal.
**Owner:** "All approved as long as neural network and trees unimpacted" (2 Dec 2026, about 17:05 AEST). **The four forward books and the benchmark are not touched:** this reads quote files and SPY bars only and writes its own output.
**Origin:** Claude's candidate B; Antigravity judged it "worth a plan" and gave the outline used here (`AG_REPORT_2026-12-02_forward-books-audit_v1.md`).

## 1. The question
The cost of an option trade is roughly fixed in cents; the move it is betting on is not. If the cost grows more slowly than the move when the market is fast, a weak directional edge is worth more in fast markets and the hit rate needed to break even falls. If spreads widen in step with the move, volatility is a dead lever.

## 2. Nearest earlier tests, and why this differs
- **A4 cost map** (`ag_a4_cost_map_spy_v1.py`, `ag_a4_cost_map_spx_v1.py`): cost by entry time, hold and contract. Never by market speed.
- **A7** (log line 1171 on): between January and March 2026 realised volatility rose 1.7 times and the SPY same-day at-the-money spread fell from 1.62% to 1.08% of the premium. One month against another, not a map.
- **A15 / A16 volatility scaling** shrank wide days in the training target. If fast markets are cheaper per unit of move, that scaling pushed against the economics. This measurement can say so; it changes no book.

## 3. Data (all already on train2 and already read by earlier tests)
- **SPX:** `~/mm/gex/friend_spx` (SPXW best bid / ask at the end of each minute), **3 Apr 2023 to 30 Apr 2026**. Same-day (0DTE) and next expiry (1DTE).
- **SPY:** `~/mm/conf_v1/claude_cache_spy0dte` and `claude_cache_spy1dte`, **3 Nov 2025 to 30 Apr 2026**.
- **May-Oct 2026 is not loaded** from any of them.
- **Market speed and the move:** SPY one-minute bars (moomoo history, to 30 Apr 2026). SPX uses SPY's percentage move.

## 4. What is measured
- **Clock points:** every 5 minutes from 09:45 to 15:00 New York (60-minute hold) and to 15:40 (15-minute hold).
- **Market speed, known at the clock point:** realised volatility of the last 30 one-minute returns. Its tenth is its rank among all clock points of the previous 60 trading days (none before 20 days). Tenth 10 = fastest.
- **A random-side trade** (A4's rule): half a call and half a put at the money (the strike where call and put mids are closest), bought at the ask, sold at the bid after 15 or 60 minutes (missing exit bid = $0), commission US$1.40 a round trip on SPY and US$2.60 on SPX.
- For each tenth:
  - **all-in cost** = the average loss of that trade, turned into cents of the underlying at a delta of 0.5 and a $680 price;
  - **spread part** of it (the two half-spreads) and commission part;
  - **typical move** = average absolute SPY move over the hold, in cents at $680;
  - **break-even hit rate** = 50% + cost / (2 x typical move).
- Also by tenth of the prior day's VIX (rank in the previous 250 days), as a second cut.

## 5. How it is read (fixed now)
- Primary cell: **SPX, same-day option, 15-minute hold.** Two halves: Apr 2023 - Sep 2024 and Oct 2024 - Apr 2026.
- **LEVER:** the break-even hit rate in the fastest tenth is at least 3 percentage points below the all-points figure, in both halves.
- **WEAK LEVER:** 1.5 to 3 points in both halves. **NO LEVER:** anything else.
- The 60-minute hold, the next-day option and SPY are reported beside it as information.
- **What a LEVER would and would not mean:** it would mean a direction rule should be judged, and perhaps run, in fast markets only, and that the volatility scaling of A15 / A16 deserves a second look at the first forward read. It would not be an edge: it says where an edge would be worth more, not that one exists. Nothing in the forward books changes.

## 6. Limits, stated now
- The cost is for small orders crossing the quoted spread. Fast markets may have thinner size at the quote; one-minute quotes cannot show that.
- Speed tenths mix times of day (the open is fast). The table also shows the share of each tenth that falls before 10:30.
- A delta of 0.5 is assumed for the at-the-money contract.

## 7. Cost
- None. train2 CPU, 3 workers, about 20 minutes.

## RESULT (2 Dec 2026): NO LEVER by the written rule (fastest tenth below the all-points break-even hit rate by 1.35 and 2.52 points in the two halves; 1.5 needed in both for even a weak lever). The slope is steady in every cell: slowest tenth 58.06%, all points 54.84%, fastest tenth 52.63% (SPX same-day, 15 minutes). Full text in `CYCLE_LOG_0dte_v1.md`, "CS1 RESULT"; numbers in `cs1_results_v1.json`.
