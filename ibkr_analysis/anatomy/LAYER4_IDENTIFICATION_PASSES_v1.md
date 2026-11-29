# Layer 4 identification - items that PASS (eligible for the A100 search) - v1, 22 Nov 2026
Source: layer4_identify_intraday_v1_report.txt, layer4_identify_daily_v1_report.txt, layer4_identify_owner_v1_report.txt.
Hit = the claimed event happened; base = every bar of that timeframe; matched = after a 3-bar move in the old direction (stricter, info).

## Owner's reversal rule (15m)
- bearish -> swing top 53.5 / 59.0% vs 24%; bullish -> swing bottom 61.2 / 51.3% vs 24% (PASS both)

## Candles and volume sequences (part 1)
| TF | code | claim | n 16-19 / 20-23 | hit % | base % | matched % |
|---|---|---|---|---|---|---|
| 15m | HAM | reversal | 215 / 260 | 39.5 / 37.3 | 24.1 / 24.2 | 40 / 40 |
| 15m | SE | reversal | 514 / 744 | 36.4 / 35.9 | 30.4 / 29.8 | 43 / 41 |
| 15m | DCC | reversal | 115 / 153 | 43.5 / 54.9 | 30.4 / 29.8 | 43 / 41 |
| 15m | PRC | reversal | 94 / 126 | 62.8 / 52.4 | 30.2 / 30.2 | 47 / 47 |
| 15m | DJS_T | reversal | 91 / 135 | 45.1 / 44.4 | 30.4 / 29.8 | 43 / 41 |
| 15m | DJS_B | reversal | 50 / 92 | 64.0 / 46.7 | 30.2 / 30.2 | 47 / 47 |
| 15m | SS | reversal | 220 / 185 | 35.9 / 37.8 | 24.3 / 23.9 | 36 / 36 |
| 15m | HX_B | reversal | 50 / 66 | 58.0 / 42.4 | 30.2 / 30.2 | 47 / 47 |
| 15m | CA_B | reversal | 46 / 64 | 56.5 / 56.2 | 30.2 / 30.2 | 47 / 47 |
| 15m | CA_S | reversal | 86 / 105 | 46.5 / 46.7 | 30.4 / 29.8 | 43 / 41 |
| 15m | SL_B | direction | 502 / 515 | 53.6 / 54.4 | 46.7 / 47.2 | - |
| 15m | SL_S | direction | 331 / 342 | 47.1 / 50.6 | 40.7 / 40.0 | - |
| 15m | DJ_N | reversal | 2154 / 2106 | 27.4 / 25.9 | 24.3 / 23.9 | 36 / 36 |
| 15m | seq SV | reversal | 82 / 89 | 47.6 / 57.3 | 36.2 / 36.3 | 50 / 49 |
| 15m | seq DT | direction | 455 / 423 | 50.1 / 50.4 | 40.7 / 40.0 | - |
| 1h | BE | reversal | 115 / 126 | 47.8 / 48.4 | 38.6 / 37.1 | 57 / 54 |
| 1h | SS | reversal | 51 / 51 | 51.0 / 43.1 | 31.3 / 29.6 | 42 / 39 |
| 4h | crabel ID | expansion | 332 / 258 | 59.0 / 58.1 | 49.4 / 48.6 | - |

## Daily book rules (part 2)
| rule | claim | n | hit % | base % | after a 3-day move % |
|---|---|---|---|---|---|
| Connors R2 cumulative RSI2(2d)<35 above SMA200 | bottom | 61 / 61 | 80.3 / 62.3 | 37.0 / 36.6 | 58 / 55 |
| Connors R3 Double 7's | bottom | 110 / 94 | 70.9 / 61.7 | 37.0 / 36.6 | 58 / 55 |
| Connors R5 VIX RSI | bottom | 59 / 37 | 78.0 / 59.5 | 37.0 / 36.6 | 58 / 55 |
| Connors R6 10-day low above SMA200 | bottom | 81 / 74 | 77.8 / 63.5 | 37.0 / 36.6 | 58 / 55 |
| Connors R9 10-day low | bottom | 107 / 141 | 74.8 / 60.3 | 37.0 / 36.6 | 58 / 55 |
| Davey 2-bar LONG (2 lower closes) | bottom | 183 / 203 | 61.7 / 59.6 | 37.0 / 36.6 | 58 / 55 |
| Davey 2-bar SHORT (2 higher closes) | top | 305 / 274 | 51.8 / 46.0 | 34.9 / 34.3 | 45 / 44 |
| Giot VIX >= 90th pct of 504 days | bottom | 95 / 102 | 49.5 / 53.9 | 37.0 / 36.6 | 58 / 55 |

