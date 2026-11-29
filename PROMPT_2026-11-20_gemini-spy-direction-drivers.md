SPY direction, one driver at a time: Gemini Deep Research prompts (owner 20 Nov 2026: "lets tackle 1 by 1 what determines direction of spy").
Run one prompt per session, in order. Each prompt = shared frame + one driver.

SHARED FRAME (paste at the top of every prompt)
---
Research question: How much does [DRIVER] determine the direction of SPY (the S&P 500)?
Separate two things clearly, for every finding:
 (a) EXPLAINS: moves together with SPY at the same time (useful to understand, not to trade);
 (b) PREDICTS: known BEFORE the move and forecasts SPY's direction over the next 1 minute, 15 minutes, 1 hour, 1 day and 5 days.
For each predictive claim give: the paper or source; the sample period; the effect in basis points of SPY return (or hit rate / R-squared / information coefficient); whether it held OUT OF SAMPLE and after 2018; whether it survived costs of about 1-2 basis points per trade; and how fast the market prices it today (has it faded since publication?).
Mark every claim VERIFIED (you read the paper / table), SECONDARY (cited elsewhere) or UNCERTAIN. Flag any study whose sample includes 2024-2025 (we keep that period for testing).
End with: the 2 most testable rules for this driver (exact rule, horizon, expected effect, number of trades needed for t = 2), and the free data needed.
No personal financial advice, no broker or product recommendations.
---

DRIVER 1: Scheduled macro news and the Fed
CPI, jobs report, PCE, ISM, retail sales, FOMC statements, press conferences, minutes, Fed speakers. Surprise versus consensus and which surprises matter most since 2021; the pre-FOMC drift (Lucca-Moench) and whether it survived; post-announcement drift or reversal; how many minutes SPY takes to absorb a surprise; whether the reaction depends on the regime (inflation vs growth worries, good news = bad news periods).
What we measured: a Fed press-conference reversal rule was right-signed but weak (t 1.4, 2018-23).

DRIVER 2: Interest rates, the dollar and credit
10-year and 2-year Treasury yields, real yields, the yield curve, the US dollar index, high-yield and investment-grade credit spreads, Treasury futures. Do they LEAD SPY at 1 minute to 5 days, or only move with it? Has the stock-bond correlation sign change (after 2021) changed which way the effect runs? Any lead from credit (HYG, CDX) to stocks?

DRIVER 3: Mega-cap earnings and index concentration
The largest stocks are about a third of the S&P 500. How much of SPY's daily direction comes from a handful of names (earnings, guidance, news)? Do mega-cap moves after hours or pre-market predict SPY the next day? Earnings-season effects on the index (announcement premium, index drift during reporting weeks). Do leaders (e.g. NVDA, MSFT, AAPL) lead SPY intraday?

DRIVER 4: Mechanical flows
Dealer gamma hedging (GEX), option expiry (monthly OPEX, quarterly, 0DTE), volatility-control and risk-parity funds, CTA trend followers, pension / 60-40 rebalancing (month and quarter end), corporate buybacks and the buyback blackout, passive and ETF flows, index rebalances, leveraged-ETF end-of-day rebalancing. Which of these predict DIRECTION (not just volatility), at what horizon, and with what size after 2018?
What we measured: dealer gamma predicts the SIZE of moves strongly, not their direction; 60/40 month-end rebalancing right-signed (t 1.7-2.2, 2018-23) but too weak to pass alone.

DRIVER 5: Overnight vs intraday, and global markets
Overnight (futures) vs regular-session returns and which carries the equity premium; gap fill or gap continuation; intraday momentum (first half hour predicting the last half hour, Gao-Han-Li-Zhou 2018) and its status after publication; do Asia and Europe sessions lead the US open; ES / NQ futures leading SPY at seconds to minutes.

DRIVER 6: Sentiment and positioning
AAII and other surveys, put/call ratios, CFTC Commitments of Traders, VIX level and term structure, fund-manager surveys, retail order flow (e.g. Robinhood-era studies), news and social-media sentiment including LLM-scored news. Contrarian vs momentum at each horizon; which measures still predict after 2018.

DRIVER 7: Calendar effects
Turn of the month, day of the week, holidays, pre-FOMC days, options-expiry weeks, tax-loss and January effects, presidential cycle, the "Halloween" effect. Which survived out of sample after publication and after 2018, net of costs; which are just famous.

DRIVER 8: Order flow and market microstructure
Order-flow imbalance, trade signing, limit-order-book imbalance in ES futures and SPY, VPIN, large-trade (block / sweep) flow, cross-asset lead-lag at the 1-second to 15-minute scale. How much short-horizon direction is predictable from order flow, how quickly it decays, and whether anything is left after costs for a trader without co-location (about 100-300 ms latency).
What we measured: a 364-input machine-learning model reached an information coefficient of about +0.024 at 15 minutes on unseen 2024-25 data, below costs.
