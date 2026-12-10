# Deep-research prompt: turning a small, reliable 60-minute directional edge on SPY into option profit (v1, 10 Dec 2026)

Paste everything below the line into the research tool.

---

I have a measured, modest directional signal on SPY and I am losing money expressing it with options. I want evidence-based answers on
which option structure and execution method keep the most of a small edge. Please give numbers and sources, not general advice.

## The situation (measured on 2017, 2019, 2022 out-of-sample years)
- A signal, checked every 5 minutes from 09:35 to 14:55 New York, says "SPY likely up over the next 60 minutes" on roughly 15-20% of
  those moments. On those moments SPY rose on average about 2.0-2.3 basis points more over the next hour than its average hour
  (around +1.5 to +1.9 bp better than simply always being long). The "down" side of the signal does not work.
- Bought as same-day-expiry SPY calls at the ask and sold at the bid 60 minutes later (commission $0.0065 per share each way):
  at-the-money calls lose about 5-6% of premium per trade; calls $1 in the money lose about 2% per trade. Always buying a call at the
  same times loses about 8% (at the money) and 3% ($1 in the money). So the signal helps, but costs eat it.
- Account size: about US$5,000. Defined risk only (no naked short options). Positions must be flat by the close.

## Questions
1. **Structure.** For a 60-minute hold and an expected move of about +2 bp on SPY (about $0.12 at SPY ≈ $600), compare, with expected
   cost per trade in % of premium and in basis points of the underlying:
   - same-day calls at different moneyness (ATM, $1, $3, $5, deep in the money near 0.90 delta);
   - next-day and 2-7 day expiry calls (less decay per hour, more vega);
   - call debit spreads (which widths, which strikes);
   - synthetic long (long call, short put, same strike) versus shares;
   - micro E-mini futures (MES) or SPY shares with leverage, as a benchmark.
   Use real typical SPY bid-ask spreads by moneyness and expiry (cite a source or a typical figure with its date), and the theta per
   hour by moneyness for same-day and next-day options.
2. **Execution.** Evidence on fill rates and price improvement for limit orders placed at the mid or one tick inside the spread on SPY
   options (retail brokers such as Interactive Brokers), how often they fill within 1-5 minutes, and the adverse-selection cost when they
   do fill. Are there published studies or broker statistics?
3. **Timing.** Is theta decay for same-day SPY options spread evenly through the day, or concentrated (for example after 14:00)? How does
   that change the best hold time and entry window for a 60-minute idea?
4. **Break-even.** For each structure, what minimum average move (in bp over 60 minutes) is needed to break even after spread, commission
   and decay? Show the arithmetic.
5. **Evidence.** Studies or credible practitioner data on retail traders' realised costs in short-dated SPY / SPX options (for example
   Bryzgalova, Pavlova & Sikorskaya on retail 0DTE losses; Beckmeyer, Branger & Gayda), and what they imply for a small edge.
6. **Recommendation.** Given an edge of about +2 bp per hour on 15-20% of moments, which single structure and execution method gives the
   best expected return per trade and per year on US$5,000, and is any option structure likely to beat simply trading SPY shares or MES?
   Say plainly if no option structure can keep a +2 bp edge.

Cite every number with its source and date; mark estimates as estimates.
