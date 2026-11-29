# Pre-Registered Broad Earnings Straddle Run-up Test — TRAIN Result (`E <= 2023-06-30`)

**Verdict (Train): FAIL** (criteria: `mean(r) > 0`, `t >= 2.0` clustered by calendar week of `E`, and `mean(r) > 0` in both chronological halves).

## 1. Primary Train Result & Split-Half Check
| Sample / Metric | Events (N) | Week Clusters (G) | Mean | t (wk-clustered) | Median | SD | E Range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All Used Train Events (Net `r`) | 469 | 106 | 2.03% | 1.299 | -2.64% | 27.79% | 2016-01-26 .. 2023-06-29 |
| First Half (chronological `E`) | 234 | 67 | 2.78% | 1.371 | -0.84% | 26.51% | 2016-01-26 .. 2022-07-26 |
| Second Half (chronological `E`) | 235 | 40 | 1.28% | 0.534 | -4.39% | 29.05% | 2022-07-26 .. 2023-06-29 |
| All Used Train Events (Gross) | 469 | 106 | 5.56% | 3.584 | 0.20% | 28.25% | 2016-01-26 .. 2023-06-29 |
| Beside: 5% Per-Leg Slippage + Comm. | 469 | 106 | -5.30% | -3.777 | -9.84% | 25.41% | 2016-01-26 .. 2023-06-29 |

## 2. Event Funnel & Drop Counts (`earnings_broad.csv` `filing_date <= 2023-06-30`)
| Step / Reason | Count |
| --- | --- |
| Total raw filings with `filing_date <= 2023-06-30` | 4388 |
| Dropped: `kind == 'other_202'` (earlier in 40-day cluster) | 335 |
| Dropped: `timing == 'intraday'` (09:30–16:00 ET) | 63 |
| Dropped: ticker not in `universe_200.csv` | 0 |
| Dropped: outside calendar / `E > 2023-06-30` / `idx(E) < 3` | 0 |
| Dropped: no expiry-year option file for `[D, D+14d]` | 2316 |
| Dropped: zero option trades on entry day `D` (e.g. pre-Oct-2021) | 455 |
| Dropped: no traded expiry strictly `> E` with `<= 14d` from `D` | 178 |
| Dropped: no strike with both `C` & `P` traded in `D 15:40-15:44` | 533 |
| Dropped: missing `C` or `P` exit trade in `E 15:00-15:44` | 39 |
| **Used Train Events** | 469 |

## 3. "Beside" Subgroups & Breakdowns (Net Return `r`)
| Subgroup | N | Clusters | Mean `r` | t | Median `r` | SD `r` |
| --- | --- | --- | --- | --- | --- | --- |
| Mag 7 (`mag7 == True`) | 85 | 53 | 5.48% | 1.831 | -0.57% | 26.65% |
| Non-Mag 7 (`mag7 == False`) | 384 | 75 | 1.27% | 0.749 | -3.14% | 28.01% |
| 50 Most-Traded (`rank <= 50`) | 289 | 101 | 4.81% | 2.592 | -0.67% | 25.59% |
| Ranks 51–178 | 180 | 67 | -2.43% | -1.194 | -7.59% | 30.54% |
| Timing: `after_close` | 324 | 100 | 2.57% | 1.409 | -2.03% | 27.42% |
| Timing: `before_open` | 145 | 47 | 0.82% | 0.344 | -5.66% | 28.66% |

### 3a. By Year of Event Day `E`
| Year | N | Clusters | Mean `r` | t | Median `r` | SD `r` |
| --- | --- | --- | --- | --- | --- | --- |
| 2016 | 6 | 6 | -2.33% | -0.518 | -0.00% | 11.05% |
| 2017 | 6 | 3 | -2.45% | -0.465 | -4.69% | 10.71% |
| 2018 | 8 | 6 | 19.70% | 0.965 | 2.17% | 54.94% |
| 2019 | 8 | 7 | -0.64% | -0.233 | 1.27% | 7.46% |
| 2020 | 8 | 6 | -8.93% | -1.840 | -5.89% | 11.46% |
| 2021 | 64 | 13 | 1.09% | 0.397 | 0.50% | 20.37% |
| 2022 | 235 | 42 | 3.94% | 1.788 | -1.03% | 27.25% |
| 2023 (`2023` H1) | 134 | 23 | -0.70% | -0.205 | -7.56% | 31.53% |

### 3b. By Calendar Days to Expiry at Entry (`expiry - D`)
| DTE at Entry | N | Clusters | Mean `r` | t | Median `r` | SD `r` |
| --- | --- | --- | --- | --- | --- | --- |
| 4d | 124 | 59 | 6.30% | 1.975 | -1.16% | 29.93% |
| 6d | 4 | 1 | -28.37% | NaN | -29.28% | 5.07% |
| 7d | 165 | 77 | -1.09% | -0.469 | -7.06% | 29.66% |
| 8d | 113 | 60 | 0.10% | 0.043 | -1.98% | 21.45% |
| 9d | 53 | 35 | 7.66% | 2.046 | 5.83% | 27.47% |
| 10d | 9 | 9 | 6.91% | 0.762 | 4.21% | 27.21% |
| 11d | 1 | 1 | -14.49% | NaN | -14.49% | NaN |

## 4. Timing Check & Split-Spanning Audit
- **Overnight Timing Check (`after_close` / `16:00–23:59 ET` events whose straddle lost `> 25%` from `E-1` close to `E` open `09:30–09:59 ET`):** **`1`** flagged out of `285` measurable (`324` total used `after_close` events; `39` lacked both legs in both `E-1` close and `E 09:30–09:59` open).
  - Flagged events: SCHW (2023-04-17, -37.6%)
- **Holds spanning detected corporate splits (`[D, E]`):** `0` events.