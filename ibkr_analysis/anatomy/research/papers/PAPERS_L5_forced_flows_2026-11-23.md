# Layer 5 research round: forced flows that move SPY at predictable times (Claude, 23 Nov 2026; owner "Go you go")
**Why:** every L5 test built from SPY's own price and volume stalls at AUC 0.53-0.55. Options order flow was the only input that
added direction information, and it works into the CLOSE. This round looks for MECHANISMS that force someone to trade at a
predictable time.

**Method:** 8 web searches. Open-access papers and summaries only.

**Claim status:**
- **[P]** = from the paper's own abstract or page;
- **[S]** = from a secondary summary, not verified in the full text;
- **[U]** = unverified practitioner material.

## 1. Dealer gamma hedging -> market intraday momentum (the strongest lead)
**Baltussen, Da, Lammers & Martens (2021)**, "Hedging Demand and Market Intraday Momentum", *Journal of Financial Economics* 142,
377-403.

**Claims:**
- [P] In 60+ futures (1974-2020), the return from the prior close up to the last 30 minutes positively predicts the LAST 30 minutes'
  return. It reverts over the next days.
- [P] For the S&P 500, it is present when net gamma exposure (NGE) is negative and stronger the more negative; absent when NGE is
  positive.
- [P] Mechanism: hedging short gamma means trading with the move (option dealers, leveraged-ETF managers).
- [P] Gao, Han, Li & Zhou (2018): SPY first half-hour return predicts the last half-hour (R2 1.6%, 1993-2013).
- [S] No clean post-2015 / 0DTE-era replication of the last-30-minute effect was found. **The decay is untested.**

**Our record:** G2 (the unconditional first-half-hour + rest-of-day agreement for the last half-hour) FAILED here (22 Nov). The
GAMMA-CONDITIONED version has not been tested.

**Free data:**
- [S] OI-based gamma (SqueezeMetrics DIX / GEX) is paid, about $720 / month.
- **A flow-based proxy is possible from our own 5-minute aggressor flow (2014+):** customers' cumulative net buying of SPY options
  over recent days means dealers are net short gamma.
- [S] Precedents: the OptionMetrics "DOOD" signed-flow measure; ISE signed index-option flow predicting weekly S&P returns.
- [U] Vendor "flow-signed GEX" products.

**Candidate L5 test (not run):**
- Decision at 15:30 (row 929); label = the direction of the last ~28 minutes (entry at the 15:31 open, exit at the 15:58 open).
- Inputs: the return so far today (prior close -> 15:30), our flow-based dealer-gamma proxy, and their interaction, + C2f's flow.
- **Prior:** AUC 0.55-0.60 at best on the negative-gamma days, lower unconditionally.

## 2. Signed index-option order flow -> weekly / daily index returns
**Claims:**
- [S] Weekly ISE index PUT order flow positively predicts weekly S&P 500 returns, robust to macro and lagged returns, stronger in
  macro-announcement weeks.
- [S] Pan & Poteshman (2006) did not find that net buying predicts S&P returns, so the evidence is mixed.
- [S] Michael, Cucuringu & Howison (arXiv 2201.09319): option volume imbalance predicts; most of the information is in
  high-IV contracts and in puts.

**Free data:** our 5-minute flow aggregated to days / weeks (SPY / QQQ / IWM, 2014+).

**Candidate:** a NEW horizon (daily / weekly direction) from put-call aggressor imbalance. Prior: weak to moderate; few independent
weekly samples (about 400 in 2016-23).

## 3. Pension / month-end rebalancing
**Harvey, Mazzoleni & Melone (2025)**, "The Unintended Consequences of Rebalancing", NBER w33554.

**Claims:**
- [P] When stocks are overweight, funds sell equities and buy bonds; equity returns fall about 17 bp the next day.
- [S] Strongest at month-end (calendar rebalancing, benefit payments). Robust to momentum / reversal / macro controls.

**Free data:** yes (SPY and TLT / AGG month-to-date returns).

**Candidate:** a daily context input (L4) or a month-end rule. Prior: real but rare (about 96 month-ends in 2016-23), so too few
samples for a stand-alone AUC >= 0.60 test. Best used as an input.

## 4. Leveraged-ETF rebalancing (late day)
- [P] Ivanov & Lenkey (2018, *Journal of Financial Markets*): after netting creation / redemption flows, the impact on late-day
  returns and volatility is economically insignificant (flows offset up to about 85%).
- [S] Lenkey's 2024 survey reports significant associations in the literature, so it is contested.
- **Priority:** LOW (contested, and fund AUM history is not on disk).

## 5. End-of-day reversal (cross-section)
- [P] Baltussen, Da & Soebhag (2025): individual stocks reverse sharply in the last 30 minutes, separate from market-level
  momentum. The authors attribute it to retail attention buying and short-seller risk management, not gamma hedging.
- **Relevance:** single stocks, not SPY. Not applicable to the SPY model.

## 6. 0DTE options and volatility
- [S] Dim, Eraker & Vilkov (SSRN 4692190): higher 0DTE / short-term gamma goes with LOWER realised volatility.
- [S] Cboe (2025): net market-maker 0DTE gamma hedging is de minimis (about 0.2% of SPX liquidity).
- [S] A 2026 Princeton thesis disputes the gamma-feedback channel.
- **Relevance:** volatility, not direction. Possible inputs for P1 (straddle).

## Ranking for Layer 5 (owner's bar: OOS AUC >= 0.60 before any money test)
| Rank | Idea | Data | Why |
|---|---|---|---|
| 1 | Gamma-conditioned last-half-hour momentum (section 1) with a flow-based dealer-gamma proxy | free (our flow file) | The strongest peer-reviewed mechanism; it fits our only success (flow predicts into the close); never tested conditioned on gamma |
| 2 | Daily / weekly direction from put-call aggressor imbalance (section 2) | free | A new horizon; mixed evidence |
| 3 | Month-end rebalancing pressure as an L4 input (section 3) | free | Real but rare; an input, not a model |
| - | Leveraged-ETF rebalancing, the end-of-day cross-section reversal | - | Contested / not SPY |

## Sources
- https://www3.nd.edu/~zda/intramom.pdf ; https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403
- https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/
- https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/
- https://www.nber.org/papers/w33554 ; https://rpc.cfainstitute.org/blogs/enterprising-investor/2025/rebalancings-hidden-cost-how-predictable-trades-cost-pension-funds-billions
- https://ideas.repec.org/a/eee/finmar/v41y2018icp36-56.html ; https://www.federalreserve.gov/pubs/feds/2013/201348/201348pap.pdf
- https://www3.nd.edu/~zda/EOD.pdf ; https://optionmetrics.com/research/a-soebhag-g-baltussen-and-z-da-end-of-day-reversal/
- https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/ ; https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact
- https://optionmetrics.com/blog/2022_gamma_gravity/ ; https://www.arxiv.org/pdf/2201.09319
- https://flashalpha.com/articles/flashalpha-vs-squeezemetrics-gex-api (vendor; pricing claim)
