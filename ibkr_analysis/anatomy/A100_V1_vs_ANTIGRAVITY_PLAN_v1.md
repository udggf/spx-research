# A100 search v1 vs Antigravity's round-2 "four-phase plan" (22 Nov 2026) - reconciliation, BEFORE any A100 run
The plan is Antigravity's pasted hand-off. The A100 search is already pre-registered (PREREG_2026-11-22_a100-search-v1.md, owner
confirmations recorded) and built (D:\0dte\colab_kit\anatomy_a100). It has NOT been run: no money result has been seen, so additions
can still be pre-registered. Nothing below changes v1 until the owner agrees.

## 1. Already covered by v1 (no change needed)
| Plan item | v1 |
|---|---|
| Pre-register on 2016-19, never tune on 2020-23 | Choices on 2016-19 only; 2020-23 one-shot confirm; 2024-25 lockbox once |
| Trial ledger / DSR with all trials | Every one of 997,920 configurations counted; DSR with N = all scored, raw kurtosis, per-day SR (a100_core.py l.284-292) |
| <= 5 free parameters (5B.12 / 5B.23) | Exactly 5 searched settings per setup |
| T-N truncation look-ahead test (5B.12) | Signals rebuilt on data cut at 2020-12-31: identical (export_log.txt); 144 stage-2 inputs: 0 differing values |
| Davey monkey benchmark >= 90% (5B.20) | Gate 2: 8,000 random-entry runs, same direction / count / config / governor |
| Davey bootstrap Monte Carlo (5B.21) | Gate 3: 2,500 resamples, P(total < 0) < 5%, 95th-pct drawdown |
| >= 1-tick limit penetration (5B.20) | Limits fill only if price trades 1 cent through |
| Tharp expectancy x opportunities (5B.23) | Reported for every finalist |
| Linear SPY / MES first (5B.1, 5B.12, 5B.14) | Instrument = SPY shares (frozen Layer 5) |
| Meta-labeling overlay (5B.29-5B.32) | Stage 2: LightGBM keep / skip filter over the rules' signals, walk-forward by year on 2016-19 |
| Errata relevant to code we run | Chan Ex 7.1 sign (chan_test_v1 uses cl - op); Tharp ER abs (part 4 l.116); causal XABCD, no hindsight D (part 4); DSR raw kurtosis, non-annualised SR |

## 2. Worth adding to v1 before the run (cheap; proposed as REPORTED, not new gates, unless the owner says otherwise)
1. CSCV probability of backtest overfitting (PBO, S = 16) per setup, on the design-period configuration x day P&L matrix.
2. Concentration: HHI of daily P&L and "total without the 2 best days" for every stage-1 finalist (stage 2 already gates the latter).
3. Carver cost speed: annual cost in Sharpe units per finalist, flagged above 0.13.
4. Optional stage-2 inputs from AFML ch. 17-19, all computable from 1-minute OHLCV and covered by the same look-ahead check:
   Corwin-Schultz and Roll spread estimates, Amihud illiquidity, bulk-volume VPIN proxy, fractionally differentiated close
   (d fitted on 2016-19), Kontoyiannis entropy. ~10 inputs on top of 144.

## 3. Not adoptable in v1 (data or design reasons)
| Plan item | Why |
|---|---|
| SPX / XSP VRP short strangles, risk reversals (4B.27, 4B.29), VX futures / VXX tiers / ES-VX (4B.24, 4B.28) | No SPX option prices or VX futures on disk; Databento OPRA quotes start 2023 (paid) |
| MOC imbalance (4B.4), TRIN / TICK (4B.40) | No imbalance or breadth data (self-built S&P 500 breadth = possible v2) |
| SPY vs constituents / RSP (4B.23), PEAD (4B.26b) | Constituent set and RSP not on disk (megacaps + earnings dates are: possible v2) |
| Dollar bars + CUSUM events (4B.47) as the bar basis | Would replace the frozen Layer 0-1 time bars; can enter stage 2 as inputs only |
| HRP vs Carver portfolio weights (5B.27, 5B.32) | One SPY position at a time (frozen Layer 6 rule E): there are no weights to fit |
| CPCV 66 paths, DSR > 0.95, PSR > 0.95 as HARD gates | Owner confirmed v1 gates; with ~1M counted trials DSR > 0.95 is close to unreachable for small intraday edges. Owner's call |
| Exit A/B suites (OU optimal trading rules, Tharp 3-layer stacks, Bulkowski knots) | v1 scope confirmed by the owner (trailing stops etc. left for v2) |
| Live kill switches (Davey quit rule, live monkey decay) | Written once a finalist exists (paper stage, Layer 9) |

## 4. One point the plan overlooks
"Do not touch 2020-23 before pre-registration" can no longer hold fully: the 72 A100 setups were SELECTED by identification tests that
used 2020-23 (Layer 4 rule: z >= 2 in both halves). That is identification, not money, but it is not independent of the money confirm.
So 2024-25 (lockbox, never opened) is the only fully clean test. v1 already treats the lockbox as the final word.
