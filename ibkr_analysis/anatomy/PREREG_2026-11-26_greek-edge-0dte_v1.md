# Full Greek check for an edge, mainly same-day (0DTE) options (pre-registered)

Filed 2026-11-26 08:25 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "I want a full greek check not just delta, also theta,
gamma, all those things, to see if we could obtain edge, especially 0DTE". Research, not advice.

## The question, in Greek terms
A same-day option's value changes through delta (direction), gamma (how much SPY actually moves), theta (the time decay the market
charges for that movement, set by implied volatility) and vega (implied volatility changing). Earlier tests read direction, or bought
and sold whole structures. **None isolated the gamma-against-theta race: is the same-day option, on some days and at some times,
priced below (or above) the movement that follows?** Removing direction (delta-hedging) measures exactly that.

**Known before (disclosed):** long ATM same-day straddles held to the close lost at every hour (price map, 2016-23); the straddle was
priced above the move in 7 of 8 years; a "cheap / dear" filter (recent realised volatility against VIX) separated nothing (row 58,
closed); short butterflies are about zero at mid and negative crossed. The Greek reading itself is new.

## Part 1: 0DTE, SPY same-day quotes 2016-2023 (`opra_0dte`), SPY 1-minute panel
**Each expiry day, at decision stamps t = 10:00, 12:00, 14:00, 15:00:** K = the $1 strike nearest SPY (close of the minute before t).
- **Implied volatility** from the ATM straddle's middle price (Black-Scholes, rate 0, time = trading minutes left to 16:00 / (252 x 390)).
  From it: the straddle's delta, gamma, theta, vega.
- **Y1, the Greek edge (measurement):** the straddle bought at its middle price at t, delta-hedged every minute with SPY at the entry
  volatility, valued at the 15:55 middle price; as % of the entry price. Positive = movement beat the decay (long gamma wins).
  Also reported: realised gamma gain (sum of 1/2 gamma x move squared) against theta paid, per day.
