# Natenberg, *Option Volatility and Pricing* (2nd ed.): rules for Layers 5, 8 and 6

Source: Sheldon Natenberg, *Option Volatility and Pricing: Advanced Trading Strategies and Techniques*, 2nd ed., McGraw-Hill Education (2015; the PDF title page says 2014). Read from the owner's PDF (842 PDF pages) on 22 Nov 2026 (AEST).

Purpose: exact, computable rules and numbers for the S&P 500 (SPY / SPX) project. Layer 5 covers the trade plan and instrument, Layer 8 managing and exiting option positions, and Layer 6 concrete position-risk rules.

**Notes on reading this file**

- **Page numbers.** The e-book has no printed page numbers. The "print p. ~N" figures are interpolated from the book's own index, which gives print pages; we located 11 indexed terms in the PDF and interpolated between them, so they are accurate to about +/-2 pages. The PDF page is exact.
- **Text only.** Many tables and figures are images and did not come through in text extraction. Entries use only the numbers given in the running text; where a figure or formula was an image, the entry says so ("not legible in extract", "reconstructed").
- **Summaries.** Everything is summarised in our own words. "Author's example" marks the book's numbers. "How it could be measured" is our proposal, not the author's.
- **Not covered.** Chapters 1-2 (financial contracts, forward pricing) were skipped: they hold no rule that changes a decision here. Chapter 15 (option arbitrage) was skimmed for pin and legging risk only. The glossary and appendix were not used.
- **Our horizons.** Moves of 5-30 bp over 15-90 minutes, or over 1-5 days. Where the book speaks in days, the intraday versions (sqrt(minutes / (390 x 252)) and similar) are our extension and are labelled so.

## Index (151 methods)