## Promising but too rare (< 30 cases a half) - A100 may loosen
- 15m morning star, evening star, 1h piercing (z > 2 both halves); Connors R1 RSI2 < 5 (28 / 30 cases).
## Part 3 - Crabel upthrust / spring, Shannon AVWAP cross (layer4_identify_part3_v1_report.txt)
| item | n 16-19 / 20-23 | hit % | every bar % | info % |
|---|---|---|---|---|
| 15m Crabel upthrust -> swing top | 501 / 595 | 32.1 / 33.6 | 24.3 / 23.9 | after a 3-bar move 36 / 36 |
| 15m Crabel spring -> swing bottom | 480 / 520 | 34.0 / 42.3 | 24.1 / 24.2 | after a 3-bar move 40 / 40 |
| 1h Crabel upthrust -> swing top | 153 / 153 | 53.6 / 45.8 | 31.3 / 29.6 | after a 3-bar move 42 / 39 |
| 1h Crabel spring -> swing bottom | 87 / 121 | 52.9 / 40.5 | 30.9 / 29.7 | after a 3-bar move 47 / 45 |
| 15m AVWAP cross entry B long -> uptrend resumes | 700 / 596 | 52.4 / 57.7 | 46.7 / 47.2 | buy-the-dip entry A 42 / 42 |
| 15m AVWAP cross entry B short -> downtrend resumes | 144 / 196 | 61.8 / 56.1 | 40.7 / 40.0 | entry A 41 / 43 |
| 1h AVWAP cross entry B short -> downtrend resumes | 53 / 55 | 66.0 / 65.5 | 39.8 / 42.0 | entry A 39 / 44 |

