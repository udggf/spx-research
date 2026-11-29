# Parameter ranges for the A100 search (owner 22 Nov 2026: "if we can't measure, try our best; the A100 will optimise those
# parameters because we don't know which one is best")
Items come from MANUAL_REVIEW_LIST.md. Every range here is OUR choice, not the book's (the book gave no number). Ranges are kept
wide enough to include the usual values in the trading literature, and coarse enough that the search stays honest.

## How the A100 search must be judged (so it does not just find luck)
1. **Two stages, in order.**
   - Stage 1 (measurement): does the item measure what it claims? Example: does "flat AVWAP" really pick flat stretches? Does a
     volume indicator agree with actual up-versus-down volume? Score it on 2016-19 and check the chosen value on 2020-23.
   - Stage 2 (money): only for items that pass stage 1, inside the owner's strategies.
2. **The bar rises with the number of tries.** Try 100 values and one will look good by luck. Each search records how many
   combinations it tried, and uses the deflated Sharpe ratio / a reality check for money results, or Bonferroni for stage 1.
3. **Prefer plateaus to peaks.** A value is accepted only if its neighbours also do well. A lone spike is luck.
4. **Choose on 2016-19, confirm on 2020-23, and open 2024-25 once at the very end.**
5. **Anchors where the book gives one.** Example: Crabel's early entry should occur on roughly 10% of days. Values far from an anchor
   are dropped before scoring.

## Group 1 - the book gives no number (fill the gap)
| Item | Parameter(s) | Range to try | Anchor / stage-1 check |
|---|---|---|---|
| Crabel early entry EE1 / EE2 | "near the extreme" = distance of price from the day's high / low; entry window | 0.05-0.50 ATR, step 0.05; window 30 / 60 / 90 / 120 min after the open | book: ~10% of days; then follow-through vs drift |
| Crabel early-entry failure EEF | same as EE + bars allowed to fail | EE grid x 1-5 bars | follows EE |
| Crabel live trend day TDu / TDd | time of the check; how strict "trend" is | 13:00-15:30 every 30 min; range position 0.7-0.95 of the day's range; >= 0-2 pullbacks allowed | day closes in the top / bottom 20% of its range |
| Risk-adjusted momentum (3.3) | lookback L, skip S, per timeframe | L 5 / 10 / 20 / 40 / 60 / 120 bars; S 0 / 1 / 2 | sign agrees with the next L-bar move above drift |
| Smoothed tanh momentum (3.4) | lookback L, scale k | L as above; k 0.5 / 1 / 2 / 4 | same |
| TTI adaptive signal line (3.35) | adjustment strength | 0.5-2.0, step 0.25 | crosses agree with the real volume shift |
| Shannon AVWAP flat / chop / trapped (3.23, 3.25) | flat = slope below x; chop = k crosses in N bars; trapped = pierce then back inside within m bars | x 0-0.20 ATR per 10 bars (step 0.025); N 10 / 20 / 30, k 2-5; m 1-5 | flat stretches have small later range; trapped pierces reverse more than random pierces |
| AVWAP pinch / handoff / multi-day / gap playbook (4.21-4.24) | pinch distance between two AVWAPs; gap size | pinch 0.1-1.0 ATR; gap 0.1-1.0% | pinch is followed by a range expansion |
| Donchian setup (4.2) | lookback T | 5 / 10 / 20 / 55 / 100 bars | breakouts continue more than random breaks |
| IBS on SPY (4.3) | buy below / sell above | low 0.10-0.30, high 0.70-0.90, step 0.05 | next-day return vs drift |
| Layer 4 hooks (4.38) | the hook's strictness (to get enough cases) | loosen until >= 30 cases in 2016-19 | then judge as usual |

## Group 2 - exact book formula, but it failed the measurement check at the book's default lengths
Here the A100 searches the LENGTHS only, for stage 1 (does it measure what it says?). The book formula stays unchanged.
| Item | Parameter(s) | Range to try | Stage-1 check (worst year must pass) |
|---|---|---|---|
| VPCI sign / VPCI vs signal (3.36) | short / long lengths | short 5-20, long 20-100 | agrees with actual up-vs-down volume |
| VW-MACD histogram (3.35) | fast / slow / signal | fast 6-16, slow 20-40, signal 5-12 | agrees with the real move as well as plain MACD (>= 74%) |
| TTI spread (3.35) | lengths | same grid as VW-MACD | tracks up-vs-down volume above 50% every year |
| CMF four zones (3.31) | length; inner band | length 10-50; band 0.02-0.15 | each zone right more often than a coin flip |
| CMF sign on DAILY (3.31) | length | 10-50 | worst year >= 65% (it passes on 15m / 1h / 4h already) |
| NVI / PVI regime (3.33) | average length | 50 / 100 / 150 / 200 / 255 days | says both "bull" and "bear" in the period, and is right when it does |

## Group 3 - not searchable (data missing) - stays on the manual review list
- TRIN / capital-weighted volume, the Connors TRIN rule: need NYSE TRIN / breadth data.
- FOMC leg 2: needs VIX futures and the options layer.
- Connors end of month: not a missing number - it has the book's numbers and narrowly failed (t 2.35 < 2.54). The A100 may test
  its day-of-month (20-25) and hold (3-7 days), but it then faces the higher bar of rule 2 above.

