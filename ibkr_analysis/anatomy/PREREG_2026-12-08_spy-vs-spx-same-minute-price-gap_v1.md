# Plan: do SPY and SPX same-day options disagree by more than the cost, and how often? (v1), written 16:40 AEST 8 Dec 2026 before any number

**Correction first.** I named "same-day option against the minute's realised move" as the next test. The record shows it is closed: realised move was 0.55-0.81 of the straddle price in every state (6 Dec, quiet-morning straddle FAIL), the fastest-tenth straddle lost (-1.84% over 15 min), implied-against-realised gave no vote (8 Dec, 16 tries). It is not re-run.

**Different question (not in the record):** the same option exists twice, on SPY and on SPX. If one quote lags the other, a single option can be bought below what the other market says it is worth. Many chances a day, single options only, and it uses what the new chain record adds (both roots, every strike, each minute).

**Step 1 = power screen only, no trade result.** Data: the stored chain days from 3 Dec 2026 (new days). Each minute 09:35-15:55: forward per root from put-call parity at the strike where call and put mids are closest; time value of each SPX option at its strike as a fraction of the forward, interpolated linearly in strike/forward to each SPY strike within 1.5% of the money; gap = (SPX-implied bid, scaled to SPY) minus SPY ask, in cents, less US$0.013 commission. Counted: minutes with gap > 0 for calls and puts, per day, and the median size.
**Rule:** fewer than 20 gaps a day above cost, or median under 1 cent -> NOT WORTH A TEST, closed. Otherwise step 2 gets its own plan (does the gap close within the next minutes, at real quotes, on days not used here). 1-minute snapshots are not simultaneous to the second; a gap seen here is an upper bound, and that is stated with the result.

## RESULT, 16:41 AEST 8 Dec: NOT WORTH A TEST, closed (`sxg_results_v1.json`, one run)
- 3 Dec: 381 minutes, 16,859 SPY quotes compared, 0 gaps above cost. 4 Dec: 381 minutes, 16,704 quotes, 0 gaps. Rule needed 20 a day.
- Where it sits: the typical SPY ask is 6.1c (3 Dec) and 8.1c (4 Dec) ABOVE what the SPX bid says it is worth, after the 1.3c commission.
- Mechanism: the two markets are tied together to well inside their own spreads. A buyer pays the SPY half-spread and would have to sell at the SPX bid, whose spread alone is several SPY cents; the makers quoting both keep the gap under that. No single-option buyer gets a discount here.
- Limits: two days; the closest approach was not stored (only the count and medians); SPY options are American and SPX European, a small difference on the last day.
- Next test: the out-of-the-money side the owner asked for. Rule first: what a cheap out-of-the-money same-day option pays by time of day and distance, on the chain record as days build, against the closed 6 Dec lotto result (-52% to -58%) so it is a new cut, not a repeat; power screen before any pricing.
