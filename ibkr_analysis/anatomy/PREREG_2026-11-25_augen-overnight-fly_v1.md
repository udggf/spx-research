# Augen's "evening before expiry" trade, defined-risk, on SPY next-day options (Nov 2025 - Oct 2026)

Filed 2026-11-25 22:37 AEST (clock-read), BEFORE any result. Owner: "try" (to the proposal after reading Augen, *Trading Options
at Expiration*, 2009, ch. 1 and 3).

## The idea (from the book, paraphrased)
Options lose about a third of their remaining time between the close of the day before expiry and the next open, and at-the-money
options often open about a third cheaper on expiry morning. Augen sold straddles / strangles and 1:3 ratios at Thursday's close and
bought them back at Friday's open (monthly single-stock expiries, 2007-08 examples). He also writes that the market lowers implied
volatility into each close to offset the overnight decay, so the edge varies. With SPY options expiring every weekday, every evening
is "the evening before expiry".

## Known before running (disclosed)
- These quotes are NOT a fresh sample: the old 0DTE bot was tested on them (laptop databases incl. `databento-1dte.db`), and SPY minute
  prices for Nov 2025 - Jul 2026 were opened on 24 Nov 2026 for playbooks B and E. No overnight short-premium test was run on them.
- Same-day results 2016-2023: a short $2 iron butterfly held from 09:35-14:00 to the close was negative to break-even after the full
  spread; the late-day version failed on SPX quotes. This trade is different: entered at the close, closed at the next morning.

## Data
train2 `~/mm/in/owner_spy_chain_20251103_20261030/options/YYYY-MM-DD.parquet` (whole SPY chain, Databento OPRA cbbo-1m, a row
stamped T = best bid / ask at T:00 UTC, converted to New York time). 249 full days, 3 Nov 2025 - 29 Oct 2026.

## Trade (fixed now)
- **Days:** every trading day D whose next trading day N has a SPY expiry dated N (daily expiries: all of them). Fridays (and the
  day before a holiday) hold over more than one night; reported separately and included in the primary.
- **Contracts:** SPY options expiring on N, $1 strikes.
- **SPY price at the decision:** from put-call parity on the expiry-N chain at the 15:54 quotes: the strike K with the smallest
  |call mid - put mid|, S = K + call mid - put mid.
- **Structure (primary): short iron butterfly, $2 wings.** Sell the call and the put at the centre strike (nearest S), buy the call
  at centre + 2 and the put at centre - 2. Defined risk: at most $2 less the credit, so no margin beyond the risk.
  Secondary: $5 wings (same rules).
- **Entry:** the quotes stamped 15:55 on D. **Exit (primary):** the quotes stamped 09:35 on N. Secondary exits 09:31 and 10:00.
  A leg with no valid quote at the stamp uses the first valid one up to 2 minutes later; if none, the day is dropped and counted.
  Valid = bid and ask present, ask > 0, bid >= 0, bid <= ask.
- **Fills (headline):** cross every leg: sell at the bid, buy at the ask, at entry and at exit. Also reported: half-way between mid and
  the far side, and mid (diagnostic). Exit value is capped to [0, width] (count printed).
- **Commission:** $0.70 a contract per leg each way: $5.60 per butterfly ($0.056 per share).
- **Result:** dollars per butterfly (100 shares) and as a share of the risk (width - credit).

## Reading (fixed now)
Primary cell = $2 wings, 09:35 exit, full crossing. It **PASSES** only if ALL of:
1. mean result > 0 in both halves: 3 Nov 2025 - 30 Apr 2026, and 1 May - 29 Oct 2026;
2. day bootstrap (10,000) one-sided 95% lower bound of the mean > 0;
3. mean > 0 without the 2 best days of each half;
4. positive in at least 8 of the 12 calendar months.
The other 5 cells (2 widths x 3 exits, less the primary) are reported in full; none can pass in its place.
Also reported: win rate, median, worst day, largest fall of the running total, Fridays vs other days, credit and exit value as
shares of the straddle price, SPY's overnight move.

**A PASS means forward paper only** (one year, not a fresh sample). The owner trades SPX: SPX next-day quotes would be the next
check before any money. Nothing here is advice.

Script: `augen_overnight_fly_v1.py` (train2 `~/mm/augen_v1/`), output `optB_out_v1\augen_v1\`. Ledger: +1 rule (primary).


## RESULT (25 Nov 2026 22:49 AEST, clock-read; `optB_out_v1\augen_v1\augen_v1.log`, `_result.json`, `_trades.csv`): FAIL

248 night pairs; 244 traded (2 no price from parity, 2 no entry quote, 0 no exit quote; 11 exits capped to the width).

**Primary ($2 wings, sold 15:55, bought back 09:35, every leg crossed, $5.60 fees), dollars per butterfly:**
- mean **-$13.21**, median -$11.10, 10.7% winners, worst -$49.60, best +$18.40; total -$3,223 over 244 nights.
- Halves: -$13.37 (120) and -$13.06 (124). Without each half's 2 best: -$13.85 / -$13.52. **0 of 12 months positive.** Bound -$14.53.
- Fridays (47): -$12.58; other nights (197): -$13.36.
- As a share of the risk: -41%. The credit is $1.65 of the $2 width (83%), so the risk is only about $0.35 a share.
- **At mid prices with no fees: +$0.51 (bound -$0.67): flat.** Half-way fills: -$9.23.

| Cell | Crossing | Half-way | Mid, no fees (lower bound) |
|---|---|---|---|
| $2, 09:31 | -$13.83 | -$9.54 | +$0.48 (-0.66) |
| $2, 09:35 (primary) | -$13.21 | -$9.23 | +$0.51 (-0.67) |
| $2, 10:00 | -$15.23 | -$10.09 | +$2.38 (+0.80) |
| $5, 09:31 | -$11.71 | -$7.72 | +$1.93 (-3.36) |
| $5, 09:35 | -$11.18 | -$7.45 | +$1.90 (-3.44) |
| $5, 10:00 | -$14.45 | -$7.78 | +$4.67 (-1.94) |

**What the quotes say about the book's claim.** The at-the-money next-day straddle is cheaper the next morning: median -10.4% by 09:35
(-9.9% at 09:31, -12.0% at 10:00), mean $4.80 -> $4.66. That is real overnight decay, but about a tenth, not the "one third" Augen
describes for 2007-08 single stocks, and a $2 butterfly keeps almost none of it: at mid it earns $0.5 to $2 a night, against about
$8 of bid-ask crossing on four legs twice and $5.60 of fees.

**Reading.** The overnight decay exists and is already priced: the evening quotes carry it. As a defined-risk trade that crosses
the spread it loses every month. Only a trader filled at mid with near-zero fees would be about flat. Closed; do not re-test other
widths or exit minutes on this year. Ledger: +1 rule, not found.
