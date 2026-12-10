# Deep-research prompt: expressing a +18-cent, 23-minute SPY intraday edge with options at the lowest cost (v1, 10 Dec 2026)

Paste everything below the line into the research tool.

---

I have an intraday SPY signal and I need to know which option form and execution method keeps most of its edge. Numbers and sources
please, not general advice.

## The signal (measured out of sample, 2022 - Nov 2025, 907 trades)
- Long or short SPY, median hold about 23 minutes, one position at a time, about one trade a day.
- Average result: +18 cents of SPY a trade before costs (SPY roughly $400-600 over the period), standard error about 6 cents. Strongly
  concentrated on volatile days.
- As same-day-expiry at-the-money SPY options (median premium $1.15 a share, about 0.24% of SPY):
  - at traded prices with fees: +0.7% of premium a trade (+$3.14 a contract);
  - at bid / ask (buy the ask, sell the bid), 2022-2023 quoted trades: -2.9% of premium a trade;
  - calm / normal / volatile days at traded prices: -2.0% / +2.4% / +6.2% of premium.
  - Skipping the most expensive options (by premium relative to recent range) separated losers (-$2.89 a contract) from winners
    (+$4.65), p 0.088.
- Account about US$5,000, defined risk only, flat by the close.

## Questions
1. **Spread cost by form.** For a 23-minute hold and an expected move of ~18 cents, compare the expected round-trip cost (spread + fees +
   time decay over 23 minutes) as % of premium and in cents of SPY for: same-day calls / puts at the money, 1-3 strikes in the money;
   next-day expiry; 2-5 day expiry; vertical debit spreads; and SPY shares / micro E-mini futures as benchmarks. Use typical SPY spreads by
   moneyness, expiry and time of day (cite a dated source).
2. **Getting inside the spread.** Evidence on fill rates and price improvement for mid-price or one-tick-inside limit orders on SPY options
   at retail brokers (Interactive Brokers in particular), how long fills take, how often they fail when the price runs, and the adverse
   selection when they fill. Any studies on marketable-limit vs mid-peg for short holds.
3. **Volatile days.** Since the edge is on volatile days: how do SPY option spreads, the variance risk premium and gamma change on high-
   volatility days, and does that make options better or worse for a short directional hold then?
4. **A filter on option price.** Is there evidence that skipping options whose implied volatility (or premium relative to recent realised
   range) is high improves short-hold long-option returns? How should such a filter be defined so it is not fitted to the past?
5. **Time of day.** How does same-day option decay and spread vary through the session (open, midday, last two hours), and how should that
   shape entry windows for a 23-minute hold?
6. **Recommendation.** For this signal on US$5,000, which form and execution method gives the best expected return per trade, what the
   break-even edge is for each, and whether any option form beats trading SPY shares or MES. Say plainly if none does.

Cite every number with its source and date; mark estimates.