- **Y2 (implementable, long):** the straddle bought at the asks at t + 1 minute, sold at the 15:55 bids, $0.007 a share per leg each way,
  NOT hedged (the owner's account cannot short shares).
- **Y3 (implementable, short, defined risk):** the $2 iron butterfly at the same strike sold at t + 1 (bids / asks crossed), bought back at
  15:55, 4 legs each way; return on risk ($2 less the credit).

**Features known at t (fixed list):** IV; IV / prior VIX close; IV / prior VIX9D close; IV / realised volatility of the last 30 minutes;
IV / realised volatility since the open; IV / realised volatility of the previous session; skew = (IV of the K-2 put - IV of the K+2 call)
/ IV; SPY's move since the open / the move the open's straddle implied; the change in IV since 09:45 (vega move); the prior day's dealer
gamma estimate (SqueezeMetrics GEX, z-score over 252 days); the prior day's VIX change; Fed decision day; Monday; Friday; the stamp.

**Model (fixed):** ridge regression of Y1 on the standardised features, all four stamps pooled, fitted on **2016-2019**; penalty chosen
by 5-fold time-ordered validation inside 2016-2019. (Fitting details fixed at 08:27, still before any result: ratio features enter as
logs, clipped at their 2016-19 1st / 99th percentiles; Y1 is clipped at its 2016-19 1st / 99th percentiles for the FIT only, never for
reading results.) Read on **2020-2023** (option prices of those years were used before, but never for
this question). Reported beside it, no verdict: the IV / realised and skew quintile tables on 2016-2019.

**Reading (fixed), on 2020-2023 only:**
- **Is there a Greek edge at all?** Mean Y1 overall and by stamp (the variance premium), AUC of the model for the sign of Y1.
- **LONG LEAD** only if, on the days in the TOP fifth of the model's score: Y2 (unhedged, crossed) mean > 0 with a one-sided 95% day
  bootstrap bound > 0, > 0 in both 2020-21 and 2022-23, > 0 without the 2 best days.
- **SHORT LEAD** only if, on the BOTTOM fifth: Y3 (iron butterfly, crossed) passes the same four tests.
- Either lead earns forward paper only. A delta-hedged result that is positive but not tradable without margin is reported as such.

## Part 2: multi-day (dip-buy calls), the other Greeks in choosing the contract
Same 98 v2.0 real-quote trades and pricing as `PREREG_2026-11-26_greek-selection_v1.md` (BASE = today's contracts). Candidate calls:
delta 0.20-0.60, 7-45 days. Four cells:
- **G1 most gamma per theta** (max gamma / |theta|: the most convexity per dollar of decay).
- **G2 least vega per delta** (least exposed to the volatility drop after a dip, per unit of direction).
- **G3 cheapest volatility:** the call with the lowest implied volatility in that set.
- **G4 cheapest expiry:** delta nearest today's contract's delta, on the expiry (7-45 days) whose implied volatility is lowest.
Same reading as the delta test: a cell BEATS today's contracts only if the paired difference is > 0 with a 98.75% bound > 0, > 0 in both
halves (2014-19, 2020-25), and > 0 without the 2 best.

## Count of tries
Part 1: one model, two leads (long, short). Part 2: 4 cells. All reported.

---

## PART 2 RESULT (26 Nov 2026 08:27 AEST, clock-read; `greek_selection_v2.py` -> `optB_out_v1\greek_selection\greek_selection_v2.log`): NONE BEATS TODAY'S CONTRACTS
BASE reproduces as before: 98 trades, +28.5% a trade, mean / sd 0.30.

| Cell | Return | Winners | mean / sd | Delta | Days | Vega (% of price per vol point) | vs BASE | Triggers A / B / C |
|---|---|---|---|---|---|---|---|---|
| BASE | +28.5% | 65% | 0.30 | 0.49 (A 0.26, B 0.15) | 8 | 8.4% | - | +46.6 / +45.1 / +13.8 |
| G1 most gamma per theta | +22.4% | 63% | 0.27 | 0.21 | 22 | 19.8% | -6.1 (bound -18.3) | +55.3 / +32.3 / +5.7 |
| G2 least vega per delta | +22.7% | 68% | 0.33 | 0.58 | 7 | 4.9% | -5.8 | +42.2 / +27.1 / +13.5 |
| G3 cheapest implied volatility | +23.1% | 66% | 0.28 | 0.21 | 25 | 18.3% | -5.4 | +55.9 / +32.0 / +6.9 |
| G4 same delta, cheapest-volatility expiry | +20.6% | 67% | 0.32 | 0.49 | 22 | 9.2% | -7.8 | +43.0 / +32.1 / +7.0 |

- No cell beats BASE in either half. G4 is "steadier" by the fixed definition (mean / sd 0.082 / 0.516 against 0.079 / 0.468) but
  earns 7.8 points less: a small trade of return for steadiness, no edge.
- Fear trades (A) did a little better with a far out-of-the-money 3-week call (G1 / G3: +55% against +47%), on 19 trades; ordinary dips
  (C) did much worse with it. Not a finding on its own (one trigger, not pre-set).
- **Reading:** across delta, gamma per theta, vega per delta and implied volatility, today's contracts are as good as anything the
  Greeks pick. The contract choice is not where an edge is hiding.

---

## PART 1 RESULT (26 Nov 2026 08:29 AEST, clock-read; `greek_edge_0dte_v1.py`, `greek_edge_0dte_model_v1.py` -> `optB_out_v1\greek_edge\`): A REAL GREEK EDGE EXISTS, ON THE SELLING SIDE, AND NO DEFINED-RISK FORM KEEPS IT
4,792 decision rows on 1,198 expiry days (fit 2016-19: 1,884; read 2020-23: 2,908).

**1. The gamma-against-theta race (delta-hedged ATM straddle held to 15:55, at the middle price):**

| Stamp | 2016-19 | 2020-23 | Days the movement beat the decay |
|---|---|---|---|
| 10:00 | -6.2% | -9.4% | 31% / 26% |
| 12:00 | -7.9% | -8.7% | 25% / 26% |
| 14:00 | -7.7% | -8.8% | 26% / 23% |
| 15:00 | -5.9% | -8.0% | 23% / 22% |
- **Same-day options are systematically priced above the movement that follows**, at every hour, in both periods, on about three days
  in four. This is the variance premium: the buyer of gamma pays 6-9% of the straddle's price more than SPY's movement returns.
  It is the one consistent Greek edge in the data, and it belongs to the SELLER.
- (The "movement earned / decay paid" split printed in the log was computed wrongly - the decay term is not the true theta - and is not used.)

**2. Can a model find days or hours where it is absent or larger?** Ridge model on 17 Greek / state features (fit 2016-19), read on 2020-23:
AUC 0.564 for the sign (the owner's bar is 0.60). It ranks in the right order (hedged result by score fifth: -11.9, -10.8, -8.5, -7.0, -5.3%),
but even the best fifth is negative: there are no days where buying same-day gamma is cheap. Strongest inputs: implied volatility above the
last 30 minutes' realised volatility (worse for the buyer), Fridays and Mondays (worse), a rise in implied volatility since 09:45 (better),
high dealer gamma (worse for the buyer; dealers dampen the moves).

**3. The tradable forms, crossed:**
| | 2016-19 | 2020-23 | Top fifth of the score (LONG test) | Bottom fifth (SHORT test) |
|---|---|---|---|---|
| Long straddle, unhedged (Y2) | -19.6% | -11.5% | -8.3% (bound -13.3) | |
| Short $2 iron butterfly, on risk (Y3) | -7.8% | -18.6% | | -15.0% (bound -20.3) |
- **LONG LEAD: no. SHORT LEAD: no.** The butterfly's wings and four crossings each way cost more than the 6-9% premium the seller earns.
- The only form that would keep the premium is selling the straddle and hedging its direction with SPY shares. That needs margin
  (naked short options, short shares), which the owner's account rules exclude. Reported, not tested.

**Reading.** The full Greek check finds one real edge in same-day options: implied volatility is too high, almost always. It is the
reason every long same-day structure in this project lost. It cannot be collected with long options or the defined-risk spreads tested.
