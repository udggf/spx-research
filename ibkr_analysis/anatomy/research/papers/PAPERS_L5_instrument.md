# Layer 5: trade plan and instrument (SPY shares vs MES / ES vs 0DTE SPX / SPY / XSP options)

Extraction date: 22 Nov 2026. Only freely available sources were used: author or repository copies, SEC and exchange pages, open conference PDFs, and free abstracts. SSRN blocked automated download (HTTP 403), so any paper available only on SSRN is marked "abstract only". All results are the authors' claims and have not been verified by us. Numbers marked "derived by us" are plain arithmetic on the source's own numbers and are labelled as such.

## Index

| # | Source | Access | Entries |
|---|--------|--------|---------|
| A | Vilkov, "0DTE Trading Rules: Tail Risk, Implementation, and Tactical Timing" (SSRN 4641356, 2023-2026), with the author's replication package `vilkovgr/0dte-strategies` (GitHub, corrected tables of Aug 2026) | Full text of the replication repo (KNOWN-ISSUES.md, output/tables/*.tex, docs/paper/paper-annotated.md). SSRN PDF not fetched (403) | 6 |
| B | Fu, Li, Musto & Pearson, "Hope at a Reasonable Price: Customer Use of Limit Orders in the 0DTE Market", SEC DERA Working Paper, Mar 2025 | Full text | 7 |
| C | "Risky Intraday Order Flow and Option Liquidity", working paper, 23 May 2025, hosted on Hitesh Doshi's University of Houston page (no author names in the file) | Full text | 3 |
| D | Almeida, Freire & Hizmeri, "0DTE Asset Pricing", draft of 23 May 2025 (FMA Derivatives 2025 conference PDF) | Full text | 4 |
| E | Bryzgalova, Pavlova & Sikorskaya, "Retail Trading in Options and the Rise of the Big Three Wholesalers", Journal of Finance 78(6), 2023 | Full text (LBS Research Online repository copy) | 3 |
| F | Beckmeyer, Branger & Gayda, "Retail Traders Love 0DTE Options... But Should They?", SSRN 4404704, Mar 2023 | Abstract only (numbers via Swedroe's summary, WealthManagement.com, 23 May 2023) | 2 |
| G | Muravyev & Ni, "Why Do Option Returns Change Sign from Day to Night?", JFE 136(1), 2020 | Abstract only (RePEc/IDEAS) | 1 |
| H | Muravyev & Pearson, "Options Trading Costs Are Lower than You Think", RFS 33(11), 2020 | Abstract only (RePEc/IDEAS) | 1 |
| I | Bandi, Fusari & Renò, "0DTE Option Pricing", SSRN 4503344, 2023 | Abstract only (author CV / conference listings) | 1 |
| J | Dim, Eraker & Vilkov, "0DTEs: Trading, Gamma Risk and Volatility Propagation", SSRN 4692190, 2024 | Abstract only (Oxford seminar abstract, 11 Apr 2024) | 1 |
| K | Cboe (Mandy Xu), "Volatility Insights: Much Ado About 0DTEs", 8 Sep 2023, and "0DTEs Decoded: Positioning, Trends, and Market Impact", 2 May 2025 | Full text (web notes) | 3 |
| L | Cboe, "Why Trade XSP vs. SPY? A Breakdown of the Benefits", 1 Jun 2023, with the CME Micro E-mini S&P 500 contract specification | Full text (web notes) | 2 |
| M | CME Group, "The Big Picture: A Cost Comparison of Futures and ETFs" (2016 edition) | Excerpt only (cmegroup.com timed out; spread assumption from the report's quoted text) | 1 |
| N | Dalvi & LaFond, "Effects of Weekly Option Introduction on Market Participant Behavior and Volatility Expectations", NYU Stern Glucksman thesis, 21 May 2026 | Full text | 1 |
| - | Colin Bennett, "Trading Volatility" (2014) | Not used. No author-released free copy was found; the copies that turned up were on unauthorized hosting sites | 0 |

Total: 36 entries.

---

## A. Vilkov, "0DTE Trading Rules" (replication package, corrected Aug 2026)

```
Layer: 5
Method name: Cost model for held-to-expiry 0DTE SPX structures (half-spread per leg + fixed fee)
Source: Vilkov, G., "0DTE Trading Rules: Tail Risk, Implementation, and Tactical Timing", SSRN 4641356 (2023, rev. 2026); replication repo https://github.com/vilkovgr/0dte-strategies, KNOWN-ISSUES.md (entry "2026-08: Transaction-cost unit-scale error")
Access: full text (replication repo); paper PDF not fetched
What it claims to identify or do: Says what it really costs to enter SPXW 0DTE positions at 10:00 ET and hold them to the 16:00 cash settlement.
Exact rule or number: Cost per leg = half the observed NBBO spread + 0.5 bp of spot (fixed fee/slippage). Corrected mean half-spread = 2.2 bp of spot per leg; an earlier version wrongly charged 0.022 bp. The implied mean dollar spread is about $1.33 per SPXW 0DTE option (moneyness 0.98-1.02). Entry turnover for a two-leg strangle = 24 bp of spot (earlier figure wrongly 0.24 bp). Held to expiry, only the entry side pays a spread, because cash settlement has no exit spread.
Market / period / data tested: SPXW 0DTE, Cboe 30-minute NBBO bars, Sep 2016 - Jan 2026 (shipped panel dated 2024-05-01, 953 days in the table)
Inputs needed: bid, ask and mid of each leg at entry; spot
Parameters left open: entry time (main 10:00 ET; appendix 16:00 the day before, 13:00, 15:00); moneyness grid
Reported result: Once the cost is charged at its true size, "no structure retains a materially positive net Sharpe ratio" (authors' claim, unverified).
How it could be measured with our data: From the SPY 0DTE bid/ask (Nov 2025 - Jul 2026), compute half-spread / SPY price in bp, per leg, by minute and by moneyness. Compare with 2.2 bp. Use the same formula in the 2022-2025 P&L estimate.
Notes: An earlier version reported net Sharpe ratios of about +0.8 to +0.9. Those came from the unit error and are void. This is a cautionary case: one factor-of-100 slip in the cost units reversed the paper's conclusion. Sample is SPX, not SPY.
```

```
Layer: 5
Method name: Unconditional net P&L of seven 0DTE structures, entry 10:00 ET, held to close
Source: Vilkov, repo output/tables/0dte_implementable_pnl.tex (corrected)
Access: full text (repo table)
What it claims to identify or do: Gives the mean P&L of each standard structure at mid, at bid/ask, and at bid/ask + 0.5 bp.
Exact rule or number: Mean P&L in % of spot per day [mid / bid-ask / bid-ask+0.5bp], with Sharpe [mid / net]:
  Strangle/Straddle -0.0059 / -0.0165 / -0.0215, SR -0.27 / -0.97;
  Iron Butterfly/Condor -0.0073 / -0.0324 / -0.0374, SR -0.56 / -2.67;
  Risk Reversal +0.0157 / +0.0074 / +0.0024, SR +0.65 / +0.10;
  Bull Call Spread -0.0101 / -0.0418 / -0.0468, SR -0.35 / -1.59;
  Call Ratio Spread -0.0140 / -0.0494 / -0.0544, SR -0.55 / -2.11;
  Bear Put Spread +0.0138 / -0.0159 / -0.0209, SR +0.48 / -0.73;
  Put Ratio Spread +0.0251 / -0.0092 / -0.0142, SR +1.06 / -0.61.
  Entry turnover (bp of spot): 24.1, 31.0, 2.7, 79.1, 74.9, 62.9, 57.4. Obs 952-953 days.
Market / period / data tested: SPXW 0DTE, panel dated 2024-05-01 (953 days)
Inputs needed: leg quotes at 10:00; settlement value at 16:00
Parameters left open: moneyness of each leg (representative near-ATM configurations within ±0.5%)
Reported result: At mid, put ratio spreads earn +2.5 bp of spot per day. After costs, every structure except the risk reversal is negative, and the risk reversal nets +0.24 bp per day (SR 0.10). Net figures (authors' claim, unverified).
How it could be measured with our data: Rebuild the same structures from the SPY 0DTE quotes at 10:00 ET and compare mid P&L against bid/ask P&L. The gap between the two columns is the cost drag per structure.
Notes: The cost drag is roughly 1-5 bp of spot per day, which is the same size as the mid edge. Units per KNOWN-ISSUES: P&L columns are % of spot.
```

```
Layer: 5
Method name: Conditional 10:00 ET logistic rule (direction = sign(p_hat - 0.5)), strict out-of-sample
Source: Vilkov, repo output/tables/0dte_conditional_oos.tex (corrected); paper section "Strict Out-of-Sample Trading Protocol"
Access: full text (repo table and annotated paper)
What it claims to identify or do: Decides each day whether to go long or short each structure, using only data available by 10:00 ET (implied state, slope proxies, lagged realized moments, lagged P&L).
Exact rule or number: Hit rates 58-69%. Mean gross 0.0-2.1 bp of spot per day. Mean net -4.3 to +0.22 bp per day. Best net: strangle/straddle rolling +0.222 bp (SR 0.07) and risk reversal expanding +0.108 bp (SR 0.03). Iron butterfly/condor: net SR -3.8 to -4.1. N = 681-682 OOS days (OOS from Apr 2019).
Market / period / data tested: SPXW 0DTE, OOS Apr 2019 - early 2026; expanding and 252-day rolling windows
Inputs needed: 10:00 ET implied variance, skew, lagged realized moments, lagged strategy P&L
Parameters left open: model class (logistic main; model zoo of ridge, elastic net, trees, NN); window
Reported result: A hit rate near 65-69% still yields a net P&L near zero or negative, because the gross edge (about 1-2 bp) is close to the cost (about 2-4 bp). Authors' claim, unverified. The earlier headline net SR 0.93 (put ratio) and 0.82 (top-three basket) became -0.75 and -0.82 after the correction.
How it could be measured with our data: Treat this as the benchmark bar. Our own 15-90 min direction signal must beat about 2-4 bp of option cost per trade before it beats this.
Notes: Per the repo, the model-zoo tables charge only 0.5 bp and should be read as an upper bound, about 5 times too optimistic.
```

```
Layer: 5
Method name: Tail-risk profile of held-to-expiry 0DTE structures
Source: Vilkov, repo output/tables/0dte_tail_risk_diagnostics.tex
Access: full text (repo table)
What it claims to identify or do: Measures the left tail and loss frequency of each structure.
Exact rule or number: ES 1% (% of spot): straddle 1.61, iron fly/condor 0.79, risk reversal 1.64, bull call 1.07, call ratio 1.33, bear put 0.92, put ratio 0.77. Worst day (% of spot): -2.67, -1.80, -2.84, -1.70, -2.66, -1.09, -0.96. Loss probability: 69.9%, 48.7%, 52.7%, 57.7%, 56.3%, 63.6%, 61.2%.
Market / period / data tested: SPXW 0DTE, 952-953 days
Inputs needed: daily P&L series
Parameters left open: none
Reported result: The worst day is 40-100 times the mean daily P&L (authors' claim, unverified).
How it could be measured with our data: Compute ES 1% and worst day of our estimated SPY 0DTE P&L 2022-2025 per trade type, in bp of SPY.
Notes: Even long-premium structures lose on most days (straddle loses 70% of days).
```

```
Layer: 5
Method name: Realized skewness, not variance, drives 0DTE P&L; 0DTE variance risk premium is tiny
Source: Vilkov, docs/paper/paper-annotated.md, Tables "strat_ret_expl", "inference_cluster_mht", Figure "fig:vrp"
Access: full text (annotated paper)
What it claims to identify or do: Explains which realized moment of the index return drives daily structure P&L.
Exact rule or number: Realized variance alone explains at most about 4.5% of P&L variation (R², put ratio spreads). Realized skewness is the main channel. Implied variance and skew add about 2-7 percentage points of R². Median realized VRP from 10:00 ET is about 0.0011% of the underlying (0.11 bp).
Market / period / data tested: SPXW 0DTE 2016-2026
Inputs needed: 1-min index returns 10:00-16:00 (realized variance, skewness); implied moments at 10:00
Parameters left open: return sampling frequency
Reported result: Authors' claim, unverified.
How it could be measured with our data: With SPY 1-minute bars 2016-2023, compute realized skewness from 10:00 to 16:00, then regress our option-P&L estimate on it.
Notes: For a directional trade, the payoff depends on where the path ends, not only on volatility. Option sellers are not paid much for carry (VRP about 0.1 bp).
```

```
Layer: 5
Method name: Robustness of results to entry time (16:00 the day before, 10:00, 13:00, 15:00)
Source: Vilkov, annotated paper, appendix (entry-time figures; table strat_ret_expl_1500)
Access: full text (annotated paper)
What it claims to identify or do: Checks whether the conclusions depend on entry time.
Exact rule or number: Not specified numerically in the text read; the authors say the qualitative findings hold at all entry times.
Market / period / data tested: SPXW 0DTE 2016-2026
Inputs needed: quotes at each entry time
Parameters left open: entry time
Reported result: Qualitative only (authors' claim, unverified).
How it could be measured with our data: Repeat our cost and P&L tables for entries at 10:00, 13:00 and 15:00 using the SPY 0DTE quotes.
Notes: The repo warns that some figure files are reused across entry times. Check before trusting a panel.
```

## B. Fu, Li, Musto & Pearson (SEC DERA, 2025)

```
Layer: 5
Method name: SPXW tick-size rule and marketable-order cost
Source: Fu, L., Li, S., Musto, D.K., Pearson, N.D., "Hope at a Reasonable Price: Customer Use of Limit Orders in the 0DTE Market", SEC DERA Working Paper, 16 Mar 2025, https://www.sec.gov/files/dera-hope-reasonable-prc-2503.pdf, Introduction pp. 1-3 and Section 4
Access: full text
What it claims to identify or do: Sets the baseline cost of crossing the SPXW 0DTE spread.
Exact rule or number: Tick = $0.05 for options priced below $3 and $0.10 at $3 or above. A marketable order pays half the spread: $0.05 at a 2-tick spread below $3, $0.075 at a 3-tick spread, $0.10 at a 4-tick spread, and $0.10 at a 2-tick spread above $3. The SPXW limit order book uses strict price-time priority; the SPX book is pro-rata.
Market / period / data tested: SPXW 0DTE, OPRA trades and quotes (MIDAS), 1 Jul 2020 - 28 Sep 2023
Inputs needed: BBO, option price
Parameters left open: none
Reported result: As stated (exchange rule plus measurement).
How it could be measured with our data: Check the SPY 0DTE tick grid and the spread distribution in ticks. SPY options have a different multiplier and tick regime from SPXW.
Notes: SPXW is 100 × index (about 10 times SPY's notional per contract); a $0.05 tick on SPXW is a far smaller fraction of exposure than $0.01 on SPY.
```

```
Layer: 5
Method name: Midpoint limit order ("MTO"), wait 1 second, then cross
Source: Fu et al. (2025), Section 4, Table 5 (two-tick spreads), pp. 2-3 and 15-16
Access: full text
What it claims to identify or do: Measures the all-in expected cost of posting at the midpoint and crossing if not filled, compared with a market order.
Exact rule or number: Rule: post at mid; if not filled in 1 s, replace with a marketable order. Buying a call below $3 at a 2-tick spread: fill rate 50% (Jul 2020 - Apr 2022), rising to 62% (Apr 2022 - Sep 2023). Cost of the replacement marketable order is $0.056 (early) and $0.057 (late), i.e. a $0.006-0.007 adverse-selection penalty on top of $0.05. All-in expected cost is $0.028 (early) and $0.021 (late), against $0.05 for a market order. Above $3 the replacement costs $0.14 instead of $0.10, and the MTO net effective spread is about $0.04 against $0.10. Midpoint fill rate across cases: about 45% to 60% below $3, and about 60% to 70% above $3.
Market / period / data tested: SPXW 0DTE, Jul 2020 - Sep 2023
Inputs needed: BBO at submission, fill or no fill within 1 s, BBO 1 s later
Parameters left open: wait time (1 s is the authors' mechanical choice)
Reported result: Expected cost is about half that of a marketable order (authors' claim, unverified).
How it could be measured with our data: Our SPY 0DTE quotes can show how often the mid trades through or the BBO moves within N seconds. A fill-rate estimate needs trade prints; we have only quotes, so the MTO fill rate can only be bounded.
Notes: For a 15-90 min hold, the order type matters on both entry and exit.
```

```
Layer: 5
Method name: Inside-the-spread limit orders at 3- and 4-tick spreads
Source: Fu et al. (2025), Tables 6 and 7, pp. 16-17
Access: full text
What it claims to identify or do: Gives fill rates and costs for limit orders that improve the bid by 1, 2 or 3 ticks.
Exact rule or number: 3-tick spread, buying a call below $3: a 1-tick-improving order fills 22% → 36% of the time (early → late) at net effective cost 5.5 → 3.8 cents; a 2-tick-improving order fills 84% → 90% at 3.5 → 3.2 cents; a market order costs 7.5 cents. 4-tick spread, call buyer: fill rates for 1/2/3-tick improvements are 13%/52%/87% (early) and 33%/65%/89% (late); net cost 7.8/5.4/5.8 cents (early) and 5.5/4.2/5.8 cents (late); a market order costs 10 cents.
Market / period / data tested: SPXW 0DTE, Jul 2020 - Sep 2023
Inputs needed: BBO in ticks, order placement, fill within 1 s
Parameters left open: aggressiveness (ticks of improvement)
Reported result: Authors' claim, unverified.
How it could be measured with our data: Not directly (no trade prints). Use it as a prior for the fill rate in our option P&L estimate.
Notes: The cheapest placement is usually 1 tick less aggressive than the mid at wide spreads.
```

```
Layer: 5
Method name: ATM 0DTE spread width over the day, 2020 vs 2023
Source: Fu et al. (2025), Section 2.5 and Figure 3, pp. 4-5 and 11-12
Access: full text
What it claims to identify or do: Shows how the quoted width (in ticks) of the ATM 0DTE call changes through the day and across years.
Exact rule or number: Around 1:00 pm, ATM: in Jul 2020 the spread was 1 tick wide only 0.5% of the time and 3 or more ticks wide 76% of the time. In Jul 2023 it was 1 tick 64.7% of the time and 2 ticks 35.3%, rarely wider. In Jul 2023 there were almost no wider spreads "before the end of the day" (widening appears late in the session).
Market / period / data tested: SPXW 0DTE ATM calls and puts, July 2020 and July 2023, 9:30-16:00
Inputs needed: minute-by-minute BBO
Parameters left open: none
Reported result: Spreads narrowed strongly as the 0DTE market grew (authors' claim, unverified).
How it could be measured with our data: Compute the share of each minute that the SPY 0DTE ATM spread is 1, 2 or 3+ ticks, Nov 2025 - Jul 2026, and plot it by minute.
Notes: Costs measured on 2016-2021 data overstate today's SPXW ATM costs. See C1 and A1.
```

```
Layer: 5
Method name: Converting an option spread into basis points of delta exposure
Source: Fu et al. (2025), Section 5.2, p. 18
Access: full text
What it claims to identify or do: Expresses an option's transaction cost relative to the index exposure it buys.
Exact rule or number: cost_bp = spread_cost_$ / (|delta| × index level) × 10,000. Example from the paper: a 2.8-cent realized spread at index 4,000 and delta 0.5 = 0.14 bp; at delta 0.25 = 0.28 bp.
Market / period / data tested: SPXW, index about 4,000
Inputs needed: spread or cost in $ per unit, option delta, index level
Parameters left open: which spread (quoted, effective, realized)
Reported result: As computed.
How it could be measured with our data: Apply this to every SPY 0DTE quote: half-spread / (|delta| × SPY price). That gives the round-trip cost in bp of underlying move, comparable to the 5-30 bp target moves.
Notes: This formula ignores theta and gamma. The full break-even must add the option's time decay over the hold.
```

```
Layer: 5
Method name: Realized spread (what the counterparty earns after 1 s and 1 min)
Source: Fu et al. (2025), Section 5.1, pp. 3-4 and 17
Access: full text
What it claims to identify or do: Measures adverse selection against customer limit orders.
Exact rule or number: Counterparty revenue 1 s after a filled MTO is about 2.5 cents (early period) and about half that (late). One minute after, it is below 1 cent in the late period. Realized spreads are always below half the quoted spread. For pick-off orders, the largest late-period realized spread is 2.8 cents.
Market / period / data tested: SPXW 0DTE, Jul 2020 - Sep 2023
Inputs needed: trade price, BBO mid 1 s and 1 min later
Parameters left open: horizon
Reported result: Authors' claim, unverified.
How it could be measured with our data: Not directly (no trade prints).
Notes: Market makers earn little per contract, a sign of competitive quoting.
```

```
Layer: 5
Method name: 0DTE option price by moneyness through the day (which tick regime applies)
Source: Fu et al. (2025), Section 2.5 and Figure 2, p. 11
Access: full text
What it claims to identify or do: Shows when near-ATM 0DTE calls drop below $3 (into the $0.05 tick regime).
Exact rule or number: Strikes are $5 apart, about 0.125% of moneyness at index 4,000. In Jan 2023, calls $15-20 OTM (about 0.375-0.5% OTM) are below $3 in the middle of the day; calls just OTM do not fall below $3 until the last hour.
Market / period / data tested: SPXW 0DTE calls, Jan 2023
Inputs needed: minute mids by strike
Parameters left open: none
Reported result: As stated.
How it could be measured with our data: Plot SPY 0DTE mids by moneyness and minute to see premium decay over the day directly.
Notes: This is a direct picture of intraday time decay: the ATM premium only falls below $3 in the final hour.
```

## C. "Risky Intraday Order Flow and Option Liquidity" (2025)

```
Layer: 5
Method name: Effective spread of ATM SPX options by days to expiry
Source: "Risky Intraday Order Flow and Option Liquidity", working paper, 23 May 2025, https://bauer.uh.edu/hdoshi/docs/DPS_May_2025.pdf, Section 4.3 and Table 2 (p. 45-46)
Access: full text
What it claims to identify or do: Measures what investors actually pay to trade ATM SPX options, by maturity bucket.
Exact rule or number: Effective spread = 2 × |ln(trade price) - ln(NBBO mid)|, volume-weighted per day, ATM = |delta| 0.375-0.625. Mean ES, calls / puts: 0DTE 8.7% / 9.5% of mid; 1-6 DTE 6.2% / 6.3%; 7-13 DTE 3.5% / 3.6%; 14-20 DTE 2.8% / 2.9%; 21-27 DTE 2.5% / 2.5%; 42-48 DTE 2.0% / 1.9%. 0DTE sample about 1,040 days.
Market / period / data tested: SPX options, OPRA trades 9:30-16:00, 2004-2021
Inputs needed: trade prices, NBBO mid at trade time
Parameters left open: none
Reported result: Authors' claim, unverified. The spread trends down over the sample.
How it could be measured with our data: Compute the quoted half-spread as a % of mid for SPY 0DTE ATM by minute. We cannot compute an effective spread without trades; quoted / 2 is an upper bound for a market order.
Notes: These are older data (mostly pre-2022, when 0DTE existed only on Mon/Wed/Fri expiries). Source B shows ATM spreads narrowed a lot by 2023.
```

```
Layer: 5
Method name: Spreads widen with intraday order-flow volatility, most for 0DTE
Source: same paper, Table 3 Panel A1, Section 4.3
Access: full text
What it claims to identify or do: Links the daily effective spread to the volatility of 5-minute order imbalances.
Exact rule or number: Coefficient on log(SD of 5-min order flow): 0.020 for 0DTE calls (t = 4.1) and 0.020 for 1-6 DTE (t = 7.3), against 0.001-0.004 for 14-48 DTE. A one-unit rise in log(SD) therefore goes with about +2 percentage points of effective spread at 0DTE. Controls: volume, |order imbalance|, VIX, Greeks, lagged spread, calendar dummies.
Market / period / data tested: SPX ATM options, 2004-2021
Inputs needed: signed 5-min order flow
Parameters left open: interval length (5 min in paper)
Reported result: Authors' claim, unverified.
How it could be measured with our data: Without signed flow, use quote-update intensity or 1-min SPY volatility as a proxy, and test whether SPY 0DTE spreads widen on volatile days.
Notes: Costs rise exactly on the days when large moves happen.
```

```
Layer: 5
Method name: U-shaped intraday spread pattern
Source: same paper, Section 4.4 (citing Cao, Jacobs & Ke 2024), Table 4 (hourly regressions)
Access: full text
What it claims to identify or do: States that option bid-ask spreads widen at the open and at the close.
Exact rule or number: Qualitative: U-shape; the order-flow effect holds in every trading hour. No hour-by-hour spread levels are given in the text read.
Market / period / data tested: SPX options 2004-2021
Inputs needed: hourly effective spreads
Parameters left open: none
Reported result: Authors' claim, unverified.
How it could be measured with our data: Plot the SPY 0DTE half-spread by minute.
Notes: See D1 for the same pattern in 0DTEs specifically.
```

## D. Almeida, Freire & Hizmeri, "0DTE Asset Pricing" (2025)

```
Layer: 5
Method name: Best time window for 0DTE spreads (10:00-14:00)
Source: Almeida, C., Freire, G., Hizmeri, R., "0DTE Asset Pricing", draft 23 May 2025, https://fmai.memberclicks.net/assets/docs/Derivatives2025/Almeida.pdf, Section 3.1 and Figure 3
Access: full text
What it claims to identify or do: Finds the times of day when 0DTE relative spreads are lowest.
Exact rule or number: Relative spread = (ask - bid) / mid. Volume is highest at the open and close, but those are also the times of the widest relative spread. The spread is "relatively stable at its minimum" between 10:00 and 14:00. The figure's levels are not given in the text. Strikes per moneyness bin fall from about 4 at 10:00 to 2 at 14:00.
Market / period / data tested: SPX 0DTE, 6 Jan 2012 - 18 Mar 2025
Inputs needed: intraday quotes
Parameters left open: none
Reported result: Authors' claim, unverified.
How it could be measured with our data: Compute the median SPY 0DTE relative spread per 5-min bucket. Test whether 10:00-14:00 is the minimum and how fast it widens after 14:00 (where relative spreads may rise as premiums shrink).
Notes: An entry window of 10:00-14:00 is consistent with this.
```

```
Layer: 5
Method name: Long-volatility 0DTE (delta-hedged ATM calls, straddles) loses on average
Source: Almeida et al. (2025), Section 4.1 and Figure 6
Access: full text
What it claims to identify or do: Estimates the sign of hold-to-close returns for long ATM 0DTE volatility.
Exact rule or number: All 0DTE strategies tested (ATM delta-hedged call, delta-neutral straddle, simple straddle), entered at 10:00-14:00 and held to close, have negative average returns. Significance is strongest for entries from 12:00 to 14:00. Exact means are not given in the text read (figure only). The annualized 0DTE VRP is up to 4 times that of longer maturities.
Market / period / data tested: SPX 0DTE, 2012-2025
Inputs needed: ATM option prices at entry; settlement
Parameters left open: entry time (10:00 to 14:00 in 30-min steps)
Reported result: Authors' claim, unverified.
How it could be measured with our data: In the 2022-2025 P&L estimate, split long-option P&L into a delta part (direction) and a residual (vol / theta). The residual should be negative on average.
Notes: A directional option buyer pays this premium. Direction must earn more than the vol drag.
```

```
Layer: 5
Method name: Sharpe of selling a delta-hedged ATM 0DTE call, by entry time, before and after bid/ask
Source: Almeida et al. (2025), Table 6 (p. 57)
Access: full text
What it claims to identify or do: Shows how bid/ask execution changes the result of a short-vol 0DTE strategy.
Exact rule or number: Per-trade (not annualized) Sharpe ratio, entries 10:00, 10:30 ... 14:00. Short ATM call delta-hedged before costs: 0.002, -0.016, -0.015, -0.002, 0.003, 0.015, 0.017, 0.016, 0.010. After costs (buy at ask, sell at bid): -0.037, -0.042, -0.039, -0.027, -0.023, -0.011, -0.010, -0.012, -0.033. The authors' stochastic-dominance (SSD) violation strategy after costs: 0.122, 0.115, 0.101, 0.118, 0.117, 0.114, 0.121, 0.159, 0.146.
Market / period / data tested: SPX 0DTE, Jan 2012 - Mar 2025
Inputs needed: ATM call quotes, delta, settlement
Parameters left open: hedge frequency (not specified in the text read)
Reported result: Bid/ask execution turns a zero-edge short-vol strategy negative at every entry time. The SSD strategy stays positive after costs but "mostly stagnates" after 2022. Authors' claim, unverified.
How it could be measured with our data: Repeat the before/after comparison on the SPY 0DTE quotes for the trade types we use.
Notes: The row layout in the extracted text was rebuilt from the PDF. Check against the PDF before quoting.
```

```
Layer: 5
Method name: Structural break at daily expiries (May 2022)
Source: Almeida et al. (2025), abstract, Sections 4.3 and 5.1
Access: full text
What it claims to identify or do: Tests whether 0DTE mispricing profits survive after daily SPX expiries began.
Exact rule or number: Profitable before 2022; dissipates after daily availability of 0DTEs (May 2022). The text read gives no numbers after 2022.
Market / period / data tested: SPX 0DTE 2012-2025
Inputs needed: date split at May 2022
Parameters left open: none
Reported result: Authors' claim, unverified.
How it could be measured with our data: Treat 2022-2025 as the relevant regime. Do not calibrate option edges on pre-2022 data.
Notes: Consistent with Source A's 2022 break table and Source B's narrowing spreads.
```

## E. Bryzgalova, Pavlova & Sikorskaya (JF 2023)

```
Layer: 5
Method name: Retail spreads in ultra-short-term options
Source: Bryzgalova, S., Pavlova, A., Sikorskaya, T., "Retail Trading in Options and the Rise of the Big Three Wholesalers", Journal of Finance 78(6), 3465-3514, 2023, https://lbsresearch.london.edu/id/eprint/2827/, Introduction pp. 4-5 and Section I.D
Access: full text
What it claims to identify or do: Measures the costs retail traders pay in options with less than a week to expiry.
Exact rule or number: Quoted spread 12.6% of mid; effective spread 6.6% (price improvement of about half). Slightly OTM options: quoted 29%. "Micro" trades up to $250: quoted 23.5%. For comparison (cited): S&P 500 stock-option quoted spread 17.2% (Muravyev & Pearson 2020); S&P 500 stocks 3.55 bp (Hagströmer 2021). 50% of retail trades are in options with less than a week to expiry.
Market / period / data tested: US equity options (mostly single-stock; not 0DTE index), Nov 2019 - Jun 2021, OPRA with SLIM retail flag
Inputs needed: trade prices, NBBO
Parameters left open: none
Reported result: Authors' claim, unverified.
How it could be measured with our data: Compute the SPY 0DTE quoted spread as a % of mid by moneyness. Expect the OTM spread % to be much higher than ATM.
Notes: Option costs are about three orders of magnitude larger than stock costs in % terms. Single-stock scope; SPY options are far more liquid.
```

```
Layer: 5
Method name: Retail losses come mostly from indirect costs; long short-dated options lose even gross
Source: Bryzgalova et al. (2023), Introduction p. 5 and Section II, Table VI
Access: full text
What it claims to identify or do: Splits retail option P&L into gross performance and costs.
Exact rule or number: Nov 2019 - Jun 2021: aggregate retail loss $2.1 bn at a 10-day holding horizon. Indirect costs (trade price vs mid) $6.4 bn, against about $0.9 bn in commissions. The buy portfolio loses on average even gross (theta); the sell portfolio is positive gross and net, but not significant except intraday.
Market / period / data tested: US equity options, retail (SLIM) trades
Inputs needed: trade price, later mids at 1, 2, 5, 10 days and expiry
Parameters left open: holding horizon
Reported result: Authors' claim, unverified.
How it could be measured with our data: In our 0DTE P&L, report gross (mid to mid) and net (ask in, bid out) separately. Most of the gap is spread, not commission.
Notes: Zero commission does not mean low cost.
```

```
Layer: 5
Method name: Embedded leverage of weekly options
Source: Bryzgalova et al. (2023), Introduction p. 4 (Table IA.IV in the Internet Appendix)
Access: full text (main text; appendix not read)
What it claims to identify or do: Measures how much underlying exposure per dollar of premium weekly options give.
Exact rule or number: Embedded leverage often exceeds 50.
Market / period / data tested: US equity weekly options, 2019-2021
Inputs needed: delta, option price, underlying price (leverage = |delta| × S / option price)
Parameters left open: none
Reported result: Authors' claim, unverified.
How it could be measured with our data: Compute |delta| × SPY / mid for SPY 0DTE by minute. It explodes late in the day.
Notes: High leverage also magnifies the % spread cost on the premium.
```

## F. Beckmeyer, Branger & Gayda (2023), abstract only

```
Layer: 5
Method name: Retail 0DTE effective spreads and losses
Source: Beckmeyer, H., Branger, N., Gayda, L., "Retail Traders Love 0DTE Options... But Should They?", SSRN 4404704, 30 Mar 2023; numbers as reported by L. Swedroe, WealthManagement.com, 23 May 2023
Access: abstract only (SSRN blocked; numbers via a secondary summary)
What it claims to identify or do: Measures retail costs and losses in SPX 0DTE options.
Exact rule or number: Effective spread, retail vs non-retail: calls 6.1% vs 13.1%, puts 4.9% vs 10.1%. Retail losses: more than $70 m total; $184k per day on average; $358k per day after 16 May 2022. About 60% of daily losses are attributed to transaction costs. Retail order sizes: 72.2% one contract, 25.2% 2-5 contracts, 2.6% 6-10.
Market / period / data tested: SPX 0DTE, Jan 2021 - Feb 2023 (summary)
Inputs needed: trade-level data with retail identification
Parameters left open: not specified
Reported result: Authors' claim, unverified.
How it could be measured with our data: Not directly. Use as a prior: cost alone can turn a small directional edge negative.
Notes: Source B (SEC) argues that this paper's trade/quote timestamps are out of order, so trades are compared with the quote that came after them. That would bias effective-spread estimates. Treat these numbers with care.
```

```
Layer: 5
Method name: Spreads widen into expiry, retail still trades the last hour
Source: Beckmeyer et al. (2023), per Swedroe summary
Access: abstract only
What it claims to identify or do: Describes how 0DTE spreads behave near the close.
Exact rule or number: Spreads widen as expiration approaches; retail keeps trading with less than one hour left. No levels are given in the summary.
Market / period / data tested: SPX 0DTE 2021-2023
Inputs needed: minute spreads
Parameters left open: not specified
Reported result: Authors' claim, unverified.
How it could be measured with our data: SPY 0DTE half-spread in % of mid, 15:00-16:00 against 10:00-14:00.
Notes: Consistent with D1.
```

## G. Muravyev & Ni (JFE 2020), abstract only

```
Layer: 5
Method name: Delta-hedged option returns: intraday positive, overnight negative
Source: Muravyev, D., Ni, X., "Why Do Option Returns Change Sign from Day to Night?", Journal of Financial Economics 136(1), 219-238, 2020, DOI 10.1016/j.jfineco.2018.12.006, https://ideas.repec.org/a/eee/jfinec/v136y2020i1p219-238.html
Access: abstract only
What it claims to identify or do: Splits delta-hedged S&P 500 index option returns into open-to-close and close-to-open parts.
Exact rule or number: Average delta-hedged return -0.7% per day; overnight (close to open) -1% per day; intraday (open to close) +0.3% per day. Similar across maturity, moneyness and equity options.
Market / period / data tested: S&P 500 index options and equity options; period not specified in the abstract
Inputs needed: option mids at open and close, deltas
Parameters left open: not specified
Reported result: Authors' claim, unverified. Explanation offered: option prices fail to reflect that volatility is much higher intraday than overnight.
How it could be measured with our data: Not testable for 0DTE (no overnight leg). For a 1DTE or longer alternative, compare intraday-only holding against holding overnight.
Notes: Holding options intraday has historically not been penalized in delta-hedged terms; the cost is concentrated overnight. Measured on mids, so it says nothing about spread costs. Source D finds negative returns for 0DTE long volatility from 10:00 to close, so the two results do not transfer directly.
```

## H. Muravyev & Pearson (RFS 2020), abstract only

```
Layer: 5
Method name: Timing executions cuts effective option spreads
Source: Muravyev, D., Pearson, N.D., "Options Trading Costs Are Lower than You Think", Review of Financial Studies 33(11), 4973-5014, 2020, DOI 10.1093/rfs/hhaa010, https://ideas.repec.org/a/oup/rfinst/v33y2020i11p4973-5014..html
Access: abstract only
What it claims to identify or do: Shows that traders who buy when fair value is near the ask (and sell near the bid) pay much less than the conventional spread.
Exact rule or number: For timing traders, effective spreads are below 40% of conventional measures. The overall average effective spread is about one-quarter smaller than conventional estimates.
Market / period / data tested: US equity options (period not specified in the abstract)
Inputs needed: high-frequency underlying price, option fair-value model, quotes
Parameters left open: fair-value model
Reported result: Authors' claim, unverified.
How it could be measured with our data: With SPY 1-min prices and SPY 0DTE quotes, compute the "fair" option value from the latest SPY price and test how often the quote lags. Do the bid or ask sit away from fair value after SPY moves?
Notes: Relevant because our trades are triggered by underlying moves, which is exactly when quotes may lag.
```

## I. Bandi, Fusari & Renò (2023), abstract only

```
Layer: 5
Method name: 0DTE pricing formula with jumps; hedging P&L
Source: Bandi, F.M., Fusari, N., Renò, R., "0DTE Option Pricing", SSRN 4503344, 2023 (abstract as listed in Fusari's CV and conference pages)
Access: abstract only
What it claims to identify or do: Proposes a pricing formula that fits the 0DTE implied-volatility surface, including OTM strikes. Estimates 0DTE return and variance risk premia through jumps in the underlying.
Exact rule or number: Not specified in the abstract.
Market / period / data tested: intraday SPX 0DTE option data, Jan 2014 - May 2023
Inputs needed: intraday option surface, underlying
Parameters left open: not specified
Reported result: "Superior pricing" and better hedging P&L than existing strategies (authors' claim, unverified).
How it could be measured with our data: Not without the paper.
Notes: Listed for completeness. No usable number.
```

## J. Dim, Eraker & Vilkov (2024), abstract only

```
Layer: 5
Method name: 0DTE gamma does not amplify index moves
Source: Dim, C., Eraker, B., Vilkov, G., "0DTEs: Trading, Gamma Risk and Volatility Propagation", SSRN 4692190, 2024; seminar abstract, Oxford Mathematical Finance, 11 Apr 2024, https://www.maths.ox.ac.uk/node/67396
Access: abstract only
What it claims to identify or do: Tests whether 0DTE dealer gamma or volume shocks amplify S&P 500 moves.
Exact rule or number: No numbers in the abstract. High 0DTE open-interest gamma does not propagate volatility; intraday 0DTE volume shocks do not amplify recent index returns. The markets have become more integrated over time.
Market / period / data tested: SPX 0DTE and S&P 500 (period not specified in the abstract)
Inputs needed: 0DTE open interest by strike, volume, index returns
Parameters left open: not specified
Reported result: Authors' claim, unverified.
How it could be measured with our data: Not needed for instrument choice.
Notes: Relevant only as a warning not to build a "gamma squeeze" timing rule into the trade plan without our own evidence.
```

## K. Cboe research notes (Mandy Xu, 2023 and 2025)

```
Layer: 5
Method name: SPX 0DTE volume share and market-maker net position
Source: Xu, M. (Cboe), "Volatility Insights: Much Ado About 0DTEs - Evaluating the Market Impact of SPX 0DTE Options", 8 Sep 2023, https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options
Access: full text
What it claims to identify or do: Sizes 0DTE volume and the hedging flow market makers need.
Exact rule or number: 0DTE share of SPX volume: about 5% (2016), over 40% after Tue/Thu expiries, about 50% in Aug 2023. 2023 average: about 1.23 m contracts per day (about $500 bn notional). Example (15 Aug 2023, 4440 put): 52k bought against 55k sold, so market makers were net short about 3k contracts (3% of gross). Hedging flow: 0.04-0.17% of daily S&P futures liquidity on average (whiskers 1.3-1.9%). 98% of SPX 0DTE volume is electronic.
Market / period / data tested: SPX 0DTE 2016 - Aug 2023 (Cboe data)
Inputs needed: not applicable
Parameters left open: none
Reported result: Exchange's own analysis (interested party), unverified.
How it could be measured with our data: Not needed.
Notes: The exchange has a stake in how 0DTEs are perceived.
```

```
Layer: 5
Method name: Retail share and structure mix in SPX 0DTE (2025)
Source: Xu, M. (Cboe), "0DTEs Decoded: Positioning, Trends, and Market Impact", 2 May 2025, https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact
Access: full text
What it claims to identify or do: Updates 0DTE volume, retail share and strategy mix.
Exact rule or number: Almost 2 m SPX 0DTE contracts per day. Retail share about 50-60% (fell from 57% to 47% in the early-April 2025 volatility spike, then rebounded to 60%). Over 95% of 0DTE trades are limited-risk (long options or spreads); 4% are naked short. Net market-maker gamma hedging is at most 0.2% of SPX daily liquidity.
Market / period / data tested: SPX 0DTE to Apr 2025
Inputs needed: not applicable
Parameters left open: none
Reported result: Exchange's own analysis, unverified.
How it could be measured with our data: Not needed.
Notes: Retail share drops in stress, which may be when spreads widen (see C2).
```

```
Layer: 5
Method name: Close-to-close vs intraday realized volatility gap
Source: Xu (2023), same note
Access: full text
What it claims to identify or do: Compares close-to-close and intraday realized volatility.
Exact rule or number: YTD 2023 average gap between close-to-close and intraday realized volatility = 2.7 vol points, equal to the 10-year average.
Market / period / data tested: S&P 500, 2013-2023
Inputs needed: daily and intraday returns
Parameters left open: sampling frequency (not specified)
Reported result: Exchange's own analysis, unverified.
How it could be measured with our data: SPY 1-minute 2016-2023: realized volatility from 1-min returns against close-to-close, by year.
Notes: Feeds the option-decay side: implied volatility for the remaining day is priced against intraday realized volatility.
```

## L. Contract facts: XSP vs SPY options, and MES

```
Layer: 5
Method name: XSP vs SPY option contract differences
Source: Cboe, "Why Trade XSP vs. SPY? A Breakdown of the Benefits", 1 Jun 2023, https://www.cboe.com/insights/posts/why-trade-xsp-vs-spy-a-breakdown-of-the-benefits
Access: full text
What it claims to identify or do: Lists structural differences between Mini-SPX (XSP) and SPY options.
Exact rule or number: XSP = 1/10 of SPX notional (similar notional to SPY); cash-settled, European, PM-settled; weekly expiries; global trading hours (SPX/SPXW/XSP 8:15 pm - 9:15 am ET) and curb session 4:15-5:00 pm ET. SPY options: physically settled into SPY shares, American (early assignment possible), regular hours only. Tax: index options may qualify for Section 1256 (60% long-term / 40% short-term); SPY options held under 1 year are taxed short-term. No spread or fee numbers.
Market / period / data tested: product rules (2023)
Inputs needed: not applicable
Parameters left open: none
Reported result: Exchange marketing material; tax treatment needs a tax adviser and depends on jurisdiction (not checked for the owner's country).
How it could be measured with our data: Not applicable. Compare SPY vs XSP 0DTE spreads only if XSP quotes are obtained.
Notes: Physical settlement and early assignment matter for SPY short legs held to the close; XSP and SPX avoid both.
```

```
Layer: 5
Method name: MES / ES minimum tick
Source: CME Group, Micro E-mini S&P 500 contract specifications (cmegroup.com; read via search excerpt)
Access: excerpt only
What it claims to identify or do: Sets the minimum price increment of the micro and standard S&P futures.
Exact rule or number: MES = $5 × S&P 500 index; minimum tick 0.25 index points = $1.25 per contract. ES is $50 × index, so a 0.25-point tick = $12.50 (standard spec). Trades nearly 23 hours a day. Derived by us: at index 5,000, one tick = 0.25 / 5,000 = 0.5 bp of notional.
Market / period / data tested: contract spec
Inputs needed: index level
Parameters left open: none
Reported result: Exchange specification.
How it could be measured with our data: We have no MES quotes. If MES trades at a 1-tick spread (not verified), a round trip costs 1 tick = 0.5 bp at index 5,000 before commissions.
Notes: A third-party blog claims MES is almost always 1 tick wide during regular hours. It was not verified and is not used here.
```

## M. CME, "The Big Picture: A Cost Comparison of Futures and ETFs" (2016), excerpt only

```
Layer: 5
Method name: Spread-crossing cost assumption, ES vs SPY
Source: CME Group, "The Big Picture: A Cost Comparison of Futures and ETFs - For the Active Individual Trader" (2016 edition), https://www.cmegroup.com/trading/equity-index/files/report-the-big-picture-for-the-active-individual-trader.pdf
Access: excerpt only (the page timed out; assumption text read from the report's quoted passage)
What it claims to identify or do: Compares the cost of holding S&P exposure through ES futures and through SPY, VOO and IVV.
Exact rule or number: Bid-ask cost = one tick: ES 1.25 bp, SPY 0.5 bp (index level at the time of the report, around 2,000). Market impact beyond the spread assumed minimal. Holding costs: ETF management fee against futures roll financing. The fully funded 12-month comparison favoured ETFs by 10.2-13.7 bp, falling to 0.2-3.7 bp with a 10 bp lower futures funding rate.
Market / period / data tested: ES, SPY, IVV, VOO, around 2015-2016
Inputs needed: tick size, price, funding rate
Parameters left open: funding spread (LIBOR-based then; now outdated)
Reported result: Exchange's own analysis (interested party), unverified.
How it could be measured with our data: SPY 1-minute bars give no quotes. Derived by us: SPY's $0.01 tick at a $500 price = 0.2 bp; ES's 0.25 point at 5,000 = 0.5 bp. The tick share of price has changed with the index level since 2016.
Notes: For a 15-90 minute hold, holding costs (fees, financing) are negligible; only spread and commission count.
```

## N. Dalvi & LaFond (NYU Stern thesis, 2026)

```
Layer: 5
Method name: SPY daily-expiry calendar (when SPY 0DTE exists)
Source: Dalvi, S., LaFond, H., "Effects of Weekly Option Introduction on Market Participant Behavior and Volatility Expectations", NYU Stern Glucksman Institute, 21 May 2026, https://www.stern.nyu.edu/sites/default/files/2026-06/Glucksman_SiddheshDalvi_HenryLaFond.pdf, Exhibit 1
Access: full text
What it claims to identify or do: Dates the introduction of each weekday SPY expiry.
Exact rule or number: SPY weekly expiries were introduced on: Friday 11 Jun 2010; Wednesday 30 Aug 2016; Monday 16 Feb 2018; Tuesday 14 Nov 2022; Thursday 16 Nov 2022. A SPY 0DTE therefore exists every trading day only from 16 Nov 2022. (SPXW: Tuesday 18 Apr 2022 and Thursday 11 May 2022 per Source B.)
Market / period / data tested: SPY, IWM, QQQ options calendars
Inputs needed: not applicable
Parameters left open: none
Reported result: As stated (student thesis; dates not checked against Cboe circulars).
How it could be measured with our data: Restrict the SPY 0DTE P&L estimate for 2022 to days when a same-day SPY expiry existed. Before 16 Nov 2022, Tuesdays and Thursdays had no SPY 0DTE.
Notes: Important for the 2022-2025 estimated P&L sample.
```

---

## Rule of thumb for choosing the instrument (only from the numbers above)

1. **Cost of one SPX 0DTE option leg is several bp of index in older data, under 1 bp at ATM in recent data.**
   - Vilkov (A, panel 2016-2024): mean half-spread 2.2 bp of spot per leg, plus a 0.5 bp fee.
   - The SPX ATM effective spread was 8.7-9.5% of the option price in 2004-2021 (C).
   - By July 2023, the SPXW ATM spread was 1 tick 64.7% of the time and 2 ticks 35.3% (B).
   - With B's conversion, a 2-tick spread crossed at $0.05 on a delta-0.5 option at index 4,000 = 0.05 / 2,000 = 0.25 bp per side (derived by us).
   - Conclusion: older papers overstate today's ATM cost. Measure our own SPY 0DTE spread before deciding.
2. **Cost of the futures and shares.**
   - MES / ES minimum tick: 0.25 points = 0.5 bp at index 5,000 (L, derived).
   - SPY tick $0.01: 0.2 bp at $500 (M, derived).
   - CME's 2016 assumption: ES 1.25 bp and SPY 0.5 bp per spread crossing (M).
   - For a 15-90 minute hold, holding costs are negligible next to the spread (M).
3. **Options add time decay.** Every 0DTE long-volatility structure from 10:00 to the close loses money on average (D). The VRP from 10:00 is a median 0.11 bp of spot (A), small for the seller but a cost for the buyer. Muravyev & Ni (G) find positive intraday delta-hedged returns of +0.3% per day for longer-dated index options. So for a buyer the drag is clearest in 0DTEs, not in longer expiries held intraday (abstract-level evidence only).
4. **At bid/ask, gross edges of 1-2 bp per day vanish.**
   - Vilkov's best structures earn +1.6 to +2.5 bp of spot per day at mid. After costs they net -1.4 to +0.24 bp (A).
   - Out-of-sample rules with 65-69% hit rates net -4.3 to +0.22 bp (A).
   - Almeida's short delta-hedged call turns from about zero to negative at every entry time from 10:00 to 14:00 (D).
   - Conclusion: an option trade needs a gross edge well above about 2-4 bp of underlying move to survive, before decay.
5. **Order type: post first.** Posting at the mid and crossing after 1 s halves the expected cost: $0.021-0.028 against $0.05 at a 2-tick spread (B). Timing executions against quote lag can cut effective spreads to under 40% of the quoted spread (H).
6. **Time of day.**
   - Option relative spreads are lowest and stable from 10:00 to 14:00; they are widest at the open and close (D, C).
   - Spreads widen on volatile-order-flow days, by about 2 percentage points per unit of log order-flow volatility at 0DTE (C).
   - Late in the day, wider 0DTE spreads appear (B, F).
   - Conclusion: avoid opening or closing 0DTE positions in the first 30 minutes and after 14:00 unless the edge is larger.
7. **Tail and frequency.** Held-to-expiry structures lose on 49-70% of days. The worst day is -1 to -2.8% of spot (A). Retail losses are mostly cost: indirect costs were $6.4 bn against $0.9 bn in commissions (E), and about 60% of losses in Beckmeyer et al. (F, abstract only).
8. **Choosing between products.**
   - SPY options are American and physically settled; XSP and SPX are European, cash-settled and Section 1256-eligible (L). This favours XSP / SPX for legs held to the close.
   - A SPY 0DTE exists every day only from 16 Nov 2022 (N); SPXW from 11 May 2022 (B).
   - On these numbers, for a 5-30 bp move over 15-90 minutes: MES or SPY shares cost about 0.2-0.5 bp per crossing with no decay. A 0DTE option costs that plus its spread converted by delta, plus the remaining-day volatility premium. The option only wins when the move is large relative to its premium. That ratio is the first thing to measure on our SPY 0DTE bid/ask data (Nov 2025 - Jul 2026).
