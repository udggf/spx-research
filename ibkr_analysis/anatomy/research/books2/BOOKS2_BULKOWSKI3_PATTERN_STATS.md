# Bulkowski 3rd Edition (2021) — Complete 75-Pattern Machine-Readable Statistics Reference

**Source:** Thomas N. Bulkowski, *Encyclopedia of Chart Patterns*, 3rd Ed. (Wiley, 2021; `150,000` samples across `1,396` stocks, July 1991–2020).
**Machine-Readable CSV for A100 / Claude Pipeline:** `BOOKS2_BULKOWSKI3_PATTERN_STATS.csv`

> **CRITICAL A100 / MODELING CAVEATS:**
> 1. **All values are `author's claim, unverified`** measured from next-day open to the zero-cost perfect-trade `20%` Ultimate High/Low (`BOOKS2_INDEX.md` Audit #22). Treat `avg_move_pct` as a relative cross-pattern ranking/prior, NOT a realistic realized return!
> 2. **No Hindsight Conditioning:** For busted patterns, use `all_busted_perf_pct` (never `single_busted_perf_pct` alone); for XABCD harmonics, `fib_turn_D_pct` (`84%–92%`) is conditioned on `D` being a completed minor pivot (vs unconditional `AB=CD` `32%–38%`).
> 3. **Erratum #37 Fixed:** `Bump-and-run reversal, top` and `bottom` failure-rate ranks (swapped in `b01.xhtml`) are corrected in both the CSV and table below.
> 4. **Chart Patterns vs Candlesticks:** This file covers all **75 multi-bar chart patterns** from *Encyclopedia of Chart Patterns* (3rd Ed., 2021). Short-term 1–5 bar Japanese candlestick stats (*Encyclopedia of Candlestick Charts*, 2008) are NOT in this book (not yet provided).

## Compact Cross-Pattern Table (Full 36-Column Matrix in `BOOKS2_BULKOWSKI3_PATTERN_STATS.csv`)

| Ch | Pattern | Cat | Reg | Dir | N | AvgMove% | Fail5% | PRank | FRank | TB/PB% | 0.5H% | 1.0H% | StopEdge/Mid/Far% | 90s->10s Fail% | AllBust% (Rate%) |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 2 | AB=CD, Bearish | fibonacci | bull | down | 2649 | -12.7 | 26.3 | 5 | 4 |  |  |  |  |  |  |
| 2 | AB=CD, Bearish | fibonacci | bear | down | 696 | -21.6 | 10.2 | 3 | 5 |  |  |  |  |  |  |
| 3 | AB=CD, Bullish | fibonacci | bull | up | 1741 | 38.4 | 11.6 | 4 | 4 |  |  |  |  |  |  |
| 3 | AB=CD, Bullish | fibonacci | bear | up | 565 | 30.5 | 3.7 | 3 | 3 |  |  |  |  |  |  |
| 4 | Bat, Bearish | fibonacci | bull | down | 537 | -14.3 | 17.7 | 1 | 1 |  |  |  |  |  |  |
| 4 | Bat, Bearish | fibonacci | bear | down | 128 | -20.2 | 4.5 | 4 | 1 |  |  |  |  |  |  |
| 5 | Bat, Bullish | fibonacci | bull | up | 259 | 44.3 | 10.2 | 1 | 2 |  |  |  |  |  |  |
| 6 | Big M | daily | bull | down | 2090 | -16.6 | 14.3 | 8 | 2 | 67 | 80 | 55 | 70/16/2 | 13->14 | 38 (38) |
| 6 | Big M | daily | bear | down | 569 | -22.3 | 8.1 | 10 | 9 | 63 | 82 | 58 | 68/11/0 |  | 34 (18) |
| 7 | Big W | daily | bull | up | 2172 | 46.1 | 9.3 | 11 | 5 | 64 | 88 | 74 | 73/20/2 | 8->11 | -15 (18) |
| 7 | Big W | daily | bear | up | 514 | 29.6 | 9.3 | 8 | 5 | 66 | 77 | 55 | 75/13/1 |  | -18 (20) |
| 8 | Broadening Bottoms | daily | bull | up | 599 | 44.8 | 16.4 | 15 | 25 | 69 | 81 | 65 | 77/23/3 | 15->17 | -15 (25) |
| 8 | Broadening Bottoms | daily | bull | down | 405 | -14.6 | 26.2 | 23 | 24 | 62 | 70 | 41 | 73/15/1 | 13->31 | 32 (42) |
| 9 | Broadening Formation, Right-Angled and Ascending | daily | bull | up | 551 | 42.7 | 15.1 | 18 | 18 | 68 | 86 | 68 | 74/22/2 | 10->23 | -14 (26) |
| 9 | Broadening Formation, Right-Angled and Ascending | daily | bull | down | 455 | -14.3 | 28.4 | 25 | 26 | 63 | 68 | 40 | 70/17/2 | 20->33 | 33 (48) |
| 10 | Broadening Formation, Right-Angled and Descending | daily | bull | up | 601 | 42.6 | 20.8 | 19 | 32 | 64 | 82 | 65 | 78/26/5 | 19->25 | -13 (29) |
| 10 | Broadening Formation, Right-Angled and Descending | daily | bull | down | 335 | -15.3 | 23.0 | 18 | 17 | 69 | 76 | 51 | 74/17/2 | 17->25 | 43 (43) |
| 11 | Broadening Tops | daily | bull | up | 1215 | 41.6 | 18.0 | 22 | 29 | 67 | 83 | 66 | 79/24/4 | 14->23 | -14 (29) |
| 11 | Broadening Tops | daily | bear | up | 200 | 25.0 | 17.5 | 14 | 14 | 64 | 73 | 52 | 79/20/3 |  | -20 (29) |
| 11 | Broadening Tops | daily | bull | down | 804 | -13.4 | 27.2 | 28 | 25 | 67 | 70 | 42 | 75/18/3 | 17->33 | 38 (47) |
| 11 | Broadening Tops | daily | bear | down | 205 | -21.6 | 9.3 | 14 | 11 | 67 | 73 | 46 | 67/8/2 |  | 38 (15) |
| 12 | Broadening Wedge, Ascending | daily | bull | up | 329 | 41.1 | 15.2 | 23 | 21 | 68 | 78 | 61 |  | 10->22 | -13 (19) |
| 12 | Broadening Wedge, Ascending | daily | bull | down | 361 | -12.5 | 31.0 | 33 | 30 | 62 | 32 | 17 |  | 22->42 | 41 (42) |
| 13 | Broadening Wedge, Descending | daily | bull | up | 542 | 39.3 | 17.9 | 27 | 28 | 62 | 65 | 52 |  | 14->21 | -14 (21) |
| 13 | Broadening Wedge, Descending | daily | bull | down | 215 | -13.2 | 34.9 | 29 | 33 | 64 | 52 | 32 |  | 27->34 | 50 (47) |
| 14 | Bump-and-Run Reversal, Bottom | daily | bull | up | 1099 | 55.1 | 9.4 | 1 | 6 | 61 | 57 | 46 |  | 13->7 | -13 (12) |
| 14 | Bump-and-Run Reversal, Bottom | daily | bear | up | 282 | 34.7 | 10.3 | 2 | 7 | 69 | 32 | 17 |  |  | -22 (10) |
| 15 | Bump-and-Run Reversal, Top | daily | bull | down | 1488 | -17.2 | 13.6 | 3 | 1 | 64 | 41 | 17 |  | 12->15 | 48 (22) |
| 15 | Bump-and-Run Reversal, Top | daily | bear | down | 278 | -24.2 | 6.8 | 3 | 4 | 65 | 59 | 32 |  |  | 22 (7) |
| 16 | Butterfly, Bearish | fibonacci | bull | down | 1013 | -13.0 | 27.3 | 4 | 5 |  |  |  |  |  |  |
| 16 | Butterfly, Bearish | fibonacci | bear | down | 217 | -20.2 | 7.6 | 4 | 3 |  |  |  |  |  |  |
| 17 | Butterfly, Bullish | fibonacci | bull | up | 709 | 39.5 | 11.4 | 2 | 3 |  |  |  |  |  |  |
| 17 | Butterfly, Bullish | fibonacci | bear | up | 173 | 27.8 | 2.6 | 5 | 1 |  |  |  |  |  |  |
| 18 | Cloudbanks | monthly | bull | up | 439 | 386 |  |  |  |  |  |  |  |  |  |
| 19 | Crab, Bearish | fibonacci | bull | down | 1357 | -14.3 | 19.8 | 1 | 2 |  |  |  |  |  |  |
| 19 | Crab, Bearish | fibonacci | bear | down | 209 | -22.9 | 8.9 | 2 | 4 |  |  |  |  |  |  |
| 20 | Crab, Bullish | fibonacci | bull | up | 553 | 39.1 | 7.1 | 3 | 1 |  |  |  |  |  |  |
| 20 | Crab, Bullish | fibonacci | bear | up | 184 | 32.7 | 2.6 | 2 | 1 |  |  |  |  |  |  |
| 21 | Cup with Handle | daily | bull | up | 913 | 53.6 | 5.3 | 3 | 2 | 62 | 84 | 64 | 82/9/1 | 6->5 | -15 (10) |
| 22 | Cup with Handle, Inverted | daily | bull | down | 556 | -17.1 | 17.6 | 6 | 7 | 67 | 83 | 62 | 78/9/0 | 18->14 | 47 (29) |
| 22 | Cup with Handle, Inverted | daily | bear | down | 388 | -23.0 | 8.8 | 7 | 10 | 60 | 81 | 62 | 72/3/0 |  | 54 (10) |
| 23 | Diamond Bottoms | daily | bull | up | 351 | 39.3 | 13.1 | 27 | 15 | 52 | 88 | 73 |  | 5->26 | -12 (22) |
| 23 | Diamond Bottoms | daily | bull | down | 126 | -19.1 | 15.1 | 1 | 5 | 67 | 82 | 55 |  | 11->19 | 34 (35) |
| 24 | Diamond Tops | daily | bull | up | 340 | 28.9 | 20.9 | 39 | 33 | 57 | 83 | 65 |  | 20->28 | -13 (34) |
| 24 | Diamond Tops | daily | bull | down | 393 | -17.2 | 15.0 | 3 | 3 | 58 | 86 | 63 |  | 7->24 | 36 (33) |
| 25 | Diving Board | weekly | bull | up | 760 | 73.0 | 4.0 | 1 | 1 |  | 79 | 62 | 74/23/7 | 2->6 |  |
| 26 | Double Bottoms, Adam & Adam | daily | bull | up | 1154 | 39.4 | 16.4 | 26 | 25 | 67 | 88 | 73 | 76/22/3 | 6->20 | -17 (29) |
| 27 | Double Bottoms, Adam & Eve | daily | bull | up | 1020 | 42.9 | 12.3 | 17 | 14 | 67 | 85 | 69 | 76/21/3 | 5->20 | -16 (23) |
| 28 | Double Bottoms, Eve & Adam | daily | bull | up | 759 | 42.1 | 11.6 | 20 | 12 | 67 | 89 | 72 | 74/20/3 | 4->16 | -15 (21) |
| 29 | Double Bottoms, Eve & Eve | daily | bull | up | 952 | 49.7 | 11.7 | 5 | 13 | 65 | 85 | 66 | 77/18/2 | 8->20 | -15 (20) |
| 30 | Double Tops, Adam & Adam | daily | bull | down | 1114 | -15.2 | 24.7 | 19 | 21 | 64 | 83 | 64 | 66/16/3 | 16->27 | 22 (44) |
| 31 | Double Tops, Adam & Eve | daily | bull | down | 651 | -16.0 | 20.7 | 10 | 13 | 64 | 79 | 54 | 71/16/1 | 12->26 | 32 (40) |
| 32 | Double Tops, Eve & Adam | daily | bull | down | 662 | -15.4 | 21.5 | 16 | 14 | 64 | 82 | 55 | 70/18/4 | 9->27 | 34 (44) |
| 33 | Double Tops, Eve & Eve | daily | bull | down | 942 | -15.9 | 20.0 | 12 | 11 | 65 | 71 | 43 | 71/12/1 | 15->25 | 38 (36) |
| 34 | Flags | daily | bull | up | 573 | 9 |  |  |  |  |  |  |  |  |  |
| 34 | Flags | daily | bear | up | 148 | 10 |  |  |  |  |  |  |  |  |  |
| 34 | Flags | daily | bull | down | 384 | -8 |  |  |  |  |  |  |  |  |  |
| 34 | Flags | daily | bear | down | 173 | -16 |  |  |  |  |  |  |  |  |  |
| 35 | Flags, High and Tight | daily | bull | up | 1028 | 38.6 | 15.1 | 30 | 18 | 67 | 82 | 44 | 65/0/0 | 14->21 |  |
| 35 | Flags, High and Tight | daily | bear | up | 394 | 24.6 | 19.5 | 15 | 16 | 68 | 78 | 29 | 64/0/0 |  |  |
| 36 | Gaps | daily | bull | up | 284 |  |  |  |  |  |  |  |  |  |  |
| 36 | Gaps | daily | bear | up | 149 |  |  |  |  |  |  |  |  |  |  |
| 36 | Gaps | daily | bull | down | 283 |  |  |  |  |  |  |  |  |  |  |
| 36 | Gaps | daily | bear | down | 148 |  |  |  |  |  |  |  |  |  |  |
| 37 | Gartley, Bearish | fibonacci | bull | down | 2417 | -14.1 | 21.5 | 3 | 3 |  |  |  |  |  |  |
| 37 | Gartley, Bearish | fibonacci | bear | down | 558 | -23.3 | 7.3 | 1 | 2 |  |  |  |  |  |  |
| 38 | Gartley, Bullish | fibonacci | bull | up | 1918 | 36.3 | 13.5 | 5 | 5 |  |  |  |  |  |  |
| 38 | Gartley, Bullish | fibonacci | bear | up | 394 | 29.2 | 5.9 | 4 | 5 |  |  |  |  |  |  |
| 39 | Head-and-Shoulders Bottoms | daily | bull | up | 3197 | 45.2 | 10.5 | 13 | 10 | 65 | 86 | 71 |  | 5->17 | -13 (16) |
| 39 | Head-and-Shoulders Bottoms | daily | bear | up | 635 | 28.2 | 9.4 | 10 | 6 | 66 | 74 | 51 |  |  | -19 (15) |
| 40 | Head-and-Shoulders Bottoms, Complex | daily | bull | up | 933 | 47.0 | 6.6 | 9 | 3 | 66 | 88 | 71 |  | 5->7 | -14 (12) |
| 40 | Head-and-Shoulders Bottoms, Complex | daily | bear | up | 263 | 31.6 | 12.2 | 6 | 9 | 67 | 72 | 45 |  |  | -21 (16) |
| 41 | Head-and-Shoulders Tops | daily | bull | down | 2847 | -16.1 | 18.8 | 9 | 10 | 68 | 77 | 51 |  | 10->23 | 35 (32) |
| 41 | Head-and-Shoulders Tops | daily | bear | down | 730 | -23.7 | 5.2 | 4 | 2 | 67 | 80 | 55 |  |  | 16 (10) |
| 42 | Head-and-Shoulders Tops, Complex | daily | bull | down | 651 | -16.7 | 18.1 | 7 | 9 | 66 | 72 | 47 |  | 10->23 | 33 (29) |
| 42 | Head-and-Shoulders Tops, Complex | daily | bear | down | 229 | -22.6 | 7.0 | 9 | 5 | 65 | 72 | 46 |  |  | 26 (10) |
| 43 | Horn Bottoms | weekly | bull | up | 1079 | 59.0 | 6.0 | 2 | 2 |  | 91 | 74 | 67/24/5 | 7->7 | -21 (16) |
| 43 | Horn Bottoms | weekly | bear | up | 406 | 34.0 | 9.0 | 1 | 2 |  | 78 | 53 | 74/22/4 |  | -29 (20) |
| 44 | Horn Tops | weekly | bull | down | 843 | -19.0 | 9.0 | 1 | 1 |  | 81 | 54 | 69/22/4 | 8->8 | 45 (28) |
| 44 | Horn Tops | weekly | bear | down | 325 | -26.0 | 3.0 | 1 | 1 |  | 83 | 56 | 62/15/1 |  | 24 (12) |
| 45 | Island Reversals | daily | bull | up | 1166 | 31.3 | 31.0 | 38 | 39 | 54 | 94 | 82 | 48/22/8 | 30->33 | -14 (33) |
| 45 | Island Reversals | daily | bear | up | 182 | 19.7 | 29.7 | 20 | 20 | 52 | 91 | 75 | 42/13/5 |  | -14 (25) |
| 45 | Island Reversals | daily | bull | down | 975 | -12.7 | 33.7 | 31 | 31 | 55 | 81 | 62 | 43/21/7 | 30->36 | 22 (39) |
| 45 | Island Reversals | daily | bear | down | 181 | -22.1 | 13.8 | 12 | 16 | 58 | 80 | 61 | 36/12/6 |  | 17 (13) |
| 46 | Measured Move Down | daily | bull | down | 962 | -18 |  |  |  |  | 97 | 43 |  |  |  |
| 46 | Measured Move Down | daily | bear | down | 418 | -31 |  |  |  |  | 93 | 38 |  |  |  |
| 47 | Measured Move Up | daily | bull | up | 1038 | 24 |  |  |  |  | 99 | 60 |  |  |  |
| 47 | Measured Move Up | daily | bear | up | 300 | 27 |  |  |  |  | 100 | 52 |  |  |  |
| 48 | Pennants | daily | bull | up | 949 | 7 |  |  |  |  |  |  |  |  |  |
| 48 | Pennants | daily | bear | up | 207 | 10 |  |  |  |  |  |  |  |  |  |
| 48 | Pennants | daily | bull | down | 728 | -6 |  |  |  |  |  |  |  |  |  |
| 48 | Pennants | daily | bear | down | 222 | -13 |  |  |  |  |  |  |  |  |  |
| 49 | Pipe Bottoms | weekly | bull | up | 8826 | 54.0 | 8.0 | 3 | 3 |  | 90 | 77 | 66/26/7 | 8->10 | -22 (16) |
| 49 | Pipe Bottoms | weekly | bear | up | 2746 | 33.0 | 8.0 | 2 | 1 |  | 84 | 60 | 71/25/6 |  | -25 (18) |
| 50 | Pipe Tops | weekly | bull | down | 4001 | -19.0 | 13.0 | 1 | 2 |  | 80 | 54 | 69/22/5 | 11->15 | 48 (27) |
| 50 | Pipe Tops | weekly | bear | down | 1411 | -24.0 | 5.0 | 2 | 2 |  | 83 | 55 | 63/16/3 |  | 28 (13) |
| 51 | Rectangle Bottoms | daily | bull | up | 535 | 47.6 | 15.1 | 8 | 18 | 64 | 90 | 79 | 72/21/4 | 12->22 | -16 (26) |
| 51 | Rectangle Bottoms | daily | bull | down | 367 | -15.7 | 24.3 | 14 | 20 | 66 | 79 | 55 | 65/13/3 | 20->20 | 46 (43) |
| 51 | Rectangle Bottoms | daily | bear | down | 160 | -25.5 | 6.3 | 2 | 3 | 64 | 88 | 69 | 63/16/1 |  | 18 (16) |
| 52 | Rectangle Tops | daily | bull | up | 945 | 50.9 | 15.4 | 4 | 23 | 66 | 90 | 78 | 71/24/5 | 12->24 | -11 (26) |
| 52 | Rectangle Tops | daily | bear | up | 171 | 24.4 | 15.2 | 16 | 12 | 70 | 83 | 60 | 71/19/2 |  | -20 (31) |
| 52 | Rectangle Tops | daily | bull | down | 566 | -12.6 | 34.3 | 32 | 32 | 64 | 75 | 54 | 70/18/3 | 41->21 | 49 (51) |
| 53 | Roof | daily | bull | up | 140 | 34.3 | 25.7 | 35 | 37 | 60 | 76 | 62 |  | 9->12 | -15 (32) |
| 53 | Roof | daily | bull | down | 190 | -15.4 | 21.6 | 16 | 15 | 66 | 81 | 63 | 65/14/3 | 6->7 | 36 (39) |
| 54 | Roof, Inverted | daily | bull | up | 242 | 33.8 | 23.1 | 37 | 35 | 58 | 79 | 65 | 72/25/7 | 16->26 | -11 (35) |
| 54 | Roof, Inverted | daily | bull | down | 235 | -14.0 | 25.1 | 26 | 22 | 64 | 63 | 47 |  | 18->27 | 44 (36) |
| 55 | Rounding Bottoms | daily | bull | up | 990 | 47.8 | 4.3 | 7 | 1 | 64 | 84 | 65 | 93/12/1 | 3->5 |  |
| 55 | Rounding Bottoms | daily | bear | up | 216 | 37.1 | 6.0 | 1 | 2 | 67 | 73 | 51 | 91/13/2 |  |  |
| 56 | Rounding Tops | daily | bull | up | 552 | 54.6 | 8.9 | 2 | 4 | 63 | 77 | 58 |  | 10->9 |  |
| 56 | Rounding Tops | daily | bear | up | 197 | 23.0 | 17.3 | 19 | 13 | 64 | 57 | 34 |  |  |  |
| 56 | Rounding Tops | daily | bull | down | 399 | -17.2 | 20.1 | 3 | 12 | 58 | 38 | 14 |  | 17->23 |  |
| 56 | Rounding Tops | daily | bear | down | 286 | -20.6 | 11.9 | 16 | 13 | 62 | 35 | 12 |  |  |  |
| 57 | Scallops, Ascending | daily | bull | up | 1361 | 42.1 | 10.9 | 20 | 11 | 68 | 80 | 62 | 80/15/2 | 11->12 | -15 (15) |
| 57 | Scallops, Ascending | daily | bear | up | 409 | 23.4 | 17.8 | 18 | 15 | 64 | 61 | 35 | 80/12/1 |  | -20 (29) |
| 57 | Scallops, Ascending | daily | bull | down | 284 | -14.7 | 23.2 | 22 | 18 | 64 | 57 | 29 | 75/10/0 | 24->22 | 38 (35) |
| 58 | Scallops, Ascending and Inverted | daily | bull | up | 1776 | 45.1 | 9.5 | 14 | 7 | 66 | 81 | 64 | 77/15/2 | 7->12 | -15 (17) |
| 58 | Scallops, Ascending and Inverted | daily | bear | up | 290 | 28.4 | 9.0 | 9 | 4 | 67 | 76 | 53 | 76/11/1 |  | -19 (16) |
| 59 | Scallops, Descending | daily | bull | up | 448 | 39.1 | 14.1 | 29 | 17 | 67 | 73 | 52 | 1/9/66 | 14->16 | -14 (24) |
| 59 | Scallops, Descending | daily | bull | down | 1597 | -15.9 | 17.8 | 12 | 8 | 65 | 63 | 34 | 66/9/1 | 12->22 | 43 (31) |
| 59 | Scallops, Descending | daily | bear | down | 633 | -23.4 | 7.1 | 6 | 6 | 61 | 66 | 34 | 64/5/0 |  | 23 (12) |
| 60 | Scallops, Descending and Inverted | daily | bull | up | 477 | 47.0 | 16.0 | 9 | 24 | 58 | 77 | 62 | 80/18/3 | 11->18 | -12 (20) |
| 60 | Scallops, Descending and Inverted | daily | bull | down | 1118 | -16.0 | 17.0 | 10 | 6 | 66 | 58 | 29 | 74/11/1 | 11->20 | 45 (28) |
| 60 | Scallops, Descending and Inverted | daily | bear | down | 452 | -22.0 | 10.0 | 13 | 12 | 61 | 47 | 23 | 65/6/0 |  | 29 (9) |
| 61 | Three Falling Peaks | daily | bull | down | 2300 | -14.9 | 22.5 | 21 | 16 | 66 | 47 | 23 | 72/8/0 | 15->24 | 40 (35) |
| 61 | Three Falling Peaks | daily | bear | down | 884 | -22.8 | 7.4 | 8 | 7 | 63 | 49 | 24 | 71/3/0 |  | 34 (10) |
| 62 | Three Peaks and Domed House | multi_year_unquantified | special | special |  |  |  |  |  |  |  |  |  |  |  |
| 63 | Three Rising Valleys | daily | bull | up | 3061 | 48.0 | 9.7 | 6 | 8 | 66 | 75 | 57 | 81/13/1 | 8->11 | -15 (14) |
| 63 | Three Rising Valleys | daily | bear | up | 519 | 24.4 | 12.1 | 16 | 8 | 66 | 59 | 30 | 79/9/0 |  | -21 (23) |
| 64 | Triangles, Ascending | daily | bull | up | 899 | 43.0 | 17.0 | 16 | 27 | 64 | 85 | 70 | 73/24/4 | 14->21 | -13 (29) |
| 64 | Triangles, Ascending | daily | bull | down | 531 | -12.8 | 38.2 | 30 | 35 | 63 | 67 | 44 |  | 19->47 | 36 (46) |
| 65 | Triangles, Descending | daily | bull | up | 737 | 37.8 | 22.1 | 33 | 34 | 60 | 77 | 64 | 2/14/67 | 14->28 | -14 (28) |
| 65 | Triangles, Descending | daily | bear | up | 157 | 30.3 | 21.7 | 7 | 17 | 64 | 63 | 45 | 0/12/67 |  | -20 (23) |
| 65 | Triangles, Descending | daily | bull | down | 650 | -15.5 | 23.2 | 15 | 18 | 58 | 74 | 50 | 67/14/2 | 19->24 | 40 (42) |
| 65 | Triangles, Descending | daily | bear | down | 216 | -21.4 | 13.0 | 15 | 14 | 61 | 72 | 45 | 67/12/0 |  | 26 (22) |
| 66 | Triangles, Symmetrical | daily | bull | up | 1950 | 34.2 | 25.4 | 36 | 36 | 62 | 74 | 58 |  | 18->34 | -13 (32) |
| 66 | Triangles, Symmetrical | daily | bear | up | 394 | 26.1 | 23.4 | 13 | 18 | 65 | 59 | 36 |  |  | -18 (24) |
| 66 | Triangles, Symmetrical | daily | bull | down | 1300 | -12.3 | 36.9 | 34 | 34 | 65 | 58 | 36 |  | 24->41 | 37 (48) |
| 66 | Triangles, Symmetrical | daily | bear | down | 441 | -19.1 | 19.3 | 17 | 18 | 67 | 60 | 39 |  |  | 18 (22) |
| 67 | Triple Bottoms | daily | bull | up | 2549 | 45.6 | 13.3 | 12 | 16 | 65 | 88 | 74 | 76/22/4 | 11->16 | -14 (23) |
| 67 | Triple Bottoms | daily | bear | up | 550 | 26.6 | 12.7 | 11 | 10 | 67 | 80 | 55 | 74/14/1 |  | -20 (25) |
| 68 | Triple Tops | daily | bull | down | 1964 | -14.4 | 25.3 | 24 | 23 | 66 | 72 | 49 | 72/17/2 | 16->27 | 42 (43) |
| 68 | Triple Tops | daily | bear | down | 677 | -22.3 | 7.7 | 10 | 8 | 66 | 78 | 53 | 69/10/1 |  | 34 (14) |
| 69 | V-Bottoms | daily | bull | up | 1997 | 39.5 | 18.9 | 24 | 30 | 55 | 85 | 52 |  | 17->22 | -18 (30) |
| 69 | V-Bottoms | daily | bear | up | 1678 | 32.0 | 14.1 | 5 | 11 | 58 | 85 | 42 |  |  | -22 (26) |
| 70 | V-Bottoms, Extended | daily | bull | up | 288 | 39.5 | 10.4 | 24 | 9 | 62 | 92 | 51 |  | 7->13 |  |
| 70 | V-Bottoms, Extended | daily | bear | up | 135 | 33.4 | 7.4 | 3 | 3 | 73 | 93 | 36 |  |  |  |
| 71 | V-Tops | daily | bull | down | 2416 | -15.0 | 29.2 | 20 | 27 | 56 | 82 | 37 |  | 27->31 | 41 (46) |
| 71 | V-Tops | daily | bear | down | 1599 | -23.6 | 14.3 | 5 | 17 | 56 | 91 | 55 |  |  | 22 (25) |
| 72 | V-Tops, Extended | daily | bull | down | 1217 | -18.4 | 15.0 | 2 | 3 | 63 | 95 | 49 |  | 13->20 |  |
| 72 | V-Tops, Extended | daily | bear | down | 334 | -25.7 | 5.1 | 1 | 1 | 66 | 98 | 60 |  |  |  |
| 73 | Wedges, Falling | daily | bull | up | 583 | 38.3 | 25.7 | 31 | 37 | 62 |  | 62 |  | 22->33 | -15 (31) |
| 73 | Wedges, Falling | daily | bear | up | 176 | 26.2 | 23.9 | 12 | 19 | 61 |  | 53 |  |  | -17 (24) |
| 73 | Wedges, Falling | daily | bull | down | 277 | -13.8 | 29.2 | 27 | 27 | 74 |  | 29 |  | 25->30 | 39 (32) |
| 74 | Wedges, Rising | daily | bull | up | 582 | 37.9 | 19.4 | 32 | 31 | 72 |  | 63 |  | 20->21 | -14 (21) |
| 74 | Wedges, Rising | daily | bull | down | 888 | -9.1 | 51.4 | 36 | 36 | 72 |  | 32 |  | 33->61 | 43 (63) |
| 74 | Wedges, Rising | daily | bear | down | 231 | -16.9 | 27.7 | 19 | 19 | 70 |  | 42 |  |  | 22 (42) |
| 75 | Wolfe Wave, Bearish | daily | bull | down | 5937 | -11.8 | 29.6 | 35 | 29 |  |  |  |  | 27->35 |  |
| 75 | Wolfe Wave, Bearish | daily | bear | down | 1140 | -18.6 | 13.4 | 18 | 15 |  |  |  |  |  |  |
| 76 | Wolfe Wave, Bullish | daily | bull | up | 5084 | 34.8 | 15.2 | 34 | 21 |  |  |  |  | 16->16 |  |
| 76 | Wolfe Wave, Bullish | daily | bear | up | 1167 | 32.5 | 5.2 | 4 | 1 |  |  |  |  |  |  |
