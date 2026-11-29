# Same-day and next-day S&P 500 options: what the published evidence says

Date: 26 Nov 2026. Scope: SPX, SPY, XSP options that expire today (0DTE) or tomorrow (1DTE).
All times are New York time. "Mid" means the middle of bid and ask (no spread paid).
"bp" means one hundredth of one percent.

How to read the "seen" notes:
- **Full text** = I read the paper's own PDF text.
- **Part** = I read the abstract and some sections of the PDF.
- **Summary** = I saw only an abstract page or someone else's write-up. Numbers from these are second-hand.

---

## 1. Summary in ten lines

1. Before costs, sellers of same-day S&P options collect a real premium. It is small in money terms: a median of about 0.001% of the index from 10:00 to the close (Vilkov), or 1.5-3% a year in variance terms (Almeida, Freire, Hizmeri).
2. After the bid-ask spread, no fixed rule survives, for buyers or sellers. Vilkov's corrected tables (Aug 2026) show no structure with a positive net result. Almeida et al.'s plain "always sell" rule turns negative once it pays bid / ask.
3. Buyers lose on average. Far out-of-the-money calls lose most, then out-of-the-money puts. Long straddles lose at every entry time from 10:00 to 14:00.
4. Retail traders as a group lost money in 2021-2023. About 60% of their loss was trading cost (Beckmeyer, Branger, Gayda).
5. The steady winner is whoever earns the spread: market makers. Customer flow is balanced between buying and selling (Cboe).
6. One "cheap or dear" rule (Almeida et al.) made good money until 2022. It went flat after daily expiries began.
7. Scheduled news days are different. Next-day at-the-money calls bought at 15:55 the day before CPI, payrolls, GDP or the Fed averaged +22% against +3% on other days; puts averaged -28% (Johannes, Kaeck, Seeger, Shah; mid prices, 2012-2023).
8. Option sellers earn mostly overnight and over weekends, at mid. The size (1-2.5% of the option price a night) is smaller than paying the spread twice.
9. In the index itself, intraday momentum is the best-documented pattern (peer-reviewed to 2020; a practitioner "noise band" rule to early 2024). The overnight drift and the pre-Fed drift have faded.
10. For a small account using long options and defined-risk spreads, two ideas are supported and not yet tested here: a bullish 1DTE trade on the eve of scheduled news, and noise-band momentum with in-the-money options. Most other ideas repeat tests already run here, and the literature agrees with those results.

---

## 2. Table of findings

Columns: source | market and years | trade or pattern | size | after costs? | winning side | quality | seen

### A. Academic work on 0DTE and very short options