| # | Method | Layer | Chapter | Page (print, PDF) |
|---|---|---|---|---|
| 1 | [AM vs PM expiration settlement](#m1) | 5 / 8 | 3 | ~27 (PDF 55) |
| 2 | [Automatic exercise threshold and "do not exercise" notice](#m2) | 8 | 3 | ~33 (PDF 64) |
| 3 | [Settlement into cash vs physical underlying](#m3) | 5 / 8 | 3 | ~29-31 (PDF 57-60) |
| 4 | [Margin for limited-risk positions](#m4) | 6 | 3 | ~34 (PDF 65) |
| 5 | [Break-even price at expiration for a single option](#m5) | 5 | 4 | ~46-47 (PDF 82-83) |
| 6 | [Slope method for P&L and break-evens of multi-leg positions](#m6) | 5 | 4 | ~44-50 (PDF 79-88) |
| 7 | [Underlying price input from the hedge side of the bid-ask spread](#m7) | 5 | 5 | ~64-65 (PDF 108-110) |
| 8 | [Time input in hours/minutes near expiration, and loss of model reliability](#m8) | 5 / 8 | 5 | ~64 (PDF 108) |
| 9 | [Square-root-of-time scaling of annual volatility](#m9) | 5 | 6 | ~76-78 (PDF 126-128) |
| 10 | [Normal-distribution move probabilities](#m10) | 5 / 6 | 6 | ~74-76 (PDF 122-126, 153) |
| 11 | [Observed-move consistency test for a volatility estimate](#m11) | 5 / 8 | 6 | ~78-79 (PDF 128-130) |
| 12 | [Implied volatility as the price; buy below expected realized, sell above](#m12) | 5 | 6 | ~86-89 (PDF 139-144) |
| 13 | [Where a volatility change hits hardest](#m13) | 5 | 6 | ~90-93 (PDF 145-150) |
| 14 | [Delta as equivalent underlying position](#m14) | 5 / 6 | 7 | ~101-103 (PDF 161-164) |
| 15 | [Delta approximates probability of finishing in the money; judge payoff, not win rate](#m15) | 5 / 6 | 7, 18 | ~103 (PDF 164) |
| 16 | [Average-delta (delta + gamma/2) value update](#m16) | 5 | 7 | ~105-106 (PDF 167-168) |
| 17 | [Time decay of an at-the-money option accelerates near expiration](#m17) | 5 / 8 | 7, 9 | ~107-108 (PDF 170-171) |
| 18 | [Exit when the edge is gone](#m18) | 8 | 7 | ~116 (PDF 183) |
| 19 | [Delta-neutral hedge and periodic rehedge (dynamic hedging)](#m19) | 5 / 8 | 8 | ~118-123 (PDF 185-193) |
| 20 | [Breakeven realized volatility of a hedged option](#m20) | 5 | 8 | ~128-129 (PDF 200-201) |
| 21 | [Rehedge at fixed intervals or at a delta limit](#m21) | 8 / 6 | 8, 11 | ~125-128 (PDF 195-200) |
| 22 | [Exit on implied-volatility re-rating](#m22) | 8 | 8 | ~129-130 (PDF 201-202) |
| 23 | [Transaction costs set adjustment frequency; retail cannot earn the bid-ask](#m23) | 5 / 6 | 8 | ~125-126 (PDF 195-196, 206) |
| 24 | [Delta drift from volatility and time](#m24) | 5 / 8 | 9 | ~133-138 (PDF 207-216) |
| 25 | [Vega characteristics across strike, volatility and time](#m25) | 5 | 9 | ~144-148 (PDF 223-228) |
| 26 | [Gamma rises for ATM options as time passes or volatility falls](#m26) | 5 / 6 | 9 | ~149-154 (PDF 229-236) |
| 27 | [Lambda (elasticity) = delta x S / option value](#m27) | 5 | 9 | ~154-156 (PDF 237-239) |
| 28 | [Direction-only view -> trade the underlying](#m28) | 5 | 10 | ~159 (PDF 244) |
| 29 | [Leg order and package quotes for spreads](#m29) | 5 | 10, 11 | ~163-164 (PDF 249-250) |
| 30 | [Rank mispricing by implied volatility](#m30) | 5 | 10 | ~164 (PDF 251) |
| 31 | [Position size from breakeven-volatility margin](#m31) | 6 | 10 | ~164-165 (PDF 251-252) |
| 32 | [Diversify outcomes to cut worst-case loss at equal edge](#m32) | 6 | 10 | ~165-166 (PDF 252-253) |
| 33 | [New delta = gamma x price move](#m33) | 8 | 11 | ~207 (PDF 314) |
| 34 | [Contract ratio for delta neutrality](#m34) | 5 | 11 | ~170-172 (PDF 259-261) |
| 35 | [Butterfly value bounds and size vs straddle](#m35) | 5 | 11 | ~174-175 (PDF 264-266) |
| 36 | [Condor bounds and neutral point](#m36) | 5 | 11 | ~176-177 (PDF 267-268) |
| 37 | [Ratio spread, long more options than short (backspread)](#m37) | 5 | 11 | ~179-181 (PDF 271-273) |
| 38 | [Ratio spread, short more options than long (frontspread)](#m38) | 5 / 6 | 11 | ~181-182 (PDF 274-275) |
| 39 | [Christmas tree / ladder](#m39) | 5 | 11 | ~183-185 (PDF 276-280) |
| 40 | [Calendar spread value vs time, price and IV](#m40) | 5 | 11 | ~187-189 (PDF 282-286) |
| 41 | [Calendars around a pending announcement](#m41) | 5 / 8 | 11 | ~188-189 (PDF 285-286) |
| 42 | [Rho and dividend risk of stock-option calendars](#m42) | 5 | 11 | ~194-196 (PDF 294-297) |
| 43 | [Diagonal acts like a calendar when deltas match](#m43) | 5 | 11 | ~196-197 (PDF 297-298) |
| 44 | [Classification of volatility spreads by gamma and vega; risk ranking](#m44) | 5 / 6 | 11 | ~197-199 (PDF 298-301) |
| 45 | [Ignore sunk entry price when managing](#m45) | 8 | 11 | ~199-200 (PDF 302-303) |
| 46 | [Vega sign from IV vs forecast](#m46) | 5 | 11 | ~200-206 (PDF 303-313) |
| 47 | [Calendars from expected IV change](#m47) | 5 | 11 | ~206 (PDF 312-313) |
| 48 | [If you will not adjust, define the exit at entry](#m48) | 8 | 11 | ~208 (PDF 315) |
| 49 | [Naked directional position chosen by implied-volatility level](#m49) | 5 | 12 | ~211 (PDF 320) |
| 50 | [Directional ratio spread and its delta inversion](#m50) | 5 / 8 | 12 | ~212-213 (PDF 321-323) |
| 51 | [Bullish/bearish butterfly or calendar by placing the centre strike away from the market](#m51) | 5 | 12 | ~214-216 (PDF 324-327) |
| 52 | [Vertical spread as the structure whose directional sign never inverts](#m52) | 5 | 12 | ~216-217 (PDF 327-330) |
| 53 | [Choose expiration from the time horizon of the expected move](#m53) | 5 | 12 | ~219 (PDF 332) |
| 54 | [Total directional exposure from spread delta and size; wider strikes give more delta](#m54) | 5 / 6 | 12 | ~219-220 (PDF 333-334) |
| 55 | [Buy the ATM option when IV is low, sell the ATM option when IV is high](#m55) | 5 | 12 | ~221-223 (PDF 335-339) |
| 56 | [Vertical that includes the ITM option profits if the market sits still; vertical of OTM options needs movement](#m56) | 5 | 12 | ~222-223 (PDF 337-338) |
| 57 | [Low-delta far-OTM (or deep-ITM) vertical executed many times](#m57) | 5 | 12 | ~223 (PDF 338-339) |
| 58 | [Location of maximum gamma, vega, theta of a vertical spread](#m58) | 5 / 8 | 12 | ~224 (PDF 340) |
| 59 | [Limited-risk vertical vs open-ended underlying at the same delta](#m59) | 6 | 12 | ~227-228 (PDF 345-346) |
| 60 | [Scale candidate strategies to equal theoretical edge, then compare risks](#m60) | 6 | 13 | ~232-233 (PDF 353-354) |
| 61 | [P&L-vs-price graph to see tail behaviour beyond current Greeks](#m61) | 6 | 13 | ~233-234 (PDF 354-356) |
| 62 | [Breakeven (implied) volatility of the whole spread](#m62) | 5 / 6 | 13 | ~235 (PDF 357) |
| 63 | [Sign of volga decides whether vol changes accelerate losses](#m63) | 6 | 13 | ~236, 237-238 (PDF 358-359, 361-362) |
| 64 | [Avoid strategies where short-run bad luck can end trading](#m64) | 6 | 13 | ~236-237, 246 (PDF 359-360, 375) |
| 65 | [Prefer two-sided spreads when bid-ask and liquidity limit three-sided ones](#m65) | 5 | 13 | ~237 (PDF 360) |
| 66 | [How long a long-gamma position can wait before its edge disappears](#m66) | 8 | 13 | ~230, 239 (PDF 350, 364) |
| 67 | [Straddles/strangles offer the least margin for error](#m67) | 5 | 13 | ~240 (PDF 365) |
| 68 | [Position size proportional to volatility margin for error](#m68) | 6 | 13 | ~240-241 (PDF 365-366) |
| 69 | [Gamma/theta efficiency for same-expiry strategies](#m69) | 5 | 13 | ~246-247 (PDF 375-376) |
| 70 | [Delta adjustment choice and the size-creep trap](#m70) | 8 | 13 | ~247-249 (PDF 376-379) |
| 71 | [Match gamma sign and adjustment frequency to trend-following or contrarian style](#m71) | 8 | 13 | ~249-250 (PDF 379-380) |
| 72 | [Liquidity check: be willing to hold to expiry](#m72) | 5 / 8 | 13 | ~250-251 (PDF 380-382) |
| 73 | [Synthetic relationships to switch calls and puts or find cheaper equivalents](#m73) | 5 / 8 | 14 | ~254-260 (PDF 387-396) |
| 74 | [Parity between call vertical and put vertical on the same strikes](#m74) | 5 | 14 | ~259 (PDF 394) |
| 75 | [Iron butterfly/condor equal width minus regular butterfly/condor](#m75) | 5 | 14 | ~260-262 (PDF 396-398) |
| 76 | [Pin risk at expiration](#m76) | 8 / 6 | 15 | ~273-274 (PDF 411-412) |
| 77 | [Execution (legging) risk of multi-leg trades](#m77) | 5 / 8 | 15 | ~272-273 (PDF 410-411) |
| 78 | [Arbitrage boundaries for American and European options](#m78) | 5 / 8 | 16 | ~289-298 (PDF 428-438) |
| 79 | [Call early-exercise criterion and timing](#m79) | 8 | 16 | ~298-301 (PDF 439-442) |
| 80 | [Put early-exercise criterion and dividend blackout](#m80) | 8 | 16 | ~301-304 (PDF 442-445) |
| 81 | [Exercise today only if one day's gain exceeds one day's volatility value (theta of companion)](#m81) | 8 | 16 | ~305-306 (PDF 446-448) |
| 82 | [Alternatives to early exercise](#m82) | 8 | 16 | ~306-308 (PDF 448-450) |
| 83 | [Size of the early-exercise premium and model choice](#m83) | 5 | 16 | ~309-311, 316-317 (PDF 451-454, 462-463) |
| 84 | [Delta of American conversions/boxes is not neutral](#m84) | 6 | 16 | ~313-314 (PDF 456-458) |
| 85 | ["Would I exercise it if I owned it?" assignment test and cash squeeze](#m85) | 8 / 6 | 16 | ~317-320 (PDF 463-466) |
| 86 | [Protective option = insurance with deductible = strike distance](#m86) | 5 / 6 | 17 | ~322-324 (PDF 470-473) |
| 87 | [Covered call protection and upside cap](#m87) | 5 | 17 | ~325-327 (PDF 474-477) |
| 88 | [Hedge choice by IV vs expected volatility; delta-target hedging](#m88) | 5 | 17 | ~328, 331-333 (PDF 478, 483-485) |
| 89 | [Collar (long underlying + long put + short call) as a bull vertical](#m89) | 5 | 17 | ~328-331 (PDF 478-482) |
| 90 | [Volatility drag and Sharpe ratio](#m90) | 6 | 17 | ~334-335 (PDF 486-488) |
| 91 | [Dynamic replication of a protective option and its 1987 failure](#m91) | 6 | 17 | ~335-337 (PDF 488-491) |
| 92 | [ATM option value ~ 0.4 x F x sigma x sqrt(t)](#m92) | 5 | 18 | ~349-351 (PDF 509-512) |
| 93 | [Delta-neutral straddle price](#m93) | 5 | 18 | ~351-352 (PDF 512-513) |
| 94 | [Critical underlying prices for maximum gamma, theta and vega](#m94) | 5 | 18 | ~352-355 (PDF 514-518) |
| 95 | [Gamma rent / break-even movement for a long or short gamma position](#m95) | 5 / 8 | 19 | ~369 (PDF 538-539) |
| 96 | [Realized-vs-implied dominance by holding period](#m96) | 5 / 8 | 20 | ~380-381 (PDF 555-557) |
| 97 | [Close-to-close historical volatility conventions](#m97) | 5 | 20 | ~381-383 (PDF 557-560) |
| 98 | [Parkinson high-low volatility](#m98) | 5 | 20 | ~383-384 (PDF 560-561) |
| 99 | [Garman-Klass volatility](#m99) | 5 | 20 | ~384 (PDF 561) |
| 100 | [Open-hours weighting of range and close-to-close estimators](#m100) | 5 | 20 | ~385-386 (PDF 562-563) |
| 101 | [Mean-reverting volatility; S&P 500 long-run level](#m101) | 5 | 20 | ~386-388 (PDF 564-566) |
| 102 | [Volatility cone: min/avg/max realized vol by window length](#m102) | 5 / 6 | 20 | ~388-391 (PDF 566-570) |
| 103 | [Life-matched weighting of historical volatilities](#m103) | 5 | 20 | ~391-393 (PDF 570-573) |
| 104 | [Exponentially weighted moving average variance](#m104) | 5 / 6 | 20 | ~393-394 (PDF 573-574) |
| 105 | [IV over-prediction of S&P 500 realized volatility (variance premium)](#m105) | 5 | 20 | ~394-398 (PDF 574-579) |
| 106 | [Early close driven by implied-volatility moves](#m106) | 8 | 20 | ~398 (PDF 579) |
| 107 | [Vega weighted by relative IV moves across expiries](#m107) | 6 | 20, 21 | ~398-402 (PDF 579-584) |
| 108 | [Implied volatility of a calendar spread](#m108) | 5 | 20 | ~406-410 (PDF 590-595) |
| 109 | [Forward volatility formula](#m109) | 5 | 20 | ~410-412 (PDF 595-598) |
| 110 | [Scenario analysis over price, volatility and time](#m110) | 6 / 8 | 21 | ~415-421 (PDF 602-610) |
| 111 | [Upside and downside net contract position](#m111) | 6 | 21 | ~422-424 (PDF 611-613) |
| 112 | [Delta-neutral target price = S - delta / gamma](#m112) | 8 | 21 | ~423-427 (PDF 613-618) |
| 113 | [Breakeven volatility = vol input + edge / vega](#m113) | 5 / 6 | 21 | ~424-428 (PDF 614-619) |
| 114 | [Pre-planned responses to adverse and favourable moves](#m114) | 8 | 21 | ~427-429, 436 (PDF 618-620, 629) |
| 115 | [Quote skewing to reduce risk; spread widening for size](#m115) | 5 / 6 | 21 | ~429-431 (PDF 620-622) |
| 116 | [Diversify gamma across strikes and expiries](#m116) | 6 | 21 | ~431 (PDF 623) |
| 117 | [Capital to survive 20% price move or doubled IV](#m117) | 6 | 21 | ~435-436 (PDF 628-629) |
| 118 | [Buy back far-OTM shorts when price < margin; sell far-OTM longs at any price](#m118) | 8 | 21 | ~422 (PDF 611) |
| 119 | [Accelerating decay of near-ATM front options](#m119) | 8 | 21 | ~436 (PDF 630) |
| 120 | [Index change = sum(weight x component % change)](#m120) | 5 | 22 | ~449-451 (PDF 649-651) |
| 121 | [VWAP closing price](#m121) | 5 | 22 | ~451-452 (PDF 651-652) |
| 122 | [Index forward F = S x [1 + (r - d) x t]](#m122) | 5 | 22 | ~452-453 (PDF 653-654) |
| 123 | [Index futures delta versus cash index](#m123) | 6 | 22 | ~453-457 (PDF 654-659) |
| 124 | [Settlement style: AM (opening prices) vs PM (closing prices)](#m124) | 5 / 8 | 22 | ~454, 459-460, 462 (PDF 655-656, 662-664, 667) |
| 125 | [Implied forward F = (C - P) x (1 + r t) + X](#m125) | 5 | 22 | ~460-461 (PDF 664-666) |
| 126 | [Downward bias of stock index futures](#m126) | 5 | 22 | ~457-458 (PDF 660-661) |
| 127 | [Transaction costs scale with the number of rehedges (high-gamma penalty)](#m127) | 5 | 23, 25 | ~465 (PDF 672) |
| 128 | [Margin / funding capacity as a hidden position risk](#m128) | 6 | 23 | ~465 (PDF 671) |
| 129 | [Path dependence of a hedged option's value (volatility timing vs gamma)](#m129) | 5 | 23 | ~468-471 (PDF 675-680) |
| 130 | [Gap risk concentration: ATM, near expiry, low volatility](#m130) | 6 | 23 | ~472-476 (PDF 681-688) |
| 131 | [When to prefer a richer model (jump-diffusion, CEV, stochastic vol) over Black-Scholes](#m131) | 5 | 23 | ~472, 476, 478-479 (PDF 681, 687, 690-691) |
| 132 | [Implied volatility above average realized volatility as a gap premium](#m132) | 5 | 23 | ~476 (PDF 687-688) |
| 133 | [Expiration straddle (long ATM straddle close to expiry)](#m133) | 5 | 23 | ~476-478 (PDF 688-690) |
| 134 | [Direction-dependent volatility and the real-world delta of a "neutral" position](#m134) | 5 | 23, 24, 25 | ~478 (PDF 690) |
| 135 | [Fat-tail check of S&P 500 returns (kurtosis)](#m135) | 6 | 23 | ~479-483 (PDF 691-698) |
| 136 | [Model reliability falls as expiration approaches](#m136) | 8 | 23 | ~476-477 (PDF 687, 689) |
| 137 | [Investment (downside) skew and its causes](#m137) | 5 | 24 | ~485-490 (PDF 701-708) |
| 138 | [Modelling the skew in standardised coordinates](#m138) | 5 | 24 | ~490-496 (PDF 708-717) |
| 139 | [Skew dynamics assumption for revaluing a position after a move](#m139) | 8 | 24 | ~491-494 (PDF 709-714) |
| 140 | [Skew input sensitivities (skewness b, kurtosis c)](#m140) | 6 | 24 | ~497-500 (PDF 718-722) |
| 141 | [Skew-adjusted delta](#m141) | 5 | 24 | ~500 (PDF 722) |
| 142 | [Risk reversal (skewness strategy)](#m142) | 5 | 24 | ~503-505 (PDF 726-729) |
| 143 | [Kurtosis strategy: vega-neutral strangle vs straddle (dragonfly)](#m143) | 5 | 24 | ~505-506 (PDF 729-731) |
| 144 | [Calendar spreads chosen on both implied-vol and skew mispricing](#m144) | 5 | 24 | ~506-507 (PDF 731-733) |
| 145 | [Market-implied distribution from butterflies](#m145) | 5 | 24 | ~508-513 (PDF 734-741) |
| 146 | [Realized volatility / variance settlement formula](#m146) | 6 | 25 | ~516-517 (PDF 745-747) |
| 147 | [1/K^2 strip for constant variance exposure (VIX logic)](#m147) | 5 | 25 | ~519-522, 534-536 (PDF 751-754, 772-775) |
| 148 | [Vega drift as the underlying moves](#m148) | 8 | 25 | ~519-520 (PDF 751-752) |
| 149 | [VIX change as a predictor of realized volatility (negative finding)](#m149) | 5 | 25 | ~523-525 (PDF 755-758) |
| 150 | [VIX futures / options behaviour rules](#m150) | 6 | 25 | ~525-534 (PDF 759-771) |
| 151 | [Hedging indirect volatility exposure (covered calls, rebalancing costs)](#m151) | 6 | 25 | ~536-537 (PDF 775-776) |


## Chapter 3: Contract Specifications and Option Terminology

<a id="m1"></a>
### 1. AM vs PM expiration value

```
Layer: 5 | 8
Method name: AM vs PM expiration settlement
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 3 (Contract Specifications and Option Terminology), print p. ~27 (PDF p. 55)
What it claims to identify or do: Which underlying print fixes the option's final value; it decides whether a position held into the last trading day carries overnight / opening-print risk.
Exact rule or number: AM-settled contracts take their final value from the underlying's OPENING price on expiration day; PM-settled contracts from the CLOSE of the last trading day. Index contracts are commonly AM; single-stock options are PM.
Conditions where it applies: Any option held to expiration.
Inputs needed: Contract specification (AM or PM), last trading day.
Parameters the author leaves open: Which individual index series use which style (exchange-specific).
Author's illustration / result: Introduced to relieve large closing order imbalances on expiration Friday (author's example, descriptive).
How it could be measured with our data: SPY options are PM, physically settled; SPX monthlies AM, SPXW (incl. 0DTE) PM. For any 0DTE record, check that settlement P&L uses the 16:00 ET close; for SPX AM series compare the opening print with the prior close on SPY 1-min 2016-2023 to size the gap risk of holding AM series overnight.
Notes: The book does not discuss daily/0DTE series; confirm the style per series with the exchange.
```

<a id="m2"></a>
### 2. Automatic exercise threshold

```
Layer: 8
Method name: Automatic exercise threshold and "do not exercise" notice
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 3 (Contract Specifications and Option Terminology), print p. ~33 (PDF p. 64)
What it claims to identify or do: Which in-the-money options are exercised at expiration without instruction, and when a holder should override it.
Exact rule or number: The exchange auto-exercises options in the money by at least a set threshold; the holder can file an exercise notice below it, or a do-not-exercise notice above it, when transaction costs exceed the intrinsic value. Author's example thresholds: 0.05 (retail) and 0.02 (professional).
Conditions where it applies: Options held through the expiration.
Inputs needed: Final underlying price, strike, threshold, per-contract exercise/assignment and closing costs.
Parameters the author leaves open: The actual threshold (exchange-specific).
Author's illustration / result: 0.03 in the money is not auto-exercised at a 0.05 threshold; 0.06 is, unless a do-not-exercise notice is filed (author's example).
How it could be measured with our data: For SPY 0DTE positions held to the close, count expiries where the option finished within a few cents of the strike and compare intrinsic value with the round-trip cost of the resulting 100 shares (spread of SPY at 16:00 + commissions) from the 1-min data.
Notes: Book thresholds are illustrative; the current OCC rule (0.01 for equity/ETF options) is not in the book and must be confirmed. For physically settled SPY, a near-the-money short leg also carries after-close assignment risk (pin risk), which is covered elsewhere in the book.
```

<a id="m3"></a>
### 3. Cash vs physical settlement

```
Layer: 5 | 8
Method name: Settlement into cash vs physical underlying
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 3 (Contract Specifications and Option Terminology), print p. ~29-31 (PDF p. 57-60)
What it claims to identify or do: What position (if any) remains after exercise or assignment.
Exact rule or number: Physical (stock) settlement: call exerciser pays strike x 100 and receives 100 shares; assigned put writer pays strike x 100 and receives shares. Cash settlement: no position, account credited/debited (final index - strike) x multiplier. European options exercise only at expiration; American (most stock/ETF options) any business day.
Conditions where it applies: Any exercised or assigned option.
Inputs needed: Settlement style, exercise style, multiplier, final price.
Parameters the author leaves open: None.
Author's illustration / result: Index fixed at 300, multiplier $500: three 250 calls credit (300-250) x 500 x 3 = $75,000 (author's example).
How it could be measured with our data: SPY (physical, American) vs SPX (cash, European). For a 0DTE spread held to the close, compute the share position that would arise from each leg finishing in the money and the overnight gap of SPY (close to next open, 1-min data) as the risk of that residual stock.
Notes: Cash-settled European index options remove early-assignment and residual-share risk.
```

<a id="m4"></a>
### 4. Margin capped at maximum risk

```
Layer: 6
Method name: Margin for limited-risk positions
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 3 (Contract Specifications and Option Terminology), print p. ~34 (PDF p. 65)
What it claims to identify or do: Capital tied up by a position.
Exact rule or number: For a position with a defined maximum loss, required margin never exceeds that maximum loss; a long option never requires more than its premium. Unlimited-risk positions are margined by a risk-array scenario method (OCC system, CME SPAN).
Conditions where it applies: Exchange-cleared options.
Inputs needed: Position legs, maximum loss.
Parameters the author leaves open: The scenario grid used by OCC/SPAN.
Author's illustration / result: None numeric.
How it could be measured with our data: For each 0DTE structure in the P&L estimate, max loss = debit paid (long options, debit spreads) or width - credit (credit spreads); use it as capital at risk per trade.
Notes: Broker margin rules may be stricter.
```


## Chapter 4: Expiration Profit and Loss

<a id="m5"></a>
### 5. Single-option expiration break-even

```
Layer: 5
Method name: Break-even price at expiration for a single option
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 4 (Expiration Profit and Loss), print p. ~46-47 (PDF p. 82-83)
What it claims to identify or do: How far the underlying must move for a held-to-expiry option to stop losing.
Exact rule or number: Long call BE = K + premium paid. Long put BE = K - premium paid. Short put BE = K - premium received. Short call BE = K + premium received. Beyond the BE the P&L changes 1 point per point of underlying (slope +/-1); on the other side the loss is capped at the premium (long) or gain capped at the premium (short).
Conditions where it applies: Held to expiration; ignores carry.
Inputs needed: Strike, premium (use the actual fill: ask for buys, bid for sells).
Parameters the author leaves open: None.
Author's illustration / result: Underlying 98; long 100 call at 3.50 -> BE 103.50; short 95 put at 2.25 -> BE 92.75 (author's example).
How it could be measured with our data: For each SPY 0DTE strike at decision time, required move = (K + ask - S)/S in bp for calls (S - K + ask)/S for puts; compare with the expected 15-90 min move of the directional signal and with the empirical distribution of SPY 1-min moves to the 16:00 close (2016-2023).
Notes: Book gives no rule for exiting before expiry here; this is the held-to-expiry case only.
```

<a id="m6"></a>
### 6. Piecewise-slope break-evens

```
Layer: 5
Method name: Slope method for P&L and break-evens of multi-leg positions
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 4 (Expiration Profit and Loss), print p. ~44-50 (PDF p. 79-88)
What it claims to identify or do: Exact expiration P&L at every price and all break-even points of any combination of options and underlying.
Exact rule or number: Slope in each interval between strikes = sum of leg slopes (long call +1 above K, short call -1 above K, long put -1 below K, short put +1 below K, long underlying +1, short -1). Compute P&L at one strike, then P&L(K2) = P&L(K1) + slope x (K2 - K1). A break-even inside an interval = K + (-P&L(K))/slope.
Conditions where it applies: Same-expiry options (expiration values only).
Inputs needed: Legs, quantities, net debit/credit.
Parameters the author leaves open: None.
Author's illustration / result: P&L -3.00 at 95 with slope +1 to 105 gives BE 98.00 and +7.00 at 105; slope -2 above 105 gives second BE 105 + 7/2 = 108.50 (author's example).
How it could be measured with our data: Implement as a function over the SPY 0DTE chain; apply to every vertical, ratio and butterfly candidate at the observed bid/ask to list break-evens in bp from spot.
Notes: Exact; no tuning parameters.
```


## Chapter 5: Theoretical Pricing Models

<a id="m7"></a>
### 7. Underlying price input: use the side you would hedge at

```
Layer: 5
Method name: Underlying price input from the hedge side of the bid-ask spread
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 5 (Theoretical Pricing Models), print p. ~64-65 (PDF p. 108-110)
What it claims to identify or do: Which underlying price to feed the pricing model so that the computed theoretical edge is achievable.
Exact rule or number: Buying calls or selling puts (long market exposure) -> value the option at an underlying price near the BID (you would hedge by selling). Selling calls or buying puts (short market exposure) -> use a price near the ASK. In a very liquid underlying with a narrow spread the midpoint is acceptable; in an illiquid or fast market, give extra thought, because even small orders may not fill at the quote.
Conditions where it applies: Any model-based evaluation of an option before trading.
Inputs needed: Underlying bid, ask, direction of the option position.
Parameters the author leaves open: The spread width at which mid stops being acceptable.
Author's illustration / result: Last 75.25, market 75.20-75.40; candidates are last, mid 75.30, bid or ask depending on the hedge side (author's example).
How it could be measured with our data: SPY spread is usually 1 cent, so the effect on SPY 0DTE option values is about delta x 0.005 per share; compare with the option's own spread in the Nov 2025 - Jul 2026 bid/ask file to confirm that the option spread, not the underlying spread, dominates the cost.
Notes: For SPY the underlying effect is negligible; the rule matters more for the option legs themselves (see the bid-ask entries from Ch 11 and Ch 13).
```

<a id="m8"></a>
### 8. Model reliability declines close to expiration

```
Layer: 5 | 8
Method name: Time input in hours/minutes near expiration, and loss of model reliability
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 5 (Theoretical Pricing Models), print p. ~64 (PDF p. 108)
What it claims to identify or do: How to enter time near expiry and how much to trust model values then.
Exact rule or number: Time is entered in years (days/365 for interest; price-moving days only for volatility, which the model handles if you annualise consistently). Close to expiration a trader may switch to hours or minutes, but discrete inputs no longer represent the continuous passage of time well; the author reports that many traders stop using model values altogether very close to expiration.
Conditions where it applies: The final days and hours of an option's life (0-DTE throughout).
Inputs needed: Time to expiry in minutes, volatility per unit time.
Parameters the author leaves open: The point at which model values should be dropped (not specified).
Author's illustration / result: None numeric.
How it could be measured with our data: For each minute of the Nov 2025 - Jul 2026 SPY 0DTE bid/ask data, compute a Black-Scholes value with t = minutes left / (390 x 252) (trading-time convention) and an IV taken from the open; track the gap between model and mid against minutes to the close. The minute at which that gap blows up relative to the spread gives a measured cutoff.
Notes: Cutoff not specified. Choice of calendar vs trading-time clock for 0DTE is left to us.
```


## Chapter 6: Volatility

<a id="m9"></a>
### 9. Volatility scaled by the square root of time (daily /16, weekly /7.2)

```
Layer: 5
Method name: Square-root-of-time scaling of annual volatility
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 6 (Volatility), print p. ~76-78 (PDF p. 126-128)
What it claims to identify or do: Turn an annual (implied or realized) volatility into the size of a one standard deviation move over a shorter period.
Exact rule or number: sigma_period = sigma_annual x sqrt(t), t in years. Using 256 trading days, daily SD = sigma_annual / 16; using 52 weeks, weekly SD = sigma_annual / 7.2. For short periods centre the distribution at the current price (forward ~ spot).
Conditions where it applies: Any horizon shorter than the option life; assumes random-walk (independent) price changes.
Inputs needed: Annual volatility, horizon, price.
Parameters the author leaves open: Trading days per year (250-260; 365 if trading is effectively continuous); intraday scaling is not given.
Author's illustration / result: Price 100, vol 20%: daily SD = 1.25 (1.25%), weekly SD = 2.78. Stock 45, vol 37%: daily SD 1.04 (1-SD range 43.96-46.04, 2-SD 42.92-47.08); weekly SD 2.31 (author's example).
How it could be measured with our data: Our horizons: 15-90 minutes and 1-5 days. Implied 1-SD move over m minutes = S x IV x sqrt(m / (390 x 252)) (our extension of the rule to trading minutes). At IV 15%: 15 min ~ 0.19%, 60 min ~ 0.37%, 90 min ~ 0.45%, 1 day ~ 0.94%. Compare our expected moves of 5-30 bp with these: a 5-30 bp target over 15-90 min is roughly 0.25-1.5 SD. Check the scaling on SPY 1-min 2016-2023 by computing realized SD of m-minute returns vs sqrt(m) x 1-min SD, by time of day.
Notes: Intraday volatility is not uniform (open and close are more volatile); the book does not address that.
```

<a id="m10"></a>
### 10. Standard-deviation probability bands and the once-a-month 2-SD day

```
Layer: 5 | 6
Method name: Normal-distribution move probabilities
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 6 (Volatility), print p. ~74-76 (PDF p. 122-126, footnote PDF p. 153)
What it claims to identify or do: The chance of a move of a given number of SDs, used to judge whether a payoff is worth its odds.
Exact rule or number: Within +/-1 SD: 68.3% (about 2/3); +/-2 SD: 95.4% (about 19/20); +/-3 SD: 99.7% (about 369/370). One tail is half the outside probability (beyond +2 SD on one side ~ 1 in 40). With about 20 trading days a month, expect a daily 2-SD move about once a month.
Conditions where it applies: When the normal (or lognormal) assumption is acceptable; real markets have fatter tails (see Ch 23 entries).
Inputs needed: Volatility, horizon, distance to the target in SDs.
Parameters the author leaves open: None.
Author's illustration / result: A bet paying 30 to 1 on a ball landing beyond +2 SD on one side is a bad bet because the true odds are about 1 in 40 (author's example).
How it could be measured with our data: For a long OTM 0DTE option, distance to strike in SDs (using the IV-based 1-SD above) gives the model probability; compare with the empirical frequency of moves of that size in SPY 1-min 2016-2023 for the same time of day and horizon. Use for payoff-vs-odds checks of OTM structures.
Notes: The author stresses fat tails later; the bands are a baseline only.
```

<a id="m11"></a>
### 11. Check that realized moves are consistent with the volatility input

```
Layer: 5 | 8
Method name: Observed-move consistency test for a volatility estimate
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 6 (Volatility), print p. ~78-79 (PDF p. 128-130)
What it claims to identify or do: Detect that the volatility one is trading on is wrong, using price changes rather than an observable "current volatility".
Exact rule or number: With the 1-SD daily move computed from the volatility, about 1 day in 3 should exceed it and about 1 in 20 should exceed 2 SD. If over several days no move exceeds 1 SD and there is no special reason (e.g. holiday week), the volatility is too high and should be lowered (and vice versa). Draw firm conclusions only from samples of about 20, 50 or 100 days. The standard measure is settlement-to-settlement (close-to-close) changes; daily, weekly and four-weekly intervals gave similar 250-day volatility for the S&P 500 in 2003-2012.
Conditions where it applies: Ongoing check of any volatility assumption behind an open option position.
Inputs needed: Volatility input, sequence of close-to-close changes.
Parameters the author leaves open: Formal test threshold (not specified).
Author's illustration / result: Stock 45, vol 37% (1-SD = 1.04); five changes +0.98, -0.65, -0.70, +0.25, -0.85 never exceed 1.04; their actual volatility is 27.8%, inconsistent with 37% (author's example).
How it could be measured with our data: Intraday version: from the open, count how many 5-minute SPY returns exceed the IV-implied 5-minute SD; if the fraction stays far below 1/3 by mid-morning, the day's realized is running below implied (favours sellers / against long premium). Test on SPY 1-min 2016-2023 whether the morning fraction predicts the afternoon realized/implied ratio.
Notes: 1 in 3 and 1 in 20 are the normal-distribution rates; fat tails change the 2-SD rate.
```

<a id="m12"></a>
### 12. Price options in implied-volatility points, with contemporaneous inputs

```
Layer: 5
Method name: Implied volatility as the price; buy below expected realized, sell above
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 6 (Volatility), print p. ~86-89 (PDF p. 139-144)
What it claims to identify or do: Decide whether options are cheap or dear, and avoid false signals from stale prices.
Exact rule or number: Mispricing in vol points = implied vol - your volatility estimate. If implied is below expected future realized volatility, prefer buying options; if above, prefer selling. Compare options across strikes by implied vol, not by premium. Inputs must be simultaneous: an option price paired with an underlying price from a different time gives a wrong implied vol.
Conditions where it applies: Any choice between buying and selling premium, and between strikes.
Inputs needed: Option mid, simultaneous underlying price, time, rate; volatility forecast.
Parameters the author leaves open: How large the vol-point gap must be to act (see "margin for error" entries).
Author's illustration / result: 105 call: value 2.94 at 25% vol, market 3.60 -> implied 28.50%, i.e. 0.66 or 3.5 vol points overpriced. Reaching 3.60 by changing the stock price would need 100.16 vs 98.50, or a rate of 13.30% vs 6.00%, so the gap must be volatility. If the 3.60 trade happened 2 hours earlier with stock at 99.25, the true implied was 26.95%. A 100 call at 5.40 (27.51%) is "cheaper" than the 105 at 3.60 (28.50%) (author's example).
How it could be measured with our data: In the SPY 0DTE bid/ask data compute IV from the mid with the SPY price at the same second/minute; quantify how often IV computed with a 1-minute-stale SPY price differs by more than 1 vol point. Then compare the opening ATM 0DTE IV with the day's realized volatility (SPY 1-min) to see whether long or short premium had the edge, by IV level.
Notes: For 0DTE a few seconds of staleness matters; the author gives no tolerance.
```

<a id="m13"></a>
### 13. Volatility sensitivity by moneyness and expiry

```
Layer: 5
Method name: Where a volatility change hits hardest
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 6 (Volatility), print p. ~90-93 (PDF p. 145-150)
What it claims to identify or do: Which option to choose to express (or avoid) a volatility view.
Exact rule or number: (1) In points, a volatility change moves the at-the-money option most. (2) In percent, it moves the out-of-the-money option most. (3) It moves a long-term option more than an otherwise equal short-term one. In-the-money options are the least sensitive to volatility and the most to the underlying. Calls and puts at the same strike and expiry have nearly equal implied vols and move by about the same amount when vol changes (put-call parity).
Conditions where it applies: All option choice decisions.
Inputs needed: Strike, expiry, volatility.
Parameters the author leaves open: None.
Author's illustration / result: Gold, vol 14% -> 18%: 1600 (ATM) call 41.65 -> 51.60 (+9.95 points); 1800 call 0.78 -> 3.05 (+291%); 1600 put 29.26 -> 39.21 (+9.95); 1400 put 0.13 -> 0.89 (+585%). A 4-point change in 8-week gold vol was common (author's example).
How it could be measured with our data: In the 0DTE bid/ask data regress the percent change of OTM vs ATM option mids on the change in ATM IV within the day; expect OTM options to carry the largest percent IV exposure. Use to judge how much a 0DTE OTM long depends on IV holding up vs the underlying move.
Notes: For 0DTE, vega is small in points (rule 3), so the price change is driven mostly by delta/gamma; percent IV effects on cheap OTM options remain large.
```


## Chapter 7: Risk Measurement I

<a id="m14"></a>
### 14. Delta-equivalent position and hedge ratio

```
Layer: 5 | 6
Method name: Delta as equivalent underlying position
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 7 (Risk Measurement I), print p. ~101-103 (PDF p. 161-164)
What it claims to identify or do: Size an option position so its directional exposure equals a chosen stock position.
Exact rule or number: Underlying delta = 100 (per contract of 100 shares). Equivalent shares = sum(contracts x delta) (in whole-number delta per 100-share contract). Neutral hedge ratio = 100 / option delta (e.g. delta 50 -> 2 options per underlying contract; delta 40 -> 5 options per 2; put delta -75 -> buy 3 underlying per 4 puts bought). The equivalence holds only for small moves and unchanged other conditions.
Conditions where it applies: Comparing an option trade with a stock trade of equal directional risk.
Inputs needed: Deltas, contract counts.
Parameters the author leaves open: None.
Author's illustration / result: Position +500 deltas ~ 5 underlying contracts; a +2.00 underlying move -> +10.00, a -1.25 move -> -6.25 (author's example).
How it could be measured with our data: For each 0DTE trade in the 2022-2025 estimated P&L file, compute entry delta x 100 = equivalent SPY shares and compare the option P&L with the P&L of that many SPY shares over the same minutes (SPY 1-min) to isolate the gamma/theta/spread component.
Notes: Delta changes fast near expiry (see Ch 9 entries), so the equivalence for 0DTE holds only over very small moves.
```

<a id="m15"></a>
### 15. Delta as probability, and win rate vs payoff

```
Layer: 5 | 6
Method name: Delta approximates probability of finishing in the money; judge payoff, not win rate
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 7 (Risk Measurement I), print p. ~103 (PDF p. 164); Ch 18 (The Black-Scholes Model), print p. ~351 (PDF p. 512)
What it claims to identify or do: Quick probability estimate for a strike, and a warning against high-win-rate short premium.
Exact rule or number: |delta| ~ probability of finishing in the money (delta 25 -> ~25%). The exact risk-neutral probability is N(d2), which is always a little smaller than the delta N(d1); they are close for short-term options. A strategy must be judged on expected value: selling a 10-delta option wins ~9 times in 10 but has negative expected value if the tenth loss exceeds the nine premiums. The author prefers several small losses offset by an occasional large win over many small wins with an occasional disaster.
Conditions where it applies: Strike choice for directional options; evaluating short OTM options.
Inputs needed: Delta (or d2), premium, distribution of losses.
Parameters the author leaves open: None.
Author's illustration / result: 10-delta sale example (author's example, descriptive).
How it could be measured with our data: For SPY 0DTE options, bucket by entry delta and compare the realized ITM frequency at the close with |delta| and N(d2); then compute mean P&L per bucket including the bid-ask cost, separately for buyers and sellers.
Notes: Risk-neutral probability is not the real-world probability; the gap is what the test measures.
```

<a id="m16"></a>
### 16. Delta-gamma estimate of the option's new value after a move

```
Layer: 5
Method name: Average-delta (delta + gamma/2) value update
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 7 (Risk Measurement I), print p. ~105-106 (PDF p. 167-168)
What it claims to identify or do: Estimate the option P&L for an expected underlying move without a full re-pricing.
Exact rule or number: New value ~ C + dS x delta + (dS^2) x gamma / 2, with delta in decimal form and gamma in delta (decimal) per point; equivalently use the average of the starting delta and delta + dS x gamma. Ignores time decay and vol change over the move.
Conditions where it applies: Moderate moves where gamma is roughly constant.
Inputs needed: Option value, delta, gamma, expected move dS.
Parameters the author leaves open: Size of move where the approximation fails (not specified).
Author's illustration / result: Price 97.50, call 3.65, delta 40, gamma 2.5; underlying to 101.50: new delta 50, average 45, new value ~ 3.65 + 4.00 x 0.45 = 5.45 (author's example).
How it could be measured with our data: For a target move of 5-30 bp of SPY (~0.30-1.80 dollars at SPY 600) over 15-90 minutes, compute the option payoff = delta x dS + gamma x dS^2 / 2 - theta x elapsed - half-spread x 2, and the break-even move dS* that solves payoff = 0. Validate against actual 0DTE mid changes in the bid/ask data.
Notes: Near 0DTE expiry gamma changes quickly (see gamma entries), so the estimate is less reliable for larger moves.
```

<a id="m17"></a>
### 17. ATM theta rises sharply into expiration

```
Layer: 5 | 8
Method name: Time decay of an at-the-money option accelerates near expiration
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 7 (Risk Measurement I), print p. ~107-108 (PDF p. 170-171); Ch 9 (Risk Measurement II), print p. ~140-144 (PDF p. 217-222)
What it claims to identify or do: How fast a held option loses value while the move has not yet happened.
Exact rule or number: Theta is largest at the money and falls as the option moves in or out of the money. Early in life ITM, ATM and OTM decay at similar rates; near expiration ATM decay accelerates (towards infinity at the moment of expiry) while ITM and OTM decay slows. ATM theta is proportional to volatility (theta at 20% = 2 x theta at 10%) and to the strike/price level. ATM value is proportional to sqrt(time), so one-day theta ~ TV_t x (1 - sqrt((t - 1)/t)) with t in days. A high strike has more theta than an equally distant low strike (lognormal effect).
Conditions where it applies: Holding long options while waiting for a move; short options as decay income.
Inputs needed: ATM value, days (or minutes) left, volatility.
Parameters the author leaves open: None.
Author's illustration / result: ATM theta -0.03 with 3 months, -0.06 with 3 weeks, -0.16 with 3 days (author's example). ATM option worth 2.50 with 30 days: theta ~ 2.50 x (1 - sqrt(29/30)) ~ 0.042 per day, a little more the next day (author's example; the formula is an image in the PDF and is reconstructed here from the stated square-root rule).
How it could be measured with our data: Intraday version: ATM 0DTE value V(m) ~ V(open) x sqrt(m / 390) with m minutes left; decay over the next k minutes = V(m) x (1 - sqrt((m - k)/m)). E.g. with 60 minutes left an ATM option loses ~13% of its value in 15 minutes if the price does not move. Fit the actual decay of near-ATM mids against sqrt(m) in the Nov 2025 - Jul 2026 bid/ask data, on minutes where SPY is unchanged.
Notes: The intraday sqrt(minutes) curve is our extension; the author speaks in days.
```

<a id="m18"></a>
### 18. Close positions whose theoretical edge has turned negative

```
Layer: 8
Method name: Exit when the edge is gone
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 7 (Risk Measurement I), print p. ~116 (PDF p. 183)
What it claims to identify or do: When to close.
Exact rule or number: If, under current inputs, a position's theoretical edge is negative, close it out; the longer it is held, the more likely it ends in a loss. A deliberately negative-edge trade is acceptable only as a hedge that makes the remaining profit more secure.
Conditions where it applies: Any open option position after market conditions change.
Inputs needed: Current theoretical value of each leg vs the prices at which the position can be exited.
Parameters the author leaves open: Size of a negative edge worth paying the exit spread for.
Author's illustration / result: Position 2 in the risk example has a negative theoretical edge (author's example, figure not legible in extract).
How it could be measured with our data: For 0DTE trades, recompute the edge each minute as (model value with the updated directional forecast) - exit bid; test whether exiting the first time this turns negative beats holding to the target or the close in the 2022-2025 P&L estimates.
Notes: Compare the remaining negative edge with the exit spread before acting.
```


## Chapter 8: Dynamic Hedging

<a id="m19"></a>
### 19. Delta-neutral hedge ratio and dynamic hedging

```
Layer: 5 | 8
Method name: Delta-neutral hedge and periodic rehedge (dynamic hedging)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 8 (Dynamic Hedging), print p. ~118-123 (PDF p. 185-193)
What it claims to identify or do: Converts a mispriced option into a bet on realized volatility only, and captures (theoretical value - price).
Exact rule or number: Underlying hedge = -(option delta x number of options). At each rehedge, recompute delta with the SAME volatility input and trade underlying back to zero delta. Expected total P&L (adjustments + original hedge + interest) = number x (theoretical value - price), present-valued.
Conditions where it applies: Option bought below (or sold above) model value at the trader's volatility forecast; underlying freely tradable.
Inputs needed: Delta at each rehedge time, volatility forecast, rehedge schedule.
Parameters the author leaves open: Rehedge frequency (weekly used only because it fits the page).
Author's illustration / result: Stock 97.70, 10 weeks, r 6%, forecast vol 37.62%: June 100 call value 5.89, bought at 5.00, delta 50 -> buy 100 calls, sell 50 stock. Original hedge -422.50, adjustments +467.55, total cash +90.24, PV +89.21 vs predicted +89.00 (author's example).
How it could be measured with our data: Replay on SPY 0DTE: buy at ask, delta-hedge with SPY shares every N minutes using 1-min prices; decompose P&L into option P&L, hedge P&L and costs; check mean P&L against (model value at forecast vol - ask).
Notes: The example was constructed to match; real single hedges deviate.
```

<a id="m20"></a>
### 20. Breakeven volatility equals implied volatility at the trade price

```
Layer: 5
Method name: Breakeven realized volatility of a hedged option
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 8 (Dynamic Hedging), print p. ~128-129 (PDF p. 200-201)
What it claims to identify or do: The realized volatility above (below) which a delta-hedged long (short) option makes money.
Exact rule or number: Breakeven realized volatility = the option's implied volatility at the price traded. Long option hedged: profit if realized vol > IV paid; loss if below. Short option hedged: reverse.
Conditions where it applies: Delta-hedged positions held to expiry with regular rehedging.
Inputs needed: IV at fill price, realized volatility over the life.
Parameters the author leaves open: Sampling interval for realized volatility.
Author's illustration / result: Call bought at 5.00 has IV 32.40%; realized 37.62% -> profit; at 32.40% the hedge breaks even (author's example). Overpriced put: futures 61.85, 10 weeks, r 8%, realized 21.48%, March 60 put value 1.46, sold at 1.70 (IV 23.92%), delta -35; PV P&L +23.96 vs predicted +24.00 (author's example).
How it could be measured with our data: For each SPY 0DTE option, compute IV from the mid and from the ask (entry) and bid (exit); compare with realized vol from SPY 1-min returns from entry to 16:00. Fraction of days realized > IV(ask) gives the base rate of long-gamma profitability.
Notes: For 0DTE, IV must be annualised with the remaining intraday minutes; the book gives no intraday convention.
```

<a id="m21"></a>
### 21. Rehedge frequency and delta bands

```
Layer: 8 | 6
Method name: Rehedge at fixed intervals or at a delta limit
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 8 (Dynamic Hedging), print p. ~125-128 (PDF p. 195-200); Ch 11 (Volatility Spreads), print p. ~206-208 (PDF p. 313-315)
What it claims to identify or do: When to adjust a delta-neutral position.
Exact rule or number: Four choices: (1) regular intervals matching the interval used to estimate volatility (daily-vol estimate -> adjust daily; weekly -> weekly); (2) whenever the position reaches a pre-set delta limit, long or short; (3) by feel (e.g., skip an adjustment at known support); (4) never adjust, which accepts the maximum delta the position can take; then the trader must decide at entry the conditions for holding and for closing. Adjusting more often brings results closer to the model but costs more; adjustments do not change expected profit, only the dispersion of outcomes.
Conditions where it applies: Any delta-neutral volatility position.
Inputs needed: Delta, gamma, transaction costs, risk tolerance.
Parameters the author leaves open: The delta limit; the interval.
Author's illustration / result: Limits of 500, 1,000, 1,500 deltas would have skipped the rehedges at weeks 1 / 1,3,8 / 1,3,7,8 of the Ch 8 example; a new independent trader may be uncomfortable at 200 deltas, a large firm treats several thousand as neutral; footnote: even 500 may be too much for many (author's example).
How it could be measured with our data: Simulate SPY 0DTE delta-hedged positions with rehedge every 1, 5, 15, 30 min and with delta bands (in SPY share-equivalents), net of SPY spread; compare mean and variance of P&L.
Notes: Retail traders with higher costs should adjust less often and accept more variance; book gives no optimal frequency formula.
```

<a id="m22"></a>
### 22. Close early when implied volatility reaches the target; hold through adverse IV moves

```
Layer: 8
Method name: Exit on implied-volatility re-rating
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 8 (Dynamic Hedging), print p. ~129-130 (PDF p. 201-202)
What it claims to identify or do: When a volatility position can be closed before expiry, and when an interim loss is not a reason to exit.
Exact rule or number: If implied volatility moves to the trader's forecast, close the option and the hedge at once: the full theoretical edge is realized without holding. If implied volatility moves against the position while the realized-vol forecast is unchanged, keep the position and keep adjusting; the expected profit is still the original edge.
Conditions where it applies: Hedged volatility positions.
Inputs needed: Current IV, forecast vol, hedge.
Parameters the author leaves open: How long to wait; when to revise the forecast.
Author's illustration / result: Call bought at 5.00 (IV 32.40%); IV jumps to 37.62% -> call 5.89, close for +0.89 x 100 = +89.00. IV falls to 30.35% -> call 4.65, mark-to-market -35.00, but hold for the expected +89.00 (author's example).
How it could be measured with our data: On 0DTE bid/ask data, track IV of held options intraday; count how often IV(bid) reaches the entry forecast before 16:00 and compare P&L of "exit at target IV" vs "hold to close".
Notes: Book states longer holding raises the chance that model inputs are wrong.
```

<a id="m23"></a>
### 23. Retail cost structure and bid-ask advantage

```
Layer: 5 | 6
Method name: Transaction costs set adjustment frequency; retail cannot earn the bid-ask
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 8 (Dynamic Hedging), print p. ~125-126 incl. footnote 4 (PDF p. 195-196, 206)
What it claims to identify or do: Whether a hedged strategy is viable after costs.
Exact rule or number: A strategy is viable only if expected edge exceeds initial plus adjustment costs; higher costs -> fewer adjustments -> larger variance around the same expected value. A retail trader cannot capture the market maker's buy-at-bid / sell-at-ask advantage and should not try.
Conditions where it applies: All option trading.
Inputs needed: Commission, spread, number of adjustments.
Parameters the author leaves open: No numeric cost threshold.
Author's illustration / result: None numeric.
How it could be measured with our data: From 0DTE bid/ask (Nov 2025-Jul 2026) compute half-spread as % of mid by moneyness and time of day; subtract from the estimated P&L 2022-2025 per trade; require edge > round-trip cost.
Notes: None.
```


## Chapter 9: Risk Measurement II

<a id="m24"></a>
### 24. Implied delta shifts with IV, time and moneyness (vanna and charm)

```
Layer: 5 | 8
Method name: Delta drift from volatility and time
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 9 (Risk Measurement II), print p. ~133-138 (PDF p. 207-216)
What it claims to identify or do: Why a delta-neutral or delta-sized position stops being so without any underlying move.
Exact rule or number: More time or higher volatility pushes deltas towards 50; less time or lower volatility pushes them towards 0 or 100. Near expiry one day (a large share of the remaining life) can change delta dramatically. Delta sensitivity to volatility (vanna) and to time (charm) is near 0 at delta 50 (and at 0/100) and largest near deltas 20 and 80 (puts -20/-80). Vanna changes mainly with volatility; charm mainly with time. Many traders use the implied delta (computed at the option's implied vol), so the hedge changes when IV changes.
Conditions where it applies: Managing deltas of OTM/ITM options, especially in the last days or hours.
Inputs needed: Deltas, IV, time left.
Parameters the author leaves open: None.
Author's illustration / result: 40 calls, IV 32%, delta 25 -> short 10 underlying to be neutral (1,000 deltas). IV rises to 36%, delta 30 -> position +200 deltas with no underlying move (author's example).
How it could be measured with our data: In the 0DTE bid/ask data track the implied delta of 20-delta and 80-delta options at fixed SPY price across the day; quantify how much an OTM 0DTE long loses delta (and value) through the afternoon from charm alone. Relevant to an exit rule that recomputes the position delta every few minutes.
Notes: For 0DTE the charm effect is at its strongest.
```

<a id="m25"></a>
### 25. Vega near expiry is small; vega and volga by delta

```
Layer: 5
Method name: Vega characteristics across strike, volatility and time
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 9 (Risk Measurement II), print p. ~144-148 (PDF p. 223-228)
What it claims to identify or do: How much an IV change matters for the chosen option.
Exact rule or number: Vega is largest at the money and proportional to the strike (an ATM 100 option has twice the vega of an ATM 50). ATM vega is almost constant as volatility changes (it falls very slightly with higher vol); ITM/OTM vegas rise with higher vol. Volga (vega change per vol change) is ~0 at delta 50 and largest near deltas 10 and 90. Vega rises with time to expiry and falls as time passes; vega decay is greatest for deltas 10-90 and speeds up as expiry nears. Long-term options are always more volatility-sensitive than short-term ones (for futures-style forwards; see Ch 18 exception at high rates).
Conditions where it applies: Choosing expiry/strike when an IV change is expected or feared.
Inputs needed: Vega, delta, time left.
Parameters the author leaves open: None.
Author's illustration / result: No numbers beyond the proportionality rules (author's figures).
How it could be measured with our data: Compute 0DTE vega (per vol point) at the open and at 14:00 for ATM SPY options and compare with their theta per 15 minutes and gamma x (expected move)^2 / 2; this ranks which Greek dominates a 15-90 minute hold. Expect IV changes to matter far less than the move and decay for 0DTE.
Notes: For a 1-5 day horizon, using 1-2 week options adds vega exposure that the 0DTE structure largely avoids.
```

<a id="m26"></a>
### 26. Gamma of short-dated ATM options and the riskiest options

```
Layer: 5 | 6
Method name: Gamma rises for ATM options as time passes or volatility falls
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 9 (Risk Measurement II), print p. ~149-154 (PDF p. 229-236)
What it claims to identify or do: Where directional risk changes fastest, and which options to be most careful with.
Exact rule or number: Gamma, theta and vega are all largest at the money. ATM gamma is inversely proportional to price (an ATM 50 option has twice the gamma of an ATM 100). ATM gamma rises as time passes or volatility falls; ITM/OTM gamma falls in that case. Speed (gamma per point) is largest near deltas 15 and 85. Color (gamma per unit time) is largest for ATM options (gamma growing as time passes) and for 5/95 delta options (gamma shrinking); ~0 near 15/85 delta. Zomma (gamma per vol) has the same pattern. Rule: ATM options close to expiry in a low-volatility market are among the riskiest options to trade, since delta can go from ~50 to near 0 or 100 on a small move.
Conditions where it applies: Short-dated, near-the-money options; especially short gamma.
Inputs needed: Gamma, time, volatility.
Parameters the author leaves open: None.
Author's illustration / result: 100 call, market 97.50 -> 102.50: near expiry / low vol, delta 25 -> 75, gamma ~ (75 - 25)/5 = 10; far from expiry / high vol, delta 45 -> 55, gamma ~ 2 (author's example).
How it could be measured with our data: From the 0DTE bid/ask data compute ATM gamma by time of day; a long ATM 0DTE call bought at 15:00 gains/loses delta at several times the morning rate per dollar. Use the gamma profile to choose entry time for a given expected move and to set position limits on short 0DTE options (Layer 6).
Notes: Gamma figures are images; only the prose rules and the worked example are used here.
```

<a id="m27"></a>
### 27. Lambda (leverage): highest for OTM short-dated options in low volatility

```
Layer: 5
Method name: Lambda (elasticity) = delta x S / option value
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 9 (Risk Measurement II), print p. ~154-156 (PDF p. 237-239)
What it claims to identify or do: Percent return of the option per percent move in the underlying; how to get the most leverage for a directional view.
Exact rule or number: Lambda = delta (decimal) x S / TV. Lambda is highest for out-of-the-money options and rises as time passes or volatility falls. Maximum percent leverage relative to the underlying comes from OTM options close to expiry in a low-volatility market; but the bid-ask spread and liquidity may make a large-lambda position impractical compared with the underlying.
Conditions where it applies: Choosing between stock and options, and among strikes, for a directional view.
Inputs needed: Delta, underlying price, option value, bid-ask.
Parameters the author leaves open: The spread level at which lambda stops being worth it (not specified).
Author's illustration / result: Call worth 4.00, delta 20, S = 100: lambda = 0.20 x 100 / 4.00 = 5 (1% underlying move -> ~5% option move) (author's example).
How it could be measured with our data: For SPY 0DTE strikes compute lambda at entry and a spread-adjusted lambda = delta x S / ask, with the exit at the bid; compute what percent move of SPY is needed just to cover the round-trip spread (spread / (delta x S)). Compare across strikes and times of day.
Notes: Spread cost as a fraction of premium also rises with OTM-ness; the book does not quantify it.
```


## Chapter 10: Introduction to Spreading

<a id="m28"></a>
### 28. Directional view alone favours the underlying

```
Layer: 5
Method name: Direction-only view -> trade the underlying
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 10 (Introduction to Spreading), print p. ~159 (PDF p. 244)
What it claims to identify or do: Instrument choice when the only forecast is direction.
Exact rule or number: If direction is the trader's sole consideration, take the position in the underlying; an option position can lose even when the direction is right because of time decay and changes in implied volatility. Use options when the view also covers volatility/magnitude or when the trade is a spread with a theoretical edge.
Conditions where it applies: Pure directional forecast with no volatility view.
Inputs needed: The forecast (direction, and whether size of move / volatility is forecast).
Parameters the author leaves open: No threshold for when a directional view plus a magnitude view justifies an option.
Author's illustration / result: None numeric.
How it could be measured with our data: For each directional signal, compare P&L of SPY shares (1-min, 2016-2023, with spread cost) with the matched 0DTE long call/put (Nov 2025-Jul 2026 bid/ask, or 2022-2025 P&L estimates) over the same holding window; the rule predicts the option wins only when realized move exceeds the premium-implied break-even.
Notes: Qualitative rule; no number in the book.
```

<a id="m29"></a>
### 29. Execute the harder leg first; trade spreads as one package

```
Layer: 5
Method name: Leg order and package quotes for spreads
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 10 (Introduction to Spreading), print p. ~163-164 (PDF p. 249-250); Ch 11 (Volatility Spreads), print p. ~208-209 (PDF p. 315-317)
What it claims to identify or do: Reduces execution risk and cost of multi-leg trades.
Exact rule or number: If legs must be traded separately, execute the less liquid leg first, so the trader is not left with a naked leg. When possible, ask for one bid/ask for the whole spread: a package market is usually narrower than the sum of the individual legs' bid-ask widths. Only the net price matters, not the individual leg prices. Use limit or contingency orders (all-or-none, fill-or-kill, immediate-or-cancel, stop-limit, etc.) and double-check every order.
Conditions where it applies: Multi-leg option orders.
Inputs needed: Leg quotes, package quote.
Parameters the author leaves open: Expected improvement of a package quote.
Author's illustration / result: Legs bought/sold individually: buy spread at 16, sell at 9 (width 7); package quote 11/14 (width 3) (author's example). Straddle quoted 6.25/6.75: any call/put split summing to 6.75 is the same trade (author's example).
How it could be measured with our data: For 0DTE verticals and butterflies, compute leg-sum width from bid/ask; compare with the actual complex-order fills if available in the IBKR records; else treat leg-sum width as the upper bound on cost.
Notes: Electronic exchanges accept common spreads as single orders; complex ratios may need piecemeal execution.
```

<a id="m30"></a>
### 30. Measure mispricing in volatility, not price

```
Layer: 5
Method name: Rank mispricing by implied volatility
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 10 (Introduction to Spreading), print p. ~164 (PDF p. 251)
What it claims to identify or do: Which of several options is the better buy/sell.
Exact rule or number: Compare options by the gap between implied volatility and the forecast volatility, not by price minus theoretical value.
Conditions where it applies: Choosing among strikes/expiries.
Inputs needed: IV of each option, forecast vol.
Parameters the author leaves open: None.
Author's illustration / result: Forecast 23%: option A value 7.00 trading 8.00 (IV 26%), option B value 6.00 trading 6.75 (IV 28%); B is more overpriced despite the smaller price gap (author's example).
How it could be measured with our data: For each 0DTE strike compute IV(ask) and IV(bid); for a directional signal, choose the strike with the lowest IV(ask) minus forecast-vol among those with the needed delta.
Notes: None.
```

<a id="m31"></a>
### 31. Size by margin for error in volatility

```
Layer: 6
Method name: Position size from breakeven-volatility margin
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 10 (Introduction to Spreading), print p. ~164-165 (PDF p. 251-252)
What it claims to identify or do: How large a theoretically profitable position may be.
Exact rule or number: Size so that the trader survives if volatility reaches the level where the position loses; the wider the distance between forecast vol and the position's breakeven vol, the larger the size can be. Do not scale size up just because edge per unit is positive.
Conditions where it applies: Any position whose profit depends on a volatility estimate.
Inputs needed: Forecast vol, breakeven vol of the position, P&L at adverse vol, capital.
Parameters the author leaves open: Survivable loss; how many vol points of margin are enough.
Author's illustration / result: Forecast 35%; call trades 4.00, value 3.50; sell 4 calls / buy 1 underlying, edge 2.00 per 4x1. At 400x100, edge 200; if vol is 45% the calls are worth 4.50 and the +200 turns into -200. With a 5-point margin (breakeven 40%) do 40x10; with a 10-point margin (45%) do 400x100 (author's example).
How it could be measured with our data: For each 0DTE structure, compute the realized-vol (or move) at which P&L = 0 and set size so that P&L at the 95th percentile realized vol from SPY 1-min history is within the daily loss limit.
Notes: Book gives no formula for "enough" margin.
```

<a id="m32"></a>
### 32. Spread the bets (casino example)

```
Layer: 6
Method name: Diversify outcomes to cut worst-case loss at equal edge
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 10 (Introduction to Spreading), print p. ~165-166 (PDF p. 252-253)
What it claims to identify or do: Why spreads and many small independent bets keep the edge but reduce short-run ruin risk.
Exact rule or number: Edge (%) stays the same however bets are split; worst-case loss falls when the bets are mutually exclusive or offsetting. Avoid one large bet on one outcome.
Conditions where it applies: Positive-edge strategies with limited capital.
Inputs needed: Edge, payoff distribution, capital.
Parameters the author leaves open: Bet limits.
Author's illustration / result: Roulette edge 5%: one $2,000 bet on one number -> worst case -$70,000; two $1,000 bets on different numbers -> worst case -$34,000; 38 x $1,000 on all numbers -> sure +$2,000; a casino with $50,000 capital is ruined by the first case (author's example).
How it could be measured with our data: Compare the drawdown of 0DTE P&L 2022-2025 when the same daily risk is placed as one trade vs split across times of day or strikes.
Notes: None.
```


## Chapter 11: Volatility Spreads

<a id="m33"></a>
### 33. Delta drift estimated from gamma

```
Layer: 8
Method name: New delta = gamma x price move
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~207 (PDF p. 314)
What it claims to identify or do: Quick estimate of directional exposure after a move, to trigger an adjustment.
Exact rule or number: Change in delta ~= gamma x change in underlying price.
Conditions where it applies: Small to moderate moves.
Inputs needed: Position gamma, price move.
Parameters the author leaves open: Move size beyond which the approximation fails.
Author's illustration / result: Delta neutral with gamma -200 at 50.00; market falls to 48.00 -> about +400 deltas long (author's example).
How it could be measured with our data: On 0DTE positions compare predicted delta (gamma x 1-min SPY move) with recomputed delta; gamma of 0DTE ATM options is large late in the day, so measure error by time of day.
Notes: None.
```

<a id="m34"></a>
### 34. Delta-neutral ratio straddle and strangle strike choice

```
Layer: 5
Method name: Contract ratio for delta neutrality
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~170-172 (PDF p. 259-261)
What it claims to identify or do: How many of each option make a straddle/strangle neutral or deliberately directional.
Exact rule or number: Puts per call = call delta / |put delta|. A 1:1 in-the-money/out-of-the-money straddle has net delta = call delta + put delta (directional). Strangle strikes are chosen with equal |delta| for neutrality.
Conditions where it applies: Straddles and strangles off the money.
Inputs needed: Deltas.
Parameters the author leaves open: None.
Author's illustration / result: Underlying 100, Sept 95 call delta 75, put delta -25: 1:1 gives +50 (a bull straddle); neutral = 1 call : 3 puts (author's example).
How it could be measured with our data: On 0DTE chains, a 1:1 straddle at a non-ATM strike is a directional bet of size (call delta + put delta); compare such tilted straddles with a long call/put for the same signal.
Notes: Long straddle and strangle: +gamma, -theta, +vega; short: the reverse.
```

<a id="m35"></a>
### 35. Butterfly bounds and pricing

```
Layer: 5
Method name: Butterfly value bounds and size vs straddle
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~174-175 (PDF p. 264-266)
What it claims to identify or do: Fair price range of a butterfly, and its use as a limited-risk short straddle.
Exact rule or number: Butterfly 1x2x1, equal strike spacing, same type and expiry. Expiry value is 0 outside the wings and max = strike spacing at the body. Price paid must be between 0 and the spacing, set by the probability of finishing near the body. ATM-body long butterfly ~ short straddle (-gamma, +theta, -vega) with risk capped; European call and put butterflies on the same strikes must trade at the same price.
Conditions where it applies: Same-expiry options; parity of call/put flies requires European options.
Inputs needed: Strikes, quotes, distribution of the final price.
Parameters the author leaves open: None.
Author's illustration / result: 90/100/110 fly worth 10 max; a trader might pay up to 8.00 if a finish near 100 is likely, only 1.00-2.00 if unlikely. Buying 300 butterflies may be less risky than selling 100 straddles (author's example).
How it could be measured with our data: For a directional target (e.g., SPY +20 bp by the close), a butterfly centred on the target strike: cost (at ask) vs max value; hit-rate of finishing within the wings from SPY 1-min closes 2016-2023.
Notes: Size and risk are not the same thing in options.
```

<a id="m36"></a>
### 36. Condor

```
Layer: 5
Method name: Condor bounds and neutral point
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~176-177 (PDF p. 267-268)
What it claims to identify or do: Limited-risk strangle equivalent.
Exact rule or number: 1x1x1x1, same type and expiry, equal spacing between the two lower and the two upper strikes; expiry value between 0 and that spacing; max between the inner strikes; approximately delta neutral when the underlying is midway between the inner strikes.
Conditions where it applies: Same-expiry options.
Inputs needed: Strikes, quotes.
Parameters the author leaves open: Width of the body.
Author's illustration / result: None numeric.
How it could be measured with our data: As for the butterfly, with a wider body; compare cost/max-value ratios at observed 0DTE bid/ask.
Notes: Call and put condors identical if European.
```

<a id="m37"></a>
### 37. Backspread (buy more than sell)

```
Layer: 5
Method name: Ratio spread, long more options than short (backspread)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~179-181 (PDF p. 271-273)
What it claims to identify or do: A volatility position that wants a move and prefers one direction.
Exact rule or number: Same type and expiry, more bought than sold, typically delta neutral; +gamma, -theta, +vega. Call backspread: unlimited profit up, worthless far down; put backspread: unlimited down. To profit if the move goes the "wrong" way, it must be put on for a credit; under a traditional model, a delta-neutral backspread is always a credit. Worst result: the underlying sits at the long strike at expiry.
Conditions where it applies: Expectation of a large move with a directional preference, implied vol low.
Inputs needed: Deltas, quotes.
Parameters the author leaves open: Ratio and strikes.
Author's illustration / result: Delta-neutral call ratio with underlying at 100: profit on big moves either way, much larger if up; loss if 100 at expiry (author's example, table not legible in extract).
How it could be measured with our data: For an up signal with expected move 10-30 bp, price 1x2 call backspreads on SPY 0DTE at bid/ask; compute P&L distribution by realized move to the close from the 1-min data.
Notes: Common single-order ratios: 2:1, 3:1, 4:1, 3:2.
```

<a id="m38"></a>
### 38. Frontspread (sell more than buy)

```
Layer: 5 | 6
Method name: Ratio spread, short more options than long (frontspread)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~181-182 (PDF p. 274-275)
What it claims to identify or do: Short-volatility position with risk limited on one side.
Exact rule or number: -gamma, +theta, -vega. Call version: risk limited on the downside (worthless below the lower strike), unlimited up. Put version: limited up, unlimited down.
Conditions where it applies: Expectation of little movement / falling IV with a side the trader is less afraid of.
Inputs needed: Deltas, quotes.
Parameters the author leaves open: Ratio.
Author's illustration / result: None numeric.
How it could be measured with our data: For a "drift up slowly" view, 1x2 call frontspread on 0DTE: max-gain at the short strike; tail loss measured from the 99th percentile SPY up-move to the close.
Notes: Unlimited side needs a hard stop (book gives none here).
```

<a id="m39"></a>
### 39. Christmas tree (ladder)

```
Layer: 5
Method name: Christmas tree / ladder
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~183-185 (PDF p. 276-280)
What it claims to identify or do: Strangle-like volatility position with one side capped.
Exact rule or number: Call tree: buy (sell) one lower-strike call, sell (buy) one call at each of two higher strikes; put tree mirror. Long tree (1 bought, 2 sold) ~ short strangle with limited risk one side; short tree (1 sold, 2 bought) ~ long strangle with limited profit one side; strikes usually chosen for delta neutrality.
Conditions where it applies: Same-expiry options.
Inputs needed: Strikes, deltas, quotes.
Parameters the author leaves open: Strike spacing.
Author's illustration / result: None numeric (figures only).
How it could be measured with our data: A long call tree (buy ATM, sell +1 and +2 strikes) as a "move up but not too far" structure on 0DTE; evaluate at bid/ask against realized-move bins.
Notes: Less liquid; may need piecemeal execution.
```

<a id="m40"></a>
### 40. Calendar spread behaviour

```
Layer: 5
Method name: Calendar spread value vs time, price and IV
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~187-189 (PDF p. 282-286)
What it claims to identify or do: Shows that short-dated ATM options decay faster than longer ones, and calendars are long vega but short gamma.
Exact rule or number: Long calendar (buy long-dated, sell short-dated, same strike): gains when time passes with no move and when IV rises; collapses when the underlying moves far from the strike; -gamma, +theta, +vega. ATM theta rises as expiry nears; long-dated options have larger vega.
Conditions where it applies: Near-ATM, same underlying.
Inputs needed: Two expiries' quotes, IVs.
Parameters the author leaves open: Strike, months.
Author's illustration / result: Underlying 100, vol 20%, June (4 months) vs April (2 months) 100 calls: spread 1.34; after 1 month April loses 0.96, June 0.61 -> 1.69; in the last month April loses its whole 2.30, June 0.73 -> 3.26 (author's example).
How it could be measured with our data: Compare decay per minute of 0DTE vs 1DTE ATM SPY options in the bid/ask data; a long 1DTE / short 0DTE calendar profits on quiet afternoons.
Notes: The book's illustration is in months, not hours.
```

<a id="m41"></a>
### 41. Event-driven calendar (scheduled news)

```
Layer: 5 | 8
Method name: Calendars around a pending announcement
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~188-189 (PDF p. 285-286)
What it claims to identify or do: How IV behaves before and after scheduled news.
Exact rule or number: Before a scheduled announcement of unknown content, the underlying tends to stay still while implied volatility rises -> long calendars widen. If the news turns out irrelevant, IV drops and calendars narrow.
Conditions where it applies: Known event date (earnings, statements; for SPY: FOMC, CPI, payrolls).
Inputs needed: Event calendar, IV term structure.
Parameters the author leaves open: Size of the IV rise/fall.
Author's illustration / result: CEO statement announced one week ahead; stock quiet, IV rises; statement irrelevant -> IV falls (author's example).
How it could be measured with our data: On 0DTE data, compare IV of the ATM option on event days vs non-event days at 09:45 and after the release time; measure the post-release IV drop and the realized move.
Notes: Implies long options bought before the release pay the event premium; book gives no number.
```

<a id="m42"></a>
### 42. Calendar interest-rate and dividend effects

```
Layer: 5
Method name: Rho and dividend risk of stock-option calendars
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~194-196 (PDF p. 294-297)
What it claims to identify or do: Non-volatility risks in calendars on stock/ETF options.
Exact rule or number: Long call calendar: positive rho, negative dividend risk (higher dividend narrows it). Long put calendar: negative rho, positive dividend risk. Effect grows with the time between expiries. A no-dividend call calendar is worth at least the carry between expiries, if short stock can be carried.
Conditions where it applies: Stock/ETF calendars spanning a rate change or dividend.
Inputs needed: Rates, dividend dates.
Parameters the author leaves open: None.
Author's illustration / result: Stock 100, r 8%: March (3 m) forward 102.00, June (6 m) 104.00; at 10%: 102.50 and 105.00 -> June more sensitive (author's example).
How it could be measured with our data: Only relevant for SPY calendars spanning an ex-dividend date (quarterly); flag those dates in the 0DTE/1DTE data.
Notes: Negligible for same-expiry spreads.
```

<a id="m43"></a>
### 43. Diagonal spread equal-delta rule

```
Layer: 5
Method name: Diagonal acts like a calendar when deltas match
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~196-197 (PDF p. 297-298)
What it claims to identify or do: Lets a diagonal be analysed as a calendar.
Exact rule or number: A 1:1 diagonal of the same option type with roughly equal deltas behaves like a conventional calendar; all other diagonals must be analysed case by case.
Conditions where it applies: Diagonals.
Inputs needed: Deltas.
Parameters the author leaves open: Tolerance for "approximately equal".
Author's illustration / result: Figure 11-29 (not legible in extract).
How it could be measured with our data: Not a priority for 0DTE.
Notes: None.
```

<a id="m44"></a>
### 44. Gamma-theta sign rule and risk ranking of volatility spreads

```
Layer: 5 | 6
Method name: Classification of volatility spreads by gamma and vega; risk ranking
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~197-199 (PDF p. 298-301)
What it claims to identify or do: Which structures carry the most risk per view.
Exact rule or number: Positive gamma always means negative theta, and vice versa (cannot have both). Four classes by sign of gamma and vega: (+gamma,+vega) long straddle/strangle, short butterfly/condor, backspreads; (-gamma,-vega) the reverse; (-gamma,+vega) long calendar; (+gamma,-vega) short calendar. Size of gamma/vega: straddles and strangles largest (largest gain if right, largest loss if wrong); butterflies and condors smallest; ratio spreads and Christmas trees between. A position whose delta makes direction matter more than volatility is no longer a volatility spread.
Conditions where it applies: All volatility spreads.
Inputs needed: Greeks.
Parameters the author leaves open: Delta threshold for "volatility spread" (subjective).
Author's illustration / result: Figures 11-30, 11-31 (tables not legible in extract).
How it could be measured with our data: Compute greeks of candidate 0DTE structures; check P&L variance by class in the 2022-2025 estimates.
Notes: None.
```

<a id="m45"></a>
### 45. Judge an open position by its characteristics, not entry price

```
Layer: 8
Method name: Ignore sunk entry price when managing
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~199-200 (PDF p. 302-303)
What it claims to identify or do: Decision basis for managing open positions.
Exact rule or number: Once a spread is on, which market moves help or hurt it is fixed by its greeks, not by the price paid; decide what to do now (maximise profit or minimise loss) without regard to the earlier trades.
Conditions where it applies: Any open position.
Inputs needed: Current greeks and forecast.
Parameters the author leaves open: None.
Author's illustration / result: None numeric.
How it could be measured with our data: Exit rules in the 0DTE replay should be functions of current state (time left, delta, IV, forecast), not of the entry price; test whether entry-price-based stops add anything.
Notes: None.
```

<a id="m46"></a>
### 46. Choosing a strategy from implied vs forecast volatility

```
Layer: 5
Method name: Vega sign from IV vs forecast
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~200-206 (PDF p. 303-313)
What it claims to identify or do: Which family of structures has positive theoretical edge.
Exact rule or number: Best: buy underpriced and sell overpriced options. When all options look cheap (IV < own forecast), choose positive-vega spreads: long straddles/strangles, short butterflies/condors, backspreads (incl. short Christmas trees), long calendars. When all look expensive (IV > forecast), choose negative-vega spreads: short straddles/strangles, long butterflies/condors, frontspreads (incl. long Christmas trees), short calendars. Because straddles/strangles are the riskiest, consider ratio spreads and butterflies even if they include some mispriced legs.
Conditions where it applies: A volatility forecast exists.
Inputs needed: Forecast vol, IV per option.
Parameters the author leaves open: Size of IV-forecast gap needed.
Author's illustration / result: Forecast 20%; with all IV at 17% only positive-vega spreads show positive edge; at 23% only negative-vega spreads do (author's example; figures 11-32/11-33 not legible in extract).
How it could be measured with our data: Forecast intraday realized vol from SPY 1-min history (e.g., same-time-of-day realized vol); compare with 0DTE ATM IV; split 0DTE P&L estimates by the sign of (IV - forecast) and by structure.
Notes: For a directional view, the same rule picks between long options / backspreads (IV cheap) and verticals/frontspreads/flies (IV rich).
```

<a id="m47"></a>
### 47. Calendar corollary on expected IV change

```
Layer: 5
Method name: Calendars from expected IV change
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~206 (PDF p. 312-313)
What it claims to identify or do: When calendars fit.
Exact rule or number: Long calendars when IV is low and expected to rise; short calendars when IV is high and expected to fall. Exceptions: a long calendar can still fit high IV if the market is expected to stagnate while IV stays high; a short calendar can fit low IV if a large move is expected without a rise in IV.
Conditions where it applies: Multiple expiries.
Inputs needed: IV level, expected IV path, expected realized movement.
Parameters the author leaves open: None numeric.
Author's illustration / result: None numeric.
How it could be measured with our data: 0DTE/1DTE IV pairs around event days.
Notes: None.
```

<a id="m48"></a>
### 48. Not adjusting requires pre-set close conditions

```
Layer: 8
Method name: If you will not adjust, define the exit at entry
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 11 (Volatility Spreads), print p. ~208 (PDF p. 315)
What it claims to identify or do: Prevents a volatility trade from turning into an unplanned directional bet.
Exact rule or number: Max directional exposure of an unadjusted position = its maximum possible delta (e.g., 5 short straddles -> up to +/-500 deltas). If the trader will not adjust and does not want direction to dominate, the only alternative is to close; the hold and close conditions must be decided when the position is opened.
Conditions where it applies: Volatility positions held without hedging.
Inputs needed: Position, max delta.
Parameters the author leaves open: The close conditions themselves.
Author's illustration / result: Five short straddles can reach +/-500 deltas (author's example).
How it could be measured with our data: For 0DTE short-premium structures, record the time and price at which |delta| crosses a set limit; compare closing there vs holding.
Notes: None.
```


## Chapter 12: Bull and Bear Spreads

<a id="m49"></a>
### 49. Naked option choice by implied volatility

```
Layer: 5
Method name: Naked directional position chosen by implied-volatility level
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~211 (PDF p. 320)
What it claims to identify or do: Which single-option position to use for a directional view, depending on whether implied volatility (IV) is high or low.
Exact rule or number: Bullish + IV high -> sell puts; bullish + IV low -> buy calls. Bearish + IV high -> sell calls; bearish + IV low -> buy puts. "High/low" = IV versus the trader's own volatility forecast.
Conditions where it applies: Any directional view expressed with one option leg.
Inputs needed: IV of candidate option; own forecast of realized volatility over the option's life; direction.
Parameters the author leaves open: Threshold for "high" vs "low" IV; strike choice.
Author's illustration / result: None numeric. Author warns both have little margin for error: a long option loses if the move is in the wrong direction OR too slow to beat time decay; a short option has open-ended loss on a violent adverse move.
How it could be measured with our data: For each 0DTE signal, compute IV of the ATM option (bid/ask mid, Nov 2025-Jul 2026) vs realized volatility of SPY over the remaining session (1-min bars); split est. 0DTE P&L 2022-2025 of long calls/puts by IV-minus-realized bucket and compare with short-put/short-call P&L in the same buckets.
Notes: Author prefers spreads with more margin for error over naked positions. No numeric threshold given.
```

<a id="m50"></a>
### 50. Bull/bear ratio spread delta inversion

```
Layer: 5 | 8
Method name: Directional ratio spread and its delta inversion
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~212-213 (PDF p. 321-323)
What it claims to identify or do: Shows that a ratio spread skewed to be bullish/bearish can flip its directional sign, so it is a volatility trade first and a directional trade second.
Exact rule or number: (a) Short-gamma ratio (sell more than buy): a fast move in the favoured direction flips delta sign; in the limit all options go to delta 100 and the position delta -> (long qty - short qty) x 100. (b) Long-gamma ratio (buy more than sell): passage of time or falling volatility pushes all deltas away from 50 and can flip the sign.
Conditions where it applies: Any ratio spread used to express direction.
Inputs needed: Deltas of each leg now and under scenarios of price move, time passing, volatility change.
Parameters the author leaves open: How large a move or how much time triggers the flip in general (depends on strikes, time, vol).
Author's illustration / result: Author's example: underlying 101, 10 weeks, vol 30%, June 100 call delta 56, June 110 call delta 28. Buy 2 x 100 calls / sell 3 x 110 calls = +28 delta; if market rises to 130-140 position goes to -100 delta. Buy 3 x 110 / sell 1 x 100 = +28 delta; if time passes with no move and deltas become 70 and 15, position delta = 3x15 - 70 = -25.
How it could be measured with our data: Using 0DTE quotes (Nov 2025-Jul 2026), build 1x2 and 2x3 call ratios at signal time; recompute model delta every minute from SPY 1-min path and IV; record how often the sign flips before the close and the P&L when the directional call was right.
Notes: For 0DTE, time decay is fastest on the last day, so long-gamma ratios flip quickly if the move is slow (book's general claim; no 0DTE number given).
```

<a id="m51"></a>
### 51. Directional butterflies and calendars invert

```
Layer: 5
Method name: Bullish/bearish butterfly or calendar by placing the centre strike away from the market
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~214-216 (PDF p. 324-327)
What it claims to identify or do: A long butterfly or long calendar centred above (below) the market is bullish (bearish) but only until the market passes the centre strike.
Exact rule or number: Long butterfly / long calendar: delta > 0 while underlying < centre strike, delta < 0 while underlying > centre strike. Butterfly maximum value at expiry = distance between adjacent strikes (e.g., 5.00 for 95/100/105). Long calendar wants the short-term option to expire exactly at the money.
Conditions where it applies: Butterflies, long calendars (both negative gamma).
Inputs needed: Centre strike vs current price, expected terminal price.
Parameters the author leaves open: Optimal distance of centre from market.
Author's illustration / result: Author's example: underlying 100, buy 105/110/115 call butterfly = bullish; at 120 it becomes bearish (wants a fall back to 110).
How it could be measured with our data: For directional signals with an expected move of k bp, price a 0DTE butterfly centred at spot x (1 + k) from the bid/ask file; compare realized P&L with the signal's realized terminal move; check share of days the close overshoots the centre.
Notes: A butterfly centred at the target expresses "the price will end near X", not "the price will go up"; overshoot turns a correct direction into a loss.
```

<a id="m52"></a>
### 52. Vertical spread keeps its direction

```
Layer: 5
Method name: Vertical spread as the structure whose directional sign never inverts
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~216-217 (PDF p. 327-330)
What it claims to identify or do: Identifies the vertical spread (same type, same expiry, different strikes, 1:1) as the structure to use when direction is the main view and volatility is secondary.
Exact rule or number: Bull spread = buy lower strike, sell higher strike (calls or puts); bear spread = buy higher strike, sell lower strike. Delta of a bull spread is > 0 under all conditions; bear < 0 under all conditions. Value at expiry is between 0 and the strike width W; current price lies in [0, W] and depends on probability of finishing below the lower, between, or above the higher strike. Call spread and put spread on the same strikes have nearly the same delta and P&L (European assumption).
Conditions where it applies: Directional view; European exercise assumed for the call/put equivalence.
Inputs needed: Strikes, width W, probability distribution of the terminal price.
Parameters the author leaves open: Strike width; distance from market.
Author's illustration / result: Author's example: 100/105 call spread worth 0 below 100 and 5.00 above 105 at expiry; 95/105 put spread worth 10.00 below 95. Market at 80: call spread near 0, put spread near 10.
How it could be measured with our data: Directly from 0DTE bid/ask: track vertical price vs SPY distance to strikes intraday; verify price stays in [0, W] and estimate the cost of crossing two bid-ask spreads relative to W.
Notes: Recommended default for directional Layer-5 trades in this book.
```

<a id="m53"></a>
### 53. Match expiry to the horizon of the expected move

```
Layer: 5
Method name: Choose expiration from the time horizon of the expected move
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~219 (PDF p. 332)
What it claims to identify or do: Option expiry must cover the period in which the move is expected.
Exact rule or number: Do not use an expiry that ends before the expected move is likely to occur; move to longer expiries as the horizon lengthens, subject to liquidity.
Conditions where it applies: Any option-based directional trade.
Inputs needed: Forecast horizon of the move; liquidity by expiry.
Parameters the author leaves open: How much buffer beyond the horizon.
Author's illustration / result: Author's example: in May, expecting a move not within two months -> June/July options make no sense; use September or December.
How it could be measured with our data: For 15-90 min signals, 0DTE covers the horizon only if signal time + horizon < 16:00 ET; for 1-5 day signals compare 0DTE roll vs 1-5 DTE (not in our quote set; flag as data gap).
Notes: A 1-5 day view should not be expressed with 0DTE options by this rule.
```

<a id="m54"></a>
### 54. Directional size = spread delta x number of spreads

```
Layer: 5 | 6
Method name: Total directional exposure from spread delta and size; wider strikes give more delta
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~219-220 (PDF p. 333-334)
What it claims to identify or do: How to scale a directional position to a target delta.
Exact rule or number: Position delta = (delta of one spread) x (number of spreads). Example target 500 deltas = 10 spreads of 50 delta or 20 spreads of 25 delta. For same-expiry, near-ATM verticals, a wider strike distance gives a larger delta and a larger maximum profit/loss (not true when both legs are deep ITM or far OTM, where both deltas are near 100 or 0).
Conditions where it applies: Near-the-money verticals, same expiry.
Inputs needed: Leg deltas; target delta.
Parameters the author leaves open: Target delta (trader's confidence).
Author's illustration / result: Author's example: 95/110 is more bullish than 95/105, which is more bullish than 95/100.
How it could be measured with our data: Convert a signal's desired SPY share exposure into number of 0DTE verticals using model deltas from the bid/ask file; check realized P&L per unit delta.
Notes: none.
```

<a id="m55"></a>
### 55. At-the-money rule for vertical strike choice

```
Layer: 5
Method name: Buy the ATM option when IV is low, sell the ATM option when IV is high
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~221-223 (PDF p. 335-339)
What it claims to identify or do: Selects which of two equal-delta verticals to trade, given IV versus the trader's volatility forecast.
Exact rule or number: The ATM option is the most sensitive in total points to volatility, so it is the most mispriced in points. If IV < own forecast: buy the ATM option and complete the spread with the OTM option (bull call: buy ATM call / sell OTM call; bear put: buy ATM put / sell OTM put). If IV > own forecast: sell the ATM option and complete with the ITM option (bull call: buy ITM call / sell ATM call). If no strike is exactly ATM, use the nearest; strictly the reference is the at-the-forward strike. Applies also when legging in one option at a time.
Conditions where it applies: Bull/bear verticals; options in the same expiry.
Inputs needed: IV of strikes, own realized-volatility forecast over the option life, forward price.
Parameters the author leaves open: Size of the IV-forecast gap that justifies a trade.
Author's illustration / result: Author's example (interest 0; forecast vol 25%): both spreads 20 delta. Values at 25%: 95/100 = 2.91, 100/105 = 1.92. At IV 20%: prices 3.06 and 1.82, so edge = -0.15 and +0.10 -> choose 100/105. At IV 30%: prices 2.81 and 1.98, edge = +0.10 and -0.06 -> choose 95/100. Bear put at low IV: pay 1.94 for spread worth 2.09, delta -20, edge +0.15.
How it could be measured with our data: For each directional signal, compute 0DTE IV at the ATM strike vs a realized-volatility forecast (from SPY 1-min, e.g., trailing 30-60 min scaled); compare est. P&L of "long ATM / short OTM" vs "long ITM / short ATM" verticals in the two IV regimes.
Notes: The rule needs a volatility forecast; without one the book gives no basis to choose.
```

<a id="m56"></a>
### 56. ITM-containing vs OTM verticals: needs movement or not

```
Layer: 5
Method name: Vertical that includes the ITM option profits if the market sits still; vertical of OTM options needs movement
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~222-223 (PDF p. 337-338)
What it claims to identify or do: Links the expected size of the move (volatility view) to strike placement.
Exact rule or number: With market at the middle strike K: bull spread (K-W)/K wins full W if the market does not fall (positive theta, negative gamma); bull spread K/(K+W) needs the market to rise (positive gamma, negative theta) but costs less, so it makes more when right and loses less when wrong. Prefer the OTM-type spread when own volatility forecast > IV (move more likely); prefer the ITM-type spread when forecast < IV. The spread including the ITM option always costs more.
Conditions where it applies: Same-expiry bull/bear verticals at adjacent strikes.
Inputs needed: Expected move size vs implied move; IV.
Parameters the author leaves open: none numeric.
Author's illustration / result: Author's example: underlying 100; at 110 both 95/100 and 100/105 reach 5.00; at 90 both are 0; at 100 unchanged the 95/100 is worth 5.00 and the 100/105 is 0.
How it could be measured with our data: Split 0DTE directional signals by expected move (5-30 bp) vs implied move to the close (ATM straddle mid / spot); compare est. P&L of the spread whose short leg is ATM vs whose long leg is ATM.
Notes: For a small expected move (5-10 bp) in 0DTE, this rule points to the spread with the short leg at the money (theta-positive) unless the move is expected to exceed the implied move.
```

<a id="m57"></a>
### 57. Far out-of-the-money vertical for leverage

```
Layer: 5
Method name: Low-delta far-OTM (or deep-ITM) vertical executed many times
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~223 (PDF p. 338-339)
What it claims to identify or do: Strong directional opinion can be expressed with cheap far-OTM verticals in large count.
Exact rule or number: Both strikes far OTM -> low cost, low delta, high probability of expiring worthless; executed many times gives a highly leveraged payoff of W per spread if the market passes the upper strike. Still apply the IV rule: if IV low buy the option closer to the money, if IV high sell the option closer to the money.
Conditions where it applies: Strong directional conviction.
Inputs needed: Strikes, cost, count.
Parameters the author leaves open: Strike distance, count.
Author's illustration / result: Author's example: market 100, strongly bullish trader buys 115/120 call spread; pays up to 5.00 at expiry if above 120.
How it could be measured with our data: Compare est. P&L per dollar risked of 0DTE verticals with short strike 2-3 implied-sigma away vs near-ATM verticals; include bid-ask cost, which is large relative to price for cheap far-OTM spreads.
Notes: No number for the probability or cost; bid-ask spread as a share of premium not discussed here.
```

<a id="m58"></a>
### 58. Vertical spread Greeks peak just outside the strikes

```
Layer: 5 | 8
Method name: Location of maximum gamma, vega, theta of a vertical spread
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~224 (PDF p. 340)
What it claims to identify or do: Where a vertical's risk is concentrated as time passes or volatility falls.
Exact rule or number: The largest (absolute) gamma, vega and theta of a vertical tend to occur with the underlying just below the lower strike or just above the upper strike; declining volatility and passing time have similar effects on value, delta, gamma and vega.
Conditions where it applies: Verticals approaching expiry or after a volatility fall.
Inputs needed: Spot vs strikes.
Parameters the author leaves open: Magnitudes (shown only in figures 12-8 to 12-13, not extracted).
Author's illustration / result: Figures 12-8 to 12-13 (not readable in extraction).
How it could be measured with our data: In 0DTE quotes, compute the minute-by-minute change of vertical mid price vs SPY position relative to strikes in the last 2 hours; locate the maximum sensitivity.
Notes: For exit timing: P&L swings are largest when SPY sits just outside a strike late in the day.
```

<a id="m59"></a>
### 59. Vertical spread versus underlying risk

```
Layer: 6
Method name: Limited-risk vertical vs open-ended underlying at the same delta
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 12 (Bull and Bear Spreads), print p. ~227-228 (PDF p. 345-346)
What it claims to identify or do: Why use a vertical rather than the underlying for a directional view.
Exact rule or number: Same delta can be obtained with fewer underlying units or many verticals; vertical loss is capped at the debit (or W - credit), underlying loss is open-ended; vertical profit is capped. A bull spread can profit even if the market fails to rise (or falls slightly) when volatility was estimated correctly.
Conditions where it applies: Directional trades of equal delta.
Inputs needed: Target delta; max loss per instrument.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: 500 deltas = 5 underlying contracts or 25 call verticals of 20 delta each.
How it could be measured with our data: For the same signals, compare distribution (max loss, P&L percentiles) of SPY share trade (1-min data) vs 0DTE vertical with equal initial delta (bid/ask data).
Notes: none.
```


## Chapter 13: Risk Considerations

<a id="m60"></a>
### 60. Equalize theoretical edge before comparing risk

```
Layer: 6
Method name: Scale candidate strategies to equal theoretical edge, then compare risks
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~232-233 (PDF p. 353-354)
What it claims to identify or do: Theoretical edge alone cannot rank strategies, since size scales edge; compare risk at equal edge.
Exact rule or number: Resize each candidate so that total theoretical edge is about equal; then compare gamma, vega, P&L under large moves and volatility changes.
Conditions where it applies: Choosing among several strategies for the same view.
Inputs needed: Edge per unit, Greeks per unit.
Parameters the author leaves open: Which risk to prioritize (trader's concern).
Author's illustration / result: Author's example (forecast vol 18%, all options overpriced): Spread 1 short straddle 4:3 edge 6.65; Spread 2 ratio call spread 10x20 edge 1.80 (50x100 -> 9.00); Spread 3 long put butterfly edge 0.60. Resized: Spread 2 to 35x70, Spread 3 to 100x200x100 -> each about 6.00 edge. Spread 2 gamma -165.5, vega -0.875 (smallest).
How it could be measured with our data: When choosing a 0DTE structure for a signal, normalize candidates to equal expected P&L (from the model) and compare simulated P&L under SPY move scenarios drawn from 1-min history.
Notes: none.
```

<a id="m61"></a>
### 61. Scenario P&L graph across underlying prices

```
Layer: 6
Method name: P&L-vs-price graph to see tail behaviour beyond current Greeks
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~233-234 (PDF p. 354-356)
What it claims to identify or do: Greeks are local; large moves require a full revaluation graph.
Exact rule or number: Revalue the position across a range of underlying prices; classify risk as unlimited both sides (short straddle), unlimited one side (ratio spread), or limited both sides (butterfly).
Conditions where it applies: Any position with gamma.
Inputs needed: Pricing model, price grid.
Parameters the author leaves open: Grid width.
Author's illustration / result: Author's example: short straddle loses without limit both ways; call ratio spread unlimited upside loss, small profit far downside; butterfly flat on both sides.
How it could be measured with our data: Revalue planned 0DTE positions on a grid of SPY moves equal to historical 15-90 min move quantiles from 1-min data (e.g., 1st/99th percentile).
Notes: none.
```

<a id="m62"></a>
### 62. Breakeven volatility (margin for error in vol)

```
Layer: 5 | 6
Method name: Breakeven (implied) volatility of the whole spread
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~235 (PDF p. 357)
What it claims to identify or do: How far volatility can move against the position before the expected profit is zero.
Exact rule or number: Breakeven volatility = volatility over the life of the options at which the position shows neither profit nor loss. Margin for error = |breakeven vol - forecast vol| in volatility points. Prefer larger margin.
Conditions where it applies: Any spread with nonzero gamma or vega.
Inputs needed: Spread prices, pricing model, forecast vol.
Parameters the author leaves open: Minimum acceptable margin.
Author's illustration / result: Author's example (forecast 18%): short straddle breakeven ~21%, ratio spread ~23%, long butterfly ~21.5%. Second set: short put calendar ~20.5%, diagonal call spread ~22%, put diagonal ratio ~20%.
How it could be measured with our data: For each candidate 0DTE structure at signal time, solve for the realized volatility (from SPY 1-min returns to the close) at which model P&L = 0; record margin vs forecast and test whether larger-margin trades had better realized P&L 2022-2025.
Notes: Also read as risk of a sudden change in implied volatility.
```

<a id="m63"></a>
### 63. Volga shapes volatility risk

```
Layer: 6
Method name: Sign of volga decides whether vol changes accelerate losses
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~236, 237-238 (PDF p. 358-359, 361-362)
What it claims to identify or do: Distinguishes structures whose vega worsens as volatility moves (negative volga) from those whose vega improves (positive volga).
Exact rule or number: Volga ~ 0: vega constant (ATM short straddle; short calendar). Negative volga (ratio spread sell-more): rising vol increases loss rate, falling vol reduces profit rate. Positive volga (long butterfly): rising vol reduces loss rate, falling vol increases profit rate.
Conditions where it applies: Negative-vega strategies under vol uncertainty.
Inputs needed: Vega at several vol levels.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: diagonal call spread vega falls to 0 at ~10% vol; put diagonal ratio vega turns positive below ~11% vol.
How it could be measured with our data: Recompute vega of 0DTE structures at IV +/- 5 points from the bid/ask surface; check P&L of structures after intraday IV spikes (e.g., large SPY down-moves).
Notes: none.
```

<a id="m64"></a>
### 64. Survival over expected value

```
Layer: 6
Method name: Avoid strategies where short-run bad luck can end trading
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~236-237, 246 (PDF p. 359-360, 375)
What it claims to identify or do: Expected profit is irrelevant if one loss exceeds capital.
Exact rule or number: Do not initiate any strategy whose plausible single loss exceeds available capital; a good spread is the one that loses least when wrong, not the one that wins most when right.
Conditions where it applies: All positions.
Inputs needed: Max plausible loss per trade, capital.
Parameters the author leaves open: Ratio of max loss to capital.
Author's illustration / result: Author's example: +$7,000 half the time, -$5,000 half the time = +$1,000 average; with $3,000 capital the first loss ends the trader.
How it could be measured with our data: From est. 0DTE P&L 2022-2025, compute worst single-trade and worst-day loss per structure; cap size so worst loss is a set fraction of account.
Notes: Fraction not specified.
```

<a id="m65"></a>
### 65. Execution cost of multi-leg spreads

```
Layer: 5
Method name: Prefer two-sided spreads when bid-ask and liquidity limit three-sided ones
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~237 (PDF p. 360)
What it claims to identify or do: Practical override of the theoretically best structure.
Exact rule or number: Three-legged spreads (butterflies) cost more in bid-ask and are harder to fill at target prices; legging one at a time exposes the trader to market moves until all legs are done; large size worsens prices and transaction costs. If the best theoretical spread is impractical, choose among the remaining by margin for error.
Conditions where it applies: Multi-leg structures, thin strikes.
Inputs needed: Bid-ask per leg, depth.
Parameters the author leaves open: Cost thresholds.
Author's illustration / result: Author's example: butterfly needs 100x200x100 to match edge; if May 46/48/50 puts lack liquidity it fails; then ratio spread beats short straddle.
How it could be measured with our data: Sum of half-spreads per leg from 0DTE bid/ask file for verticals vs butterflies vs single options; express as bp of SPY and as % of expected profit.
Notes: none.
```

<a id="m66"></a>
### 66. Gamma-theta time budget

```
Layer: 8
Method name: How long a long-gamma position can wait before its edge disappears
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~230, 239 (PDF p. 350, 364)
What it claims to identify or do: Theta risk: the time without movement after which the trade's theoretical edge is gone.
Exact rule or number: For negative-theta positions, compute value vs time with no price move; the time at which value crosses entry edge is the time budget. Positive gamma always pairs with negative theta and vice versa.
Conditions where it applies: Long options, long straddles, OTM-type verticals.
Inputs needed: Theta path over remaining life.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: diagonal call spread decay turns positive after 5 weeks; diagonal ratio spread profit gone after 7 weeks.
How it could be measured with our data: For a long 0DTE call/put bought on a 15-90 min signal, compute from quotes the minutes of no SPY move after which the option mid has lost the expected profit; use as a time stop.
Notes: Gives a time-based exit rule.
```

<a id="m67"></a>
### 67. Straddles and strangles are the riskiest spreads

```
Layer: 5
Method name: Straddles/strangles offer the least margin for error
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~240 (PDF p. 365)
What it claims to identify or do: Rule of thumb when there is no time for computer analysis.
Exact rule or number: Long or short straddles/strangles are the riskiest spreads; long ones bleed daily if no move, short ones lose large on violent moves. Prefer other structures with more margin for error.
Conditions where it applies: Quick decisions without full analysis.
Inputs needed: none.
Parameters the author leaves open: none.
Author's illustration / result: None numeric.
How it could be measured with our data: Compare P&L variance and worst loss of 0DTE straddles vs butterflies/verticals in est. P&L 2022-2025.
Notes: none.
```

<a id="m68"></a>
### 68. Size by margin for error

```
Layer: 6
Method name: Position size proportional to volatility margin for error
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~240-241 (PDF p. 365-366)
What it claims to identify or do: Instead of fixing a minimum margin, set size from the margin.
Exact rule or number: Small margin for error -> small size; large margin -> large size. Whether 5 vol points is large or small depends on the market and trader.
Conditions where it applies: Volatility-sensitive positions.
Inputs needed: Breakeven vol, forecast vol, judgement of how rare the breakeven vol is.
Parameters the author leaves open: Size function.
Author's illustration / result: Author's example: forecast 25%; 2x1 ratio with breakeven 23% (2 points margin) -> 20x10; same spread with breakeven 18% (7 points), judged very rare -> 100x50.
How it could be measured with our data: Bucket 0DTE trades by (forecast vol - breakeven vol); estimate realized P&L per bucket; derive a size schedule.
Notes: Size schedule not specified.
```

<a id="m69"></a>
### 69. Efficiency ratio gamma/theta

```
Layer: 5
Method name: Gamma/theta efficiency for same-expiry strategies
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~246-247 (PDF p. 375-376)
What it claims to identify or do: Quick comparison of strategies with equal edge and same expiry.
Exact rule or number: Efficiency = gamma / theta. Long gamma: larger |gamma/theta| is better. Short gamma: smaller |gamma/theta| is better (author's text); use only when all options expire together and edges are similar; otherwise vega analysis is needed.
Conditions where it applies: Single-expiry strategies.
Inputs needed: Position gamma and theta.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: among Spreads 1-3, Spread 3 (butterfly) is most efficient (table not extracted).
How it could be measured with our data: Compute gamma/theta per $ for candidate 0DTE long calls, verticals at signal time using the bid/ask surface; test whether higher efficiency predicts higher P&L per $ theta paid.
Notes: The text first says short-gamma wants |gamma/theta| as large as possible, then that smaller is better; the second statement is consistent with the logic.
```

<a id="m70"></a>
### 70. How to adjust: underlying vs options

```
Layer: 8
Method name: Delta adjustment choice and the size-creep trap
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~247-249 (PDF p. 376-379)
What it claims to identify or do: Which instrument to adjust delta with, and when to cut size.
Exact rule or number: Adjusting with the underlying changes only delta (gamma, theta, vega of the underlying = 0). Adjusting with options changes all Greeks. Buying options against a short-gamma position reduces all risks but gives up edge if options remain overpriced; selling more overpriced options adds edge but increases size and gamma/vega risk. New traders should avoid adjustments that increase position size. When size is too large: (1) reduce the spread, or (2) adjust in the underlying.
Conditions where it applies: Any option position needing delta adjustment.
Inputs needed: Current Greeks, prices vs values.
Parameters the author leaves open: Maximum acceptable size.
Author's illustration / result: Author's example: underlying 99.25, sell 20 x 95/105 strangles (deltas -32/+34) -> -40. Market to 97: deltas -39/+25 -> +280; sell 11 more calls -> -5. Market to 101: deltas -24/+37 -> -667; sell 28 more puts -> +5. Position grows from 20x20 to 48x31.
How it could be measured with our data: For 0DTE positions that move against the signal, simulate two policies: hedge with SPY shares vs add options; compare worst-case loss on 1-min SPY paths.
Notes: none.
```

<a id="m71"></a>
### 71. Adjustment frequency and trend style

```
Layer: 8
Method name: Match gamma sign and adjustment frequency to trend-following or contrarian style
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~249-250 (PDF p. 379-380)
What it claims to identify or do: Uses hedging frequency to express a view on trend continuation.
Exact rule or number: Negative gamma: adjustments always go with the trend; positive gamma: adjustments always go against the trend. Trend follower: positive gamma with few adjustments, or negative gamma with frequent adjustments. Contrarian: negative gamma with few adjustments, or positive gamma with frequent adjustments.
Conditions where it applies: Delta-hedged or partially hedged option positions.
Inputs needed: Gamma sign, view on autocorrelation of returns.
Parameters the author leaves open: Adjustment interval.
Author's illustration / result: None numeric.
How it could be measured with our data: From SPY 1-min 2016-2023, estimate intraday return autocorrelation at 5-90 min; choose adjustment frequency for long 0DTE options accordingly (momentum -> hold delta; mean reversion -> rebalance often).
Notes: none.
```

<a id="m72"></a>
### 72. Liquidity and exit ease

```
Layer: 5 | 8
Method name: Liquidity check: be willing to hold to expiry
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 13 (Risk Considerations), print p. ~250-251 (PDF p. 380-382)
What it claims to identify or do: Exit cost and feasibility as an entry criterion.
Exact rule or number: Before entering illiquid options, ask whether you can live with the position until expiry. Most liquid = short-term options at or slightly OTM (narrowest bid-ask); bid-ask widens for longer-term and deeper ITM options. Most dangerous: illiquid options on an illiquid underlying. Longer-dated positions should require larger theoretical edge.
Conditions where it applies: Entry decision.
Inputs needed: Bid-ask and volume by strike/expiry.
Parameters the author leaves open: Liquidity thresholds.
Author's illustration / result: Author's example: Figure 13-17, SPX end-of-day bid-ask and volume, 1 Mar 2010: wider spreads and lower volume in back months and deep ITM (table not extracted).
How it could be measured with our data: From the 0DTE bid/ask file, tabulate spread (in $ and % of mid) by moneyness and time of day; set a maximum spread for entry and the expected exit cost.
Notes: none.
```


## Chapter 14: Synthetics

<a id="m73"></a>
### 73. Synthetic equivalence and Greek identities

```
Layer: 5 | 8
Method name: Synthetic relationships to switch calls and puts or find cheaper equivalents
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 14 (Synthetics), print p. ~254-260 (PDF p. 387-396)
What it claims to identify or do: Same exposure can be built several ways; choose the cheapest; convert positions without closing.
Exact rule or number: Long call + short put (same K, T) ~ long underlying; long underlying + long put ~ long call; short underlying + long call ~ long put. |call delta| + |put delta| ~ 100 (same K, T). Call and put with same K, T have identical gamma and vega. To turn a long call into a long put, sell 1 underlying; long put into long call, buy 1 underlying. Long straddle = call + put, or 2 calls - 1 underlying, or 2 puts + 1 underlying; pick by price of synthetic vs real.
Conditions where it applies: European options; small deviations from interest, settlement and early exercise.
Inputs needed: Call, put and underlying prices.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: call delta 75 -> put delta ~ -25; call gamma 5 -> put gamma 5.
How it could be measured with our data: For a directional 0DTE trade, compare cost of long call vs long put + 100 SPY shares at the same strike using quotes and SPY bid/ask; check delta sum ~100 from quotes.
Notes: For SPY (American, dividend) the sum can exceed 100 (see Ch 16 entry).
```

<a id="m74"></a>
### 74. Call spread + put spread = strike width

```
Layer: 5
Method name: Parity between call vertical and put vertical on the same strikes
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 14 (Synthetics), print p. ~259 (PDF p. 394)
What it claims to identify or do: Gives a quote check and a choice between debit call spread and credit put spread with the same payoff.
Exact rule or number: Bull call spread price + bull put spread credit = W at expiry (interest 0); with stock-type settlement and interest r, sum = PV(W) = W/(1 + r t).
Conditions where it applies: European options, same strikes and expiry.
Inputs needed: Both spread quotes.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: 5-point spread; call spread 3.00 -> put spread 2.00.
How it could be measured with our data: From 0DTE quotes, compute bid/ask of K/K+W call spread and K/K+W put spread; pick the side with the better fill relative to W.
Notes: SPX 0DTE is European; SPY American (early exercise can break parity slightly on ex-dividend days).
```

<a id="m75"></a>
### 75. Iron butterfly and iron condor parity

```
Layer: 5
Method name: Iron butterfly/condor equal width minus regular butterfly/condor
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 14 (Synthetics), print p. ~260-262 (PDF p. 396-398)
What it claims to identify or do: Lets one choose between debit butterfly and credit iron butterfly by price.
Exact rule or number: Butterfly value + iron butterfly value = W (adjacent strike distance) at expiry; today = PV(W). Same for condor + iron condor = inside-outside strike distance. Buying a butterfly = selling the iron butterfly.
Conditions where it applies: European options; same strikes.
Inputs needed: Quotes.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: 95/100/105 butterfly 1.75 -> iron butterfly 3.25; 90/95/105/110 condor 3.75 -> iron condor 1.25.
How it could be measured with our data: Compare executable prices of butterfly vs iron butterfly in 0DTE quotes; choose the cheaper side.
Notes: Christmas tree +95c/-100c/-105c = limited downside, unlimited upside risk (synthetic rewrite).
```


## Chapter 15: Option Arbitrage

<a id="m76"></a>
### 76. Pin risk: do not carry short at-the-money options to a physically settled expiry

```
Layer: 8 | 6
Method name: Pin risk at expiration
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 15 (Option Arbitrage), print p. ~273-274 (PDF p. 411-412)
What it claims to identify or do: The risk of ending up with an unwanted long or short underlying position the day after expiry when the underlying closes at or very near a short option's strike.
Exact rule or number: Pin risk exists only where exercise delivers the underlying (physical settlement); cash-settled index options have none. At-the-money options are often exercised even though their theoretical value is zero, because exercising is cheaper than trading the underlying, so whether a short ATM option is assigned cannot be known until after the expiry (too late to act on the other leg). Practical rule: avoid carrying short at-the-money options into expiration when settlement right at the strike is a real possibility; reduce the size as expiry approaches with the underlying near the strike, or close (accepting the bid-ask cost), or cross the position with a trader holding the opposite exposure at a fair price.
Conditions where it applies: Physically settled options (SPY), short legs whose strike is near the closing price.
Inputs needed: Distance of the close from each short strike, size of short legs, settlement style.
Parameters the author leaves open: How close to the strike counts as "pinned" (not specified).
Author's illustration / result: Short June 100 call, long June 100 put, long underlying (conversion), underlying at 100 at expiry: the trader cannot know whether the call is assigned, so he may wake up naked long or short many contracts (author's example).
How it could be measured with our data: For SPY 0DTE spreads with a short leg, measure from SPY 1-min data how often the 16:00 close is within, e.g., 0.05-0.25 dollars of the short strike, and the size of the after-hours / next-open move (overnight gap) that an unwanted 100-share-per-contract position would carry. Compare with the cost of closing the short leg at the 15:55-15:59 ask from the bid/ask data. SPX/XSP 0DTE (cash) avoids this.
Notes: The book's examples are conversions/reversals, but the rule applies to any short ATM leg.
```

<a id="m77"></a>
### 77. Legging risk: executing one leg at a time

```
Layer: 5 | 8
Method name: Execution (legging) risk of multi-leg trades
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 15 (Option Arbitrage), print p. ~272-273 (PDF p. 410-411)
What it claims to identify or do: The cost of building or unwinding a spread leg by leg.
Exact rule or number: Whenever a strategy is executed one leg at a time, prices can move adversely before the last leg is done, and the expected edge may disappear or the position may never be completed profitably. (See the Ch 10/11 entry: trade the harder leg first, or quote the whole spread as one package.)
Conditions where it applies: Any spread entered or exited in pieces.
Inputs needed: Time between leg fills, underlying volatility over that time, delta of the open leg.
Parameters the author leaves open: Acceptable legging time (not specified).
Author's illustration / result: Buying a call and selling a put (synthetic long) then finding the underlying lower than expected when selling it to complete a reversal (author's example).
How it could be measured with our data: Expected legging cost ~ |delta of first leg| x S x IV x sqrt(seconds / (390 x 60 x 252)) per share per SD; for 0DTE in fast afternoons compute it from SPY 1-min volatility and compare with the package (complex order) spread in the bid/ask data.
Notes: For 0DTE verticals, complex orders remove most of this risk.
```


## Chapter 16: Early Exercise of American Options

<a id="m78"></a>
### 78. American option lower bounds

```
Layer: 5 | 8
Method name: Arbitrage boundaries for American and European options
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~289-298 (PDF p. 428-438)
What it claims to identify or do: Floor and ceiling prices; detects options trading below parity.
Exact rule or number: American call >= max[0, S - X, (F - X)/(1 + r t)]; American put >= max[0, X - S, (X - F)/(1 + r t)], stock forward F = S(1 + r t) - D. European call on stock >= S - X/(1 + r t) - D. Upper bounds: American put <= X; European put <= X/(1 + r t); American call <= S; European call on stock <= S - D. No dividend and no interest -> American = European.
Conditions where it applies: Any listed option.
Inputs needed: S, X, r, t, D.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: futures 1,167, 6 months, 4%: 1,100 call floor 65.69 vs intrinsic 67.00. Stock 49.50, 6 months, 4%, dividend 1.30: European 45 call 4.08 < intrinsic 4.50, so American floor is 4.50.
How it could be measured with our data: Scan 0DTE SPY quotes for bid < intrinsic (deep ITM) near ex-dividend dates; check frequency.
Notes: none.
```

<a id="m79"></a>
### 79. Early exercise of calls (dividend test)

```
Layer: 8
Method name: Call early-exercise criterion and timing
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~298-301 (PDF p. 439-442)
What it claims to identify or do: When to exercise (or expect assignment on) an American call on a dividend-paying stock.
Exact rule or number: Exercise candidate if D > (price of companion OTM put) + X r t (interest cost of carrying the strike to expiry). Only the day before the stock goes ex-dividend can exercise be optimal; with no dividend before expiry, never exercise a call early. A short-stock position (lower effective rate) makes call exercise more likely.
Conditions where it applies: American calls on stock with dividend before expiry (SPY quarterly dividend).
Inputs needed: D, companion put price, X, r, t.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: S 100, 1 month, 6%, D 0.75 in 15 days, 90 put 0.20: interest 90 x 0.06/12 = 0.45; 0.75 > 0.65 -> exercise gains 0.10.
How it could be measured with our data: For SPY ITM calls held into an ex-dividend date (the day before), compute D - put - X r t from quotes; flags short-call assignment risk on 0DTE that expire on ex-div eve.
Notes: For 0DTE the interest term is near 0, so test reduces to D > OTM put price.
```

<a id="m80"></a>
### 80. Early exercise of puts and blackout period

```
Layer: 8
Method name: Put early-exercise criterion and dividend blackout
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~301-304 (PDF p. 442-445)
What it claims to identify or do: When a deep ITM American put should be exercised.
Exact rule or number: Exercise candidate if X r t > (companion OTM call price) + D. Blackout: no exercise while days to dividend < D / (X r / 365). Typical day: the day the dividend is paid (ex-date); otherwise any day the criterion holds.
Conditions where it applies: American puts on stock.
Inputs needed: X, r, t, D, companion call price.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: S 100, 2 months, 6%, D 0.40, 120 call 0.55: interest 120 x 0.06/6 = 1.20 > 0.95 -> gain 0.25. Daily interest 0.02; blackout 0.40/0.02 = 20 days.
How it could be measured with our data: Not relevant for 0DTE (t ~ 0 so X r t ~ 0); confirms 0DTE puts are not exercised early.
Notes: none.
```

<a id="m81"></a>
### 81. Daily test for immediate exercise

```
Layer: 8
Method name: Exercise today only if one day's gain exceeds one day's volatility value (theta of companion)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~305-306 (PDF p. 446-448)
What it claims to identify or do: Separates "candidate" from "exercise now".
Exact rule or number: Exercise now only if daily interest (intrinsic x r/365 for futures options) > |theta| of the companion OTM option; the delay until that holds is called fugit.
Conditions where it applies: American options satisfying the life-of-option criterion.
Inputs needed: Theta of companion option, daily interest.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: futures 100, 3 months, 8%, 80 put 0.15 (IV 24.68%): interest to expiry 0.40 > 0.15; daily interest 0.0044 < theta 0.0046 -> wait; exercise in about 4 days (theta 0.0043).
How it could be measured with our data: Not applicable to 0DTE.
Notes: none.
```

<a id="m82"></a>
### 82. Sell rather than exercise; buy protection when exercising

```
Layer: 8
Method name: Alternatives to early exercise
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~306-308 (PDF p. 448-450)
What it claims to identify or do: Better ways to realise an early-exercise decision.
Exact rule or number: If the option trades above intrinsic (and costs are small), sell it and replace with the underlying rather than exercise. Exercising a call = selling the companion put at a price of (put price + exercise gain); to keep protection, exercise and simultaneously buy the companion OTM put (if IV low; if IV high seek other protection).
Conditions where it applies: American options with early-exercise value.
Inputs needed: Option bid vs intrinsic; companion option price.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: exercising the 90 call (gain 0.10) is like selling the 90 put at 0.30; buying the 90 put at 0.20 restores protection at 0.10 less.
How it could be measured with our data: For deep ITM SPY options at exit, compare bid with intrinsic from quotes; deep ITM bids are usually at or below parity (author), so exercise may be the better exit.
Notes: Author says deep ITM options are illiquid, so selling usually gets no more than intrinsic.
```

<a id="m83"></a>
### 83. American premium and optimal exercise point

```
Layer: 5
Method name: Size of the early-exercise premium and model choice
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~309-311, 316-317 (PDF p. 451-454, 462-463)
What it claims to identify or do: How much more an American option is worth; which model to use.
Exact rule or number: With a true American model, exercise is optimal when value = parity and delta = 100. Deep ITM call premium over European -> D - X r (days from ex-date to expiry)/365; deep ITM put premium -> X r (days after dividend)/365. Premium is larger at lower volatility. Binomial (Cox-Ross-Rubinstein) preferred for discrete dividends; Barone-Adesi-Whaley treats dividends as a continuous yield. Input errors matter more than American vs European model choice.
Conditions where it applies: Stock options with dividends.
Inputs needed: D, X, r, days.
Parameters the author leaves open: none.
Author's illustration / result: Author's example: 7 weeks, 6%, D 1.00 in 4 weeks, vol 25%: 90 call premium -> 1.00 - 90 x 0.06 x 22/365 = 0.67; 110 put -> 110 x 0.06 x 21/365 = 0.38.
How it could be measured with our data: Not needed for 0DTE except on ex-dividend days for SPY.
Notes: Pseudo-American shortcut: max of BS value expiring the day before ex-date and BS value with S - D.
```

<a id="m84"></a>
### 84. American synthetic delta exceeds 100

```
Layer: 6
Method name: Delta of American conversions/boxes is not neutral
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~313-314 (PDF p. 456-458)
What it claims to identify or do: Hidden delta in "neutral" positions with American options.
Exact rule or number: For American options call delta - put delta (same K, T) can exceed 100 because ITM American delta reaches 100 sooner; higher volatility keeps it closer to 100. Conversions, reversals, boxes and rolls may not be delta neutral.
Conditions where it applies: SPY-style American options with dividends.
Inputs needed: American model deltas.
Parameters the author leaves open: Magnitude (Figure 16-12 not extracted).
Author's illustration / result: Figure 16-12 (not readable). Box 100/110 American values ~9.99 to ~10.57 depending on exercise cases (author's example: 24 days, 6%, D 0.60 in 9 days; European box 9.96).
How it could be measured with our data: Low priority for 0DTE.
Notes: none.
```

<a id="m85"></a>
### 85. Assignment risk test

```
Layer: 8 | 6
Method name: "Would I exercise it if I owned it?" assignment test and cash squeeze
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 16 (Early Exercise of American Options), print p. ~317-320 (PDF p. 463-466)
What it claims to identify or do: Predicts early assignment on short options.
Exact rule or number: If, as the owner, you would logically exercise now, expect assignment. Assignment is random across open interest; more open interest -> lower chance per contract. Short deep ITM options can cause a cash squeeze on assignment; keep enough capital to avoid forced liquidation. Dividend play: sell deep ITM call + buy stock before ex-date; if not assigned, gain ~ D; in efficient markets most calls are assigned.
Conditions where it applies: Short American options (SPY spread short legs near ex-dividend).
Inputs needed: Early exercise criterion, open interest, capital.
Parameters the author leaves open: Capital buffer size.
Author's illustration / result: Author's example: S 98.75, 5 days, D 1.00 tomorrow, sell 90 call at 8.75 + buy stock: assigned -> break even; not assigned -> +1.00. Market maker may quote ITM 85/90 call spread 5.00 bid and 5.00 ask before ex-date.
How it could be measured with our data: For SPY verticals with an ITM short call held on the day before ex-dividend, flag; otherwise 0DTE short legs at expiry are settled, not early-assigned.
Notes: Expiration pin risk is not discussed in these chapters.
```


## Chapter 17: Hedging with Options

<a id="m86"></a>
### 86. Protective put strike choice

```
Layer: 5 | 6
Method name: Protective option = insurance with deductible = strike distance
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~322-324 (PDF p. 470-473)
What it claims to identify or do: Prices the protection/cost tradeoff by strike.
Exact rule or number: Max loss of hedged position = (S - X) + premium for a long underlying with a put (or (X - S) + premium for a short with a call). Higher deductible -> lower premium. Long underlying + long put = synthetic long call.
Conditions where it applies: Hedging an existing directional position.
Inputs needed: S, X, premium.
Parameters the author leaves open: Strike choice (hedger's risk tolerance).
Author's illustration / result: Author's example: EUR 1m short, spot 1.35: 1.40 call at 0.02 costs $20,000; 1.45 call at 0.01 costs $10,000; 1.35 call at 0.04 costs $40,000.
How it could be measured with our data: For a SPY share position from a 1-5 day signal, compare adding 0DTE puts at several strikes (cost from quotes) vs realized drawdown in 1-min data.
Notes: none.
```

<a id="m87"></a>
### 87. Covered write breakeven and strike choice

```
Layer: 5
Method name: Covered call protection and upside cap
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~325-327 (PDF p. 474-477)
What it claims to identify or do: How much downside a written call covers and how much upside is kept.
Exact rule or number: Downside breakeven = S - call premium; maximum gain = (X - S) + premium (time premium only if ITM). ITM call: more protection, little upside; OTM: less protection, more upside; ATM: maximum time premium, best if market stays flat. Long underlying + short call = synthetic short put.
Conditions where it applies: Long underlying with mild or uncertain view.
Inputs needed: S, X, premium.
Parameters the author leaves open: Strike.
Author's illustration / result: Author's example: stock 100; sell 95 call at 6.50 -> breakeven 93.50, max profit = time premium 1.50; sell 105 call at 2.00 -> protection to 98, upside to 105.
How it could be measured with our data: Not a directional-signal tool; optional test of selling 0DTE OTM calls against SPY shares held for 1-5 day signals.
Notes: none.
```

<a id="m88"></a>
### 88. Buy or sell protection by implied volatility

```
Layer: 5
Method name: Hedge choice by IV vs expected volatility; delta-target hedging
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~328, 331-333 (PDF p. 478, 483-485)
What it claims to identify or do: Selects option purchase vs sale and number of options for a hedge.
Exact rule or number: If IV low vs expected vol, buy protective options; if high, sell covered options. In high-IV markets buy as few options and/or sell as many as possible; in low-IV markets buy as many and/or sell as few as possible. Hedge a fraction f of a position with options totalling delta f x 100 per unit (e.g., 50% -> one -50 delta put, not several OTM puts, when IV high). If IV high and only downside protection is wanted, use futures/forward instead of options. Verticals used as hedges: work around the ATM option (sell ATM when IV high, buy ATM when IV low).
Conditions where it applies: Hedging a directional position.
Inputs needed: IV, forecast vol, target hedge fraction, deltas.
Parameters the author leaves open: Hedge fraction.
Author's illustration / result: Author's example: underlying 100, low IV, hedge 50% of a short with two 110 call calendars of +25 delta; high IV, sell three 90 call calendars of +25 delta to hedge 75%.
How it could be measured with our data: For SPY positions from 1-5 day signals, simulate hedges with 0DTE options at f = 25/50/75% delta; compare with share reductions.
Notes: Footnote: wildly overpriced options usually have a valid reason.
```

<a id="m89"></a>
### 89. Collar equals a vertical spread

```
Layer: 5
Method name: Collar (long underlying + long put + short call) as a bull vertical
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~328-331 (PDF p. 478-482)
What it claims to identify or do: Cost-reduced protection with known Greeks.
Exact rule or number: Long collar = bull vertical; short collar = bear vertical; always positive (negative) delta. Closer to the protective option: positive gamma, negative theta, positive vega; closer to the covered option: the reverse. Zero-cost collar when both premiums equal.
Conditions where it applies: Hedging long or short underlying.
Inputs needed: Strikes, premiums.
Parameters the author leaves open: Strikes.
Author's illustration / result: Author's example: stock 100, buy 95 put, sell 105 call.
How it could be measured with our data: Equivalent to the vertical analysis on 0DTE quotes.
Notes: none.
```

<a id="m90"></a>
### 90. Volatility of returns lowers compound return

```
Layer: 6
Method name: Volatility drag and Sharpe ratio
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~334-335 (PDF p. 486-488)
What it claims to identify or do: Shows why reducing return volatility can raise terminal wealth.
Exact rule or number: Compound return = product of (1 + r_i), lower than arithmetic mean when returns vary; Sharpe ratio = mean return / standard deviation of returns (sometimes excess over risk-free).
Conditions where it applies: Comparing strategies over many periods.
Inputs needed: Periodic returns.
Parameters the author leaves open: Period length.
Author's illustration / result: Author's example: means 9%, 10%, 12% give 5-year totals +44.29%, +37.49%, +33.20%; steady 8% a year gives +46.93%.
How it could be measured with our data: Compute daily and trade-level Sharpe and compound growth of est. 0DTE P&L 2022-2025 per structure.
Notes: none.
```

<a id="m91"></a>
### 91. Option replication (portfolio insurance) fails when vol jumps

```
Layer: 6
Method name: Dynamic replication of a protective option and its 1987 failure
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 17 (Hedging with Options), print p. ~335-337 (PDF p. 488-491)
What it claims to identify or do: Replicating a put by trading the underlying to a model delta.
Exact rule or number: Hold delta x original shares of the replicated call (e.g., delta 75 -> keep 750 of 1,000 shares; delta 60 -> 600). Cost of replication rises sharply if realized volatility exceeds the model input or prices gap.
Conditions where it applies: No listed option available.
Inputs needed: Model delta, volatility estimate.
Parameters the author leaves open: Rebalance frequency.
Author's illustration / result: Author's example: 1987 crash, volatility input too low, replication costlier than expected; strategies fell out of favour.
How it could be measured with our data: Low priority; listed 0DTE options exist.
Notes: Lesson: a bought option protects against gaps; a replicated one does not.
```


## Chapter 18: The Black-Scholes Model

<a id="m92"></a>
### 92. At-the-forward option value: the 40% rule

```
Layer: 5
Method name: ATM option value ~ 0.4 x F x sigma x sqrt(t)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 18 (The Black-Scholes Model), print p. ~349-351 (PDF p. 509-512 and footnote PDF p. 520)
What it claims to identify or do: Quick value of an ATM call or put (and so of a straddle) without a computer; ties premium to the expected size of the move.
Exact rule or number: Expected value at expiry of an at-the-forward European option ~ 0.4 x F x sigma x sqrt(t) (more exactly 0.399 = peak of the standard normal density); theoretical value ~ that / (1 + r t) (or x e^(-rt)). Applies to calls and puts equally (put-call parity). The approximation is slightly too high as sigma x sqrt(t) grows, because ATM vega falls slightly with higher volatility.
Conditions where it applies: Options at (or very near) the forward price; European exercise.
Inputs needed: Forward (spot for 0DTE), volatility, time in years, rate.
Parameters the author leaves open: None.
Author's illustration / result: One-year ATF 100 option: 0.399 per vol point, so 7.98 at 20% vol and 13.965 at 35%; ATF 50 call at 20% = 3.99, 125 call = 9.975. Strike 65, 18% vol, 3 months: expected value ~ 0.4 x 65 x 0.18 x 0.5 = 2.34; with 4% rates ~ 2.34 / 1.01 = 2.32. At 40% vol and 2 years the approximation gives ~14.7 vs a true Black-Scholes expected value of 14.48 (author's example).
How it could be measured with our data: ATM 0DTE straddle ~ 0.8 x S x IV x sqrt(t). Since 0.8 ~ sqrt(2/pi), this equals the expected absolute move under a normal distribution (our link, not the author's). So the straddle price is the market's expected absolute move to the close: compare the 0DTE ATM straddle mid at each minute with the realized |close - S| from SPY 1-min data (2016-2023 for realized, Nov 2025 - Jul 2026 for quotes). A directional long call or put at the money needs the move in the chosen direction to exceed ~0.4 x S x IV x sqrt(t) plus the spread just to break even at expiry.
Notes: The approximation is for the at-the-forward strike; for 0DTE forward ~ spot.
```

<a id="m93"></a>
### 93. Delta is N(d1), probability is N(d2); a straddle at the forward is long delta

```
Layer: 5
Method name: Delta-neutral straddle price
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 18 (The Black-Scholes Model), print p. ~351-352 (PDF p. 512-513)
What it claims to identify or do: Where a straddle is truly delta neutral, so that a "neutral" structure does not hide a directional bias.
Exact rule or number: Call delta = N(d1); probability of finishing in the money = N(d2) < N(d1). Put delta = call delta - 100. An at-the-forward call has delta slightly above 50, so the at-the-forward straddle has a small positive delta. The straddle is exactly delta neutral when d1 = 0, i.e. at S = X x e^(-(r + sigma^2/2) t): below the strike by a factor that grows with time and volatility.
Conditions where it applies: Building straddles/strangles or delta-neutral spreads.
Inputs needed: Strike, volatility, time, rate.
Parameters the author leaves open: None.
Author's illustration / result: With 0 interest, the delta-neutral price of a 100 straddle is close to 100 at low vol and well below 100 at high vol and long time (author's figure 18-7; values not legible in extract).
How it could be measured with our data: For 0DTE, sigma^2 t / 2 is tiny (e.g. 15% vol, 1 day: 0.0045%), so the effect is negligible; confirm in the bid/ask data that ATM 0DTE call and put deltas sum to ~0. Matters only for multi-day holds at high IV.
Notes: Mainly a check; little decision impact for 0DTE.
```

<a id="m94"></a>
### 94. Where gamma, theta and vega peak

```
Layer: 5
Method name: Critical underlying prices for maximum gamma, theta and vega
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 18 (The Black-Scholes Model), print p. ~352-355 (PDF p. 514-518)
What it claims to identify or do: Locate the strike with the most gamma or the most vega per contract.
Exact rule or number: With zero cost of carry (b = 0), maximum gamma and maximum theta occur at the same underlying price, slightly ABOVE the strike; maximum vega occurs slightly BELOW the strike. Raising rates (b > 0) lowers the price of maximum gamma and vega and raises the price of maximum theta. Maximum gamma is where speed = 0, maximum theta where charm = 0, maximum vega where vanna = 0. For stock options with positive rates, vega can fall with more time (10% rate: beyond 33 months; 20% rate: beyond 10 months).
Conditions where it applies: Fine strike choice; long-dated stock options for the vega exception.
Inputs needed: Strike, volatility, time, rate.
Parameters the author leaves open: Exact formulas for the critical prices are in an image (not legible in extract).
Author's illustration / result: Figures 18-8 to 18-11 for a one-year 100 option (author's example; values not legible).
How it could be measured with our data: For 0DTE the offsets are a fraction of a strike interval; check in the bid/ask data whether the highest-gamma strike is the first strike above SPY. Low decision weight.
Notes: The long-dated vega exception does not apply to 0DTE.
```


## Chapter 19: Binomial Option Pricing

<a id="m95"></a>
### 95. Gamma rent: break-even move per interval is one standard deviation

```
Layer: 5 | 8
Method name: Gamma rent / break-even movement for a long or short gamma position
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 19 (Binomial Option Pricing), print p. ~369 (PDF p. 538-539)
What it claims to identify or do: How much the underlying must move over a period for a long option (hedged) to earn back its time decay, or for a short option to lose it.
Exact rule or number: A volatility position "rents" gamma at a cost equal to theta. A delta-neutral position bought at theoretical value just breaks even over an interval if the underlying moves by one standard deviation over that interval: |move| = S x sigma x sqrt(dt), with sigma the volatility at which it was priced (the implied vol). Moves larger than 1 SD favour the long-gamma side; smaller moves favour the short-gamma side. The approximation is good for short intervals with plenty of time left, and worse over long intervals or with very little time left (theta changes quickly then).
Conditions where it applies: Any long or short gamma position, delta neutral.
Inputs needed: Price, implied vol at entry, interval length.
Parameters the author leaves open: None.
Author's illustration / result: Binomial up move u = 1.05 per step of t/n = 0.25 years implies sigma = ln(1.05)/0.5 = 9.76% (author's example).
How it could be measured with our data: For a 0DTE ATM long, the per-interval break-even move is S x IV x sqrt(k / (390 x 252)) for k minutes. Count, in SPY 1-min 2016-2023, how often k-minute |moves| exceed this by time of day; with Nov 2025 - Jul 2026 IVs, compare realized vs implied 1-SD per interval directly. The author warns the rule degrades near expiry, which is exactly 0DTE: test it per hour of the day.
Notes: For a directional (unhedged) long option, the break-even also needs the move in the right direction; see the 40% rule entry.
```


## Chapter 20: Volatility Revisited

<a id="m96"></a>
### 96. Realized volatility dominates implied volatility as holding period lengthens

```
Layer: 5 | 8
Method name: Realized-vs-implied dominance by holding period
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20 (Volatility Revisited), print p. ~380-381 (PDF p. 555-557)
What it claims to identify or do: Tells which volatility decides P&L: the longer an option position is held, the more its result depends on the underlying's realized volatility and the less on changes in implied volatility; held to expiry, only realized volatility matters.
Exact rule or number: Short holding -> P&L ~ vega x change in IV. Long holding / to expiry -> P&L ~ gamma/theta exchange driven by realized vol; IV change irrelevant at expiry.
Conditions where it applies: Any option position, especially delta-hedged or straddle-type; strongest for positions carried to expiration (0DTE is the extreme case: IV change matters only intraday-to-exit, expiry value depends only on the realized path).
Inputs needed: Planned holding period, position vega, gamma, theta, IV path, realized path.
Parameters the author leaves open: Where the cross-over from "IV-driven" to "RV-driven" lies.
Author's illustration / result: author's example: S=100, 8 weeks, IV 20%, buy 100 straddle at 6.25. IV jumps instantly to 22% -> 6.87 (+0.62). IV rises to 22% over 3 weeks with S unchanged -> 5.43 (-0.82). IV drops instantly to 18% -> 5.62 (-0.63), but if S jumps to 105 at the same time -> 7.09 (+0.84); to 95 -> 6.87 (+0.62).
How it could be measured with our data: SPY 0DTE bid/ask Nov 2025-Jul 2026: decompose each simulated long-option trade's P&L into vega x dIV (entry-to-exit IV from mid) versus delta/gamma path P&L; tabulate the share explained by each by holding time (15, 30, 60, 90 min, to close).
Notes: No numeric threshold given.
```

<a id="m97"></a>
### 97. Historical volatility: sample standard deviation, log returns, zero mean

```
Layer: 5
Method name: Close-to-close historical volatility conventions
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~381-383 (PDF p. 557-560)
What it claims to identify or do: Standard way to compute historical volatility as an estimate of future realized volatility.
Exact rule or number: sigma_ann = sqrt( sum_i r_i^2 / (n-1) ) x sqrt(periods per year), with r_i = ln(P_i / P_{i-1}); mean assumed 0 (zero-mean convention); divide by n-1 (sample SD) because it is used to forecast. Trading-day year 250-260 days (typically 252); a 365-day calendar with 0 returns on non-trading days gives almost identical results (S&P 500 three-month vol, 2001-2010). Daily returns preferred to weekly because more data points (91 vs 13 in 3 months) smooth the estimate; weekly fluctuates slightly more but has the same character.
Conditions where it applies: Exchange-traded underlyings, settlement-to-settlement returns.
Inputs needed: Price series, sampling interval, annualization factor.
Parameters the author leaves open: Look-back length; choice of 252 vs 365 (said not to matter much).
Author's illustration / result: author's example: S&P 500 3-month HV computed with 252 vs 365 days, 2001-2010, graphs "almost indistinguishable"; gold daily vs weekly HV similar.
How it could be measured with our data: SPY 1-minute 2016-2023: compute daily close-to-close HV (zero-mean, n-1) and compare with 1-minute-sampled realized vol; check how well each forecasts next-day / next-90-minute realized range.
Notes: Zero mean: a series rising 1% every day would otherwise show 0 volatility.
```

<a id="m98"></a>
### 98. Parkinson extreme-value (high-low) estimator

```
Layer: 5
Method name: Parkinson high-low volatility
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~383-384 (PDF p. 560-561)
What it claims to identify or do: Captures intraday movement that close-to-close misses (a day that swings wildly but closes unchanged); usable when no reliable settlement prices exist.
Exact rule or number: sigma_ann = sqrt( (1/(4 n ln 2)) x sum_i [ln(h_i / l_i)]^2 ) / sqrt(t), where h_i, l_i = high and low of interval i, n = number of intervals, t = interval length in years (dividing by sqrt(t) = multiplying by sqrt(intervals per year)).
Conditions where it applies: Markets trading continuously during the measured interval.
Inputs needed: High and low per interval.
Parameters the author leaves open: Interval length; look-back.
Author's illustration / result: author's example: EuroStoxx 50 3-month vol 2001-2010: Parkinson and Garman-Klass consistently lower than close-to-close, because the index is calculated only ~10 hours a day (09:00-18:50) and the overnight move is unobserved.
How it could be measured with our data: SPY 1-minute 2016-2023: daily Parkinson from RTH high/low, and intraday Parkinson on 15-90 minute windows; compare forecast error versus close-to-close for next-window realized vol.
Notes: Formula image did not extract from the PDF; the standard Parkinson (1980) form is written here.
```

<a id="m99"></a>
### 99. Garman-Klass open-high-low-close estimator

```
Layer: 5
Method name: Garman-Klass volatility
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~384 (PDF p. 561)
What it claims to identify or do: Extends Parkinson with open and close prices for a more efficient estimate.
Exact rule or number: sigma_ann = sqrt( (1/n) x sum_i { 0.5 [ln(h_i/l_i)]^2 - (2 ln 2 - 1) [ln(c_i/o_i)]^2 } ) / sqrt(t); o_i = open, c_i = close, t = interval length in years.
Conditions where it applies: Continuous trading during the interval; biased low when the market is closed part of the day.
Inputs needed: OHLC per interval.
Parameters the author leaves open: Interval, look-back.
Author's illustration / result: author's example: EuroStoxx 50, lower than close-to-close (see Parkinson entry).
How it could be measured with our data: SPY 1-minute 2016-2023: GK on RTH bars (daily, or per 15-90 min window); compare with close-to-close and Parkinson.
Notes: Formula image did not extract; standard Garman-Klass (1980) form written here.
```

<a id="m100"></a>
### 100. Blending intraday estimator with close-to-close for partial-day markets

```
Layer: 5
Method name: Open-hours weighting of range and close-to-close estimators
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~385-386 (PDF p. 562-563)
What it claims to identify or do: Corrects the downward bias of range estimators when the market is closed part of the day.
Exact rule or number: Garman-Klass suggestion: weight the range estimator (Parkinson or GK) by the fraction of the 24-h day the market is open, rest to close-to-close. Natenberg's practical alternative: weight the two equally (50/50), because range estimators are more accurate while trading is continuous. The choice of estimator is said to make little difference in practice; interpreting the data matters more.
Conditions where it applies: Index/stock markets open only part of the day (SPY RTH 6.5 h of 24 h = 27%).
Inputs needed: OHLC, open-hours fraction.
Parameters the author leaves open: Exact GK weighting formula not given.
Author's illustration / result: not specified beyond EuroStoxx graph.
How it could be measured with our data: SPY 1-minute 2016-2023: test 27/73 vs 50/50 blends as forecasts of next-day close-to-close realized vol; for 0DTE, the overnight gap is irrelevant to same-day options, so the intraday estimator alone may be the right input.
Notes: Author: "it probably does not make much difference which method is chosen".
```

<a id="m101"></a>
### 101. Volatility mean reversion and S&P 500 mean level

```
Layer: 5
Method name: Mean-reverting volatility; S&P 500 long-run level
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~386-388 (PDF p. 564-566)
What it claims to identify or do: Volatility is serially correlated (next period close to last) and mean reverting (pulled toward a long-run level), unlike price.
Exact rule or number: S&P 500 Index 3-month HV mean "somewhere between 15 and 20 percent" (2001-2010). Bund ~5%. Gold returned to 10-20% after ranging 9% to over 40%. Forecast above mean -> expect decline; below mean -> expect rise.
Conditions where it applies: Almost all traded underlyings.
Inputs needed: Long history of HV.
Parameters the author leaves open: Speed of reversion; mean must be estimated per market.
Author's illustration / result: author's example: graphs for S&P 500, gold, Bund 2001-2010.
How it could be measured with our data: SPY 1-minute 2016-2023: daily realized vol series; fit AR(1) on log RV to get mean and half-life; check whether 0DTE IV at the open (Nov 2025-Jul 2026) over/under the mean predicts the sign of IV-RV.
Notes: Trending in volatility also noted (technical analysis may apply in modified form), no rule given.
```

<a id="m102"></a>
### 102. Volatility cone (term structure of realized volatility)

```
Layer: 5 | 6
Method name: Volatility cone: min/avg/max realized vol by window length
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~388-391 (PDF p. 566-570)
What it claims to identify or do: Shows the range realized vol can take over windows of different length; short windows vary far more, so short-horizon volatility is harder to predict.
Exact rule or number: S&P 500, all windows 2001-2010: 2-week realized vol min ~5%, max just over 100%, average ~18%; 300-week min ~14%, max 24%, average ~19%. Shape is conic, narrowing with window length. Offsetting rule: long-dated options have larger vega, so a 2-3 point vol error on a long-term option can cost more than a 5-6 point error on a short-term option.
Conditions where it applies: Any underlying; use to judge whether an IV sits at an extreme of the realized distribution for the option's life.
Inputs needed: Rolling realized vol for windows matched to option lives.
Parameters the author leaves open: Percentile bands; data span.
Author's illustration / result: author's example: Figures 20-6 to 20-8 (S&P 500, gold, Bund), windows 2 to 300 weeks.
How it could be measured with our data: SPY 1-minute 2016-2023: build an intraday cone for 15, 30, 60, 90 min and full-day windows (annualized); place each 0DTE IV (Nov 2025-Jul 2026) on the cone percentile for its remaining time to close.
Notes: Cites Burghardt and Lane (1990) for cones.
```

<a id="m103"></a>
### 103. Weighted historical-volatility forecast matched to option life

```
Layer: 5
Method name: Life-matched weighting of historical volatilities
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~391-393 (PDF p. 570-573)
What it claims to identify or do: Builds a volatility forecast from several look-back HVs, putting most weight on the look-back closest to the option's remaining life (serial correlation), and toward the long-run mean for long-dated options (mean reversion).
Exact rule or number: forecast = sum_k w_k x HV_k, sum w_k = 1. Author weights for HV(6w,12w,26w,52w) = (28%,22%,19%,18%): equal 25% each -> 21.75%; recency 40/20/20/20 -> 23.0%; regressive 40/30/20/10 -> 23.4%; 5-month option (peak on 26w) 15/25/35/25 -> 20.85%; 3-month option (peak on 12w) 25/35/25/15 -> 22.15%. For very long options the forecast -> long-term mean.
Conditions where it applies: When only overlapping HV windows are available; ideally windows exactly equal to option life.
Inputs needed: HVs over several windows; option time to expiry; long-run mean.
Parameters the author leaves open: The weights themselves (illustrative only).
Author's illustration / result: author's example: numbers above.
How it could be measured with our data: SPY 1-minute 2016-2023: for a 90-minute or rest-of-day horizon, combine last-30-min, last-90-min, today-so-far and prior-day realized vol with weights peaked at the window nearest the horizon; fit weights by regression on next-window RV and compare with 0DTE IV as forecasts.
Notes: Overlapping windows are not independent, so not a true time series.
```

<a id="m104"></a>
### 104. EWMA variance forecast (lambda 0.94) and GARCH components

```
Layer: 5 | 6
Method name: Exponentially weighted moving average variance
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~393-394 (PDF p. 573-574)
What it claims to identify or do: Time-series forecast of next-period variance giving more weight to recent returns.
Exact rule or number: sigma^2_next = sum_i alpha_i r_i^2, sum alpha_i = 1, alpha_n > alpha_{n-1}; weights alpha_i proportional to lambda^(n-i) (normalized: alpha_i = (1-lambda) lambda^(n-i) / (1-lambda^n)), 0 < lambda < 1. Smaller lambda -> more weight on recent returns; lambda -> 1 -> equal weights 1/n. Common risk-management choice lambda ~ 0.94. GARCH adds (a) correlation of successive return magnitudes (large follows large) and (b) a mean-reversion speed; EWMA ignores both.
Conditions where it applies: Return series (true time series).
Inputs needed: Returns, lambda.
Parameters the author leaves open: lambda (0.94 only as common value); GARCH parameters not given.
Author's illustration / result: not specified.
How it could be measured with our data: SPY 1-minute 2016-2023: EWMA on 1-minute or 5-minute squared returns (tune lambda for the intraday sampling; 0.94 is a daily-data value) to forecast next 15-90 min RV; compare with GARCH(1,1) and with 0DTE IV.
Notes: Weight-formula image did not extract; the normalized geometric form is standard and meets the stated constraints.
```

<a id="m105"></a>
### 105. Implied volatility as predictor of future realized volatility (S&P 500)

```
Layer: 5
Method name: IV over-prediction of S&P 500 realized volatility (variance premium)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~394-398 (PDF p. 574-579)
What it claims to identify or do: IV is an imperfect forecast; in normal conditions S&P 500 options are overpriced; realized vol leads implied (IV reacts after RV moves).
Exact rule or number: 2002-2010, 3- and 12-month ATM SPX IV vs subsequent realized: for much of the period IV was too high by up to 10 vol points; 2008: 3-month IV once too low by almost 50 points and once too high by 20 points; 10-point misses not uncommon in other years. Interpretation: buyers pay an insurance premium for rare vol explosions; market makers add hedging cost; model weaknesses.
Conditions where it applies: S&P 500 index options, normal regimes; exceptions in crises.
Inputs needed: ATM IV, subsequent realized vol over the option's life.
Parameters the author leaves open: No size of premium by regime or maturity beyond the above.
Author's illustration / result: author's example: Figures 20-9 to 20-11.
How it could be measured with our data: SPY 0DTE bid/ask Nov 2025-Jul 2026 + SPY 1-minute (need 2025-26 minute bars): for each day and entry time, ATM 0DTE IV vs realized vol from entry to close; distribution of IV-RV in vol points; estimated 0DTE P&L 2022-2025: check whether long-option P&L is negative on average (premium) and concentrated in few days.
Notes: Implies default choice for a directional view: avoid paying for premium unless the view's expected move exceeds the IV-implied move (see break-even entries elsewhere).
```

<a id="m106"></a>
### 106. Why positions are closed early: implied-volatility changes

```
Layer: 8
Method name: Early close driven by implied-volatility moves
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~398 (PDF p. 579)
What it claims to identify or do: Lists reasons to exit before expiry: target profit reached, risk became too large, capital better used elsewhere; the common primary cause is a change in implied volatility, so each position needs an IV-scenario plan.
Exact rule or number: Not numeric: before entry, compute P&L under IV up/down shocks as well as price shocks.
Conditions where it applies: Any option position not held to expiry.
Inputs needed: Position vega (and how vega changes), IV scenarios.
Parameters the author leaves open: Target, risk limit, IV shock sizes.
Author's illustration / result: not specified.
How it could be measured with our data: SPY 0DTE bid/ask: track intraday ATM IV change from 9:45 to exit; measure how often an exit decision (target/stop) was triggered mainly by IV change vs underlying move.
Notes: not specified.
```

<a id="m107"></a>
### 107. Term-structure-adjusted vega (whippiness factor)

```
Layer: 6
Method name: Vega weighted by relative IV moves across expiries
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~398-402 (PDF p. 579-584); also Ch 21, print p. ~432-433 (PDF p. 624-625)
What it claims to identify or do: Summed vega misstates IV risk because short-dated IV moves more than long-dated IV (mean reversion); scale each expiry's vega by its IV beta to a primary month.
Exact rule or number: Adjusted vega = sum_m vega_m x beta_m, beta_m = dIV_m / dIV_primary. Term-structure model needs three inputs: primary month, mean volatility, "whippiness" factor. Front-month IV is unstable near expiry and often inconsistent with the other months, so many traders evaluate front-month positions separately and use a non-front primary month. In Ch 21 example: June moves 75% and August 50% of April's move around a 30% mean (April 34.27, June 33.20, August 32.14).
Conditions where it applies: Multi-expiry positions.
Inputs needed: Vega by expiry, IV betas.
Parameters the author leaves open: The term-structure model ("home grown").
Author's illustration / result: author's example: vegas Apr +15, Jun -36, Aug -21, Oct +42 sum to 0; with April IV +3 (to 28) and Jun +2, Aug +1.5, Oct +1.1: P&L = -12.30; betas 0.67/0.50/0.37 give adjusted vega -4.08 per April vol point.
How it could be measured with our data: SPY 0DTE vs 1-7 DTE quotes (if the bid/ask set holds them): regress daily change in 1-7 DTE ATM IV on 0DTE ATM IV change to get betas; check how unstable 0DTE IV is relative to the curve.
Notes: For pure 0DTE trades single-expiry, so mainly a warning that 0DTE IV should not be inferred from the rest of the curve.
```

<a id="m108"></a>
### 108. Calendar-spread implied volatility (quick estimate)

```
Layer: 5
Method name: Implied volatility of a calendar spread
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~406-410 (PDF p. 590-595)
What it claims to identify or do: Finds which expiry is mispriced relative to its neighbours by solving for the single vol that prices the spread.
Exact rule or number: Exact: solve one sigma that makes model value(O2) - value(O1) = market spread price. Quick ATM approximation: IV_spread (in whole vol points) ~ (O2 - O1) / (V2 - V1), with V = vega per vol point. Downward-sloping term structure -> all spread IVs fall below the curve; upward -> above.
Conditions where it applies: ATM calendars (vega roughly constant in vol).
Inputs needed: Prices and vegas of both options.
Parameters the author leaves open: Best-fit term-structure model.
Author's illustration / result: author's example: EuroStoxx Feb/Mar 2010 IVs 29.61% / 28.06%, ATM calls 2.31 / 3.80, spread 1.49 -> spread IV 25.94%; June under-priced, September over-priced -> buy Apr/Jun, sell Jun/Sep calendar (time butterfly).
How it could be measured with our data: SPY 0DTE vs 1DTE ATM quotes (if available): compute 0DTE/1DTE forward vol daily; check whether event days (FOMC, CPI) show forward-vol spikes and whether they are realized.
Notes: Settlement prices may not reflect tradable prices.
```

<a id="m109"></a>
### 109. Forward volatility between two expiries

```
Layer: 5
Method name: Forward volatility formula
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 20, print p. ~410-412 (PDF p. 595-598)
What it claims to identify or do: Gives the volatility implied for the period between two expiries (variance is additive in time).
Exact rule or number: sigma_f = sqrt( (sigma2^2 x t2 - sigma1^2 x t1) / (t2 - t1) ); generally sigma_total^2 x (t_n - t_0) = sum_i sigma_i^2 x (t_i - t_{i-1}).
Conditions where it applies: Consecutive expiries on the same underlying.
Inputs needed: IVs and times of both expiries.
Parameters the author leaves open: none.
Author's illustration / result: author's example: forward vol graph (Fig 20-21) has the same shape as the calendar-spread IV graph; both flag mispriced months.
How it could be measured with our data: SPY 0DTE bid/ask: split a day into intraday segments: IV at 10:00 for close vs IV at 12:00 for close gives the implied 10:00-12:00 forward variance; compare with realized 1-minute variance in that segment (SPY minute bars 2025-26 needed). Also 0DTE vs 1DTE gives overnight + next-day forward vol.
Notes: Additivity of variance is also the basis for separating overnight from intraday variance.
```


## Chapter 21: Position Analysis

<a id="m110"></a>
### 110. Scenario (what-if) analysis instead of current Greeks

```
Layer: 6 | 8
Method name: Scenario analysis over price, volatility and time
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21 (Position Analysis), print p. ~415-421 (PDF p. 602-610)
What it claims to identify or do: Greeks describe risk only at current conditions; a position with all Greeks 0 can still lose. Evaluate value and Greeks over a grid of underlying prices, volatilities and times.
Exact rule or number: Directional rules for deltas: raising volatility moves call deltas toward +50 and put deltas toward -50; lowering volatility or passing time moves deltas away from 50 (OTM -> 0, ITM -> 100). Gamma, theta, vega are largest ATM, so they migrate with the price toward whichever strike the price approaches. Positive gamma always has negative theta (and vice versa); gamma and vega may have the same or opposite sign. Graph reading: upper-left to lower-right = negative delta; "frown" = negative gamma, "smile" = positive gamma.
Conditions where it applies: Any multi-leg or hedged option position.
Inputs needed: Pricing model, grid of S, sigma, t.
Parameters the author leaves open: Grid ranges.
Author's illustration / result: author's example: S=99.60, 9 weeks, 18% vol; long 10 Sep 95 puts, short 10 Sep 105 calls, long 5 underlying: delta, gamma, theta, vega all 0 now; becomes delta negative whether price rises or falls; if vol rises and deltas go to 30, delta = (10 x -30) - (10 x 30) + 500 = -100; if vol falls (deltas 20) delta = +100; with time passing the 5 underlying dominate -> positive delta. Value graphs at 14%, 18%, 22% vol.
How it could be measured with our data: SPY 0DTE bid/ask: for each candidate structure (long call, vertical, ratio) build a grid of SPY move (-30 to +30 bp), IV change (-5 to +5 points) and time (15-90 min) using Black-Scholes on the quote surface; check realized P&L against the grid prediction.
Notes: For 0DTE, the "time passes" axis dominates; delta migration away from 50 is fast.
```

<a id="m111"></a>
### 111. Net contract position (tail exposure)

```
Layer: 6
Method name: Upside and downside net contract position
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~422-424 (PDF p. 611-613)
What it claims to identify or do: Shows what the position becomes after a very large move when all options are deep ITM or worthless; reveals unlimited tail risk hidden by small Greeks.
Exact rule or number: Upside position = (net calls) + (underlying contracts); downside position = -(net puts) + (underlying contracts), i.e. long puts act as short underlying. Large moves happen more often than models suggest, so options that "couldn't possibly go into the money" must be counted.
Conditions where it applies: Positions with short options or unbalanced ratios.
Inputs needed: Contract counts.
Parameters the author leaves open: Size of "large" move.
Author's illustration / result: author's example: 95 put / 105 call / 5 underlying: short 5 on both sides (delta -> -500). Fig 21-9 position: net short 7 calls + long 13 underlying = upside +6; net long 5 puts + 13 underlying = downside +8 ("potentially disastrous").
How it could be measured with our data: For ratio spreads on SPY 0DTE: compute net contract position and the loss under the largest 1% and 0.1% intraday SPY moves (SPY 1-minute 2016-2023) from each entry time to close.
Notes: not specified.
```

<a id="m112"></a>
### 112. Price where a negative-gamma position is delta neutral

```
Layer: 8
Method name: Delta-neutral target price = S - delta / gamma
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~423-427 (PDF p. 613-618)
What it claims to identify or do: Estimates how far the underlying should move for a negative-gamma (short premium) position to reach maximum profit (profit is maximized where delta = 0).
Exact rule or number: S_neutral ~ S - (delta / gamma) (gamma assumed constant). Rough only: gamma changes with price, so the true point can be far off.
Conditions where it applies: Negative gamma positions with a delta bias.
Inputs needed: Position delta, gamma, S.
Parameters the author leaves open: none.
Author's illustration / result: author's example: S=101.25, delta -297, gamma -24.13 -> estimate 101.25 - 12.32 = 88.93; full model shows max profit near 95 (gamma grows to about -80 at 93). Upside: gamma turns positive at 104, delta positive at 112, position profitable above 124.
How it could be measured with our data: For short-premium or ratio 0DTE structures in estimated P&L 2022-2025: compare predicted best-exit price from S - delta/gamma with the realized best-exit price; measure error versus minutes to close.
Notes: Near expiry gamma changes fastest, so the approximation is worst for 0DTE.
```

<a id="m113"></a>
### 113. Breakeven (implied) volatility of a position and margin for error

```
Layer: 5 | 6
Method name: Breakeven volatility = vol input + edge / vega
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~424-428 (PDF p. 614-619)
What it claims to identify or do: Measures how wrong the volatility forecast can be before the expected profit disappears.
Exact rule or number: sigma_BE ~ sigma_forecast + (theoretical edge / |vega|) for a short-vega position (minus for long vega). Margin for error = edge / |vega| vol points. Increase it by raising edge without vega, or cutting vega without cutting edge. Volga (vega convexity) moves the true breakeven away from the linear estimate.
Conditions where it applies: Any position with a theoretical edge.
Inputs needed: Theoretical edge (value - price), position vega.
Parameters the author leaves open: What margin is "enough" depends on the market's volatility characteristics.
Author's illustration / result: author's example: forecast 27%, edge 6.00, vega -0.759 -> 27 + 7.90 = 34.90%; edge 8.00 -> 37.54%; vega -0.65 -> 36.23%; the graph shows true breakeven ~36% due to positive volga.
How it could be measured with our data: SPY 0DTE bid/ask: for a long option bought for a directional view, the analogue is breakeven realized vol (or breakeven move) = entry IV adjusted for edge; compute edge/vega per trade and test whether trades with larger margin for error have higher realized P&L (estimated P&L 2022-2025).
Notes: Also discussed in Ch 7 and Ch 13 (other forks).
```

<a id="m114"></a>
### 114. Planning actions in advance: three questions; slow vs swift moves

```
Layer: 8
Method name: Pre-planned responses to adverse and favourable moves
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~427-429, 436 (PDF p. 618-620, 629)
What it claims to identify or do: Requires a plan before trouble: (1) what to do if conditions move against me, (2) what to do if they move in my favour, (3) what to do now to avoid later damage.
Exact rule or number: Theoretical trader neutralizes delta (e.g. buy 3 underlying to offset -297 deltas). Slow favourable decline with no IV rise: buy lower-strike puts to cut downside contract risk and negative vega while locking in edge. Swift decline: ignore theory and buy protection at market; survival comes first. Prepare separate actions for slow vs swift moves in each direction. Hedge with the option that is ATM in the danger zone (short-term ATM options carry the most gamma there).
Conditions where it applies: Positions with known danger zones from scenario analysis.
Inputs needed: Scenario grid, speed of move, IV response.
Parameters the author leaves open: What counts as slow vs swift; size of hedge.
Author's illustration / result: author's example: in Fig 21-14 stock position, delta +203: sell ~200 deltas preferably by buying April 60 or 65 puts, which also reduce negative vega and gamma in the 60-65 zone; buy higher-strike calls if a takeover (big up move) is possible even if expensive.
How it could be measured with our data: Estimated SPY 0DTE P&L 2022-2025: classify adverse moves by speed (bp per minute) and compare outcomes of "hold", "close", and "buy protective option" rules on the bid/ask data.
Notes: Market reaction of IV to price moves may not match expectation; accept and act.
```

<a id="m115"></a>
### 115. Market-maker risk limits, quote skewing and size widening

```
Layer: 5 | 6
Method name: Quote skewing to reduce risk; spread widening for size
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~429-431 (PDF p. 620-622)
What it claims to identify or do: Shows how bid-ask quotes are set and moved: market makers cap Greek exposures and shift both bid and ask toward the side that reduces their risk; spreads widen for large size.
Exact rule or number: Exchange caps spread width only for minimum size (e.g. width <= 2.00, min 100 contracts). Large orders get wider quotes (author's example: 63.00-65.00 normally, 62.00-66.00 for 1,000 contracts). At a negative-gamma limit, a maker with value 64.00 quotes 63.50-65.50 instead of 63.00-65.00 (both sides +0.50) to attract sellers. Market-maker priority allocation e.g. 50% vs 25% to each of two other bidders at the same price. Market maker's three questions: market's value, own value, current inventory.
Conditions where it applies: Quoted option markets.
Inputs needed: Theoretical value, inventory Greeks, limits.
Parameters the author leaves open: Size of limits; size of skew.
Author's illustration / result: author's example: numbers above.
How it could be measured with our data: SPY 0DTE bid/ask Nov 2025-Jul 2026: measure mid vs model value (from a fitted smile) to detect quote skew by time of day and after large SPY moves; cost of crossing = half-spread as % of premium by moneyness; check if mid drift after skew predicts fills.
Notes: Footnote: market makers do not set prices "any more than a thermometer sets the temperature".
```

<a id="m116"></a>
### 116. Risk concentration at one strike or expiry

```
Layer: 6
Method name: Diversify gamma across strikes and expiries
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~431 (PDF p. 623)
What it claims to identify or do: Total gamma near 0 can hide a large short-gamma block at one strike that becomes dangerous as time passes and price approaches that strike.
Exact rule or number: Rule: any concentration at one strike, one expiry, or in one large Greek is a concern; spread exposures across strikes; risk grows as expiry nears and price approaches the strike.
Conditions where it applies: Books with many strikes; acute near expiry (0DTE pin zones).
Inputs needed: Gamma by strike.
Parameters the author leaves open: Concentration threshold.
Author's illustration / result: author's example: gamma table over 10 strikes summing to 0 with large negative gamma at 95.
How it could be measured with our data: If several 0DTE positions are held at once, sum gamma by strike and measure P&L variance when SPY ends within 0.1% of a concentrated strike.
Notes: not specified.
```

<a id="m117"></a>
### 117. Clearing-firm stress limits

```
Layer: 6
Method name: Capital to survive 20% price move or doubled IV
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~435-436 (PDF p. 628-629)
What it claims to identify or do: Gives example firm-level stress tests for option books.
Exact rule or number: Hold capital enough to withstand a 20% move in the underlying in either direction, or a doubling of implied volatility; if short, deposit more or cut size.
Conditions where it applies: Margin/risk policy for option positions.
Inputs needed: Position revaluation under +/-20% and IV x2.
Parameters the author leaves open: Exact firm rules vary.
Author's illustration / result: not specified (examples only).
How it could be measured with our data: Apply to any 0DTE structure: loss under SPY +/-20% (equal to max loss for defined-risk spreads) and under IV x2; for intraday-relevant stress use the 99.9th percentile 90-minute SPY move from 2016-2023 minute data instead.
Notes: 20% is a daily-portfolio stress, far beyond a 0DTE intraday move.
```

<a id="m118"></a>
### 118. Closing far out-of-the-money options (cabinet bid)

```
Layer: 8
Method name: Buy back far-OTM shorts when price < margin; sell far-OTM longs at any price
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~422 (PDF p. 611)
What it claims to identify or do: Decision rule for near-worthless options near expiry.
Exact rule or number: Short far-OTM: worth buying back if the price is below the margin it ties up (frees capital) and tail risk is removed. Long far-OTM believed worthless: sell at whatever bid exists ("something is better than nothing"). Exchanges may allow cabinet trades below the minimum tick (e.g. $1 vs $5 minimum).
Conditions where it applies: Late in an option's life.
Inputs needed: Option bid/ask, margin.
Parameters the author leaves open: none.
Author's illustration / result: not specified.
How it could be measured with our data: SPY 0DTE bid/ask: for options with mid <= $0.05 after 15:00 ET, measure frequency they finish ITM and the expected payoff vs the bid; decide whether to sell longs and buy back shorts late in the day.
Notes: Tail events matter: far-OTM shorts can go ITM.
```

<a id="m119"></a>
### 119. Theta concentration in near-ATM short-dated options

```
Layer: 8
Method name: Accelerating decay of near-ATM front options
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 21, print p. ~436 (PDF p. 630)
What it claims to identify or do: Most of a position's theta sits in near-ATM front-month options; their decay accelerates as time passes, so a long near-ATM short-dated position bleeds faster each day if price stays still (though IV often falls when price stays still).
Exact rule or number: Qualitative; also maximum positive gamma at a price -> maximum negative theta there if the price sits there.
Conditions where it applies: Long near-ATM short-dated options.
Inputs needed: Theta by expiry and strike.
Parameters the author leaves open: Not quantified.
Author's illustration / result: author's example: total theta -1.90, mostly from long April 70 calls (4 weeks, stock near 70); value graphs after 1 and 2 weeks.
How it could be measured with our data: SPY 0DTE bid/ask: ATM premium decay per 15 minutes by time of day with SPY unchanged (+/-2 bp) to map the intraday theta curve.
Notes: For dividend and rate risk: value change ~ change in dividend x shares held; rho +12.70 = loss of 12.70 per 100 bp rate fall.
```


## Chapter 22: Stock Index Futures and Options

<a id="m120"></a>
### 120. Index sensitivity to a component and estimating a fair index value

```
Layer: 5
Method name: Index change = sum(weight x component % change)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22 (Stock Index Futures and Options), print p. ~449-451 (PDF p. 649-651)
What it claims to identify or do: Estimates the index's true value when a component's last trade is stale (halt, wide quote).
Exact rule or number: New index = old index x (1 + sum_i %change_i x weight_i). Price-weighted: change per 1-point move in any stock = 1 / divisor.
Conditions where it applies: Halted or stale components; cap-, price- or equal-weighted indexes.
Inputs needed: Component weights, expected component prices.
Parameters the author leaves open: none.
Author's illustration / result: author's example: index 1,425.50, halted stock last 63.00, indicated 67.50-68.00, weight 2.5% -> 1,425.50 x [1 + 0.025 x 4.75/63] = 1,428.19 (or 0.57 index points per stock point -> 1,428.21).
How it could be measured with our data: Not directly (no component data); could test whether mega-cap earnings/halts lead SPY in 1-minute data if component bars were added.
Notes: Low relevance unless component data is added.
```

<a id="m121"></a>
### 121. Closing VWAP for settlement

```
Layer: 5
Method name: VWAP closing price
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~451-452 (PDF p. 651-652)
What it claims to identify or do: Some exchanges set closing prices as VWAP over a closing window so a single odd last trade does not set the index value.
Exact rule or number: Close = sum(q_i p_i) / sum(q_i) over the designated window.
Conditions where it applies: Exchanges using VWAP closes.
Inputs needed: Trades in closing window.
Parameters the author leaves open: Window length (exchange specific).
Author's illustration / result: author's example: 300 @ 43.30, 2,400 @ 43.15, 1,800 @ 43.10 -> 43.14 (bid-ask 43.10-43.30).
How it could be measured with our data: Not applicable to SPY (closing auction); note only.
Notes: US closing uses auctions; check SPY/SPX settlement rules separately.
```

<a id="m122"></a>
### 122. Index forward price with dividend yield; short-dated dividend error

```
Layer: 5
Method name: Index forward F = S x [1 + (r - d) x t]
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~452-453 (PDF p. 653-654)
What it claims to identify or do: Gives the forward (the correct underlying for option pricing); warns the yield approximation is poor for short horizons because dividends are lumpy.
Exact rule or number: Exact: F = S x (1 + r t) - D (D = dividends with interest to maturity). Approximation: F = S x [1 + (r - d) t], d = annual dividend yield. For short-dated contracts discrete dividends can make the yield approximation over- or understate the payout greatly (near 0 after the quarter's dividends are paid).
Conditions where it applies: Index forwards and options.
Inputs needed: S, r, t, dividend schedule.
Parameters the author leaves open: none.
Author's illustration / result: author's example: S=100, 4 months, r=6%, d=2.25% -> 101.25; DJIA daily dividend payout Oct-Dec 2012, annual ~2.75%.
How it could be measured with our data: SPY 0DTE: the forward over hours is ~S except on SPY ex-dividend days (quarterly); compute put-call-parity implied forward from the bid/ask and check deviation on ex-div days.
Notes: For 0DTE the carry term is negligible except ex-dividend days for SPY (American, early exercise of ITM calls before ex-date, see Ch 16).
```

<a id="m123"></a>
### 123. Futures hedge ratio 1 + r t (index arbitrage)

```
Layer: 6
Method name: Index futures delta versus cash index
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~453-457 (PDF p. 654-659)
What it claims to identify or do: Index arbitrage (buy/sell programs) and its hedge ratio; risks from rates, dividends and short sales.
Exact rule or number: Futures delta relative to cash = 1 + r t; hedge each future with (1 + r t) units of cash basket, reduce as t shrinks (4 months at 6% -> 1.02; 3 months -> 1.015). Buy program (long stock/short futures) loses on rate rise and gains on dividend rise; sell program the reverse. Settlement mismatch: futures P&L realized daily (variation), stock P&L unrealized.
Conditions where it applies: Cash/futures arbitrage.
Inputs needed: r, t, dividend estimates.
Parameters the author leaves open: none.
Author's illustration / result: author's example: numbers above.
How it could be measured with our data: Low relevance to SPY 0DTE (t ~ hours makes 1 + r t ~ 1).
Notes: Note only.
```

<a id="m124"></a>
### 124. AM vs PM settlement of index and ETF options

```
Layer: 5 | 8
Method name: Settlement style: AM (opening prices) vs PM (closing prices)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~454, 459-460, 462 (PDF p. 655-656, 662-664, 667)
What it claims to identify or do: Determines what price an expiring option settles on and whether exercise leaves a position.
Exact rule or number: Most stock index futures and options settle on component opening prices on expiration day (AM expiration), adopted to avoid market-on-close disruption; PM expiration (closing prices) used by a few index contracts. Options on ETFs settle PM (closing prices) and trade like equity options (share-settled, American). Cash index options are all European and cash settled: no position after expiry. Options on index futures in the US are American with stock-type settlement (small early-exercise value); serial-month futures options settle PM and leave a futures position.
Conditions where it applies: SPX quarterly/monthly AM, SPY options PM and physically settled.
Inputs needed: Contract specs.
Parameters the author leaves open: Product-specific rules.
Author's illustration / result: author's example: March 1,000 call, opening index 1,040, multiplier $100 -> $4,000 cash credit; Feb 1,000 call on March future at 1,025 -> long future plus $2,500 credit.
How it could be measured with our data: Our SPY 0DTE are PM, share-settled American: ITM at 16:00 creates SPY share positions (after-hours gap risk to 16:15/next open); measure SPY 16:00-to-next-open move distribution in 1-minute data to size assignment risk if held to close.
Notes: Book predates widespread SPX PM-settled daily (SPXW) 0DTE dominance; SPXW PM settlement not discussed.
```

<a id="m125"></a>
### 125. Implied forward from put-call parity (underlying for serial/odd expiries)

```
Layer: 5
Method name: Implied forward F = (C - P) x (1 + r t) + X
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~460-461 (PDF p. 664-666)
What it claims to identify or do: Derives the forward price the option market uses when no matching futures exists, and prices options off a liquid future plus a fixed offset.
Exact rule or number: F = (C - P) x (1 + r t) + X using a near-ATM call and put at strike X. Then underlying for that expiry = liquid futures price - (F_fut - F_implied), held constant as futures move. Check consistency: combo C - P should equal (F - X)/(1 + r t).
Conditions where it applies: Cash index options without a same-expiry future; any expiry for checking consistency.
Inputs needed: ATM call and put prices, r, t, strike.
Parameters the author leaves open: Which strike to use (near ATM).
Author's illustration / result: author's example: Nov 1,000 call 34.80 (text also shows 34.85), put 29.85 (29.90), 2 months, 6% -> F_Nov = 4.95 x 1.01 + 1,000 = 1,005; Dec futures 1,010 -> use Dec futures - 5.00; Dec combo 9.85, so Dec put should be 44.60 - 9.85 = 34.75; roll = 4.90.
How it could be measured with our data: SPY 0DTE bid/ask: compute implied forward from ATM call/put mids each minute; difference from SPY last trade measures stale underlying quotes and the effective price for delta; use it (not SPY last) as S in Greeks and break-even calculations.
Notes: Small text inconsistency in the author's call/put prices (34.85/29.90 vs 34.80/29.85).
```

<a id="m126"></a>
### 126. Persistent discount of index futures to fair value

```
Layer: 5
Method name: Downward bias of stock index futures
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 22, print p. ~457-458 (PDF p. 660-661)
What it claims to identify or do: Portfolio managers mostly hedge long equity by selling futures, and arbitrage against it requires costly short sales, so index futures tend to trade below theoretical value worldwide.
Exact rule or number: Qualitative: futures below fair value is the norm; above fair value "by far the exception".
Conditions where it applies: Stock index futures.
Inputs needed: Futures, cash index, r, dividends.
Parameters the author leaves open: Size of the discount.
Author's illustration / result: not specified.
How it could be measured with our data: Not directly (no futures data); analogue: compare SPY 0DTE implied forward with SPY price for systematic put-side richness.
Notes: Same hedging pressure is the usual explanation for rich index puts (skew, Ch 24 other fork).
```


## Chapter 23: Models and the Real World

<a id="m127"></a>
### 127. Transaction costs scale with the number of rehedges (high-gamma penalty)

```
Layer: 5
Method name: Transaction costs scale with the number of rehedges (high-gamma penalty)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~465 (PDF p. 672); repeated Ch 25, print p. ~515 (PDF p. 744)
What it claims to identify or do: A trade that looks good on model value can be worthless after costs; the costs are paid at entry, exit AND at every adjustment, so a high-gamma, delta-neutral-managed position pays the most.
Exact rule or number: Net edge = (model value - price) - [cost at entry + cost at exit + N_adj x cost per adjustment]; N_adj grows with position gamma when the trader keeps the position near delta neutral. Each rehedge gives up the bid-ask spread plus fees. No numeric threshold given.
Conditions where it applies: Any strategy managed by dynamic rehedging; worst for high-gamma (at-the-money, near-expiry) positions.
Inputs needed: Expected number of rehedges (from gamma, realized volatility, rehedge band), half-spread of the hedge instrument, fees per trade.
Parameters the author leaves open: Rehedge frequency/band; fee level; spread level.
Author's illustration / result: Qualitative only.
How it could be measured with our data: For each candidate 0DTE trade compute model edge minus round-trip half-spreads from the Nov 2025-Jul 2026 bid/ask file; for hedged variants simulate delta rehedges on SPY 1-minute bars (2016-2023) with a fixed band and charge SPY half-spread per rehedge; compare net vs gross P&L in the 2022-2025 estimated 0DTE P&L.
Notes: No cost numbers given in the book.
```

<a id="m128"></a>
### 128. Margin / funding capacity as a hidden position risk

```
Layer: 6
Method name: Margin / funding capacity as a hidden position risk
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~465 (PDF p. 671)
What it claims to identify or do: Models assume a position can always be carried to expiration; if margin cannot be met the trader is forced out early and the model value is never realized.
Exact rule or number: Risk of a position = max total loss AND max margin needed to keep holding it over its life; size so that the worst-case margin call can be met without forced liquidation. No numeric limit.
Conditions where it applies: Short option positions and any position whose margin can grow before expiry.
Inputs needed: Broker margin rule, stressed price scenarios, available cash.
Parameters the author leaves open: Stress size, cash buffer.
Author's illustration / result: None numeric.
How it could be measured with our data: Recompute IBKR-style margin for short 0DTE legs on 1-minute SPY paths (2016-2023) at stressed moves; record the max intraday margin vs account size.
Notes: Mostly relevant if any structure includes short options (verticals, ratios).
```

<a id="m129"></a>
### 129. Path dependence of a hedged option's value: when the volatility comes matters

```
Layer: 5
Method name: Path dependence of a hedged option's value (volatility timing vs gamma)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~468-471 (PDF p. 675-680)
What it claims to identify or do: With the same total realized volatility, a dynamically hedged ATM option is worth far more if the big moves come late (near expiry, when ATM gamma is highest) and far less if they come early; far-OTM options behave the opposite way.
Exact rule or number: Hedged value is helped most by realized volatility that occurs when the position's gamma is largest. ATM gamma rises into expiry, so late volatility favours long ATM; OTM gamma peaks early, so early volatility favours long OTM. Black-Scholes value is the average over all paths, not the value on any one path.
Conditions where it applies: Delta-hedged volatility positions. An unhedged option held to expiry depends only on the terminal price (path independent).
Inputs needed: Intraperiod volatility profile (e.g. expected intraday vol curve), gamma profile of the strike over time.
Parameters the author leaves open: Rehedge frequency (author's sim used daily closes).
Author's illustration / result: Author's example: 80 days, every day a trading day, r = 0, realized vol 28% in both paths, start and end at 100. Black-Scholes 100 straddle = 10.46 (call = put = 5.23). Daily-hedged simulation: falling-vol path straddle = 5.94 (2.97 each); rising-vol path = 12.82 (6.41 each). 80 put / 120 call BS = 0.21 / 0.54; falling vol 0.44 / 0.89; rising vol 0.05 / 0.14. Strikes 95-105 gain with rising vol; strikes below 90 or above 110 gain with falling vol.
How it could be measured with our data: For 0DTE, the intraday analogue is the U-shaped volatility curve: compute minute-level realized variance by time of day on SPY 1-min 2016-2023 and weight it by the ATM gamma at that minute; compare a long ATM 0DTE entered before the late-day volatility (e.g. 14:00-16:00 ET) vs earlier. Check against 2022-2025 estimated 0DTE P&L by entry time.
Notes: Directly relevant to 0DTE: volatility in the last hour hits a far higher ATM gamma than the same volatility in the morning.
```

<a id="m130"></a>
### 130. Gap risk is largest for short ATM options near expiry in a low-volatility market

```
Layer: 6
Method name: Gap risk concentration: ATM, near expiry, low volatility
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~472-476 (PDF p. 681-688)
What it claims to identify or do: Identifies which positions a jump (no chance to rehedge) hurts most: negative-gamma positions in ATM options close to expiration, and more so when volatility is low (ATM gamma is higher at low vol).
Exact rule or number: A gap hurts negative gamma and helps positive gamma (neither can adjust). ATM gamma rises as time falls and as volatility falls, so the damage from a given gap is greatest with little time left and low volatility. Rule: do not be short large numbers of ATM options as expiry approaches; new traders should avoid it entirely.
Conditions where it applies: Any short-gamma position close to expiry; any news release or open/close gap.
Inputs needed: Position gamma, time to expiry, implied vol, size of plausible gap.
Parameters the author leaves open: Gap size distribution; what "large number" means.
Author's illustration / result: Author's example: short 100 straddle, underlying gaps 100 -> 105. With 1 year left the damage is moderate; with 1 day left the short 100 calls become deep ITM (delta about 100) and the straddle value jumps. Figure 23-7 compares 15% and 25% vol: bigger change at 15% and close to expiry (curve values not given in text).
How it could be measured with our data: On SPY 1-min 2016-2023, measure the distribution of 1-minute and 5-minute jumps around 08:30/10:00/14:00 ET releases; reprice 0DTE ATM straddles before/after with the bid/ask data (Nov 2025-Jul 2026) to get the loss of a short straddle per jump by VIX level.
Notes: Applies to short legs of any 0DTE vertical or ratio spread.
```

<a id="m131"></a>
### 131. Jump-diffusion and CEV models: extra inputs may not help

```
Layer: 5
Method name: When to prefer a richer model (jump-diffusion, CEV, stochastic vol) over Black-Scholes
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~472, 476, 478-479 (PDF p. 681, 687, 690-691)
What it claims to identify or do: A jump-diffusion model needs two extra inputs (average jump size, jump frequency); CEV needs a vol-vs-price relationship. Unless those inputs are estimated accurately, the richer model may be no better or worse than Black-Scholes.
Exact rule or number: Use a jump/CEV model only if jump size, jump frequency (or the vol-price elasticity) can be estimated reliably; otherwise use Black-Scholes plus judgement/skew adjustment.
Conditions where it applies: Model choice for pricing short-dated options.
Inputs needed: Jump size and frequency estimates; vol-price elasticity.
Parameters the author leaves open: Estimation method and accuracy threshold.
Author's illustration / result: None numeric.
How it could be measured with our data: Estimate jump frequency/size from SPY 1-min 2016-2023 (e.g. bars beyond k sigma of local vol); test whether a jump-adjusted 0DTE value predicts mid-price errors in the Nov 2025-Jul 2026 bid/ask data better than Black-Scholes.
Notes: Author's view is that most traders handle model weakness by experience, not by more complex models.
```

<a id="m132"></a>
### 132. Black-Scholes undervalues options because it ignores gaps (implied above realized on average)

```
Layer: 5
Method name: Implied volatility above average realized volatility as a gap premium
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~476 (PDF p. 687-688)
What it claims to identify or do: Over long periods average implied volatility is almost always greater than average historical volatility. Part is hedging demand; part is that a diffusion model misses gaps, so real option value is higher than model value.
Exact rule or number: Long-run mean(implied vol) > mean(realized vol) in almost all markets; do not read the full difference as option buyers overpaying. No size given.
Conditions where it applies: Comparing implied with realized to choose buy vs sell volatility.
Inputs needed: Matched implied and subsequent realized volatility series.
Parameters the author leaves open: Size of the gap premium.
Author's illustration / result: None numeric.
How it could be measured with our data: Compare 0DTE ATM implied vol at each entry minute (bid/ask data Nov 2025-Jul 2026) with realized SPY variance to the close, including jump bars; split realized into diffusive and jump parts (1-min data) to see how much of the premium jumps pay back.
Notes: Cuts against blindly selling 0DTE premium because implied > realized.
```

<a id="m133"></a>
### 133. Expiration straddle: buy cheap ATM options in the last days and hold without rehedging

```
Layer: 5
Method name: Expiration straddle (long ATM straddle close to expiry)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~476-478 (PDF p. 688-690)
What it claims to identify or do: Because many traders sell time premium into expiry and the model ignores gaps, ATM options near expiry are often cheap relative to their real-world value; buying ATM straddles then can pay in the long run despite frequent small losses.
Exact rule or number: Buy when market price < model value of an ATM option close to expiry (model value itself is likely an underestimate). Buy both call and put (straddle) since underpriced calls imply underpriced puts at the same strike. Hold to expiry; abandon delta-neutral adjustment because near expiry the model's deltas are unreliable. Size only what you can afford to lose; expect to lose on most single trades.
Conditions where it applies: Last few days to expiry; option trading below model value; trader can absorb a losing streak.
Inputs needed: ATM straddle price, model value at a volatility estimate, time to expiry.
Parameters the author leaves open: How far below model value; days to expiry; size; volatility input.
Author's illustration / result: Author's example: 3 days to expiry, ATM call Black-Scholes value 0.75; if it trades at 0.65 it is likely a good buy. Analogy: roulette single number pays 1 in 38; true value 95 cents; buying the bet at 50 cents loses 37 of 38 times but wins in the long run.
How it could be measured with our data: Using Nov 2025-Jul 2026 0DTE bid/ask, at fixed entry times buy the ATM straddle at the ask when ask < BS value at a realized-vol forecast (from SPY 1-min); hold to the close; record win rate, mean P&L, max losing streak. Back-check on 2022-2025 estimated 0DTE P&L.
Notes: Win rate expected well below 50%; judge on mean P&L and drawdown, not hit rate.
```

<a id="m134"></a>
### 134. Volatility depends on direction: index markets are more volatile when falling

```
Layer: 5
Method name: Direction-dependent volatility and the real-world delta of a "neutral" position
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23, print p. ~478 (PDF p. 690); Ch 24 (Volatility Skews), print p. ~490, 503 (PDF p. 707, 726); Ch 25, print p. ~523-525 (PDF p. 755-758)
What it claims to identify or do: In stock indexes, volatility rises when prices fall and implied vol moves inversely with the index; so a position that is delta neutral in the model actually has a directional preference.
Exact rule or number: In an index, a long ATM straddle (call delta +50, put delta -50) is in reality delta negative (it prefers down moves, which bring higher vol); a short straddle is in reality delta positive. In commodities the sign flips. Magnitude depends on how fast implied vol changes with price.
Conditions where it applies: Index (investment-skew) markets; any long/short vega position.
Inputs needed: Regression of implied vol change on underlying return; position vega.
Parameters the author leaves open: Size of the vol-price slope.
Author's illustration / result: Author's example (S&P 500 / VIX 2003-2012): correlation of daily % changes = -0.7444; VIX % change about 5.7 times the S&P % change, opposite sign. 30-day S&P change vs realized vol over the same 30 days: correlation -0.3895 (falling markets more volatile).
How it could be measured with our data: From the 0DTE bid/ask data regress minute changes in ATM implied vol on SPY 1-min returns; real-world delta = BS delta + vega x d(IV)/d(S). Use 1-min SPY 2016-2023 to check realized-vol vs return sign at 15-90 minute horizons.
Notes: For a directional long put, the vol rise in a sell-off adds value; for a long call the vol fall in a rally subtracts value.
```

<a id="m135"></a>
### 135. Fat tails: count of big moves far exceeds the normal model

```
Layer: 6
Method name: Fat-tail check of S&P 500 returns (kurtosis)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~479-483 (PDF p. 691-698)
What it claims to identify or do: Real return distributions have more small moves, more large moves and fewer intermediate moves than a normal distribution; so normal-model tail probabilities grossly understate risk.
Exact rule or number: S&P 500 daily changes 2003-2012: n = 2,535, mean +0.0296%, standard deviation 1.31%, excess kurtosis 10.415, negative skew. Largest up move 11.58% = 8.84 SD (normal odds about 1 in 2 x 10^18); largest down move 9.03% = 6.75 SD (about 1 in 3.5 x 10^11). Kurtosis convention: normal = 0 after subtracting 3.
Conditions where it applies: Any tail-risk sizing based on a normal assumption.
Inputs needed: Return series at the horizon of the trade.
Parameters the author leaves open: Horizon; window.
Author's illustration / result: Author's example as above (also crude oil, euro, Bund show the same positive kurtosis; euro positively skewed, the others negatively).
How it could be measured with our data: Compute skewness and excess kurtosis of SPY 1-, 5-, 15-, 60-minute returns (2016-2023), the count of >4 SD moves vs normal expectation, and use the empirical tail (not normal) for stop and size rules.
Notes: Book gives daily numbers only.
```

<a id="m136"></a>
### 136. Rely less on the model near expiry

```
Layer: 8
Method name: Model reliability falls as expiration approaches
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 23 (Models and the Real World), print p. ~476-477 (PDF p. 687, 689); Afterword, print p. ~538 (PDF p. 778)
What it claims to identify or do: High-gamma ATM options near expiry are the options most likely mispriced by a diffusion model, and their model deltas are unreliable; experienced traders lean on experience then.
Exact rule or number: Near expiry: treat model values and deltas of ATM options as unreliable; fine-grained delta-neutral adjustment has no clear "right" delta; holding to expiry without adjustment can be a practical choice. Stop or adjust the model if it gives values inconsistent with common sense or markets move too fast.
Conditions where it applies: Last day(s) before expiry, ATM strikes; fast markets.
Inputs needed: Time to expiry, moneyness.
Parameters the author leaves open: When "close to expiration" begins.
Author's illustration / result: None numeric.
How it could be measured with our data: Compare 0DTE Black-Scholes mid-price errors and delta-prediction errors (option change vs delta x SPY change) by minutes-to-close in the bid/ask data; find the minute after which model errors exceed the bid-ask spread.
Notes: For 0DTE essentially the whole day is "close to expiration".
```


## Chapter 24: Volatility Skews

<a id="m137"></a>
### 137. Investment skew in index options: lower strikes carry higher implied vol

```
Layer: 5
Method name: Investment (downside) skew and its causes
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~485-490 (PDF p. 701-708)
What it claims to identify or do: In stock indexes hedgers buy low-strike puts and sell high-strike covered calls, and volatility rises in falls; result: implied vol falls as strike rises. By put-call parity the call at the same strike carries the same inflated vol ("skew is to the downside", not "to the puts").
Exact rule or number: Index skew shape: IV(low strike) > IV(ATM) > IV(high strike), with some upturn (curvature) at far strikes. Call and put at the same strike share one implied vol.
Conditions where it applies: Stock and index options (FTSE, S&P).
Inputs needed: Strike-by-strike implied vols from mid prices.
Parameters the author leaves open: Steepness.
Author's illustration / result: Author's example: FTSE 100 June 2012 options on 16 Mar 2012 (Figure 24-1), computed from bid-ask midpoints with Black-Scholes.
How it could be measured with our data: Fit the 0DTE SPY skew each minute from Nov 2025-Jul 2026 bid/ask mids; check the call/put IV equality at each strike as a data-quality filter.
Notes: For a directional trade, OTM puts are priced off a higher vol than OTM calls the same distance away.
```

<a id="m138"></a>
### 138. Skew modelling: polynomial fit and normalised axes (moneyness, standard deviations, % of ATM vol)

```
Layer: 5
Method name: Modelling the skew in standardised coordinates
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~490-496 (PDF p. 708-717)
What it claims to identify or do: Puts skews on a common scale so they can be compared across underlying levels, expirations and volatility levels, and fitted with one function.
Exact rule or number: Fit IV = f(x) with a polynomial a + b x + c x^2 + d x^3 + ... . x axis: moneyness X/S, better ln(X/S), best ln(X/S) / (sigma x sqrt(t)) = number of standard deviations from at-the-money (author notes the forward F is more correct than spot S; ATM = 0). y axis: IV(strike) / IV(ATM) x 100% (e.g. ATM 20, strike 25 -> 125%; strike 18 -> 90%). Plotted on the SD axis this is called a sticky-delta skew. Check that the fit never makes an option gain value when volatility is lowered (steep skew can do this; that is illogical and must be adjusted).
Conditions where it applies: Comparing skews across expiries or over time.
Inputs needed: Strikes, spot or forward, ATM IV, time to expiry, strike IVs.
Parameters the author leaves open: Polynomial degree; choice of sigma in the denominator (ATM IV assumed).
Author's illustration / result: Author's example: FTSE 100 skews on 16 Mar 2012 across expirations (Figures 24-6, 24-7) look similar on the SD / %-of-ATM axes; wheat skews (Figure 24-8) differ more across months.
How it could be measured with our data: For each minute of the 0DTE bid/ask data compute z = ln(K/F)/(ATM IV x sqrt(t)) and IV/ATM IV; fit a quadratic; track b and c through the day (t shrinks toward 0, so the same strike moves to large |z|).
Notes: The exact SD formula was an image not captured in the text extract; ln(X/S)/(sigma sqrt t) is implied by the surrounding text ("square-root relationship", "logarithmic scale").
```

<a id="m139"></a>
### 139. Sticky strike vs floating skew vs sticky delta

```
Layer: 8
Method name: Skew dynamics assumption for revaluing a position after a move
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~491-494 (PDF p. 709-714)
What it claims to identify or do: Specifies how each strike's implied vol is reset when the underlying or ATM vol moves; affects mark-to-model P&L and hedge ratios.
Exact rule or number: Sticky strike: each strike keeps its current IV whatever the market does (author: not consistent with observed dynamics). Floating skew: shift the whole curve right/left by the underlying move (e.g. +5 points -> curve moves 5 points right) and up/down by the ATM vol change (e.g. ATM -2 vol points -> whole curve -2). Sticky delta: curve fixed in standard-deviation (delta-like) coordinates, so as time passes a fixed OTM strike climbs the skew (in an index skew the skew looks steeper as expiry approaches).
Conditions where it applies: Revaluing open option positions intraday; computing exit targets.
Inputs needed: Current skew fit, spot change, ATM IV change.
Parameters the author leaves open: Which rule fits a given market; mixtures.
Author's illustration / result: Figure 24-4 (floating skew), Figure 24-5 (FTSE skew with time passing, unadjusted).
How it could be measured with our data: In the 0DTE bid/ask data, after each 10-30 bp SPY move, compare actual strike IV changes with the three predictions; pick the rule with the smallest error for exit/target pricing.
Notes: For 0DTE the time effect is extreme: the same strike's z-score grows fast as t -> 0.
```

<a id="m140"></a>
### 140. Skewness and kurtosis parameters and their sensitivities

```
Layer: 6
Method name: Skew input sensitivities (skewness b, kurtosis c)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~497-500 (PDF p. 718-722)
What it claims to identify or do: Treats the skew as a model input with its own risk numbers, like vega for the level.
Exact rule or number: Model IV = a + b x + c x^2 (a = ATM base vol, b = tilt/skewness, c = curvature/kurtosis; c almost always > 0 in exchange markets). Skewness sensitivity = change in option value per +1 unit of b; kurtosis sensitivity = change per +1 unit of c. Exactly ATM options have 0 sensitivity to both (pivot). Raising b lifts higher-strike vols and lowers lower-strike vols: higher strikes have positive, lower strikes negative skewness sensitivity. Raising c lifts both wings: every non-ATM option has positive kurtosis sensitivity. Most skewness-sensitive: about 25-delta puts and calls; common skewness measure = IV(-25 delta put) - IV(+25 delta call). Most kurtosis-sensitive: about 5-delta options. Choose units near a typical daily change (e.g. if b ranges 0.20-0.40, unit 0.01), optionally with a multiplier (y = a + 0.001 b x + c x^2).
Conditions where it applies: Large option books; positions holding OTM options.
Inputs needed: Fitted a, b, c; repricing under bumped b and c.
Parameters the author leaves open: Unit sizes; limits on sensitivity.
Author's illustration / result: Author's example: option falls 0.15 for +1 unit of b -> skewness sensitivity -0.15; rises 0.08 for +1 unit of c -> kurtosis sensitivity +0.08.
How it could be measured with our data: Compute the 25-delta risk reversal and 5-delta wing premium each minute from the 0DTE bid/ask data; measure how much OTM 0DTE option P&L is explained by changes in b and c vs spot and ATM vol.
Notes: Author does not set position limits, only says they must stay within acceptable bounds.
```

<a id="m141"></a>
### 141. Skewed (adjusted) delta

```
Layer: 5
Method name: Skew-adjusted delta
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~500 (PDF p. 722)
What it claims to identify or do: When the skew moves with the underlying, an option's price changes by more or less than its model delta; the effective delta includes the vega times the IV change along the skew.
Exact rule or number: Adjusted delta = model delta + vega x (change in the option's IV per 1.00 move in the underlying). Simple practical choice: price with a skew model but compute Greeks with a traditional model, unless the book is large.
Conditions where it applies: OTM options in a skewed market; estimating option P&L for a given underlying move.
Inputs needed: Model delta, vega, dIV/dS along the chosen skew-dynamics rule.
Parameters the author leaves open: dIV/dS estimate.
Author's illustration / result: Author's example: OTM put delta -20, vega 0.10; underlying +1.00 raises its IV by 0.5 point (floating investment skew); value change = -0.20 + 0.05 = -0.15, so adjusted delta = -15.
How it could be measured with our data: In the 0DTE bid/ask data regress option mid change on SPY change over 1-15 minutes by delta bucket; compare slope with BS delta to get the empirical adjusted delta for calls vs puts. Use it to compute the break-even underlying move for a directional option.
Notes: In an index skew a long call gains less, and a long put loses less on a rally, than model delta says (and vice versa on a fall).
```

<a id="m142"></a>
### 142. Risk reversal: trading the skew slope

```
Layer: 5
Method name: Risk reversal (skewness strategy)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~503-505 (PDF p. 726-729)
What it claims to identify or do: Expresses a view that the skew will steepen or flatten: buy the lower strike and sell the higher (or reverse) with OTM options, hedging the delta with the underlying.
Exact rule or number: Use about 25-delta calls and -25-delta puts (most slope-sensitive). Hedge the residual delta with the underlying. Prefer equal vega (not equal delta) on the two legs so the position is vega neutral at entry and trades mostly the slope. A vega-neutral risk reversal tends to be near gamma neutral, but not always; trader must choose which to neutralise.
Conditions where it applies: View on skew slope, not on direction or vol level.
Inputs needed: Deltas and vegas of OTM strikes.
Parameters the author leaves open: Delta level (25 typical); holding period; exit rule.
Author's illustration / result: Author's example: underlying about 100: +10 June 95 puts (delta -25), -10 June 105 calls (+25), +5 underlying; or -30 Dec 90 puts (-15), +30 Dec 110 calls (+15), -9 underlying.
How it could be measured with our data: Track the 25-delta 0DTE risk reversal from the bid/ask data; test whether its level at entry predicts the sign of the subsequent SPY move (direction filter) rather than trading it.
Notes: An unhedged risk reversal is a directional trade (long call / short put = positive delta), i.e. a cheap synthetic for a directional view, but it carries short-option tail risk.
```

<a id="m143"></a>
### 143. Kurtosis trade: strangles vs straddles (dragonfly)

```
Layer: 5
Method name: Kurtosis strategy: vega-neutral strangle vs straddle (dragonfly)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~505-506 (PDF p. 729-731)
What it claims to identify or do: Buy wings (OTM strangles) when expecting the skew curvature to rise; sell them when expecting it to fall; offset the large vega with ATM straddles (which have zero kurtosis sensitivity).
Exact rule or number: Kurtosis up -> buy strangles; down -> sell strangles. To isolate kurtosis: hedge vega with ATM straddles; if strangle vega = 1/2 straddle vega, ratio = 2 strangles per 1 straddle (opposite sides) = "dragonfly".
Conditions where it applies: View on tail pricing, not on vol level.
Inputs needed: Vegas of strangle and straddle.
Parameters the author leaves open: Strikes; exit.
Author's illustration / result: Author's example: 2 x 1 strangle/straddle vega-neutral position (table not captured in text).
How it could be measured with our data: Measure the 0DTE wing premium (5-10 delta IV / ATM IV) by time of day in the bid/ask data; check whether it is cheap or rich vs realized SPY tail frequency (1-min 2016-2023).
Notes: Mostly a volatility trade; low relevance to directional plans except as a reason not to buy far-OTM wings when kurtosis is rich.
```

<a id="m144"></a>
### 144. Combine skew and term-structure views across expiries

```
Layer: 5
Method name: Calendar spreads chosen on both implied-vol and skew mispricing
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~506-507 (PDF p. 731-733)
What it claims to identify or do: When two expirations' skews (or kurtosis) look mispriced relative to each other, pick the calendar spread whose legs exploit both the level and the skew; avoid the one where they offset.
Exact rule or number: If far-month IV is low vs near-month AND far-month OTM puts are cheap on skew: buy put calendars (buy far OTM put, sell near OTM put); avoid call calendars (effects offset). If far-month IV is high vs near: sell call calendars. Match vegas of the two months to make the skew trade vega neutral; hedge residual delta with the underlying. Kurtosis across months: buy far strangles, sell near strangles with equal vega.
Conditions where it applies: Two listed expiries with different skews.
Inputs needed: IV levels and skew fits for both months.
Parameters the author leaves open: Thresholds for "mispriced".
Author's illustration / result: Figures 24-16 and 24-17 (no numbers in text).
How it could be measured with our data: Not directly with 0DTE-only data; could compare 0DTE vs 1DTE skew if the bid/ask file includes next-day expiries.
Notes: Low relevance to Layer 5 directional trades.
```

<a id="m145"></a>
### 145. Implied probability distribution from butterfly prices

```
Layer: 5
Method name: Market-implied distribution from butterflies
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 24 (Volatility Skews), print p. ~508-513 (PDF p. 734-741)
What it claims to identify or do: Reads the probability the market assigns to each expiry price from butterfly prices; compare with your own forecast distribution to find a trade.
Exact rule or number: For strikes spaced by w, P(S_T near K) = price of the (K-w, K, K+w) butterfly / w (the sum of all butterflies = w, or its present value with interest and stock-type settlement). Narrower w -> continuous density. Trade when your distribution clearly disagrees with the implied one.
Conditions where it applies: Liquid strike strip around the forecast range.
Inputs needed: Call (or put) prices at consecutive strikes.
Parameters the author leaves open: Strike spacing; how big a disagreement justifies a trade.
Author's illustration / result: Author's example: w = 5; 75/80/85 butterfly 0.15 -> P(80) = 3%; 90/95/100 butterfly 0.50 -> P(95) = 10% (values from Black-Scholes S = 100, 3 months, vol 20%, r = 0). FTSE 100 skew-implied 3-month distribution vs lognormal: more probability of small-to-intermediate up moves, more of large down moves, less of small-to-intermediate down moves, less of large up moves (typical of stock indexes). S&P histogram agrees except it shows more big up moves than implied.
How it could be measured with our data: Build the 0DTE implied density each minute from bid/ask mids at $1 strikes (Nov 2025-Jul 2026); compare its probability of a +/-5 to 30 bp move to the close with the empirical frequency from SPY 1-min 2016-2023 conditioned on time of day; trade the structure that buys the under-priced region (e.g. a debit vertical or butterfly over the forecast range).
Notes: Using mids ignores the spread; with bid/ask, compute the cost to buy each butterfly at the ask to get the tradable (not just implied) probability.
```


## Chapter 25: Volatility Contracts

<a id="m146"></a>
### 146. Realized variance contract settlement conventions

```
Layer: 6
Method name: Realized volatility / variance settlement formula
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~516-517 (PDF p. 745-747)
What it claims to identify or do: Defines realized volatility the way the contracts settle it, and the payoff of variance vs volatility settlement.
Exact rule or number: Realized vol = sqrt(252/n x sum ln(p_i/p_{i-1})^2) x 100: zero mean, divide by n (population), annualise by trading days (252). Vol-point P&L = notional per point x (realized - strike). Variance-point value = vega notional / (2 x strike vol); variance P&L = that x (realized^2 - strike^2). Variances add over consecutive periods: sigma_total^2 x (t1 + t2) = sigma1^2 t1 + sigma2^2 t2. Caps limit seller risk (common on single stocks, rarer on indexes).
Conditions where it applies: Measuring realized vol consistently; sizing a short-vol exposure.
Inputs needed: Price series, strike, notional.
Parameters the author leaves open: Cap level.
Author's illustration / result: Author's example: vol contract bought at 20, $1,000 per point: realized 23.75 -> +$3,750; 18.60 -> -$1,400. Variance: $10,000 vega at 20 -> $250 per variance point; realized 19 -> -$9,750; 23 -> +$32,250; 50 -> +$525,000; cap 40 limits to $300,000. 2 months at 25 + 1 month at 22 combine by variance weighting.
How it could be measured with our data: Use the zero-mean, divide-by-n formula on SPY 1-min returns (2016-2023) to compute realized intraday variance from entry to close, scaled to annual terms, as the realized counterpart of 0DTE implied vol.
Notes: The convexity of variance payoff (gains grow with the square) shows why short 0DTE premium has severe tail loss.
```

<a id="m147"></a>
### 147. Constant-variance replication: 1/K^2 weighted strip

```
Layer: 5
Method name: 1/K^2 strip for constant variance exposure (VIX logic)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~519-522, 534-536 (PDF p. 751-754, 772-775)
What it claims to identify or do: A single option's vega collapses as it moves away from the money; a strip of OTM options weighted 1/K^2 at every strike gives constant variance exposure; delta-hedged, it replicates realized variance.
Exact rule or number: Weight per strike = 1/K^2; use only OTM options relative to the forward (forward from put-call parity at the nearest-to-money strike); value each at bid-ask mid; stop adding strikes after two consecutive zero-bid strikes; weight each option by strike spacing. A 1/K^2 strip gives constant variance exposure but NOT constant volatility exposure.
Conditions where it applies: Building a volatility exposure that does not drift with the underlying; computing a model-free implied variance.
Inputs needed: Full OTM strip with bids/asks, interest rate.
Parameters the author leaves open: Strike truncation beyond the zero-bid rule.
Author's illustration / result: Author's example: hedge built at 19 vs a short vol contract at 20 settles in variance points -> locked profit 39 x $250 = $9,750.
How it could be measured with our data: Compute a model-free 0DTE implied variance (VIX-style) each minute from the SPY 0DTE bid/ask strip; compare with realized variance to the close (1-min SPY) as the cleanest implied-vs-realized gauge for choosing to buy or sell options.
Notes: Exact VIX constants not given; refers to CBOE white paper.
```

<a id="m148"></a>
### 148. Single-option vega decays away from the money

```
Layer: 8
Method name: Vega drift as the underlying moves
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~519-520 (PDF p. 751-752)
What it claims to identify or do: A long option bought at the money loses volatility exposure as the market moves either way; a position bought for a vol view stops being one after a move.
Exact rule or number: Vega is maximal at the money and falls as the option goes in or out of the money; also ATM vega is larger at higher strikes. Re-evaluate the volatility thesis after a move; the position is now mainly directional.
Conditions where it applies: Any long/short option held through a move.
Inputs needed: Vega by moneyness.
Parameters the author leaves open: When to re-strike.
Author's illustration / result: Figures 25-1 to 25-3.
How it could be measured with our data: From the 0DTE bid/ask data, measure vega by moneyness and time of day; tag exits where the original vol rationale no longer applies.
Notes: Near 0DTE expiry vega is tiny everywhere, so vol views matter less than gamma/direction late in the day.
```

<a id="m149"></a>
### 149. VIX does not forecast realized volatility; it reflects demand for protection

```
Layer: 5
Method name: VIX change as a predictor of realized volatility (negative finding)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~523-525 (PDF p. 755-758)
What it claims to identify or do: Tests whether a rise in the VIX predicts higher realized volatility over the next 30 days.
Exact rule or number: 2003-2012: correlation of VIX change with the change in subsequent 30-day realized vol = +0.1561 (author calls it small and probably insignificant). VIX is driven by demand for protection in falling markets ("fear index"), not by a realized-vol forecast. Correlation of daily % changes VIX vs S&P = -0.7444, slope about -5.7. 30-day S&P change vs 30-day realized vol correlation = -0.3895.
Conditions where it applies: Using implied vol moves to forecast volatility.
Inputs needed: VIX, S&P series.
Parameters the author leaves open: Horizon other than 30 days.
Author's illustration / result: Author's example as above (Figures 25-5, 25-6, 25-7).
How it could be measured with our data: Test whether minute changes in 0DTE ATM IV predict realized SPY variance over the next 15-90 minutes (bid/ask data + 1-min SPY); test the falling-market-more-volatile rule at 15-90 minute horizons on 2016-2023.
Notes: Warns against buying options just because implied vol has risen.
```

<a id="m150"></a>
### 150. VIX futures move less than the index; contango decay

```
Layer: 6
Method name: VIX futures / options behaviour rules
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~525-534 (PDF p. 759-771)
What it claims to identify or do: Explains why VIX hedges under-deliver: the VIX cannot be traded, so futures follow the term structure, not the spot index.
Exact rule or number: (1) In contango with no change in the VIX, futures fall over time. (2) Futures almost never move as fast as the index. (3) Futures and index converge at expiry; the nearer to expiry, the closer the response. (4) Evaluate futures on their own. Curved term structure: long far/short near profits in steady contango; short far/long near profits in steady backwardation; spread sale profits if contango flattens/moves to backwardation. VIX futures $1,000 per point; VIX options $100 per point, European; settle on special opening quotation of SPX options on expiration Wednesday (opening trades; mid if no trade), which can jump. VIX option implied vols reflect futures volatility, not index volatility; VIX skew is a "half frown" (low strikes drop off, high strikes flatten). VIX 50-day vol reached nearly 200%, rarely under 50% (2003-2012).
Conditions where it applies: Using VIX products to hedge an SPX/SPY option book.
Inputs needed: VIX index, futures curve.
Parameters the author leaves open: Hedge ratio.
Author's illustration / result: Author's example: July 2011, VIX 19.4 -> 23.7 (+4.4) in four days while August futures (about 3 weeks left) rose only 2.0 (19.3 -> 21.3). Dec 2008: VIX 52.4 -> 44.9 (-7.5), January futures fell only 5.0 (52.4 -> 47.4). June 2012 VIX futures 23.95; implied distribution gives almost zero chance of VIX below 10.
How it could be measured with our data: Not with the listed data (no VIX futures); VIX index level can be used as a regime filter for 0DTE trades.
Notes: Low relevance to SPY 0DTE directional trades except as a warning about VIX hedges.
```

<a id="m151"></a>
### 151. Volatility contracts as hedges of indirect vol exposure

```
Layer: 6
Method name: Hedging indirect volatility exposure (covered calls, rebalancing costs)
Source: Natenberg, Option Volatility and Pricing, 2nd ed. (2015), Ch 25 (Volatility Contracts), print p. ~536-537 (PDF p. 775-776)
What it claims to identify or do: Identifies positions that are short volatility without looking like it, and suggests long VIX as a hedge.
Exact rule or number: Covered call writer wants the market still = short volatility; portfolio rebalancing cost rises with volatility because bid-ask spreads widen = short volatility before rebalancing; option market maker profits from volume = long volatility. Hedge gamma exposure with variance contracts, vega exposure with VIX contracts. No sizes.
Conditions where it applies: Portfolio-level hedging.
Inputs needed: Position gamma/vega; VIX product.
Parameters the author leaves open: Hedge size.
Author's illustration / result: Qualitative.
How it could be measured with our data: Measure how 0DTE bid-ask spreads widen with realized/implied vol in the Nov 2025-Jul 2026 data; any strategy with frequent trading is implicitly short volatility through costs.
Notes: Spreads widen in high volatility: this raises execution cost exactly when big directional moves occur.
```

## Rules that matter for short-horizon SPY directional trades

Items marked "our arithmetic" use the book's formulas with our own numbers; everything else is the author's rule.

1. **Direction only means the underlying (Ch 10).** If the view is only about direction (a 5-30 bp move), SPY shares beat options, because an option can lose on a correct call through time decay and IV changes. Use options only when the view also covers size or speed of the move, or volatility.
2. **The expiry must cover the move's horizon (Ch 12).** A 15-90 minute view fits 0DTE. A 1-5 day view should not use an option that expires before the move is expected.
3. **Pick the instrument by IV against your realized-vol forecast (Ch 12, Ch 6).** Bullish with low IV: buy calls, or a vertical that is long ATM and short OTM. Bullish with high IV: sell puts, or a vertical that is long ITM and short ATM. Bearish is the mirror image. Rank options by vol points, not by price.
4. **Verticals by market behaviour (Ch 12).** A vertical that contains the ITM option pays if SPY sits still. A vertical of OTM options needs the move but costs less. Verticals keep the sign of their delta in every condition; ratio spreads can flip.
5. **Break-even of an ATM long at expiry (Ch 18).** It costs about 0.4 x S x IV x sqrt(t), so the move in your direction must exceed that plus the round-trip spread. The ATM straddle costs about 0.8 x S x IV x sqrt(t), which is the market's expected absolute move.
6. **Gamma rent (Ch 19).** A delta-neutral long breaks even when |move| over an interval equals 1 SD = S x IV x sqrt(dt). At IV 15% that is about 19 bp per 15 minutes and 37 bp per hour (our arithmetic). Moves of 5-30 bp do not pay ATM decay unless delta captures them.
7. **Directional ATM 0DTE break-even (our arithmetic from the Ch 7 and Ch 9 rules).** Take SPY 600, IV 15%, 4 h left: the ATM option is worth about 1.78 and decays about 0.057 in 15 minutes. At delta 0.5, the move needed is (theta x minutes + spread) / delta, about 0.11 for decay plus about 0.08 for a 0.04 spread, roughly 3 bp. A 5 bp target leaves a thin margin.
8. **Theta accelerates into the close (Ch 7, Ch 9).** ATM value scales with sqrt(time left), so decay per minute grows as 1/sqrt(time left). OTM and ITM decay slows instead. Set a time stop: the minutes of no movement after which the edge is gone (Ch 13).
9. **Gamma peaks for ATM options near expiry in low volatility (Ch 9, Ch 23).** Delta can swing from 0 to 100 on a small move. Never carry large short ATM size into the close.
10. **Leverage versus spread (Ch 9).** Lambda = delta x S / premium is highest for cheap OTM 0DTE options. The SPY move needed just to pay the round trip is spread / (delta x S). Check it before chasing leverage.
11. **What drives P&L by holding time (Ch 20).** For very short holds P&L follows vega x change in IV. Held to expiry it follows realized volatility. 0DTE vega is small, so direction and gamma dominate.
12. **IV usually overstates realized (Ch 20, Ch 23).** S&P IV ran up to 10 vol points above subsequent realized in 2002-2010, a handicap for long premium. The book's counterpoint: ATM options in the last days can trade below their gap-adjusted value (the "expiration straddle"). Test both on 0DTE data.
13. **Skew and direction-dependent vol (Ch 23, Ch 24; the VIX figures are Ch 25, PDF 755).** In the index a "neutral" long straddle is really short delta. VIX % change is about -5.7 x S&P % change (correlation -0.74). Use skew-adjusted delta = delta + vega x dIV/dS.
14. **Execution (Ch 8, 10, 11, 13, 15).** Retail cannot earn the spread. Quote the whole spread as one package (author's example: width 3 versus 7 leg by leg). If you must leg, do the harder leg first. Prefer two-leg structures to three-leg ones in thin strikes.
15. **Use contemporaneous inputs (Ch 6).** An option price paired with a stale SPY price gives a wrong IV: 2 hours of staleness moved the author's example from 28.50% to 26.95%.
16. **Exit when IV reaches target (Ch 8).** Close and bank the full edge at once. Hold through an adverse IV move only if your realized-vol view is unchanged.
17. **Exit when the edge turns negative (Ch 7, Ch 11).** Close as soon as the current edge is negative, judging the position on current values and ignoring the entry price. If you will not adjust, fix the exit conditions at entry (Ch 11, Ch 21).
18. **Adjust without growing size (Ch 13).** Adjust delta with the underlying, which changes only delta. Avoid adjustments that keep enlarging the position. Plan separate responses for slow and swift adverse moves (Ch 21).
19. **Size by margin for error (Ch 6, 10, 13, 21).** A 2 vol-point margin may be no margin at all. Never take a trade whose plausible single loss exceeds capital. Hold capital for a 20% price move or a doubling of IV.
20. **Settlement (Ch 3, 15, 16, 22).** SPY options are PM, physically settled and American, so a short leg near the strike at 16:00 carries pin and assignment risk: close it or reduce size. SPX/XSP are cash-settled and European, with no pin risk. An ITM SPY call is exercised early only the day before ex-dividend, when D > OTM put + X r t.
21. **Distrust the model in the last hour (Ch 5, Ch 23).** Model values become less reliable near expiry, and many traders stop using them. Measure where model and mid diverge before trusting Greeks then.
22. **Win rate is not edge (Ch 7, Ch 6).** |delta| is roughly the chance of finishing ITM. Judge strategies by expected P&L, not hit rate. Check consistency as you go: about 1 interval in 3 should exceed 1 SD if the IV is right.


## QC by Claude (22 Nov 2026, AEST)
- Checked against the PDF text: stale-input IV example 28.50% -> 26.95% (PDF 142); S&P / VIX daily-change correlation -0.7444
  (Ch 25, PDF 755; the summary line said Ch 23 / 24 - corrected); VIX vs later realized vol +0.1561 (PDF 757); capital for a 20% move or a
  doubling of IV (PDF 629); S&P IV vs later realized 2002-2010 comparison (Ch 20, PDF 575). All match.
- Arithmetic re-done: 1 SD at IV 15% = 18.5 bp per 15 min, 37 bp per hour; ATM 0DTE example (SPY 600, IV 15%, 4 h) value 1.78, 15-min
  decay 0.057, move needed about 3.2 bp. Correct. (Rule 7 leaves out the small gamma gain; at moves this size it barely matters.)
- Compared with Antigravity's Natenberg entries (BOOKS2_L5_trade_plan.md, BOOKS2_L8_exits.md): same underlying-first rule, 40% rule and
  1-SD break-even; no conflicting numbers. Antigravity uses 256 days a year for daily scaling (the book's), this file 252 for intraday.
- Cosmetic: the book title was doubled in 80 source lines - removed. Print pages are interpolated (+/-2); PDF pages are exact.
