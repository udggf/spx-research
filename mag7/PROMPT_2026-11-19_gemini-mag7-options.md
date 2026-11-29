# Prompt for Gemini Deep Research: Mag 7 short-dated option signals (19 Nov 2026)

```text
I am researching strategies for BUYING short-dated single-stock options (0 to 7 days to expiry) on the "Magnificent 7": AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA. Holds from a few hours to about 5 trading days. Capital about USD 2,000, one contract at a time. Please do a deep search of academic and practitioner literature and return candidate signals of two kinds:
1. DIRECTION: predicts the sign of the stock's move over the hold (for buying a call or a put).
2. SIZE: predicts that the stock will move MORE than the option price implies (realised vs implied volatility), for buying straddles or strangles; or LESS, for defined-risk selling.

MY DATA (free): 1-minute last-trade bars per option series with 0-7 days to expiry for the seven stocks, 2022-2023 (no quotes, unsigned volume); 1-minute stock bars 2016-2023; SPY / QQQ 1-minute and SPY option data; daily VIX, VXN, VIX9D, VVIX; earnings dates can be added from free sources. Every input must be known before entry.

For each candidate give:
1. The exact rule (inputs, threshold, direction, entry and exit times in ET, holding period, which expiry and strike).
2. The source (authors, year, journal or report, link).
3. The reported effect: hit rate, average return in % of option premium or in basis points of the stock, sample period, gross or net of costs.
4. Out-of-sample evidence after publication, especially 2020-2025, and whether it holds for mega-cap stocks with very liquid weekly options. Say plainly if it decayed.
5. Whether it can be computed from MY DATA.
6. For direction signals: is the expected move larger than the option's time decay plus bid-ask spread and fees (about $0.65 a contract)? For size signals: does it predict realised minus implied volatility?

Specifically look at: earnings announcements (implied move vs realised move, pre-earnings implied-volatility run-up, post-earnings drift, buying vs selling earnings straddles; which Mag 7 names historically under- or over-move), single-stock variance risk premium at short maturities, retail call buying and "gamma squeeze" episodes (TSLA, NVDA), option volume / open-interest imbalance and dealer gamma per stock, put-call ratio and implied-volatility skew signals for single stocks (Pan & Poteshman, Cremers & Weinbaum, Xing-Zhang-Zhao and later replications), lead-lag between the Mag 7 and QQQ / SPY, intraday momentum and overnight-vs-intraday returns in mega-caps, index-rebalancing and options-expiry effects on these stocks, and analyst / product events (Apple events, NVIDIA GTC).

Also list credible evidence that buying short-dated single-stock options loses on average and that direction is not predictable after costs.

Return a table first (ranked by strength of out-of-sample evidence, not headline returns), then short notes per candidate. Mark each claim VERIFIED (you read the primary source), REPORTED (second-hand) or UNSURE. Do not invent citations; if you cannot find a source, say so.
```
