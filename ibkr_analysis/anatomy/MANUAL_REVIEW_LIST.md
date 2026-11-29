# Manual review list (owner rule 22 Nov: definitions that do not truly represent the book wait here; excluded from tests)

| Item | Step | Why it is here | Data recorded |
|---|---|---|---|
| Crabel early entry EE1 / EE2 | 3c part 2 | "near the extreme" numbers are the extraction's suggestion; gives 2.1% of days vs the book's ~10% | crabel_early_entry_days.csv.gz |
| Crabel early-entry failure EEF | 3c part 2 | depends on EE above | same file |
| Crabel live trend day TDu / TDd | 3c part 2 | strict rule holds at 15:00 on ~1% of days; book gives no frequency to check against | same file |
| Risk-adjusted momentum (3.3) and smoothed tanh momentum (3.4) | 3d | book gives monthly lookbacks only (12 months, skip 1); any intraday lookback would be invented | not recorded |
| TTI adaptive signal line (3.35) | 3d | the book gives only the direction of the adjustment, not the formula | spread recorded (strip 7) |
| Shannon AVWAP "flat / chop" state, first-pierce "trapped" rule, sub-stage matrix (3.23, 3.25) | 3d | no numbers for flat, chop or trapped | control states recorded (strips 11-14) |
| VPCI SIGN (3.36) | 3d | exact formula, but on SPY it reads "distribution" 59-83% of the time even in a rising market (SPY volume is heavier on down moves), so the book's zero-line meaning does not hold for an index | recorded (strip 8); VPCI vs its signal (strip 9) passes |
| VW-MACD histogram (3.35) | 3d | validity check: agrees with the real move only 64-68% in its worst year (plain MACD 74-81%) | momentum_states_<tf>.csv.gz |
| TTI spread (3.35) | 3d | validity check: does NOT track actual up-vs-down volume (30-49% in worst years, below a coin flip) | same |
| VPCI vs signal (3.36) | 3d | validity check: ~51-55%, a coin flip against actual up-vs-down volume | same |
| CMF-21 Dormeier four-zone reading (3.31) | 3e | the contrarian inner bands make it wrong too often (worst year 50-60%) | volumeflow_states_<tf>.csv.gz |
| CMF-21 sign on DAILY (3.31) | 3e | worst year 61% (passes on 15m / 1h / 4h) | same |
| NVI / PVI regime vs 1-year average (3.33) | 3e | NVI said "bull" 100% of 2017-2023, PVI almost never "bear": cannot discriminate on SPY in this period | same (daily) |
| Capital-weighted volume, TRIN / cap-weighted breadth (3.37) | 3e | NOT BUILT: needs market caps and full advance / decline data we do not have | - |
| Donchian setup (4.2) | 4E | book gives no lookback T | - |
| IBS on SPY (4.3) | 4E | book gives cross-sectional deciles only; SPY thresholds would be invented | - |
| FOMC leg 2 (short VIX / options after the release) (4.31) | 4E | needs the instrument layer (5) and VIX futures data | - |
| Layer 4 hooks (4.38) | 4D | only 5-6 cases in 2016-19: too rare to judge | layer4D_report.txt |
| AVWAP pinch / handoff / multi-day AVWAP / gap playbook (4.21-4.24) | 4C | key thresholds not numeric in the book | - |
| Connors & Alvarez R7 end of month + down close, hold 5 days | C&A | pooled t 2.35 < 2.54, 8/8 years positive; overnight hold | connors_test_v1_report.txt |
| Connors & Alvarez M23 TRIN rule | C&A | needs NYSE TRIN data we do not have | - |

**Owner 22 Nov:** "if we can't measure, try our best; the A100 will optimise those parameters". Items whose book gives no number, and
items that failed the measurement check at the book's lengths, now have search ranges in PARAM_RANGES_FOR_A100_v1.md (rules: measure
first, then money; the bar rises with the number of tries; plateaus not peaks; choose 2016-19, confirm 2020-23, 2024-25 last).
Only TRIN, FOMC leg 2 (data missing) stay here unsearched.

