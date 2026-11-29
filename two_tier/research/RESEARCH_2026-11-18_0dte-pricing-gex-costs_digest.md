# Deep Research report (owner, 18 Nov 2026): 0DTE pricing, gamma exposure, one-contract costs from Australia. Digest and claim status

The owner pasted the full report into the session on 18 Nov 2026 (it is in the session transcript; this file is my digest, not the original).
Most of its evidence is on SPX / SPXW index options, not SPY. Several items are dated after my own knowledge (mid-2026 onward) and are
marked UNVERIFIED BY ME: treat them as leads, not facts.

## Claims, and how they stand against our own data (D:\0dte\two_tier\ml)

| # | Claim in the report | Source it cites | Status against our data |
|---|---|---|---|
| 1 | 0DTE buyers lose on average before costs (calls, puts, straddles) | Almeida, Freire, Hizmeri (working paper, SPX 2012-2025) | CONSISTENT. Our frictionless blind buy on SPY: -0.6% to -3.8% per 45 minutes by year and side |
| 2 | The size of the move (volatility premium) is predictable (R2 21-35%); direction is not (R2 1.6-2.5%) | Bandi, Fusari, Reno (J. Finance, forthcoming) | CONSISTENT. Our rank skill: straddle result +0.19 to +0.23; direction +0.03 |
| 3 | A mispricing rule was very profitable before May 2022 and its profit "dissipated" once expiries became daily | Almeida et al. | CONSISTENT for single options. Across 72 models, buy-top-2%: +$7.66 a trade before 16 May 2022, -$6.96 after (scored_batch1). Closest variant: +$32 (n 50) before, +$6 (n 62, t 0.65) after |
| 4 | After a spread-cost bug fix (Aug 2026), no tested 0DTE strategy keeps a positive net Sharpe | Vilkov repo notice | UNVERIFIED BY ME (after my knowledge). Our own search agrees in substance: 0 of 3,418 variants clear the bar |
| 5 | Retail lost >$125M net on SPX 0DTE; single-leg debit trades worst; vertical spreads had positive median returns | Beckmeyer, Branger, Gayda (working paper) | NOT TESTED YET. Debit spreads are a testable arm from our data (wing prices are in ml_2018_2023) |
| 6 | Dealer gamma from pre-existing ("stale") open interest matters far more than same-day positions (25 bp vs 3 bp); positive gamma lowers realised volatility | Adams, Dim, Eraker et al. (working paper) | SUPPORTS our open-interest gamma inputs (build_gex.py). Effect on our models: third server batch |
| 7 | No academic validation of vendor "call wall / put wall / gamma flip" levels | Report's survey | Our level-break inputs are therefore an untested idea; the batch decides |
| 8 | One-lot midpoint limit orders fill within 1 s about 60% of the time on SPXW and halve the effective spread | SEC DERA (Fu, Li, Musto, Pearson) | DOES NOT CARRY OVER DIRECTLY: SPXW ticks are 5-10 cents, SPY is 1 cent. Our SPY trades print 48% at the ask, 46% at the bid, 6% between (hf_calibrate.log). A passive-entry test on our bars is possible |
| 9 | Australian broker costs for one $1.00 SPY contract, round trip: about $1.10 (Webull AU, Moomoo AU at $0.50/contract), about $2.12 ex GST (IBKR AU, $1.00 minimum per order), about $6.10 (Tiger AU) | Broker fee pages and guides | IBKR figure matches Gemini's fee document. The others are UNVERIFIED BY ME; the owner should read the brokers' own pages |
| 10 | tastytrade left the Australian retail market on 12 June 2026 | Broker review, regulator release | UNVERIFIED BY ME |
| 11 | Many brokers require expiring SPY 0DTE positions to be closed by about 15:45 ET | Industry white paper, FINRA note | Our hold-to-close rule exits at 15:50: move it to 15:40 or earlier in any further test |
| 12 | XSP (cash-settled, SPY-sized) has 12-13 cent spreads | Broker note | Would cost far more than SPY's 1 cent; not pursued |
| 13 | Volatility-of-volatility / the curvature of the 0DTE smile predicts the volatility premium | Bandi et al. | TESTABLE: smile skew and curvature can be built from the wing prices we already hold |

## What follows for the project
- The literature and our own results agree: the edge for a buyer of single options was a pre-May-2022 effect. Any buy-side rule must be
  judged on data after 16 May 2022, not on the whole period.
- One exception seen in our own numbers and not in the report: buying the STRADDLE on the top 2% of scores averaged -$9.83 a trade
  before May 2022 and +$7.70 after (18 models, about 39 trades each; small samples, not yet tested for significance).
- New arms suggested by evidence: smile skew / curvature inputs (#13); debit spreads (#5); a passive-entry fill test (#8); lower
  commission (#9, the owner's decision and to be verified on the broker's own pages).
- Report's "could not verify" list is kept in mind: no evidence that event days are cheap for buyers; no SPY-specific fill study; cash-account
  eligibility for spreads unconfirmed.