## Added 22 Nov - from the Chan test (chan_test_v1_report.txt)
| Item | Parameter(s) | Range to try | Anchor / check |
|---|---|---|---|
| Chan C1 buy-on-gap / short-on-gap on SPY | gap size k x sigma90 beyond the prior low / high (book 1.0 is for single stocks: 6 SPY trades in 8 years) | k 0.10-1.00, step 0.10; SMA filter 10 / 20 / 50 | >= 30 trades in 2016-19; fade beats the year's average open-to-close |
| Davey 4B.38A "Euro Night" ATR rubber-band limit fade (ES overnight) | N_b, N_ATR, ATRmult, TRmult, stop | author's own ranges: N_b 9 / 14 / 19, N_ATR 73 / 83 / 93, ATRmult 2.55-3.15, TRmult 0.51-0.71; stop = $375-425 on 6E -> scale to ES ticks by ATR | >= 1-tick limit penetration fills |
| Davey 4B.38B "Euro Day" thrust-exhaustion limit fade (SPY / ES RTH 60m) | xb, xb2, pipadd, stop | author's ranges: xb 3-5, xb2 70-80, pipadd 2-11 ticks; stop scaled from $225-425 on 6E | same |
| Davey 4B.37 48-bar breakout exits | stop Y x ATR, target Z x ATR, ATR length | Y 1-4, Z 2-8, ATR 14 / 20 | signal itself failed at 20 days (round2_batchA_v1) |
| Giot VIX extreme (H6) | percentile window; percentile; hold | window 252 / 504 / expanding; 85-95th; hold 10-40 days | only 23 trades at the paper's setting |
| Layer 5 stop distance beyond the signal candle's extreme (owner's rule, passing reversals) | extra distance | 0-1.5 ATR, step 0.25 | true reversals stopped vs false stopped (layer58_identify_v1) |
| Layer 5 entry timing for reversals | entry at the signal close / next open / after confirmation / limit k ATR beyond the signal close | k 0.25-1.0 ATR | distance from the true extreme; share of true reversals filled |

## Added 22 Nov - round-2 books, Layer 5 / 8 methods (BOOKS2_L5_trade_plan.md, BOOKS2_L8_exits.md) as A100 settings
Stops, exits and sizing are settings to search inside a passing setup, not identification items. Book numbers are the anchors.
| Item | Setting | Range to try | Anchor / note |
|---|---|---|---|
| Initial stop distance (5B.8 Grimes, 8B.17 Tharp, 8B.15 Davey, 8B.19 Bulkowski) | k x ATR from entry, or beyond the structure (signal extreme / pattern midpoint / far edge) | k 1.0-4.0 step 0.5; structure: edge / mid / far edge | Grimes >= 2 ATR floor; Tharp 2.7-3.4 x ATR(10); Bulkowski: edge stops hit 69-76% of winners vs 15-21% mid, 2-3% far edge; our Layer 5: signal-extreme stop hits 73% of true reversals |
| Breakeven move (8B.6 vs 8B.15 anti-breakeven) | move stop to entry after +x R, or never | x 0.5 / 1 / 2 / never | Davey: never; Grimes: after partial |
| Partial profit (8B.6 Grimes vs 8B.18 Tharp no scale-out) | share taken at 1R / 2R | 0 / 25 / 33 / 50% | A/B as the extract suggests |
| Targets (5B.9, 8B.14, 8B.20) | swing pivot / AB=CD measured move / 0.5 or 1.0 x pattern height / knot | the four kinds | Bulkowski: 0.5 x height hit far more often than 1.0 x |
| Trailing stop (8B.8, 8B.18) | chandelier k x ATR / parabolic SAR / prior-bar extreme | k 2-4; SAR 0.02 / 0.2 | Layer 8: swing trailing exit FAILED identification - search as an option only |
| Time stop (8B.7) | exit if not at +1R after N bars | N 1-5 bars (15m) / 1-3 (1h) | Crabel 10-minute clock PASSED (Layer 8): anchor |
| Session flat (8B.15) | flat at the close | on / off | Layer 6 rule D already closes by end of day |
Option-only methods (5B.1-5B.7, 8B.1-8B.5, 8B.12-8B.13) wait for an options strategy; Layer 5 chose shares / MES. Sizing (5B.13, 5B.17,
5B.24) stays parked with Layer 6 until a strategy shows an edge.

## A100 validation gates (5B.12, 5B.20-5B.23, 4B.42) - added to "How the A100 search must be judged"
6. At most 5 free parameters per strategy (5B.12, 5B.23); the count includes every searched setting above.
7. Random-entry benchmark (Davey 5B.20 monkey test, Tharp 4B.42 coin flip): the strategy beats >= 90% of 8,000 random-entry runs with
   the same exits, trade count and holding time.
8. Bootstrap Monte Carlo of the trade list (5B.21, 2,500 runs): report the 95th-percentile drawdown and risk of ruin at the planned size.
9. Look-ahead check (5B.12 T - N): rerun the signals on data cut N bars early; every signal before the cut must be identical.
10. Report expectancy x opportunities per day (5B.23) beside Sharpe, after costs (Layer 7 cost model).