## Layers 5 and 8 (layer58_identify_v1_report.txt)
- L5-1 confirmation entry (owner's rule only): confirmed signals 71 / 76% true reversals vs 55%. Cost: entry 1.66 ATR from the extreme vs 0.79.
- L5-2 stop at the signal candle's extreme: separates false from true (94-96% vs 73% hit), but stops most true reversals -> stop distance
  is an A100 parameter (0.5 ATR further: 43% of true vs 72% of false stopped).
- L8-3 Crabel 10-minute clock: not in profit at 10 min -> 63-68% losers at 90 min vs 51% (both signal sets).

## Part 4 - Tharp (1998), Bulkowski 3rd ed. (2021) (PREREG_2026-11-22_layer4-identification-tharp-bulkowski3-v1.md; layer4_identify_part4_v1_report.txt / .csv)
| item | n 16-19 / 20-23 | hit % | every bar % | info % |
|---|---|---|---|---|
| 1h Tharp T1 compression + 0.8 ATR10 breakout long -> trend up | 466 / 460 | 56.4 / 58.9 | 51.3 / 50.6 | same breakout WITHOUT compression 56 / 59 (compression adds nothing) |
| 1h Tharp T1 compression + 0.8 ATR10 breakout short -> trend down | 361 / 381 | 46.8 / 56.7 | 39.8 / 42.0 | without compression 47 / 57 (adds nothing) |
| 1h Tharp V1b velocity(20) zero cross up -> trend up | 312 / 323 | 59.0 / 58.5 | 51.3 / 50.6 | - |
| 1h Bulkowski any XABCD harmonic, bullish -> bottom at D | 42 / 48 | 69.0 / 64.6 | 31.0 / 29.7 | after a 3-bar move 47 / 45 |
| 1h Bulkowski any XABCD harmonic, bearish -> top at D | 74 / 54 | 60.8 / 53.7 | 31.3 / 29.6 | 42 / 39 |
| 1h AB=CD (book's control), bullish -> bottom | 115 / 122 | 64.3 / 60.7 | 31.0 / 29.7 | 47 / 45 |
| 1h AB=CD (control), bearish -> top | 160 / 138 | 54.4 / 52.9 | 31.3 / 29.6 | 42 / 39 |
| 4h AB=CD (control), bullish -> bottom | 39 / 40 | 71.8 / 60.0 | 39.3 / 36.2 | 57 / 55 |
| 15m Bat bullish -> bottom | 49 / 49 | 44.9 / 42.9 | 24.2 / 24.2 | 40 / 40 |
| 15m Crab bullish -> bottom | 33 / 38 | 63.6 / 52.6 | 24.2 / 24.2 | 40 / 40 |
| 15m any XABCD harmonic bullish -> bottom | 147 / 140 | 57.8 / 43.6 | 24.2 / 24.2 | 40 / 40 |
| 15m AB=CD (control) bullish -> bottom | 363 / 362 | 57.0 / 45.6 | 24.2 / 24.2 | 40 / 40 |
| 15m Bat bearish -> top | 56 / 47 | 57.1 / 51.1 | 24.4 / 23.9 | 36 / 36 |
| 15m Gartley bearish -> top | 64 / 62 | 43.8 / 50.0 | 24.4 / 23.9 | 36 / 36 |
| 15m any XABCD harmonic bearish -> top | 170 / 141 | 53.5 / 55.3 | 24.4 / 23.9 | 36 / 36 |
| 15m AB=CD (control) bearish -> top | 419 / 396 | 53.5 / 42.7 | 24.4 / 23.9 | 36 / 36 |
| 15m V-top (leg >= 5 ATR, 38.2% back) -> trend down | 221 / 208 | 49.3 / 48.6 | 40.5 / 40.0 | any leg size 46 / 47 |
Reading: the harmonics identify turns, but the book's control AB=CD does about as well. Bulkowski claims XABCD turns at D 84-92% vs AB=CD
32-38%; causally on SPY it is ~54-69% vs ~43-64%. The identification comes mostly from the measured stretch after a known pivot (as with
the owner's band-stretch rule), not from the Fibonacci ratios. Tharp's compression filter adds nothing to the 0.8 ATR10 breakout.
Promising but too rare: 1h Bat / Butterfly / Crab / Gartley singly (z > 2 in most halves); 15m Butterfly and Crab bearish; 1h Big M 2020-23.

## Part 5 - rest of round 2: Grimes, Bulkowski 2nd ed., gaps (PREREG_2026-11-22_layer4-identification-round2-rest-v1.md; layer4_identify_part5_v1_report.txt / .csv)
| item | n 16-19 / 20-23 | hit % | base % | info % |
|---|---|---|---|---|
| 1h Grimes failure test same bar -> top | 298 / 332 | 37.6 / 37.3 | 31.3 / 29.6 | - |
| 1h failure test same bar -> bottom | 327 / 321 | 42.5 / 39.9 | 31.1 / 29.7 | - |
| 1h failure test next bar -> top (5-bar window) | 116 / 154 | 57.8 / 53.2 | 39.2 / 37.0 | - |
| 1h failure test next bar -> bottom (5-bar window) | 126 / 135 | 58.7 / 55.6 | 38.9 / 37.1 | - |
| 15m failure test same bar -> top | 1131 / 1200 | 30.5 / 31.2 | 24.4 / 23.9 | - |
| 15m failure test same bar -> bottom | 1050 / 1115 | 34.3 / 35.4 | 24.2 / 24.2 | - |
| 15m failure test next bar -> top (5-bar window) | 472 / 541 | 41.9 / 46.8 | 30.5 / 29.8 | - |
| 15m failure test next bar -> bottom (5-bar window) | 443 / 475 | 47.0 / 50.3 | 30.2 / 30.2 | - |
| 15m Grimes impulse pullback MACD hook short -> trend down | 380 / 376 | 50.3 / 47.3 | 40.5 / 40.0 | hook without impulse 50 / 48 (impulse adds nothing) |
| 15m Grimes Anti long -> new trend up | 668 / 643 | 52.7 / 51.5 | 46.8 / 47.2 | hook without the recent turn 52 / 54 (adds nothing) |
| 15m Grimes Anti short -> new trend down | 707 / 664 | 48.9 / 47.9 | 40.5 / 40.0 | 52 / 49 (adds nothing) |
| 15m Bulkowski flag up -> trend up | 542 / 518 | 53.7 / 55.0 | 46.8 / 47.2 | plain 15-bar breakout 56 / 57 (flag adds nothing) |
| 15m Bulkowski flag down -> trend down | 359 / 365 | 51.8 / 51.2 | 40.5 / 40.0 | plain breakdown 48 / 52 |
| 15m high-and-tight flag down -> trend down | 91 / 116 | 57.1 / 53.4 | 40.5 / 40.0 | 48 / 52 |
Reading: the failure test (a poke through the latest swing high / low that closes back inside) is the strongest new item, the same
family as Crabel's upthrust / spring. For the MACD hook, the Anti and the flags, the book's extra condition adds nothing: the plain
hook / breakout does as well.
Promising but too rare: daily island bottom (92 / 77% vs 63 / 58%), 1h pipe bottom, 1h double top, 4h / 1h triangles.

## Part 6 - Carver, Systematic Trading (PREREG_2026-11-22_layer4-identification-carver-v1.md; layer4_identify_part6_v1_report.txt / .csv)
EWMAC forecast first reaches +10 (long) / -10 (short); truth TREND; 7 PASS, all 15m (8/8 years):
| item | n 16-19 / 20-23 | hit % | every bar % | f same sign (info) % |
|---|---|---|---|---|
| 15m EWMAC 2:8 long / short | 992 / 995, 926 / 984 | 53.7 / 54.8, 49.7 / 51.3 | 46.9 / 47.2, 40.4 / 40.0 | 49 / 50, 44 / 45 |
| 15m EWMAC 4:16 long / short | 570 / 590, 489 / 489 | 56.7 / 56.9, 45.6 / 55.4 | same | 47 / 49, 43 / 43 |
| 15m EWMAC 8:32 short | 229 / 277 | 48.9 / 53.8 | 40.4 / 40.0 | 41 / 43 |
| 15m EWMAC combined long / short | 490 / 533, 272 / 360 | 53.7 / 52.0, 53.3 / 54.4 | same | 46 / 49, 42 / 45 |
Reading: on SPY only the fast 15m forecasts identify direction (a momentum burst, like Tharp's 0.8 ATR breakout); daily / 4h are too
rare as crossing events, and slow speeds fail.
