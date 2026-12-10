# Deep-research prompt: dealer gamma exposure from free option-chain data — the exact formulas, in plain text (v1, 10 Dec 2026)

Paste everything below the line into the research tool.

---

I need exact, implementable formulas for estimating options dealers' net gamma exposure on SPY from free data. A previous research answer
described ten methods but every formula was lost in transmission, so this time **write every formula in plain text or code, never in
LaTeX or display math** (for example: `GEX_k = OI_k * gamma_k * 100 * S^2 * 0.01 * sign_k`). Define every symbol and its units.

## The data I have (free, recorded daily)
- Once a day at 09:40 New York: the whole SPY option chain out to 60 days, strikes within ±15% of spot. For each contract: expiry, strike,
  call/put, open interest (as of the previous close), implied volatility, delta, gamma (vendor-computed), bid, ask, last, volume so far.
- Several times a day: snapshots of the nearest four expiries, ±6-8 strikes, with the same fields.
- SPY 1-minute bars; daily VIX; the SqueezeMetrics daily DIX/GEX file (SPX-based) as a comparison series.
- No SPX options, no exchange open/close (opening vs closing) volume, no trade-side flags beyond the broker's own buy/sell tag on prints.

## What I need, for each of these methods
1. Naive open-interest GEX (the SqueezeMetrics-style convention: dealers long calls, short puts, or the reverse — say which convention and why).
2. The same, normalised by market size (by SPY market value or by 20-day dollar volume) so values are comparable across years.
3. The gamma-flip level: the spot price at which total dealer gamma changes sign, found by repricing every contract's gamma at a grid
   of hypothetical spots with Black-Scholes (give the repricing formula, the day-count, the rate and dividend inputs, and the grid).
4. Separating same-day-expiry (0DTE) gamma from the rest, and why that matters for the afternoon.
5. The intraday hedging-pressure measure (Barbon & Buraschi style): the formula for the dollar amount dealers must trade for a 1% move,
   scaled by average dollar volume.
6. The gamma-theta break-even band (GTBR, Park & Zhao style): the formula for the band and how it gates the hedging-pressure measure.
7. Any adjustment for the fact that open interest does not say who is long (customer vs dealer), with the assumption each convention makes.

For each method give: (a) the formula in plain text with units; (b) the exact inputs from my data above (field by field); (c) the
sign convention and why; (d) a worked numeric example on three made-up contracts; (e) the paper or source, with the year, and what that
source reports about predictive power for next-hour or next-day SPY returns or volatility (numbers, sample, period); (f) the known
ways a home-built number diverges from the vendors' (SpotGamma, SqueezeMetrics, Menthor Q), and which choices cause most of it.

## Also answer
- With SPY options only (no SPX), how much of the market's dealer gamma do I miss, and does it matter for direction or only scale?
- Which single measure would you expect to predict the next hour's continuation versus reversal of SPY best, and why — with evidence,
  not opinion. Say plainly where no direct evidence exists.
- Python code (numpy / scipy only) for methods 1, 3 and 5 on a pandas DataFrame with the columns listed above.

Cite sources with links. Mark anything you could not verify.