## Layer 4 identification FAILS (22 Nov; owner rule: judged on "identifies what it claims")
| Item | Why | Data |
|---|---|---|
| 107 candle / sequence / Crabel items (per code x timeframe) | hit rate not above every bar in both halves with z >= 2 | layer4_identify_intraday_v1.csv (verdict FAIL) |
| Notable: hanging man (and confirmed), 15m | marks tops LESS often than random bars (18-21% vs 24-30%) | same |
| Crabel NR4 / NR7 / ID / 2NR-8NR contraction, all timeframes incl. daily | the next bar is NARROWER than usual, not wider (volatility clusters) | same |
| Connors R4 VIX stretch; Davey 48-bar breakout; Chan momentum + pullback; Chan gap continuation | not above every day in both halves | layer4_identify_daily_v1.csv |
| 119 items too rare (< 30 a half), mostly 4h / daily candles | too few to judge | layer4_identify_intraday_v1.csv |
| 1h AVWAP cross entry B long; 4h Crabel upthrust / spring; Crabel ORB (4D) | identification not confirmed in 2020-23 | layer4_identify_part3_v1.csv, layer4D_report.txt |
| L8-1 stop exit as a "move continues" signal; L8-2 swing trailing exit as "move is over" | after the exit price is a coin flip (both signal sets) | layer58_identify_v1_report.txt |
| L5-1 confirmation entry on the pooled candle set | confirmed 35 / 34% true vs 32% (z 1.9 / 1.2) | same |
| Part 4 (Tharp, Bulkowski 3rd ed.): 35 FAIL, 72 too rare of 124 | not above every bar in both halves with z >= 2 | layer4_identify_part4_v1.csv |
| Notable: Tharp trend day -> next open in the close's direction (book 70-80%) | 58 / 54% vs 58 / 54% every day: no information on SPY | same |
| Notable: Kaufman AMA, ER > 0.60, Wilder DI cross, ADX surge / 10-bar high, velocity re-acceleration | not above every bar in both halves | same |
| Notable: Wolfe waves, Big M / W, busted breakouts, V-bottom, Gartley bullish 15m | not above every bar (Gartley: 2020-23 z 1.8) | same |
| Not tested: TRIN / TICK (no breadth data), Diving Board, Cloudbank, Pothole, Flat-top veto, Roof, Three Peaks, decay audit | no data / too rare on SPY / no claim | prereg |
| Part 5 (rest of round 2): 38 FAIL, 54 too rare of 106 | not above base in both halves with z >= 2 | layer4_identify_part5_v1.csv |
| Notable: Grimes parabolic climax "with-trend move does not continue" (4B.16) | the OPPOSITE on 15m / 1h: after a climax the move continues MORE often (15m z -6.8 / -3.4) - do not veto with-trend entries after free bars | same |
| Notable: Berkman positive-gap reversal (4B.6b) | the opposite: gaps up >= 0.75% close higher 68 / 68% vs 54 / 56% (z 1.7 / 2.5 - continuation fails only the design z) | same |
| Notable: Grimes pullback to the 20 EMA after a Keltner close (4B.15 rule 2) | trend resumes LESS often than random on 15m / 1h | same |
| Chan buy-on-gap (4B.22) | 1 + 6 cases on SPY at k = 1.0 (already on the A100 sheet with k 0.1-1.0) | same |
| Not testable: 4B.17-4B.21, 4B.23-4B.25, 4B.27-4B.30, 4B.36 | other symbols' intraday data, VX / ES futures, option chains, earnings | prereg part 5 |
| Part 6 Carver EWMAC: 24 FAIL, 25 too rare of 56 (daily / 4h / 1h, slow speeds) | not above every bar in both halves | layer4_identify_part6_v1.csv |
| Carver carry (4B.46) | needs dividend-yield / funding series; slow return claim | prereg part 6 |
