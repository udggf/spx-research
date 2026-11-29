# SPX same-day options, last hour, 2016-2023 (group A): dollars per ONE SPX butterfly or straddle (multiplier 100), held to the close

Expiry days with rows: 1356. Skipped day-times: {'20-point credit under 0.50 or over 19.50': 1, 'no quote at the strike': 4}.

## Check 2: SPX level from the options at the last stamps against the official close (points)

| Stamp | Days with a level | Median absolute difference | 95th percentile | Median signed |
|---|---|---|---|---|
| 15:59 | 1356 of 1356 | 1.16 | 4.69 | +0.06 |
| 16:00 | 1356 of 1356 | 0.48 | 2.35 | +0.00 |

Gate (the 16:00 stamp; 15:59 is used only if under 80% of days have a level at 16:00): median absolute difference 0.48 points -> PASS.

## Check 3: the at-the-money straddle's middle price at the last stamps less its payoff at the close (points; SPY showed 2.1 to 3.3 in SPX points)

| Stamp | Days | Straddle middle | Payoff | Difference | Median difference | Straddle bid-ask (sum of 2 legs) | Years with a positive mean difference |
|---|---|---|---|---|---|---|---|
| 15:59 | 1355 | 2.51 | 2.16 | +0.35 | +0.42 | 1.20 | 8 of 8 |
| 16:00 | 1351 | 2.21 | 1.54 | +0.67 | +0.27 | 2.49 | 8 of 8 |

## The two primary cells: short iron butterfly, 20-point wings, full spread crossed on four legs, $1.30 a contract a leg

| Time | Days | Credit (points) | Mean $ | Share of width | Winners | 2016-19 | 2020-23 | Years positive | 99.8% bound | Without each year's 2 best days | Worst day | Middle-price fill | Half-way fill | Passes A |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15:00 | 1355 | 7.05 | -24.9 | -1.25% | 54% | -31.1 | -20.4 | 2 of 8 | -65.4 | -35.4 | -1490 | +18.7 | -3.1 | **NO** |
|  | by year | {2016: -8.3, 2017: -25.4, 2018: -76.7, 2019: -7.0, 2020: -64.7, 2021: -90.1, 2022: 6.2, 2023: 28.8} | | | | | | | | | | | | |
| 15:30 | 1355 | 5.75 | -45.7 | -2.28% | 52% | -60.8 | -34.6 | 1 of 8 | -81.5 | -55.5 | -1750 | -2.1 | -23.9 | **NO** |
|  | by year | {2016: -46.4, 2017: -50.5, 2018: -83.5, 2019: -58.3, 2020: -119.1, 2021: -60.6, 2022: -19.7, 2023: 22.4} | | | | | | | | | | | | |

## The same cells in the SPY price map, on the days both have (dollars per SPY-sized unit; the SPX figure is a tenth of a butterfly)

| Time | Days in both | SPY map | SPX quotes | Difference | SPY credit | SPX credit / 10 |
|---|---|---|---|---|---|---|
| 15:00 | 1179 | +6.20 | -2.72 | -8.92 | 0.824 | 0.726 |
| 15:30 | 1175 | +4.15 | -4.83 | -8.98 | 0.718 | 0.591 |

## Descriptive, no verdicts: every structure and time, full spread crossed (dollars per one SPX unit)

| Structure | Time | Days | Price in (points) | Mean $ | Share | Winners | 2016-19 | 2020-23 | Years positive | Middle-price fill |
|---|---|---|---|---|---|---|---|---|---|---|
| SF20 | 15:00 | 1355 | 7.05 | -24.9 | -1.25% | 54% | -31.1 | -20.4 | 2 of 8 | +18.7 |
| SF20 | 15:30 | 1355 | 5.75 | -45.7 | -2.28% | 52% | -60.8 | -34.6 | 1 of 8 | -2.1 |
| SF20 | 15:45 | 1353 | 4.69 | -54.0 | -2.70% | 50% | -50.0 | -56.9 | 0 of 8 | -8.2 |
| SF10 | 15:00 | 1354 | 5.18 | -42.3 | -4.23% | 45% | -44.3 | -40.7 | 0 of 8 | +6.0 |
| SF10 | 15:30 | 1354 | 4.50 | -56.0 | -5.60% | 45% | -66.2 | -48.6 | 0 of 8 | -9.0 |
| SF10 | 15:45 | 1348 | 3.89 | -56.6 | -5.66% | 45% | -54.3 | -58.2 | 0 of 8 | -10.7 |
| SF30 | 15:00 | 1354 | 7.78 | -19.2 | -0.64% | 56% | -30.1 | -11.2 | 3 of 8 | +22.3 |
| SF30 | 15:30 | 1352 | 6.18 | -37.4 | -1.25% | 54% | -54.6 | -24.9 | 2 of 8 | +2.3 |
| SF30 | 15:45 | 1349 | 4.92 | -50.3 | -1.68% | 50% | -50.3 | -50.2 | 0 of 8 | -6.0 |
| LF20 | 15:00 | 1348 | 7.85 | -71.3 | -3.57% | 39% | -70.0 | -72.3 | 1 of 8 | -29.1 |
| LF20 | 15:30 | 1351 | 6.58 | -51.5 | -2.58% | 40% | -47.6 | -54.4 | 0 of 8 | -8.3 |
| LF20 | 15:45 | 1349 | 5.54 | -47.2 | -2.36% | 39% | -65.1 | -34.1 | 1 of 8 | -2.2 |
| LS | 15:00 | 1355 | 9.35 | -61.5 | -10.15% | 36% | -66.2 | -58.1 | 1 of 8 | -28.9 |
| LS | 15:30 | 1355 | 7.31 | -47.3 | -8.14% | 37% | -45.0 | -49.1 | 1 of 8 | -13.3 |
| LS | 15:45 | 1354 | 5.92 | -35.4 | -9.41% | 39% | -60.7 | -16.9 | 2 of 8 | +1.7 |
| SS | 15:00 | 1355 | 8.69 | -9.0 | +0.36% | 60% | -14.0 | -5.3 | 4 of 8 | +23.7 |
| SS | 15:30 | 1355 | 6.63 | -26.0 | -6.15% | 57% | -44.5 | -12.4 | 2 of 8 | +8.1 |
| SS | 15:45 | 1353 | 5.18 | -44.0 | -10.10% | 53% | -36.9 | -49.1 | 1 of 8 | -6.9 |

## Descriptive splits of the two primary cells (mean $ a butterfly, days)

- 15:00 weekday (Mon..Fri): 0: -35.5 (341), 1: +51.6 (125), 2: -32.3 (404), 3: -55.2 (104), 4: -24.6 (381)
- 15:00 Fed decision day: no: -21.9 (1295), yes: -90.2 (60)
- 15:30 weekday (Mon..Fri): 0: -69.6 (341), 1: +53.2 (126), 2: -76.2 (403), 3: -11.6 (104), 4: -33.8 (381)
- 15:30 Fed decision day: no: -41.1 (1295), yes: -143.0 (60)
