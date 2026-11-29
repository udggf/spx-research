# Gemini note digest: what 50,000 AUD a year on 3,000 AUD requires (pasted by the owner, 19 Nov 2026)

Owner context in the note: about 3,000 AUD (about USD 2,016 at 0.672) to trade; goal 50,000 AUD a year.

| Claim | Status |
|---|---|
| 3,000 -> 53,000 AUD in a year = x17.67 = +27.0% a month compounded, +1.15% a trading day | CHECKED (arithmetic) |
| Needs a Sharpe ratio of about 2.4 at full Kelly (g = ln 17.67 = 2.87 = SR^2 / 2) | CHECKED (arithmetic) |
| Monte Carlo: a real +0.08R edge risked at 10-15% a trade hits the goal 15-23% of the time but blows up 17-45%; a slightly negative-edge option buyer is ruined 57-99% | Plausible; not re-run by us |
| Retail 0DTE buys pay about 8.4% effective spread; single calls -9.4%, puts -5.6% margin-adjusted; debit orders lose, credit orders gain (Beckmeyer, Branger & Gayda) | Consistent with earlier digests; not re-read by us |
| Retail call / put debit spreads: median +3.0% / +3.3%, means about 0 (same paper, Table 4) | NOT CHECKED |
| MES micro futures: $5 x index, 1-tick spread, no time decay; overnight margin above USD 2,016; intraday-only margin at some brokers | NOT CHECKED (broker terms change) |
| FINRA SR-2025-017 replacing the USD 25k day-trading rule from June 2026; IBKR Australia exempt from the PDT counter | NOT CHECKED |
| Prop-firm evaluation pass / payout rates (Topstep 16.8% per attempt, 0.71% to live capital) | NOT CHECKED |
| "Zero rules passed, OOS rank correlation 0.02-0.08" in our work | Partly wrong: the GEX size signal passed layer 1; no option trade has passed |

## Our view
- The arithmetic is right and matches our results: no signal we found (or the literature reports) is anywhere near the
  Sharpe ratio of about 2.4 that the goal needs. The best-supported one (60/40 rebalancing) breaks even after option costs.
- Our measured cost for a 1-2 day at-the-money option is about $11 a trade (60/40 layer-2 test); that is the main reason
  real direction information (about $21 a trade between the two directions) does not turn into profit.
- Research that follows from the note (paper only; instrument choice is the owner's): (1) the same signal without option
  costs (a share or futures-equivalent P&L) to see the edge before costs; (2) a debit vertical instead of a single option,
  priced on real bid/ask quotes (our history is last trades only, so this can only be done in the forward record).