| Source | Market, years | Trade or pattern | Size of effect | After costs? | Winner | Quality | Seen |
|---|---|---|---|---|---|---|---|
| Almeida, Freire, Hizmeri (2025), "0DTE Asset Pricing" | SPXW, Jan 2012 - Mar 2025, entries every 30 min 10:00-14:00, held to close | Buy calls, puts, straddles, delta-hedged calls | All average returns negative. OTM calls worst. Variance premium 1.5-3.0% a year vs 0.55% for 1DTE | Mid for returns. "Always sell the hedged ATM call" has a per-trade Sharpe near zero at mid and -0.01 to -0.04 at bid / ask | Seller at mid; nobody after spread | Working paper | Full text |
| Same paper | Same | "Cheap or dear" rule (stochastic-dominance bounds): buy or sell the hedged ATM call | Per-trade Sharpe 0.10-0.16 after bid / ask, about ten times the plain seller | Yes, bid / ask | Rule-follower, until 2022; flat after | Working paper | Full text |
| Same paper | Same | High morning variance premium predicts a LOWER index return to the close | Significant at most times of day | No trading test | n/a | Working paper | Full text |
| Vilkov (2023, revised 2026), "0DTE Trading Rules" | SPXW, Sep 2016 - Jan 2026, enter 10:00 (also 13:00, 15:00), hold to close | Seven structures: straddle / strangle, iron butterfly / condor, risk reversal, bull call spread, bear put spread, 1x2 call and put ratio spreads | Median variance premium about 0.0011% of the index. Only the risk reversal (long call, short put) had steady positive mean, about 0.01% of the index. Selling slightly OTM calls or puts won on up to 75% of days, mean near zero | Half-spread about 2.2 bp of the index per leg plus 0.5 bp. Corrected net Sharpe (panel to May 2024): put ratio -0.61, risk reversal +0.10, bear put spread -0.73, straddle / strangle -0.97, iron butterfly / condor -2.67 | Nobody after spread | Working paper + author's replication notes | Summary (author's GitHub notes, two write-ups; SSRN PDF blocked) |
| Same paper | Same | Timing with a 10:00 model (implied vol, skew, yesterday's moves) | Before the correction: put ratio net Sharpe 0.93, top-3 basket 0.82. After: -0.75 and -0.82 | Yes | Nobody | As above | Summary |
| Beckmeyer, Branger, Gayda (2023), "Retail Traders Love 0DTE Options... But Should They?" | SPX, Jan 2021 - Feb 2023, exchange data with trader type | Retail buying and selling | Retail lost over US$70m; US$358k a day after May 2022. About 60% of loss is trading cost; 60% comes from puts. Retail long positions lost 53-61% of value; retail short positions gained 48-56% after fees. Retail spread paid: 6.1% (calls), 4.9% (puts) of price | Yes | Sellers and market makers | Working paper | Summary (two write-ups) |
| Chong (2026, HKUST), "Are 0DTE Options Mispriced?" | SPX 0DTE, 2020-2024 | Volatility arbitrage strategies | Large premia in prices, but Sharpe "economically insignificant" after costs | Yes | Nobody | Working paper | Summary (school page) |
| Bandi, Fusari, Renò (2023), "0DTE Option Pricing" | SPX, Jan 2014 - May 2023 | Pricing model; estimates of same-day return and variance premia | No trading rule or return figure in what I could see | n/a | n/a | Working paper | Summary |
| Dim, Eraker, Vilkov (2024), "0DTEs: Trading, Gamma Risk and Volatility Propagation" | SPX | Does 0DTE dealer hedging amplify moves? | No. High 0DTE gamma does not raise later volatility. 0DTE premium for sellers is high | n/a | n/a | Working paper | Summary (talk abstract, newsletter) |
| Adams, Fontaine, Ornthanalai (2024-25), "The Market for 0DTE" / "Do S&P500 Options Increase Market Volatility?" | SPX and E-mini | Market makers are net long gamma on 0DTE days | Index volatility about 0.6 points (annualised) lower on 0DTE days before 2022. More dealer gamma means price moves reverse for up to an hour. Difference gone once expiries are daily | n/a | n/a | Working paper | Summary (Quantpedia) |
| Brogaard, Han, Won (2023) | SPX, five-minute data, about ten years | 0DTE volume and index volatility | One standard deviation more 0DTE volume goes with about 14% higher daily volatility | n/a | n/a | Working paper | Summary (news report) |
| Johannes, Kaeck, Seeger, Shah (2024-25), "Expected 1DTE Option Returns" | SPX 1DTE, Jan 2012 - Dec 2023, enter 15:55 the day before expiry, hold to expiry | ATM call and put by day type | Release days (CPI, Fed, GDP, payrolls): call +22.1%, put -28.2%. Other days: call +2.6%, put -1.6%. Only release days are statistically significant | Mid, no costs | Call buyer and put seller on release eves | Working paper | Summary (CXO Advisory, OptionMetrics abstract) |
| Londono, Samadi (2023), "The Price of Macroeconomic Uncertainty" (Fed IFDP 1376) | SPX expiries, Jan 2017 - May 2023 | Options that span CPI, Fed, payrolls, GDP vs neighbours | Implied vol 0.4 (GDP) to 1.3 (Fed) points higher. Variance premium up to 63 bp higher for Fed days, 44% above control options | Ex-ante prices, no trade test | Seller is paid more before news | Fed working paper | Part |
| Knox, Londono, Samadi, Vissing-Jorgensen (2024-25), "Equity Premium Events" | SPX daily expiries | Which days carry extra expected return | Fed, payrolls and CPI stand out; premium rose Jun 2022 - Jun 2023. Smaller than older estimates from realised returns | n/a | n/a | Working paper | Summary |
| Cboe, "0DTEs Decoded" (May 2025) and "Much Ado About 0DTEs" (Sep 2023) | SPX, exchange's own data | Who trades | Retail 50-60%. Over 95% of trades are limited-risk. Buy and sell flow balanced. Net dealer hedging at most 0.2% of daily liquidity | n/a | n/a | Exchange note | Summary |
| DeSimone (2025, OptionMetrics), "Tomorrow's Crash Risk" | SPX 1DTE puts, Mar 2018 - Aug 2025, 15:45 snapshot | Price of the 15-delta 1DTE put predicts a crash next day | Significant beyond VIX | Not a cost-crossed test; uses naked put writing | n/a | Vendor research | Part |
| Rhoads (2025, Nasdaq white paper) | NDX 1-day ATM straddles, 2022 - Q3 2025 | Buy or sell, by weekday | Buyers did better than sellers overall. Weekend volatility looks overpriced. Tuesday priced most fairly. Fed days: straddle overpriced in 10 of the last 12 | Not stated | Mixed | Exchange-sponsored paper | Summary (search extracts; page timed out) |

### B. Patterns in the index that an option could express

| Source | Market, years | Pattern | Size | After costs? | Side | Quality | Seen |
|---|---|---|---|---|---|---|---|
| Gao, Han, Li, Zhou (2018), "Market intraday momentum", JFE | SPY, 1993-2013 | First half-hour return (from prior close) predicts last half-hour | Stronger on volatile, high-volume and news days | Magnitudes not seen | Momentum | Peer-reviewed | Summary (abstract) |
| QuantConnect replication of Gao et al. | SPY, IWM, IYR, 2015 - Aug 2020 | Same rule | Sharpe -0.63 over the whole period; +1.45 in the 2020 crash only | Platform default costs | Nobody outside crashes | Vendor tutorial | Summary |
| Baltussen, Da, Lammers, Martens (2021), "Hedging demand and market intraday momentum", JFE | 60+ futures, 1974 - May 2020 | Return from prior close to 15:30 predicts last 30 min | Equity index futures: 6.9% a year, Sharpe 1.73, right 55% of days. Stronger when dealers are short gamma | No costs. Positive in S&P futures at one tick | Momentum | Peer-reviewed | Full text |
| Zarattini, Aziz, Barbon (2024-25), "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" | SPY, 2007 - early 2024 | Trade breaks out of a time-of-day "noise band"; trail with band and VWAP | 19.6% a year, Sharpe 1.33 with volatility-scaled size up to 4x. 9.7% a year, Sharpe 1.24 at fixed size. 37% of trades win. Average 12 bp a day (scaled) | Yes for shares: $0.0035 commission + $0.001 slippage a share | Momentum | Practitioner working paper | Full text |
| Zarattini, Aziz (2023), "Can Day Trading Really Be Profitable?" | QQQ, 2016 - Feb 2023 | 5-minute opening-range break, stop at the other side of the first bar, target 10x risk | 33% a year claimed | Zero spread and slippage assumed | Momentum | Practitioner working paper | Summary |
| MQL5 blog replication (2026) | NQ, SPX, Dow, DAX, FTSE, 2015 - Jun 2026 | Same opening-range rule | Before costs +0.13R a trade on NQ (matches paper). After costs: NQ 0.00R, SPX -0.08R | Yes | Nobody | Blog | Summary |
| Muravyev, Ni (2020), "Why do option returns change sign from day to night?", JFE | SPX options, Jan 2004 - Apr 2013 | Delta-hedged option returns by day part | Overnight -1.0% a day; intraday +0.3% | Mid, before costs | Seller overnight, buyer intraday | Peer-reviewed | Summary (abstract) |
| Terstegge (2025), "Intermediary Option Pricing" | SPX options, 1996-2023; day / night 2011-2023 | Delta-hedged OTM puts | Night -2.49% (very significant); intraday +0.39%. Since about 2006 weeknights are less negative than weekends | Mid | Seller at night and over weekends | Working paper | Part |
| Jones, Shemesh (2018), "Option Mispricing around Nontrading Periods", J. Finance | US options | Option returns over weekends | Significantly lower over non-trading periods | Not seen | Seller over weekends | Peer-reviewed | Summary (abstract) |
| Boyarchenko, Larsen, Whelan (2023), "The Overnight Drift", RFS; NY Fed follow-up (Jul 2026) | E-mini S&P, 1998-2025 | Index rises 02:00-03:00 | About 3.7% a year in 1998-2020. About zero in 2021-2025 | No | Gone | Peer-reviewed + central-bank blog | Summary |
| Lucca, Moench (2015), "The Pre-FOMC Announcement Drift"; Kurov, Wolfe, Gilbert (2021), "The Disappearing Pre-FOMC Announcement Drift" | S&P 500, 1994-2011; extended to 2019 | Index rises in the 24 hours before the Fed statement | Large in 1994-2011. Essentially gone after 2015 | No | Gone | Peer-reviewed | Summary (abstracts) |
| Da, Filippou, Goyenko, Zhang, Zhou, Zhou (2026), "Intraday Option Return Predictability" | Options on S&P 500 STOCKS (not the index) | A straddle's return in a half-hour repeats next day at the open and close; reverses within the day | 73 bp a day (open), 37 bp (close) for a long-short basket | Mid, costs ignored | n/a for the index | Working paper | Part |
| Soebhag, Baltussen, Da (2024), "End-of-Day Reversal" | US stocks, cross-section | Losers of the day bounce in the last 30 min | Robust | Not seen | n/a for the index (it is a stock-picking result) | Working paper | Summary |

### C. Practitioner back-tests and statistics

| Source | Market, years | Trade | Result | Spread crossed? | Side | Quality | Seen |
|---|---|---|---|---|---|---|---|
| Option Alpha user data (25k, later 230k trades) | SPY mostly, Sep 2021 - 2023 | Iron butterflies and condors on its platform | Butterfly win rate 67-72%; condor 63-70%. Condors opened in the first 2 hours averaged -0.36% of credit; later ones +37%. 49.6% of users profitable. Profitable heavy users: enter 10:15 Mon / Wed, take 15% profit, stop at -25%, out by 12:00 | Real fills, but no cost-adjusted P / L table | Seller, weakly | Vendor statistics, chosen after the fact | Summary |
| tastylive studies (as recapped by others) | SPX 0DTE | Iron butterfly with $20 wings, profit targets; condor stops | 10% target wins 78%; 20% target wins 61% (average win $177 vs $92). About 48% of condors stopped at half the credit would have recovered | Not stated | Seller, unclear | Broker show, second-hand | Summary |
| TradesViz running back-test | SPY, 21 May - 20 Nov 2026 (128 days) | Iron condor, shorts 4 strikes out, wings 4 wide, 09:45 to 15:45, no stops | -US$3,186 after US$1,690 costs; win rate 69%; profit factor 0.50 | Last-trade prices + 1 cent slippage + $0.65 | Buyer side won | Vendor page | Summary |
| J. Platta blog (2026) | SPX 1DTE, Apr 2022 - Dec 2025 | Iron condor, 20-point wings, 2-10 delta shorts, enter 15:50, skip CPI / Fed / jobs eves, timed exits | 717 trades, 82.6% win, expectancy negative. Ten worst trades decide the result | No slippage; hourly data | Nobody | Personal blog | Summary |
| ORATS intraday back-tester page | QQQ 0DTE, Oct 2020 on | Iron condor, 20-delta shorts, 5-delta wings, 09:45, stop at 200% of credit | 1,156 trades, 81% winners, Sharpe 0.64 | 1-minute quotes with modelled slippage | Seller | Vendor marketing | Summary |
| FlashAlpha (2026) | SPY, 193 Wednesdays, Jul 2022 - Apr 2026 | Is the 10:00 straddle overpriced? | Close stayed inside the implied one-sigma move 71.0% of the time (fair is 68.3%). Median move was 0.59 of implied (fair is 0.67) | Mid, no costs | Seller, slightly | Vendor article | Summary |
| FlashAlpha (2026) | SPY, rules set on 2018-2022, tested once on 2023-2024 | Sell 0DTE puts after a drop, a put rush, or a volatility jump | "None held up" | Not stated | Nobody | Vendor article | Summary |
| OptionMetrics blog (Sep 2026) | SPX, mid-2022 to 2026 | Hold the index, sell a 25-delta 0DTE call at 10:00 at the bid | 16.5% a year, Sharpe 1.04. Selling only when put-minus-call skew is under 3%: 19.8%, Sharpe 1.14. Buy-and-hold Sharpe 1.01 | Sold at the bid | Seller, modestly | Vendor research | Summary |
| Cboe interview piece (2025) | SPX 0DTE | Mid-day iron condor, 10-point wings, about $1 a side, no stop | One example trade. No back-test | n/a | n/a | Exchange education | Summary |

No credible, cost-crossed back-test was found for: the "breakeven iron condor", a put spread at the open, a 0DTE call on a VWAP reclaim, 0DTE-against-1DTE calendars, 0DTE broken-wing butterflies, or 0DTE debit spreads. Sources for these are sales pages or forum posts without method.

---

## 3. Candidate rules, ranked by support

Each rule is written so it can be coded. "Fit" means: long options or defined-risk spreads only, small account, SPX / SPY / XSP.

### Rule 1. Bullish 1DTE trade on the eve of scheduled news (best supported, not tested here)

- **Days:** the trading day before a scheduled CPI release, Employment Situation (payrolls), GDP release, or FOMC statement.
- **Entry:** 15:55. Use the option that expires the next trading day.
- **Structure (test all three):**
  - A. Buy the at-the-money call (strike nearest the index).
  - B. Buy the at-the-money call, sell the call 1% above the index (debit spread).
  - C. Sell the at-the-money put, buy the put 1% below the index (credit spread).
- **Exit:** hold to expiry at 16:00 next day. No stop. (On SPY, close at 15:55 to avoid assignment.)
- **Control:** the same trade on every other day. The claim is the gap between the two.
- **Claimed edge:** ATM call +22.1% of premium on release days vs +2.6% on other days; ATM put -28.2% vs -1.6%. Jan 2012 - Dec 2023, mid prices. Source: Johannes, Kaeck, Seeger, Shah, "Expected 1DTE Option Returns" (seen through CXO Advisory's summary and the OptionMetrics abstract). Support: Londono and Samadi (Fed-day options carry 44% more variance premium); Knox et al. (Fed, CPI, payrolls days carry extra expected return).
- **Fit:** yes. XSP keeps one contract small.
- **Why it might fail:** results are at mid. Only about 40-45 such days a year, so a few big rallies drive the average. 2012-2023 was mostly a rising market. The pre-Fed drift on its own vanished after 2015 (Kurov, Wolfe, Gilbert). The premium on these days has been widely known since 2022.
- **Overlap with tests here:** none direct. The tested "sell a next-day iron butterfly at the close, buy back at 09:35" has no direction and exits early.

### Rule 2. Noise-band intraday momentum, expressed with in-the-money 0DTE options

- **Signal (exactly as in the paper, on SPY 1-minute bars):**
  - For each minute of the day, take the absolute move from the 09:30 open to that minute, on each of the last 14 days. Average them. Call it sigma(minute).
  - Upper band = max(today's open, yesterday's close) x (1 + sigma). Lower band = min(today's open, yesterday's close) x (1 - sigma).
  - Look only at 10:00, 10:30, 11:00 ... 15:30. If price is above the upper band, go long. If below the lower band, go short.
  - Exit a long when price is below max(upper band, session VWAP) at a check time. Mirror for shorts. Flip if the opposite band breaks. Flat at 16:00.
- **Option form (my translation; the paper trades shares):** on a long signal buy a 0DTE call with delta near 0.70. Variant: buy the 0.70-delta call and sell the 0.30-delta call. Puts for shorts. Exit on the signal's exit or at 15:55. Test with and without entries after 15:00.
- **Claimed edge:** fixed size: 9.7% a year, Sharpe 1.24, 2007 - early 2024, 37% of trades win, average gain about 9 cents a SPY share per trade. Volatility-scaled size: 19.6% a year, Sharpe 1.33, 12 bp a day. Every weekday positive; Wednesday best (18 bp). Better when VIX is higher; worse after a run-up (high 5-day RSI). Source: Zarattini, Aziz, Barbon (full text read). Background: Gao et al. 2018 and Baltussen et al. 2021 (peer-reviewed intraday momentum).
- **Fit:** yes (long options or debit spreads).
- **Why it might fail:** the edge is a few bp of the index per trade. Two option spread crossings and the day's time decay must cost less than that. About 63% of trades are small losers, and each one pays the spread twice. Independent re-runs report much lower Sharpe (0.5-0.6 on QuantConnect; "very low" in a TradingView port). The sister opening-range rule is zero after costs in replication.
- **Overlap:** partial. Opening-range breaks and late-day momentum were tested here on same-day options and lost. This trigger is different (a moving band checked all day, VWAP trail), but it is the same family.

### Rule 3. Weekend put credit spread

- **Entry:** 15:55 on Friday (or the last session before a closure of two days or more).
- **Structure:** sell the put near 0.20 delta that expires the next trading day; buy the put near 0.10 delta, same expiry.
- **Exit:** hold to expiry on Monday. Variant: buy back at 09:35 Monday.
- **Control:** the same trade on Monday to Thursday nights.
- **Claimed edge:** option returns are significantly lower over weekends (Jones, Shemesh 2018, abstract only). Delta-hedged S&P options: -1.0% overnight vs +0.3% intraday, 2004-2013 (Muravyev, Ni 2020, abstract only). OTM puts: -2.49% a night vs +0.39% intraday, 2011-2023; weeknights have become less negative than weekends (Terstegge 2025, read in part). NDX weekend volatility looks overpriced (Rhoads 2025).
- **Fit:** yes as a spread.
- **Why it might fail:** the papers measure delta-hedged options at mid. A put spread is not hedged; it is also a bet that the market does not fall. A 1-2.5% edge on the option price is smaller than the bid-ask spread on an OTM put. The overnight index drift has been flat since 2021.
- **Overlap:** close cousin of the tested next-day iron butterfly (close to 09:35), which lost. New parts: Fridays only, puts only, hold to expiry (one spread crossing fewer).

### Rule 4. Afternoon out-of-the-money call credit spread (skew filter optional)

- **Entry:** 13:00 (variants 12:00 and 14:00).
- **Structure:** sell the 0DTE call near 0.25 delta, buy the call near 0.10 delta.
- **Filter variant:** trade only if 25-delta put implied vol minus 25-delta call implied vol (0DTE, at entry) is under 3 points.
- **Exit:** hold to 16:00.
- **Claimed edge:** OTM 0DTE calls have the most negative average returns of all same-day options; the premium for upside risk is larger than for downside; the seller's edge is statistically strongest 12:00-14:00 (Almeida et al., mid, 2012-2025). Selling slightly OTM options wins on up to 75% of days with a mean near zero (Vilkov). Condors opened more than two hours after the open did far better than early ones (Option Alpha user data). Skew filter raised a call-selling overlay from 16.5% to 19.8% a year (OptionMetrics blog; that figure includes holding the index).
- **Fit:** yes.
- **Why it might fail:** the literature itself says so. Almeida's plain seller is negative at bid / ask. Vilkov's corrected tables show nothing positive after a 2.2 bp half-spread per leg, against a median premium of about 0.1 bp. The premium has been smaller since May 2022.
- **Overlap:** yes. Selling a $2-wide iron butterfly at nine times of day lost here. Only the calls-only, OTM, afternoon and skew-filter parts are new.

### Rule 5. Morning iron butterfly with a quick target and a time stop

- **Entry:** 10:15, Mondays and Wednesdays only.
- **Structure:** sell the at-the-money call and put, buy wings (test $10 and $20 on SPX; 1 and 2 on XSP).
- **Exit:** first of: profit = 15% of the credit; loss = 25% of the credit; 12:00.
- **Claimed edge:** this is the pattern of the roughly 20% of Option Alpha 0DTE users with over 100 trades who ended in profit. tastylive: a 10% target wins 78% of the time on $20-wing butterflies.
- **Fit:** yes.
- **Why it might fail:** weak evidence: a vendor describing its winners after the fact, with no cost-adjusted table. Eight leg crossings per round trip against a target of 15% of the credit. Vilkov's iron butterfly / condor is the worst structure after costs (-2.67).
- **Overlap:** iron butterflies held to the close lost here. The managed exit is the only new part.

### Lower-ranked or not ready

- **Rule 6. Morning premium as a direction signal.** Almeida et al.: a high 10:00 variance premium (mostly its upside part) predicts a lower index return to the close. No trading test, and the measure needs the full option chain. Would be expressed as a put debit spread on high-premium mornings. Exploratory only.
- **Rule 7. High VIX favours put-side, low VIX favours call-side structures** (Vilkov, VIX terciles at 10:00). Described by the author as statistically weak.
- **Rule 8. Turn-of-the-month call.** Older studies report most of the month's return near month-end. I found no primary source or recent test in this session. Fits the multi-day call approach already working on paper here, so it is cheap to check.
- **Not candidates (already tested here, literature agrees):** last-half-hour momentum (Gao; Baltussen); opening-range breaks (Zarattini, Aziz); dealer-gamma regimes (Baltussen 2021 found an effect to 2020; Cboe, Dim et al. and Adams et al. find net 0DTE dealer gamma small or stabilising since); buying straddles or butterflies and selling iron butterflies held to the close; next-day iron butterfly sold at the close.

### How the tests already run here compare with the literature

- Long straddle or butterfly held to the close loses: **agrees** (Almeida: long volatility negative at all entry times; Vilkov: straddle net Sharpe -0.97).
- Short iron butterfly held to the close loses after costs: **agrees** with the cost-crossed academic work (Vilkov -2.67). **Disagrees** only with vendor win-rate statistics, which do not cross the spread.
- Late-day short butterfly fails on SPX quotes: no paper tests it. Vendor numbers for it (for example "SPX closes within 0.2% of its 14:00 price 65.6% of the time") are not cost-crossed.
- Next-day iron butterfly sold at the close loses: **agrees after costs**. The overnight seller's edge exists at mid but is 1-2.5% of the option price, below two crossings on four legs.
- Opening-range, gamma-regime and late-day momentum signals lose on same-day options: **agrees** for recent years (replications are zero after costs; Gao's rule had a negative Sharpe in 2015-2020).
- Direction models at 0.53-0.55 and narrow debit spreads: **agrees**. Baltussen's timing rule was right 55% of days; Vilkov's bull call and bear put spreads have negative medians and negative net Sharpe.
- Multi-day dip-buy with calls: not covered by this literature. One nearby fact: Zarattini et al. find intraday momentum pays more after recent declines.

---

## 4. Effects reported to have decayed or reversed

- **"Cheap or dear" 0DTE rule (Almeida et al.):** highly profitable to 2022, flat since daily expiries (11 May 2022). The authors read this as the market becoming efficient.
- **Same-day variance premium:** smaller after May 2022; negative days more frequent; the downside part lost significance (Almeida et al., appendix tables).
- **Vilkov's timing rules:** looked profitable (net Sharpe 0.8-0.9) until a cost-unit error was fixed in Aug 2026; now negative. Signs of several structures also flip between pre- and post-2022, weakly.
- **Overnight drift (02:00-03:00):** 3.7% a year in 1998-2020, about zero in 2021-2025 (NY Fed, Jul 2026). Two overnight-return ETFs launched in 2022 closed within 14 months.
- **Pre-FOMC drift:** gone after 2015 (Kurov, Wolfe, Gilbert 2021).
- **First-half-hour / last-half-hour momentum:** negative Sharpe in 2015-2020 outside the 2020 crash (QuantConnect re-run; vendor quality).
- **Opening-range breakout:** negative in every market in 2015-2017; at most +0.06R net on NQ in 2021-2026 (MQL5 blog).
- **Weeknight option premium:** less negative since overnight equity trading grew around 2006; the weekend effect remained (Terstegge).
- **Calming effect of 0DTE on volatility:** visible before 2022 on days with an expiry; not measurable once every day has one (Adams et al.).
- **Put-selling triggers:** rules fitted on 2018-2022 failed on 2023-2024 (FlashAlpha).
- **Selling one-day NDX straddles:** poor results in 2022-2025; buyers did better (Rhoads).
- **Moved the other way:** the extra premium on Fed, CPI and payrolls days rose in 2022-2023 (Knox et al.).

---

## 5. What I could not access or verify

- **Vilkov, "0DTE Trading Rules":** SSRN blocked the PDF and two document sites refused. Numbers come from the author's GitHub replication notes (github.com/vilkovgr/0dte-strategies: README, KNOWN-ISSUES, results summary), CXO Advisory, and two commentaries. The author says the paper PDF is still being revised after the cost fix. I did not see the per-strategy tables or the 13:00 / 15:00 entry results. It is unclear whether "iron butterfly / condor" in the corrected table is scored as short or long volatility; the notes define it as short at-the-money, long wings.
- **Beckmeyer, Branger, Gayda:** second-hand (Swedroe's article, CXO Advisory, Bank of England blog).
- **Bandi, Fusari, Renò; Dim, Eraker, Vilkov; Adams, Fontaine, Ornthanalai; Brogaard, Han, Won; Chong:** abstracts, talk listings, or news summaries only. No trading-rule numbers seen.
- **Johannes, Kaeck, Seeger, Shah:** CXO summary and abstract only. I did not see straddle returns, the split by release type, or any cost treatment. Their separate FOMC event-risk paper was found only as a citation.
- **Gao et al.; Muravyev and Ni; Jones and Shemesh; Lucca and Moench; Boyarchenko et al.:** abstracts or summaries. Exact magnitudes for Gao et al. and Lucca-Moench were not confirmed here.
- **Cooper, Cliff, Gulen; Knuteson (overnight vs intraday returns):** only an abstract without numbers. A later paper cited in search results puts the overnight edge at about 2.75 bp a day since 2000; not checked.
- **Turn-of-the-month; day-of-week effects in 0DTE returns:** no primary source found. Weekday evidence is thin and inconsistent (Option Alpha: Monday best, Thursday worst; Zarattini: Wednesday best; Rhoads: weekend overpriced).
- **"The volatility edge at the open":** not found under that name.
- **tastylive studies and the Nasdaq / Rhoads pages:** only recaps or search extracts; the pages did not load.
- **Zarattini, Aziz opening-range papers and the VWAP paper:** summaries only. The noise-band paper was read in full.
- **General caution:** every "Summary" row was read through an automated page summary. A number there can be mis-copied. Check the original before relying on any single figure. The "Full text" rows (Almeida et al., Baltussen et al., Zarattini et al.) were read directly.
