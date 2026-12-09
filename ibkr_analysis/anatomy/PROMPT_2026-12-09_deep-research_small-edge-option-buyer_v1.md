# Deep research prompt: turning a small intraday direction edge into profit as a buyer of single SPY options (v1, 9 Dec 2026)

Paste everything below into a deep research tool.

---

## Who this is for and why
I trade SPY same-day (0DTE) and next-day (1DTE) options, buying single calls or puts only (no spreads, no selling). I have a
direction signal that is right about 54-56% of the time over the next hour, about 4 points better than "always up" on the same
moments, on 2016-2023 data. When I priced it with real 1-minute option quotes (buy at the ask at the signal, sell at the bid one hour
later, same-day expiry), it lost money: at-the-money -5.7% of premium per trade, one strike in the money -2.0%. Buying a call blindly
at the same moments lost -6.7% (at the money) and -3.6% (in the money), so the signal helped by 1-7 points, but an at-the-money
same-day option costs about 6-7% of its price per hour in spread plus time decay, and much more in the afternoon (-15% to -18% at
14:30-15:30). I want evidence on how option buyers turn a small direction edge into a positive expected return.

## What I need, with evidence (papers, exchange research, large public backtests)
1. **The cost of holding.** How the bid-ask spread (as a share of premium) and time decay per hour vary for SPY / SPX same-day and
   next-day options by moneyness, time of day, days to expiry, and volatility level. Which combination has the lowest round-trip cost
   per unit of delta or per unit of expected move. Effect sizes and samples.
2. **Strike choice.** Evidence on in-the-money vs at-the-money vs out-of-the-money for directional buyers over horizons of 15 minutes
   to one day: expected return, skew of outcomes, sensitivity to being right vs wrong, and how much of the underlying move is captured
   after costs.
3. **Expiry choice.** Same-day vs next-day vs a few days out for a one-hour to one-day hold: how much decay and spread each costs, and
   whether longer expiries keep more of a small edge. Any evidence specific to 0DTE vs 1DTE for SPY or SPX.
4. **Entry timing.** When during the day option buyers pay least (spread, implied volatility relative to later realised volatility,
   the "variance risk premium" by hour); evidence on intraday patterns in option returns (for example work on intraday option and
   straddle returns, 0DTE option returns, morning vs afternoon), and how implied volatility moves after the open and into the close.
5. **Exits.** Evidence on fixed-time exits vs profit targets vs stops for long options over short horizons; whether letting winners run
   or cutting early changes expected value after costs, and why (skew, decay path).
6. **Execution.** Evidence on getting filled inside the spread for SPY options (mid-price fills, limit orders, time to fill), and how much
   of the quoted spread a patient retail buyer typically pays.
7. **Break-even arithmetic.** For a single long option held one hour, what direction hit rate and average move are needed to break even
   at typical SPY costs, and published examples of strategies that made money after costs as option buyers (with their hit rate and
   payoff ratio).

## What to return
For each of the seven questions: the findings with numbers, the source (author, title, year, link, sample, years), whether tested out
of sample, and an evidence rating (strong / moderate / weak / anecdotal). Then a short list of the 5 changes with the best evidence for
improving a buyer's expected return from a small edge (strike, expiry, hour, exit, execution), each with the expected size of the
improvement where the sources give one. Mark clearly where a claim has no data behind it. No personal advice; facts and sources only.
