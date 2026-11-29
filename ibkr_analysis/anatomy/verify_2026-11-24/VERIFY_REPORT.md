# SPY RSI2 book rule - independent re-computation (24 Nov 2026)

Written from the task definition only; none of the code or results under review were opened. Scripts: `verify_core.py` (all numbers), `verify_causality.py` (look-ahead test of this pipeline), `verify_datasens.py` (data sensitivities), `verify_report.py` (this file). Full-precision numbers: `verify_out.json`, `verify_causality.json`, `verify_datasens.json`; trade lists: `trades_*.csv`. Tables show 4 decimals (percent units unless stated); nothing was rounded to match anything.

## Conventions used where the definition leaves a choice

- Indicators (RSI, SMA, P) are computed once on the whole stitched history from 1993-01-29; each period only restarts the position book (flat on its first trading day). Signals on a period's first day therefore use the previous day's RSI2 and a full SMA200.
- RSI: numpy recursion identical to pandas `ewm(alpha=1/n, adjust=False)` on up/down moves of P, first value = the first price change (max abs difference to pandas: {"2": 0.0, "4": 0.0, "5": 0.0, "7": 0.0}).
- Comparisons are strict (`<`, `>`), NaN compares false (no SMA200 before the 200th row).
- Trading days held = exit row index - entry row index. m = mean of r[t-251..t] (252 daily returns of P, the last one being the entry day's own return); if fewer than 252 exist, all available (>= 200) are used: this applied to 2 P1 trades (Jan 1994, 234 and 250 returns).
- Years for E = (last trading date in the period - first trading date in the period) / 365.25; the version with the nominal bounds (e.g. 1994-01-01..2007-12-31) is shown beside it.
- Fixed-hold variants (D2, D4): exit row = entry row + 10 (+5); a hold that would end after the period's last day is an open position and is dropped.
- Drawdown (C), main column: account = 1 at the period's first day; flat days keep the value; while in a trade the account is marked at base x P[d]/P[entry]; on the exit day it is booked at base x (1 + trade return) (actual-price return with dividends and the 0.009 cost). The 'pure P' column marks the exit day with P too (no cost).

## A. Book rule per period

| Period | Trading days used | Trades | % winners | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E | E (nominal-bound years) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 1994-01-03..2007-12-31 | 117 | 78.6325 | 0.6815 | 0.8372 | -3.7742 | 2007-02-26 | 2007-03-06 | 119.4038 | 3.8850 | 3.8834 |
| P2 | 2008-01-02..2015-12-31 | 56 | 71.4286 | 0.3779 | 0.6080 | -10.1677 | 2011-07-27 | 2011-08-11 | 22.2637 | 1.3165 | 1.3160 |
| P3 | 2016-01-04..2023-12-29 | 67 | 71.6418 | 0.3753 | 0.7576 | -4.1372 | 2020-02-24 | 2020-03-02 | 27.5630 | 1.5492 | 1.5466 |
| P4 | 2024-01-02..2026-07-09 | 24 | 75.0000 | 0.7685 | 0.8900 | -0.9394 | 2024-04-15 | 2024-04-22 | 20.0758 | 5.3282 | 5.3224 |

| Period | Buy-signal days | Ignored (position open) | Ignored (exit day) | Open at period end (dropped) | Sum of excess | Years | Mean days held |
|---|---|---|---|---|---|---|---|
| P1 | 202 | 85 | 0 | - | 0.5435 | 13.9904 | 3.1197 |
| P2 | 124 | 68 | 0 | - | 0.1052 | 7.9945 | 3.3571 |
| P3 | 122 | 55 | 0 | - | 0.1237 | 7.9836 | 3.1940 |
| P4 | 44 | 20 | 0 | - | 0.1341 | 2.5161 | 2.6250 |

## B. One continuous run 2016-01-01..2026-07-09 (book rule)

| Buy-signal days | Trades (completed) | Signal days ignored, position open | Signal days ignored, exit day | Position open at 2026-07-09 |
|---|---|---|---|---|
| 166 | 91 | 75 | 0 | - |

| Trades | % winners | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E |
|---|---|---|---|---|---|---|---|---|
| 91 | 72.5275 | 0.4790 | 0.7962 | -4.1372 | 2020-02-24 | 2020-03-02 | 53.1723 | 2.4523 |

Check: 166 = 122 (P3) + 44 (P4) signal days, 91 = 67 + 24 trades, 75 = 55 + 20 ignored; no trade straddles 2023-12-29/2024-01-02, and (1 + P3 compounded) x (1 + P4 compounded) - 1 equals the continuous compounded figure.

## C. Largest account drawdown, book rule (whole account per trade, cash at 0 between trades, marked daily on P)

| Run | Max DD % (main) | Peak | Trough | Max DD % (pure P marking, no cost) | Ref: DD % on closed trades only | Ref: buy-and-hold DD % (P) |
|---|---|---|---|---|---|---|
| P1 | 7.2473 | 1997-10-21 | 1997-10-27 | 7.2473 | 3.7742 | 47.5031 |
| P2 | 14.6079 | 2011-05-26 | 2012-05-18 | 14.5785 | 13.1461 | 51.8830 |
| P3 | 8.2829 | 2017-11-16 | 2018-10-11 | 8.2556 | 5.5126 | 33.6999 |
| P4 | 2.8872 | 2025-08-22 | 2025-11-20 | 2.8872 | 0.9394 | 18.7554 |
| 2016-2026 | 8.2829 | 2017-11-16 | 2018-10-11 | 8.2556 | 5.5126 | 33.6999 |

No book-rule position was open at the end of any period or of the continuous run, so including or excluding an open position makes no difference here.

## D. Variants (otherwise like the book rule)

- D1: RSI2(t)+RSI2(t-1)+RSI2(t-2) < 90, no 200-day filter, exit first later close with P > SMA5.
- D2: RSI5(t) < 30, no 200-day filter, exit at the close 10 trading days after entry.
- D3: RSI4(t)+RSI4(t-1)+RSI4(t-2) < 105, P > SMA200, exit first later close with RSI2 > 75.
- D4: RSI7(t) < 35, no 200-day filter, exit at the close 5 trading days after entry.

### D1

| Period | Trades | % win | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E | Signal days | Ign. (open) | Ign. (exit day) | Open at end (dropped) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 217 | 76.0369 | 0.5891 | 0.6806 | -10.8189 | 2001-08-30 | 2001-09-24 | 245.8642 | 7.4773 | 641 | 396 | 27 | 2007-12-31 |
| P2 | 109 | 70.6422 | 0.5956 | 0.6192 | -10.1677 | 2011-07-27 | 2011-08-11 | 83.4451 | 7.3329 | 361 | 227 | 25 | - |
| P3 | 106 | 75.4717 | 0.3204 | 0.7020 | -10.8243 | 2020-03-09 | 2020-03-24 | 37.2557 | 2.5955 | 320 | 200 | 14 | - |
| P4 | 36 | 83.3333 | 1.0478 | 0.9948 | -3.5920 | 2025-03-03 | 2025-03-14 | 44.7904 | 12.1063 | 93 | 49 | 8 | - |

### D2

| Period | Trades | % win | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E | Signal days | Ign. (open) | Ign. (exit day) | Open at end (dropped) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 130 | 63.0769 | 1.2090 | 1.1658 | -12.9006 | 2001-08-30 | 2001-09-20 | 338.5091 | 8.1809 | 396 | 251 | 14 | 2007-12-17 |
| P2 | 68 | 63.2353 | 1.0914 | 1.0107 | -14.0268 | 2011-07-27 | 2011-08-10 | 94.2451 | 7.6433 | 257 | 179 | 10 | - |
| P3 | 63 | 61.9048 | 0.5548 | 1.1068 | -14.9491 | 2020-02-24 | 2020-03-09 | 33.7418 | 1.0146 | 222 | 147 | 12 | - |
| P4 | 20 | 75.0000 | 1.3612 | 2.2149 | -4.1718 | 2024-07-24 | 2024-08-07 | 29.8187 | 4.8995 | 61 | 38 | 3 | - |

### D3

| Period | Trades | % win | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E | Signal days | Ign. (open) | Ign. (exit day) | Open at end (dropped) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 100 | 82.0000 | 1.1775 | 1.1067 | -3.3467 | 1998-07-23 | 1998-08-18 | 218.2714 | 6.1177 | 315 | 210 | 5 | - |
| P2 | 53 | 88.6792 | 1.0016 | 1.2377 | -7.3790 | 2011-07-28 | 2011-08-15 | 68.1753 | 4.9915 | 174 | 118 | 3 | - |
| P3 | 52 | 78.8462 | 0.3397 | 0.9127 | -24.1528 | 2020-02-24 | 2020-03-24 | 14.3814 | 0.4496 | 178 | 119 | 7 | - |
| P4 | 21 | 85.7143 | 0.8010 | 0.9896 | -5.0349 | 2025-02-24 | 2025-03-17 | 17.7563 | 3.5221 | 67 | 46 | 0 | - |

### D4

| Period | Trades | % win | Mean % | Median % | Worst % | Worst entry | Worst exit | Compounded % | E | Signal days | Ign. (open) | Ign. (exit day) | Open at end (dropped) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | 161 | 63.9752 | 0.9065 | 0.6621 | -11.2767 | 2001-09-10 | 2001-09-21 | 302.6984 | 9.0933 | 438 | 246 | 31 | - |
| P2 | 91 | 62.6374 | 1.0869 | 0.9907 | -7.6555 | 2011-07-28 | 2011-08-04 | 151.5273 | 11.7347 | 267 | 155 | 21 | - |
| P3 | 74 | 52.7027 | -0.1854 | 0.2039 | -12.5270 | 2020-03-11 | 2020-03-18 | -16.1098 | -3.3050 | 238 | 139 | 25 | - |
| P4 | 24 | 75.0000 | 0.9031 | 1.2178 | -9.0683 | 2025-03-28 | 2025-04-04 | 22.6913 | 5.2290 | 62 | 33 | 5 | - |

### D1-D4: worst single trade, continuous run 2016-01-01..2026-07-09

| Variant | Worst % | Entry | Exit | Trades 2016-2026 | Mean % 2016-2026 | E 2016-2026 | Open at end |
|---|---|---|---|---|---|---|---|
| D1 | -10.8243 | 2020-03-09 | 2020-03-24 | 142 | 0.5049 | 4.8695 | - |
| D2 | -14.9491 | 2020-02-24 | 2020-03-09 | 83 | 0.7491 | 1.9436 | - |
| D3 | -24.1528 | 2020-02-24 | 2020-03-24 | 73 | 0.4724 | 1.1846 | - |
| D4 | -12.5270 | 2020-03-11 | 2020-03-18 | 98 | 0.0812 | -1.2587 | - |

## E. SPY total return, dividends reinvested (P series: reinvested at the ex-date close)

| From close | To close | Total return % | Price-only % | Dividends in window ($/share) | Annualised % (calendar days / 365.25) |
|---|---|---|---|---|---|
| 2016-01-04 | 2023-12-29 | 172.4517 | 136.4491 | 44.4237 | 13.3765 |
| 2024-01-02 | 2026-07-09 | 63.8341 | 59.0416 | 18.0467 | 21.6784 |

## F. Sensitivity of A (P3, P4)

| Variant | Period | Trades | chg | % win | chg | Mean % | chg | Median % | chg | Worst % | Compounded % | chg | E | chg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| (i) classic RSI seed | P3 | 67 | 0 | 71.6418 | 0.0000 | 0.3753 | 0.0000 | 0.7576 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5492 | 0.0000 |
| (i) classic RSI seed | P4 | 24 | 0 | 75.0000 | 0.0000 | 0.7685 | 0.0000 | 0.8900 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |
| (ii) signals on unadjusted closes | P3 | 67 | 0 | 71.6418 | 0.0000 | 0.3735 | -0.0019 | 0.7576 | 0.0000 | -4.1372 | 27.3272 | -0.2359 | 1.3785 | -0.1708 |
| (ii) signals on unadjusted closes | P4 | 25 | 1 | 76.0000 | 1.0000 | 0.7719 | 0.0034 | 0.8709 | -0.0191 | -0.9394 | 21.1015 | 1.0257 | 5.6125 | 0.2843 |

(i) gives exactly zero change. For n = 2 the two seedings are mathematically identical: ewm with alpha = 1/2 seeded on the first move gives, after the second move, 0.5 x up1 + 0.5 x up2, which is the simple average of the first two moves, and both then follow the same recursion. Max |RSI2 classic - RSI2 ewm| over the whole history = 0.0. For RSI4/5/7 the seeds differ in the first rows (max abs in the first 60 rows: {"2": 0.0, "4": 1.2632203570480343, "5": 1.495828640364664, "7": 3.7041209552678254}) but the difference has decayed to {"4": 0.0, "5": 4.263256414560601e-14, "7": 4.263256414560601e-14} by 1994, so D1-D4 are unchanged too. A seeding effect can only appear if RSI is restarted near the period (see G, 'indicators restart each period').

(ii) RSI, SMA5 and SMA200 all on the unadjusted close (entry/exit tests too); m for E still on P.

## G. Look-ahead, off-by-one and convention checks

### G1. Look-ahead test of this pipeline (truncation)

The data were cut at 2008-10-10, 2020-03-16, 2024-08-05 and 2026-04-01 and everything recomputed. P, RSI2/4/5/7 and SMA200 before the cut were bit-identical to the full-data run (max abs difference 0.0), signals of the book rule and D1-D4 matched on every day, and every trade closed before the cut was identical. Nothing in the rule as written reads the future: all indicators are trailing, m ends on the entry day, and the trade return only uses dividends with ex-date after the entry day.

| Cut | Rows | P max abs diff | RSI2 max abs diff | SMA200 max abs diff | Signal mismatches (5 rules) | Trades equal before cut |
|---|---|---|---|---|---|---|
| 2008-10-10 | 3956 | 0.0000 | 0.0000 | 0.0000 | 0 | True |
| 2020-03-16 | 6831 | 0.0000 | 0.0000 | 0.0000 | 0 | True |
| 2024-08-05 | 7935 | 0.0000 | 0.0000 | 0.0000 | 0 | True |
| 2026-04-01 | 8350 | 0.0000 | 0.0000 | 0.0000 | 0 | True |

One property of the definition itself: the signal needs day t's close and the trade is filled at that same close (same-bar execution). This is an idealisation, not a coding bug; see 'entry next open' below for its cost.

### G2. Book-rule conventions: change versus A

| Variant | Period | Trades | chg | Mean % | chg | Worst % | Compounded % | chg | E | chg |
|---|---|---|---|---|---|---|---|---|---|---|
| Entry at next day's open (exit rule unchanged; an ex-date on the entry day is not collected) | P1 | 117 | 0 | 0.5576 | -0.1239 | -2.9115 | 90.0831 | -29.3207 | 2.8486 | -1.0364 |
|  | P2 | 56 | 0 | 0.3388 | -0.0390 | -10.1677 | 19.7365 | -2.5272 | 1.0431 | -0.2734 |
|  | P3 | 67 | 0 | 0.3212 | -0.0541 | -4.5870 | 23.0692 | -4.4938 | 1.0951 | -0.4542 |
|  | P4 | 24 | 0 | 0.6849 | -0.0836 | -1.0356 | 17.6864 | -2.3894 | 4.5309 | -0.7973 |
| Whole signal lagged one day = buy at the next day's close | P1 | 117 | 0 | 0.6884 | 0.0069 | -2.6011 | 121.1976 | 1.7938 | 4.4108 | 0.5259 |
|  | P2 | 56 | 0 | 0.4498 | 0.0720 | -9.9055 | 27.3483 | 5.0846 | 2.1406 | 0.8241 |
|  | P3 | 67 | 0 | 0.3359 | -0.0394 | -2.6953 | 24.7941 | -2.7689 | 1.5337 | -0.0156 |
|  | P4 | 24 | 0 | 0.8680 | 0.0995 | -0.7584 | 22.9647 | 2.8889 | 7.0330 | 1.7048 |
| Days held counted inclusively (exit - entry + 1) in E | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.2983 | -0.5866 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 0.9197 | -0.3968 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.0066 | -0.5426 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 4.5583 | -0.7699 |
| m window ends the day before entry (r[t-252..t-1]) | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.7954 | -0.0895 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.2364 | -0.0800 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.4447 | -0.1045 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.2698 | -0.0584 |
| m on 251 returns (252 prices) instead of 252 returns | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.8603 | -0.0247 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3258 | 0.0093 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5239 | -0.0254 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3318 | 0.0036 |
| m from unadjusted close returns instead of P | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 4.0656 | 0.1806 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.5132 | 0.1967 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.7431 | 0.1939 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.4546 | 0.1264 |
| Dividend window [entry, exit] (wrongly collects an entry-day ex-date) | P1 | 117 | 0 | 0.6880 | 0.0065 | -3.7742 | 121.0784 | 1.6747 | 3.9395 | 0.0545 |
|  | P2 | 56 | 0 | 0.3873 | 0.0094 | -10.1677 | 22.9043 | 0.6406 | 1.3825 | 0.0660 |
|  | P3 | 67 | 0 | 0.3863 | 0.0109 | -4.1372 | 28.4996 | 0.9366 | 1.6411 | 0.0918 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |
| No dividends in the trade return | P1 | 117 | 0 | 0.6653 | -0.0162 | -3.7742 | 115.3126 | -4.0912 | 3.7496 | -0.1353 |
|  | P2 | 56 | 0 | 0.3599 | -0.0179 | -10.1677 | 21.0554 | -1.2083 | 1.1910 | -0.1255 |
|  | P3 | 67 | 0 | 0.3628 | -0.0126 | -4.1372 | 26.4910 | -1.0720 | 1.4436 | -0.1056 |
|  | P4 | 24 | 0 | 0.7423 | -0.0262 | -0.9394 | 19.3307 | -0.7451 | 5.0782 | -0.2500 |
| Trade return from P ratio minus cost (instead of actual prices + dividends) | P1 | 117 | 0 | 0.6816 | 0.0000 | -3.7742 | 119.4152 | 0.0115 | 3.8853 | 0.0004 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 67 | 0 | 0.3755 | 0.0001 | -4.1372 | 27.5732 | 0.0102 | 1.5502 | 0.0010 |
|  | P4 | 24 | 0 | 0.7686 | 0.0001 | -0.9394 | 20.0782 | 0.0024 | 5.3290 | 0.0008 |
| Indicators recomputed from each period's first day (SMA200/RSI warm-up inside the period) | P1 | 110 | -7 | 0.7132 | 0.0317 | -3.7742 | 116.7214 | -2.6824 | 3.8224 | -0.0626 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 63 | -4 | 0.3787 | 0.0034 | -4.1372 | 25.9392 | -1.6238 | 1.4191 | -0.1302 |
|  | P4 | 17 | -7 | 0.7515 | -0.0170 | -0.5089 | 13.5264 | -6.5494 | 3.7024 | -1.6258 |
| Off-by-one: RSI2(t-1)+RSI2(t-2) < 35 (SMA200 test still on day t) | P1 | 120 | 3 | 0.6021 | -0.0794 | -2.6011 | 104.0212 | -15.3826 | 3.8325 | -0.0524 |
|  | P2 | 57 | 1 | 0.4406 | 0.0627 | -9.9055 | 27.2498 | 4.9861 | 2.1290 | 0.8125 |
|  | P3 | 72 | 5 | 0.3446 | -0.0308 | -2.6953 | 27.6708 | 0.1078 | 1.8222 | 0.2730 |
|  | P4 | 24 | 0 | 0.8680 | 0.0995 | -0.7584 | 22.9647 | 2.8889 | 7.0330 | 1.7048 |
| RSI2(t) < 17.5 alone instead of the two-day sum < 35 | P1 | 178 | 61 | 0.5047 | -0.1769 | -3.8603 | 142.0396 | 22.6359 | 3.2892 | -0.5958 |
|  | P2 | 105 | 49 | 0.3899 | 0.0120 | -10.1677 | 48.3211 | 26.0574 | 2.6337 | 1.3172 |
|  | P3 | 97 | 30 | 0.2099 | -0.1654 | -7.3165 | 21.2494 | -6.3136 | 0.0193 | -1.5300 |
|  | P4 | 46 | 22 | 0.5741 | -0.1944 | -2.4372 | 29.8739 | 9.7981 | 6.0147 | 0.6865 |
| P >= SMA200 instead of > | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.8850 | 0.0000 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5492 | 0.0000 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |
| Exit test also run on the entry day | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.8850 | 0.0000 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5492 | 0.0000 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |
| New buy allowed on an exit day | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.8850 | 0.0000 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5492 | 0.0000 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |
| Open position at period end closed at the last close instead of dropped | P1 | 117 | 0 | 0.6815 | 0.0000 | -3.7742 | 119.4038 | 0.0000 | 3.8850 | 0.0000 |
|  | P2 | 56 | 0 | 0.3779 | 0.0000 | -10.1677 | 22.2637 | 0.0000 | 1.3165 | 0.0000 |
|  | P3 | 67 | 0 | 0.3753 | 0.0000 | -4.1372 | 27.5630 | 0.0000 | 1.5492 | 0.0000 |
|  | P4 | 24 | 0 | 0.7685 | 0.0000 | -0.9394 | 20.0758 | 0.0000 | 5.3282 | 0.0000 |

Signal days on which P > SMA5 already holds (would become zero-day trades if the exit were tested on the entry day): {"P1": 0, "P2": 0, "P3": 0, "P4": 0, "2016-2026": 0}.

### G3. D-variant conventions (the 'no buy on exit day' rule and the hold length matter here)

| Variant | Period | Trades | chg | Mean % | Worst % | E | chg E |
|---|---|---|---|---|---|---|---|
| D1, buy allowed on exit day | P1 | 242 | 25 | 0.5454 | -10.8189 | 7.6904 | 0.2131 |
|  | P2 | 130 | 21 | 0.3529 | -10.1677 | 4.9459 | -2.3870 |
|  | P3 | 119 | 13 | 0.3104 | -10.8243 | 2.8975 | 0.3020 |
|  | P4 | 43 | 7 | 0.7963 | -5.2811 | 10.4425 | -1.6638 |
|  | 2016-2026 | 162 | 20 | 0.4394 | -10.8243 | 4.7006 | -0.1689 |
| D2, buy allowed on exit day | P1 | 135 | 5 | 1.2931 | -12.9006 | 9.1981 | 1.0172 |
|  | P2 | 69 | 1 | 0.9506 | -14.0268 | 6.5382 | -1.1051 |
|  | P3 | 67 | 4 | 0.5064 | -18.1904 | 0.9579 | -0.0567 |
|  | P4 | 21 | 1 | 1.4013 | -4.1718 | 5.4704 | 0.5709 |
|  | 2016-2026 | 88 | 5 | 0.7199 | -18.1904 | 2.0372 | 0.0936 |
| D3, buy allowed on exit day | P1 | 105 | 5 | 1.1160 | -3.3467 | 6.0203 | -0.0974 |
|  | P2 | 55 | 2 | 0.9362 | -7.3790 | 4.7434 | -0.2480 |
|  | P3 | 59 | 7 | 0.3777 | -24.1528 | 0.9910 | 0.5414 |
|  | P4 | 21 | 0 | 0.8010 | -5.0349 | 3.5221 | 0.0000 |
|  | 2016-2026 | 80 | 7 | 0.4888 | -24.1528 | 1.5958 | 0.4112 |
| D4, buy allowed on exit day | P1 | 166 | 5 | 0.8705 | -9.2154 | 9.0262 | -0.0670 |
|  | P2 | 95 | 4 | 0.6190 | -7.6555 | 6.5671 | -5.1676 |
|  | P3 | 88 | 14 | 0.3420 | -12.5270 | 2.0274 | 5.3324 |
|  | P4 | 26 | 2 | 0.7892 | -9.0683 | 4.4522 | -0.7768 |
|  | 2016-2026 | 114 | 16 | 0.4440 | -12.5270 | 2.6058 | 3.8644 |
| D2, exit 9 days after entry | P1 | 136 | 6 | 1.1642 | -13.2208 | 8.3543 | 0.1735 |
|  | P2 | 69 | 1 | 0.5255 | -20.5504 | 3.0355 | -4.6077 |
|  | P3 | 67 | 4 | 0.5762 | -16.0571 | 1.8733 | 0.8587 |
|  | P4 | 21 | 1 | 1.1987 | -5.5950 | 4.4021 | -0.4974 |
|  | 2016-2026 | 88 | 5 | 0.7248 | -16.0571 | 2.4767 | 0.5331 |
| D2, exit 11 days after entry | P1 | 129 | -1 | 1.2571 | -9.9718 | 8.1591 | -0.0217 |
|  | P2 | 65 | -3 | 0.8878 | -10.3600 | 5.4142 | -2.2291 |
|  | P3 | 59 | -4 | 0.3977 | -10.5480 | -0.7266 | -1.7413 |
|  | P4 | 19 | -1 | 1.3407 | -6.5622 | 3.9905 | -0.9090 |
|  | 2016-2026 | 78 | -5 | 0.6274 | -10.5480 | 0.4033 | -1.5402 |
| D4, exit 4 days after entry | P1 | 166 | 5 | 0.5310 | -11.9010 | 5.2580 | -3.8353 |
|  | P2 | 95 | 4 | 0.5278 | -15.4975 | 5.6413 | -6.0934 |
|  | P3 | 88 | 14 | 0.1769 | -8.6661 | 0.5564 | 3.8614 |
|  | P4 | 26 | 2 | 0.8441 | -3.4138 | 5.7601 | 0.5311 |
|  | 2016-2026 | 114 | 16 | 0.3291 | -8.6661 | 1.8015 | 3.0602 |
| D4, exit 6 days after entry | P1 | 148 | -13 | 0.7921 | -10.5161 | 7.0766 | -2.0167 |
|  | P2 | 87 | -4 | 1.0009 | -12.0939 | 9.8725 | -1.8622 |
|  | P3 | 68 | -6 | 0.2030 | -19.3703 | -0.1323 | 3.1727 |
|  | P4 | 23 | -1 | 0.9857 | -9.2303 | 5.1000 | -0.1290 |
|  | 2016-2026 | 91 | -7 | 0.4008 | -19.3703 | 1.1204 | 2.3790 |
| D1, signals on unadjusted closes | P1 | 217 | 0 | 0.5511 | -10.8189 | 6.8460 | -0.6313 |
|  | P2 | 110 | 1 | 0.5542 | -10.1677 | 6.7870 | -0.5459 |
|  | P3 | 108 | 2 | 0.3245 | -10.8243 | 2.5737 | -0.0218 |
|  | P4 | 36 | 0 | 1.0383 | -3.5920 | 11.9477 | -0.1586 |
|  | 2016-2026 | 144 | 2 | 0.5030 | -10.8243 | 4.8150 | -0.0545 |
| D2, signals on unadjusted closes | P1 | 132 | 2 | 1.2096 | -12.9006 | 8.2878 | 0.1069 |
|  | P2 | 70 | 2 | 1.1010 | -14.0268 | 7.9134 | 0.2701 |
|  | P3 | 65 | 2 | 0.6227 | -14.9491 | 1.6828 | 0.6681 |
|  | P4 | 20 | 0 | 1.3612 | -4.1718 | 4.8995 | 0.0000 |
|  | 2016-2026 | 85 | 2 | 0.7964 | -14.9491 | 2.4510 | 0.5075 |
| D3, signals on unadjusted closes | P1 | 94 | -6 | 1.3443 | -3.3467 | 6.7616 | 0.6439 |
|  | P2 | 52 | -1 | 0.8541 | -7.3790 | 3.7268 | -1.2647 |
|  | P3 | 49 | -3 | 0.3241 | -23.0238 | 0.2019 | -0.2476 |
|  | P4 | 21 | 0 | 0.8308 | -5.0349 | 3.7470 | 0.2250 |
|  | 2016-2026 | 70 | -3 | 0.4761 | -23.0238 | 1.0504 | -0.1342 |
| D4, signals on unadjusted closes | P1 | 165 | 4 | 0.7968 | -11.2767 | 7.9002 | -1.1930 |
|  | P2 | 93 | 2 | 1.0597 | -7.6555 | 11.6434 | -0.0913 |
|  | P3 | 75 | 1 | -0.1750 | -12.5270 | -3.2839 | 0.0212 |
|  | P4 | 25 | 1 | 0.9687 | -9.0683 | 6.0805 | 0.8515 |
|  | 2016-2026 | 100 | 2 | 0.1109 | -12.5270 | -1.0387 | 0.2199 |

### G4. Data checks

- Files: Yahoo 5522 rows 1993-01-29..2014-12-31; ext 2990 rows 2015-01-02..2026-11-20 (95 rows after 2026-07-09 excluded). Duplicate dates: 0 / 0; out-of-order dates: 0 / 0; NaN cells: 0 / 0; non-positive prices: 0 / 0; high/low inconsistent with open/close: 0; zero-volume rows: 0.
- Calendar: the 8417 stitched rows match, date for date, a NYSE calendar built from the holiday rules plus the special closures (1994-04-27, 2001-09-11..14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05, 2025-01-09): 0 expected days missing, 0 unexpected dates. Calendar gaps over 4 days: 2001-09-10 -> 2001-09-17 (7 d); 2006-12-29 -> 2007-01-03 (5 d); 2012-10-26 -> 2012-10-31 (5 d) (all genuine closures).
- Opens equal to the previous close: Yahoo 130 rows, ext 29 rows. Yahoo ones cluster in 1993-1997 (per year: 1993: 33, 1994: 24, 1995: 12, 1996: 10, 1997: 10); 24 of the 29 ext ones fall between 2015-12-04 and 2017-10-03 (2015-12-04, 2016-04-06, 2016-04-15, 2016-04-18, 2016-06-15, 2016-06-16, 2016-07-01, 2016-07-20, 2016-08-05, 2016-10-21, 2016-11-07, 2017-01-23, 2017-02-01, 2017-02-02, 2017-02-08, 2017-02-09, 2017-03-20, 2017-03-23, 2017-05-03, 2017-05-17, 2017-07-10, 2017-07-11, 2017-07-14, 2017-10-03, 2019-11-06, 2023-11-07, 2024-02-08, 2024-10-16, 2024-12-05). Likely stale or filled opens; they matter only for the next-open entry convention, not for the close-to-close rule.
- Price grid: 1993-2000 closes lie exactly on the 1/64 grid (1.0000 share). From 2002 the prices are float32 images of 2-decimal prices (e.g. 208.72000122070312): max deviation from 2 decimals 2.930e-05 (ext OHLC), 7.324e-06 (Yahoo closes); negligible.
- 2014/2015 seam: Yahoo last row 2014-12-31 O/H/L/C 207.99/208.19/205.39/205.54; ext first row 2015-01-02 206.38/206.88/204.18/205.43; close-to-close -0.0535%. No overlap (ext rows before 2015: 0, Yahoo rows after 2014: 0), no missing or duplicated day, same float32 storage on both sides. No level break. Dividend precision changes at the seam (Yahoo 3 decimals, SSGA 6 decimals); rounding the 2015+ dividends to 3 decimals moves P3 E by -2.51e-05 and P4 E by 5.54e-06.
- Dividends: 135 rows, no duplicates, every ex-date is a trading day (the next-trading-day rule never triggers). 2004 has 5 dividends: 2004-11-15 0.351 is an extra (special) distribution in the Yahoo list (timing matches Microsoft's special dividend; not verified against SSGA). Dropping it changes P1 E from 3.884951 to 3.887800, trades and returns unchanged. The 2015-2026 ex-dates are the third Friday of Mar/Jun/Sep/Dec, or the Thursday before when that Friday is a holiday (2026-06-18).
- Ex-date sanity: mean (open - previous close) / dividend on ex-dates = -0.552 (1993-2014, n=89) and -1.087 (2015-2026, n=46); on the day before / after: 0.142 / 0.038 and -0.075 / 0.159. The drop shows on the listed day, so the ex-dates are not shifted (noisy test).
- The ext file runs to 2026-11-20 but the dividend files stop at 2026-06-18. A run that missed the 2026-07-09 cut would give P4 = 29 trades, E 6.4784 (and would miss the September 2026 ex-date).
- 62 days have a close equal to the previous close (41 of them before 2001, on the 1/64 grid); RSI handles them (both moves zero).

### G5. What changes the answer noticeably (summary)

1. Days held in E. Counting the entry day (exit - entry + 1) changes E by -0.5866 / -0.3968 / -0.5426 / -0.7699 (P1..P4). The definition says 'trading days held'; I used exit row - entry row.
2. Fill price. Buying at the next open instead of the signal close changes E by -1.0364 / -0.2734 / -0.4542 / -0.7973; buying at the next close instead raises it in P1, P2, P4 and is about flat in P3.
3. Indicator warm-up. If indicators are restarted at each period start, the first 199 rows of each period have no SMA200, so P4 drops from 24 to 17 trades and E from 5.3282 to 3.7024 (P1 117 -> 110, P3 67 -> 63; P2 is unchanged because the market was below its 200-day average for most of 2008).
4. Off-by-one on RSI (using t-1 and t-2) changes trade counts and moves E by up to 1.7048.
5. m on unadjusted closes changes E by +0.1939 (P3) and +0.1264 (P4); m ending the day before entry changes it by -0.1045 (P3).
6. Dividends: leaving them out of the trade return changes E by -0.2500 in P4; collecting an entry-day ex-date (window [entry, exit], a bug) changes it by +0.0918 in P3.
7. For D1-D4 the 'no new buy on an exit day' rule is material (it blocks 3-31 signal days per period), most of all for D4: D4 2016-2026 E is -1.2587 with it and 2.6058 without it (D4 P3: -3.3050 vs 2.0274). A one-day change in the hold moves D4 P3 E to 0.5564 (4 days) or -0.1323 (6 days), and D2 P3 E from 1.0146 to 1.8733 (9) or -0.7266 (11). The book rule itself is immune to this rule: no signal day ever coincides with an exit day.
8. No effect on the book rule: RSI seeding (exactly 0), > vs >= SMA200, exit tested on the entry day (no signal day has P > SMA5), buy allowed on an exit day, open positions at period ends (none), years convention (at most 0.0058), trade return computed from P (at most 0.0010).
9. Drawdown measured on closed trades only understates the daily-marked figure: P2 13.1461 vs 14.6079, P3 5.5126 vs 8.2829, P1 3.7742 vs 7.2473.

## H. Event engine: BOOK, V1, V2, V3

Script `verify_event_engine.py`; numbers in `verify_event_engine.json`; trade lists `trades_H_<line>_<run>.csv`. Account = 1.0 on each run's first trading day; in a trade it is marked at each close between entry and exit as base x (1 + w x (P[t]/P[entry] - 1)); on the exit day it is booked at base x (1 + w x trade return); flat otherwise. Largest drop = max of 1 - account / running peak over those values. CAGR = final^(1/years) - 1, years as in A. Trades still open at a run's end are dropped (there were none in any line or run).

- BOOK: the book rule, w = 1.
- V1: stop at the signal day's adjusted low - ATR14, vol-target size w = min(1, 0.20 / (20-day std of P returns x sqrt 252)), skip a signal day on which P fell 4% or more.
- V2: the same stop and skip as V1, but w = 1 if the previous trading day's VIX close is below 25, else 0.5.
- V3: V1 with the skip at a 2% fall.

| Line | Run | Trades | CAGR % | Largest drop % | CAGR / drop | Stop exits | Worst w x return % | w | Return % | Worst trade | Exit type | Signals skipped | Mean w | Final account |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BOOK | P1 | 117 | 5.7770 | 7.2473 | 0.7971 | 0 | -3.7742 | 1.0000 | -3.7742 | 2007-02-26 -> 2007-03-06 | sma5 | 0 | 1.0000 | 2.1940 |
|  | P2 | 56 | 2.5462 | 14.6079 | 0.1743 | 0 | -10.1677 | 1.0000 | -10.1677 | 2011-07-27 -> 2011-08-11 | sma5 | 0 | 1.0000 | 1.2226 |
|  | P3 | 67 | 3.0962 | 8.2829 | 0.3738 | 0 | -4.1372 | 1.0000 | -4.1372 | 2020-02-24 -> 2020-03-02 | sma5 | 0 | 1.0000 | 1.2756 |
|  | P4 | 24 | 7.5422 | 2.8872 | 2.6123 | 0 | -0.9394 | 1.0000 | -0.9394 | 2024-04-15 -> 2024-04-22 | sma5 | 0 | 1.0000 | 1.2008 |
|  | 2016-2026 | 91 | 4.1402 | 8.2829 | 0.4998 | 0 | -4.1372 | 1.0000 | -4.1372 | 2020-02-24 -> 2020-03-02 | sma5 | 0 | 1.0000 | 1.5317 |
| V1 | P1 | 131 | 4.2374 | 6.7717 | 0.6258 | 32 | -2.9610 | 1.0000 | -2.9610 | 2000-04-13 -> 2000-04-14 | stop_level | 0 | 0.9880 | 1.7871 |
|  | P2 | 70 | 2.8834 | 6.7321 | 0.4283 | 23 | -3.0700 | 0.9823 | -3.1252 | 2009-07-06 -> 2009-07-08 | stop_level | 0 | 0.9920 | 1.2551 |
|  | P3 | 77 | 2.6314 | 5.0876 | 0.5172 | 27 | -2.7317 | 0.9048 | -3.0192 | 2020-09-18 -> 2020-09-24 | stop_level | 0 | 0.9911 | 1.2304 |
|  | P4 | 26 | 3.7724 | 4.4215 | 0.8532 | 8 | -2.4574 | 1.0000 | -2.4574 | 2025-11-14 -> 2025-11-20 | stop_level | 0 | 1.0000 | 1.0976 |
|  | 2016-2026 | 103 | 2.9006 | 5.0876 | 0.5701 | 35 | -2.7317 | 0.9048 | -3.0192 | 2020-09-18 -> 2020-09-24 | stop_level | 0 | 0.9934 | 1.3506 |
| V2 | P1 | 131 | 3.5339 | 6.3863 | 0.5533 | 32 | -3.1333 | 1.0000 | -3.1333 | 2000-01-24 -> 2000-01-28 | stop_level | 0 | 0.9389 | 1.6256 |
|  | P2 | 70 | 2.6838 | 5.5653 | 0.4822 | 23 | -2.0862 | 1.0000 | -2.0862 | 2012-05-09 -> 2012-05-16 | stop_level | 0 | 0.9357 | 1.2358 |
|  | P3 | 77 | 2.5695 | 5.2204 | 0.4922 | 27 | -2.3258 | 1.0000 | -2.3258 | 2023-02-17 -> 2023-02-22 | stop_level | 0 | 0.9416 | 1.2245 |
|  | P4 | 26 | 3.1463 | 4.4215 | 0.7116 | 8 | -2.4574 | 1.0000 | -2.4574 | 2025-11-14 -> 2025-11-20 | stop_level | 0 | 0.9615 | 1.0811 |
|  | 2016-2026 | 103 | 2.7046 | 5.2204 | 0.5181 | 35 | -2.4574 | 1.0000 | -2.4574 | 2025-11-14 -> 2025-11-20 | stop_level | 0 | 0.9466 | 1.3238 |
| V3 | P1 | 125 | 3.5240 | 4.7499 | 0.7419 | 30 | -2.9610 | 1.0000 | -2.9610 | 2000-04-13 -> 2000-04-14 | stop_level | 9 | 0.9918 | 1.6234 |
|  | P2 | 71 | 3.5054 | 6.7544 | 0.5190 | 22 | -3.0700 | 0.9823 | -3.1252 | 2009-07-06 -> 2009-07-08 | stop_level | 6 | 0.9920 | 1.3171 |
|  | P3 | 71 | 1.7286 | 5.0876 | 0.3398 | 25 | -2.7317 | 0.9048 | -3.0192 | 2020-09-18 -> 2020-09-24 | stop_level | 8 | 0.9904 | 1.1466 |
|  | P4 | 25 | 2.7339 | 4.4215 | 0.6183 | 8 | -2.4574 | 1.0000 | -2.4574 | 2025-11-14 -> 2025-11-20 | stop_level | 1 | 1.0000 | 1.0702 |
|  | 2016-2026 | 96 | 1.9665 | 5.0876 | 0.3865 | 33 | -2.7317 | 0.9048 | -3.0192 | 2020-09-18 -> 2020-09-24 | stop_level | 9 | 0.9929 | 1.2271 |

Exit type: `sma5` = normal exit at the close; `stop_level` = filled at the stop level; `stop_open` = the open was already at or below the stop, filled at the open. Stop exits filled at the open: V1 P1 2, P2 1, P3 6, P4 0, 2016-2026 6; V2 P1 2, P2 1, P3 6, P4 0, 2016-2026 6; V3 P1 2, P2 1, P3 6, P4 0, 2016-2026 6.

BOOK reproduces section C exactly (largest drop 7.2473 / 14.6079 / 8.2829 / 2.8872 / 8.2829), and its final account equals 1 + the compounded return in A and B.

### H1. Conventions I had to choose

- ATR14 is the simple mean of the 14 true ranges ending ON the signal day (the signal day's own range included). True range on row t uses the adjusted close of row t-1 (= P[t-1]).
- The 20-day std of P returns uses the sample formula (ddof = 1): the 20 returns r[t-19..t], including the signal day's own return.
- The stop is fixed at entry in adjusted (P) units. Each later day it is compared with that day's adjusted low (actual low x P/close of that day); the fill min(adjusted open, stop) is converted back with that day's P/close. Dividends with an ex-date after the entry day up to and including the stop day are added to the fill, as in the book rule. The stop is checked before the SMA5 exit, from the day after entry; it is never checked on the entry day.
- The skip is tested only when no position is open (signals while holding are ignored anyway). A skipped day is simply not bought; the next signal day can be taken.
- VIX: for a signal on SPY row t, I use the VIX close dated SPY row t-1, or the last VIX close before that date if the file has no row for it. File 1990-01-02..2026-11-20, 9321 rows, no duplicate dates or missing closes, so it covers the whole span. SPY trading days with no VIX row (carried forward): 1997-01-31, 1997-11-26, 1999-12-31. The file also has 33 rows on days the NYSE was closed: 2004-06-11, 2025-01-09, and from 2022-05-30 on, MLK Day, Presidents' Day, Memorial Day, Juneteenth, Independence Day, Labor Day and Thanksgiving (but not Good Friday, Christmas or New Year's Day). They are never used, because the lookup is by SPY date. V2 entries at w = 0.5: P1 16 of 131, P2 9 of 70, P3 9 of 77, P4 2 of 26, 2016-2026 11 of 103.
- Account path: on an exit day only the booking enters the path (no separate close mark for that day). Days before entry and after exit keep the last booked value.

### H2. Effect of those choices

| Convention | Line | Run | Trades | CAGR % | chg | Largest drop % | chg | Stop exits |
|---|---|---|---|---|---|---|---|---|
| ATR14 ending the day before the signal day | V1 | P1 | 130 | 3.7750 | -0.4624 | 8.8985 | 2.1268 | 35 |
|  | V1 | P2 | 69 | 3.1751 | 0.2917 | 6.5019 | -0.2301 | 22 |
|  | V1 | P3 | 77 | 2.6982 | 0.0668 | 5.0262 | -0.0613 | 27 |
|  | V1 | P4 | 26 | 3.8359 | 0.0635 | 4.4039 | -0.0176 | 8 |
|  | V1 | 2016-2026 | 103 | 2.9666 | 0.0659 | 5.0262 | -0.0613 | 35 |
|  | V2 | P1 | 130 | 3.0758 | -0.4581 | 8.8985 | 2.5121 | 35 |
|  | V2 | P2 | 69 | 2.8686 | 0.1848 | 5.3870 | -0.1783 | 22 |
|  | V2 | P3 | 77 | 2.6303 | 0.0608 | 5.1791 | -0.0413 | 27 |
|  | V2 | P4 | 26 | 3.2094 | 0.0631 | 4.4039 | -0.0176 | 8 |
|  | V2 | 2016-2026 | 103 | 2.7658 | 0.0613 | 5.1791 | -0.0413 | 35 |
|  | V3 | P1 | 124 | 3.0444 | -0.4795 | 8.8985 | 4.1485 | 33 |
|  | V3 | P2 | 70 | 3.7562 | 0.2508 | 6.5959 | -0.1585 | 21 |
|  | V3 | P3 | 71 | 1.7584 | 0.0298 | 5.0262 | -0.0613 | 25 |
|  | V3 | P4 | 25 | 2.7967 | 0.0628 | 4.4039 | -0.0176 | 8 |
|  | V3 | 2016-2026 | 96 | 2.0041 | 0.0376 | 5.0262 | -0.0613 | 33 |
| Population std (ddof = 0) for the vol size | V1 | P1 | 131 | 4.2485 | 0.0111 | 6.8693 | 0.0976 | 32 |
|  | V1 | P2 | 70 | 2.8996 | 0.0162 | 6.7321 | -0.0000 | 23 |
|  | V1 | P3 | 77 | 2.6284 | -0.0031 | 5.0876 | -0.0000 | 27 |
|  | V1 | P4 | 26 | 3.7724 | 0.0000 | 4.4215 | 0.0000 | 8 |
|  | V1 | 2016-2026 | 103 | 2.8983 | -0.0023 | 5.0876 | -0.0000 | 35 |
|  | V3 | P1 | 125 | 3.5244 | 0.0005 | 4.7758 | 0.0258 | 30 |
|  | V3 | P2 | 71 | 3.5262 | 0.0208 | 6.7544 | -0.0000 | 22 |
|  | V3 | P3 | 71 | 1.7256 | -0.0031 | 5.0876 | 0.0000 | 25 |
|  | V3 | P4 | 25 | 2.7339 | 0.0000 | 4.4215 | 0.0000 | 8 |
|  | V3 | 2016-2026 | 96 | 1.9642 | -0.0023 | 5.0876 | 0.0000 | 33 |
| Exit day also marked at the close before booking | BOOK | P1 | 117 | 5.7770 | 0.0000 | 7.2559 | 0.0086 | 0 |
|  | BOOK | P2 | 56 | 2.5462 | 0.0000 | 14.6137 | 0.0058 | 0 |
|  | BOOK | P3 | 67 | 3.0962 | 0.0000 | 8.2861 | 0.0032 | 0 |
|  | BOOK | P4 | 24 | 7.5422 | 0.0000 | 2.8886 | 0.0014 | 0 |
|  | BOOK | 2016-2026 | 91 | 4.1402 | 0.0000 | 8.2861 | 0.0032 | 0 |
|  | V1 | P1 | 131 | 4.2374 | 0.0000 | 6.7717 | 0.0000 | 32 |
|  | V1 | P2 | 70 | 2.8834 | 0.0000 | 6.7384 | 0.0063 | 23 |
|  | V1 | P3 | 77 | 2.6314 | 0.0000 | 5.0894 | 0.0018 | 27 |
|  | V1 | P4 | 26 | 3.7724 | 0.0000 | 4.4229 | 0.0015 | 8 |
|  | V1 | 2016-2026 | 103 | 2.9006 | 0.0000 | 5.0894 | 0.0018 | 35 |
|  | V2 | P1 | 131 | 3.5339 | 0.0000 | 6.3863 | 0.0000 | 32 |
|  | V2 | P2 | 70 | 2.6838 | 0.0000 | 5.5717 | 0.0064 | 23 |
|  | V2 | P3 | 77 | 2.5695 | 0.0000 | 5.2222 | 0.0018 | 27 |
|  | V2 | P4 | 26 | 3.1463 | 0.0000 | 4.4229 | 0.0015 | 8 |
|  | V2 | 2016-2026 | 103 | 2.7046 | 0.0000 | 5.2222 | 0.0018 | 35 |
|  | V3 | P1 | 125 | 3.5240 | 0.0000 | 4.7589 | 0.0090 | 30 |
|  | V3 | P2 | 71 | 3.5054 | 0.0000 | 6.7607 | 0.0063 | 22 |
|  | V3 | P3 | 71 | 1.7286 | 0.0000 | 5.0894 | 0.0018 | 25 |
|  | V3 | P4 | 25 | 2.7339 | 0.0000 | 4.4229 | 0.0015 | 8 |
|  | V3 | 2016-2026 | 96 | 1.9665 | 0.0000 | 5.0894 | 0.0018 | 33 |

Notes:
- The 4% skip never fires. Between 1994 and 2026-07-09 only 2 book signal days had a P fall of 4% or more, and both came while V1/V2 already held a position. So V1 is in effect stop + vol size, and V2 is stop + VIX size. The 2% skip (V3) removes 9 / 6 / 8 / 1 signals (P1..P4) and 9 in the continuous run.
- The vol-target size is almost always 1: the 20-day annualised vol of P is below 20% on most signal days (mean w 0.988-1.000).
- The stop cuts the worst trade: P2 worst w x return -10.1677% (BOOK) becomes -3.0700% (V1). It also raises the number of trades, because stopped-out positions free the account earlier. CAGR is lower than BOOK in P1, P3 and P4 for every line, and higher in P2.
- The ATR window choice moves V1-V3 P1 by -0.46 to -0.48 CAGR points and +2.1 to +4.1 drop points. In the other runs it raises CAGR by 0.03-0.29 and lowers the drop by 0.02-0.23.
- CAGR is also lower than BOOK in the continuous 2016-2026 run for every line.
- Stale opens (open = previous close) occur on 1 stop-exit day in P1 and 1 in P3 for V1-V3. There the fill uses that open only if it is at or below the stop.
