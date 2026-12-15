# W15 dynamic exits, paper model v1

15 December 2026 · [Frozen protocol](PREREG_2026-12-15_iw15-dynamic-exit.md) · [Results by rule and market](iw15_exit_summary.csv) · [Individual simulated trades](iw15_exit_one.csv) · [All decision checkpoints](iw15_exit_checkpoints.csv)

**Decision — keep holding as the benchmark.** The dynamic model made slightly better probability forecasts across the full spot sample. It underestimated how often the specific positions it chose to sell would recover. It failed the prewritten test for forward paper use. No services, orders, caps, stakes or halts were changed. The code is an offline research tool.

## Why exits cost money

In the one-second replay the model signalled on 100 distinct positions. There were 82 sales. Of those, 44 would have won and 38 would have lost. At one share per trade the 38 saved 16.26 units and the 44 gave up 18.11. The total fell from 23.46 to 21.61 units. Maximum cumulative drawdown across grouped start times grew from 9.46 to 11.60 units. These are normalized simulations, not wallet results.

| First sale in the combined policy | Sales | Estimated chance of winning | Actual winners | Net proceeds per share | Change vs holding |
|---|---:|---:|---:|---:|---:|
| Protect a profit | 22 | 67.3% | 16/22 (72.7%) | 74.8¢ | +0.46 units |
| Cut a loss | 60 | 35.7% | 28/60 (46.7%) | 42.8¢ | −2.31 units |
| Total | 82 | 44.2% | 44/82 (53.7%) | 51.4¢ | −1.85 units |

The two rows split actual simulated exits by whether the net bid at decision exceeded the all-in entry cost. The loss-cut subgroup explains the entire shortfall. BTC and ETH were especially costly. Of 46 sales in those two coins, the model predicted 41.2% wins and 28 won (60.9%). Net proceeds averaged 48.1¢. That cost 5.89 units, or 12.80¢ per share sold. Of 37 BTC and ETH loss cuts, 20 ultimately won. A model that sees only spot prices can miss information reflected in the contract bid, especially after selecting trades where the bid is much higher than the model. These results establish an error on that subset. The underlying cause remains uncertain.

## Replay with delayed sales

| Independent policy | Sales at 1 second | Change at 1 second | Change at 2 seconds under stress |
|---|---:|---:|---:|
| Dynamic | 82 | −1.85 | −3.53 |
| Profit exits only | 24 | −0.07 | −0.26 |
| Loss cuts only | 63 | −1.94 | −3.11 |
| Model value alone | 100 | −1.63 | −4.77 |
| Simple lead and volatility probability, same warning | 106 | −6.80 | −5.25 |
| Prior minute 7 exhaustion warning while ahead | 39 | +4.98 | +1.97 |

Each row replays all 705 positions separately. A position that exits early under one rule can exit later under another. The gain on the 22 profit exits above disappears when the profit-only rule runs independently. The 250 ms diagnostic for dynamic exits lost 3.53 units on 92 sales from 670 positions. This excludes the 35 coarse Zenodo observations, so latency comparisons use different coverage.

The primary rule cleared the minimum sale count and gained on two smaller sources. It failed pooled profitability under stress and uncertainty checks. Resampling 11 UTC days together with all their coins 20,000 times gave a 95% interval of −11.85 to +6.41 units for the one-second change. The separate minute 7 comparison had 39 exits and an interval of −0.82 to +12.93. It reuses the earlier sample. There is no independent confirmation. Do not switch rules or select a coin on these data.

| Source | Original fills | Sales | Change vs holding | Last checkpoint available |
|---|---:|---:|---:|---|
| PMData, six dates September to November | 621 | 71 | −3.14 | 10 minutes |
| Zenodo, August 21–24 | 35 | 4 | +0.47 | 14 minutes |
| Recorded December 11 UTC | 49 | 7 | +0.81 | 14 minutes |

Of 705 simulated W15 entries, 703 had an eligible checkpoint, 702 had at least one valid decision quote. Two entries at second 600 had no subsequent eligible checkpoint on PMData. The portfolio keeps all unmatched positions to settlement. PMData stops at second 620, constructs Down from the opposite Up price and lacks original quote update ages. Only 81 of 84 positions on the other sources had quotes beyond minute 10. **Just three sales took place after minute 10**, one at minute 12 and two at minute 14, together +0.19 units. This is insufficient to judge a final-minutes strategy. Only Zenodo contains usable bid size here. Its four simulated sales still qualified at five shares using best bid depth at both decision and arrival. Other results are indicative per share and cannot establish a real fill at pilot size.

## How the model works

- Train on 1,772,336 checkpoints from 221,542 BTC, ETH, SOL and XRP windows during January 2025 through July 2026. Include untraded windows. The target is the final minute average log Binance midpoint versus the pre-open minute. Contract settlement is used separately to value each replay.
- On August–November 2026, 374,784 later checkpoints across 46,848 windows gave mean squared probability error of 0.10889 versus 0.10934 for the simple volatility model. Lower is better. This small improvement appeared at all eight minutes. It does not prove an exit advantage. Many checkpoints share a settlement.
- From minutes 7 through 14 use underlying prices through the second starting three seconds before each minute. Measure distance in remaining volatility units, time remaining, recent returns, BTC or ETH confirmation, Bollinger location, exhaustion, failed breakout and reversal. A ridge logistic model uses mirrored side probabilities. No training on the reserved books.
- Consider selling if the held side weakened over 120 seconds or triggered the exhaustion or breakout warning. Require limit proceeds after fees to beat the estimated hold payout by at least 3¢. Use a limit 1¢ below the observed bid, a valid two-sided quote aged at most five seconds and the project's historical fee assumptions (BTC 0.05, others 0.01 times price times one minus price). Allow a retry at the next minute after a failed attempt. Stop once sold. Stress subtracts a further cent from the two-second bid within the limit.
- The replay uses historical W15 dip entries, not E2 trades. It is retrospective. The 12–18 December reserved 15-minute books were untouched.

## Research tools and checks

[Paper scorer](iw15_exit_paper.py) · [Frozen weights](iw15_exit_model.json) · [Fit](iw15_exit_fit.py) · [Quote extraction](iw15_exit_quotes.py) · [Replay](iw15_exit_replay.py) · [Tests](verify_iw15_exit.py) · [Calibration counts](iw15_exit_calibration.csv)

From this folder with Python, NumPy and pandas, run `python iw15_exit_replay.py --saved` and `python verify_iw15_exit.py`. The first regenerates the CSV reports. The tests independently verified all 705 one-second, 705 two-second and 670 fast cases, 1,144 matching minute 7/9 observations against the prior research and synthetic no-lookahead checks. A separate raw-price check matched 16 standalone BTC/ETH forecasts to the batch fit.

The scorer runs offline on JSON lines or via `assess`. Use uppercase coin and UP or DOWN, aligned epoch t0, checkpoint minute, bars and benchmark arrays of records (ts, high, low, close, volume), confirmed position entry_second relative to open, all-in per-share cost, held-token bid and ask, age in seconds, shares and displayed bid depth. Use ETH as the BTC benchmark, BTC for the others. Supply 6,000 seconds before open through the delayed checkpoint. Absent or insufficient depth returns hold with any hypothetical indication kept separate. No service was installed or scheduled.

The next useful measurement is whether a decline in the actual held-token bid, with enough size and a weakening spot lead, predicts the final reversal better than spot alone. Record it prospectively on a separately authorized sample. Freeze the comparison first and preserve existing reserved dates.
