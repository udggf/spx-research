# Decision: every candidate measured against cash, and how often it trades (3 November 2026)

**Status: asked for by the owner and built the same day** ("the more factors we add the harder it becomes to trigger
... sitting on a paper trade doing nothing is a waste of money as I could have got 5% interest and no token fees").

## What changed

- The bench spec takes two optional numbers of the owner's: `cash_rate_per_year` (what the fund would earn in the
  bank, 0.05 for 5%) and `fixed_costs_usd_per_month` (data subscriptions, servers, tokens not already counted). Left
  out, nothing changes. AI tokens a candidate uses are already taken off its balance night by night.
- Every candidate's report says how often it trades (trades a month of 21 nights, the share of nights with a trade,
  the longest stretch without one) and, with the owner's numbers, what the starting balance would have become in the
  bank over the same calendar days against the candidate's ending balance less the fixed costs: better or worse
  than cash. The ranking shows both.
- The signal screen says how often each setup signals.
- The bench's reports moved to `core/bench_report.py`; it and the bench's command line (`bench.py`) are outside the
  code fingerprint (`core/release.py` READS_ONLY): a change to how results are shown or which nights run re-runs no
  kept night. This commit itself changes the fingerprint once.
