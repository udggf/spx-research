# Opening half-hour indicator screen, one indicator at a time (filed 2026-11-27 12:43 AEST, zone-aware clock, BEFORE any result)
Owner 27 Nov: re-open the indicator work transparently, one indicator per visual page, first 30 minutes after the open, then the last 30.
Method page (Page 0): https://claude.ai/artifact/5vfQLF7exnfVfz99hq7Zxv (source: session scratchpad open30/index.html).
- Data: SPY regular-hours 1-minute bars (`market_data/hf_spy_stock_1m.parquet`, start-stamped); indicators on the continuous regular-hours
  series; calls at bar closes 09:31-10:00 New York; move measured from the call bar's close to the close 1 / 3 / 5 / 10 minutes later.
- Per indicator: exact call rule written on its page BEFORE its results; hit rate and mean move in the called direction (% of SPY) at each
  horizon; random comparison = same number of calls, same minute of the morning, same up / down mix, random mornings of the same years,
  1,000 draws; results per year 2016-2023.
- PASS: mean move in the called direction at 5 or 10 minutes above the random 95th percentile in BOTH 2016-2019 and 2020-2023, >= 100 calls
  in each, same direction. 2024-2025 opened once at the end for passes only. Every setting is a try; final passes must hold at 5% / N.
- Audit trigger: hit rate > 65% or mean move > 0.20% at 5 minutes -> look-ahead audit before showing.
- Order: RSI(6), Bollinger (20, 2), NEW0 / KDJ, MACD (12, 26, 9), EMA stack, VWAP distance, volume spike, hammer / engulfing, opening-range break;
  then the same for 15:30-16:00. Passes -> trade test on real option bid / ask with the owner's quick exits, vs random entries.

## Page 1 rule: RSI(6) (filed 2026-11-27 12:45 AEST, BEFORE its results; owner: "Looks fine" to Page 0)
RSI(6) = SMA(max(dC, 0), 6, 1) / SMA(|dC|, 6, 1) x 100 on 1-minute closes (moomoo / Chinese-software form, the owner's charts), continuous
regular-hours series. Call UP on the first bar whose RSI(6) closes below 25 after the previous bar was at or above 25; call DOWN on the first
bar closing above 80 after the previous bar was at or below 80 (the owner's V1 thresholds). Calls on bars closing 09:31-10:00. One setting = 1 try.

## Page 1 RESULT: RSI(6) FAIL (2026-11-27 12:48 AEST; `open30_screen_v1.py rsi6` -> `optB_out_v1/open30_rsi6_v1.json`; page https://claude.ai/artifact/UJRocpcVR9a6VcMv6gtvvi)
2016-19: 1,780 calls (973 up / 807 down), hit 54.3 / 53.7 / 52.2 / 52.1% at 1 / 3 / 5 / 10 min, mean in the called direction +0.004 / +0.005 /
+0.006 / +0.006% vs random 95th +0.002 / +0.003 / +0.004 / +0.005% (beats random at all four). 2020-23: 1,809 calls, hit 50.1 / 48.0 / 50.0 / 49.2%,
mean +0.001 / -0.000 / +0.001 / +0.001% vs random 95th +0.003 / +0.006 / +0.007 / +0.011% (beats none). -> FAIL (needs both periods).
Size: best +0.006% at 10 min, about a tenth of the ~0.05-0.10% a same-day option needs. Audit trigger: no. Spot check 2020-01-15 09:35 RSI 78.42 -> 85.74,
call down (correct). Example mornings drawn at random from ordinary days (the first automatic pick was all March 2020 crash days; changed before publishing).

## Pages 2-9 rules (filed 2026-11-27 12:51 AEST, ALL before any of their results; owner: "Pass till 10" = run pages 2-10 without stopping)
All on SPY regular-hours 1-minute bars, calls on bars closing 09:31-10:00, first bar of a new state only (no repeat while the state lasts).
- P2 Bollinger (20, 2), population sd: UP when the close goes from >= lower band to < lower band; DOWN when it goes from <= upper band to > upper band.
- P3 NEW0 中线 = SMA(RSV21, 5, 1), RSV21 = (C - LLV(L,21)) / (HHV(H,21) - LLV(L,21)) x 100: UP when it goes below 20 (看底), DOWN when above 80 (看顶).
- P4 MACD (12, 26, 9) on closes (EMA): UP when the MACD line crosses above its signal line; DOWN when it crosses below.
- P5 EMA stack (8, 20, 60): UP on the first bar with EMA8 > EMA20 > EMA60 after a bar without it; DOWN mirrored (EMA8 < EMA20 < EMA60).
- P6 VWAP (from 09:30, typical price x volume): UP when the close crosses from below to above VWAP; DOWN when it crosses from above to below.
- P7 Volume spike: bar volume >= 3 x the average volume of the same minute over the previous 20 trading days; call in the bar's own direction
  (close > open UP, close < open DOWN).
- P8 Candles (Nison shapes as in the pattern tests): UP on a hammer (lower shadow >= 2 x body, upper <= 25% of range) or bullish engulfing,
  each after a decline (close before the pattern below the close 5 bars earlier); DOWN on a shooting star or bearish engulfing after a rise.
- P9 Opening-range break, two settings (2 tries): OR5 = high / low of 09:30-09:35, calls from the 09:35 bar on; OR15 = 09:30-09:45, calls from the
  09:45 bar on; UP on the first close above the range high, DOWN on the first close below the range low; at most one call per side per day.
Tries in the screen: RSI 1 + P2-P8 7 + P9 2 = 10. Page 10 = scoreboard of all, with the 5% / 10 multiple-test note.

## Pages 2-10 RESULTS (2026-11-27 12:56 AEST; `open30_screen_v1.py <ind>` -> `optB_out_v1/open30_<ind>_v1.json`; pages built by `open30_page_v1.py`)
Mean move in the called direction at 10 min (share of 1,000 random sets as good), 2016-19 | 2020-23:
- P2 Bollinger: +0.010% (0.001) | +0.012% (0.048) -> basic PASS at 10 min, FAILS the 10-try bar 0.005 in 2020-23 = weak pass. https://claude.ai/artifact/BikfNTXFwHF9QsvgEtTG8k
- P3 NEW0: -0.001% (0.611) | +0.004% (0.305) FAIL. P4 MACD: -0.007% (0.997) | -0.007% (0.886) FAIL. P5 EMA stack: -0.001% (0.634) | -0.020% (0.992) FAIL.
- P6 VWAP: -0.001% (0.755) | +0.002% (0.237) FAIL. P7 volume spike: +0.008% (0.065; 5 min 0.030) | -0.023% (0.995) FAIL.
- P8 candles: -0.001% (0.669) | +0.010% (0.002) FAIL (2016-19). P9a OR5: -0.006% (0.965) | -0.016% (0.991) FAIL. P9b OR15: -0.010% (0.983) | -0.008% (0.810) FAIL.
- Audit trigger: none. Spot checks printed on each page. Scoreboard (page 10): https://claude.ai/artifact/T2wM6d5fzaMGxjmTxCnmb9; no confirmed pass; best sizes ~+0.01% in 10 min
  vs ~0.05-0.10% a same-day option needs. Trend-following calls (MACD, EMA stack, opening-range breaks) were followed by moves the other way.
- 2024-25 still closed; Bollinger is the only candidate for the one final read after the closing-window screen.

## CLOSING HALF-HOUR (filed 2026-11-27 12:58 AEST, BEFORE any of its results; owner: "Ho" = go)
Same data, measurement, random comparison and pass rule as the opening screen. Calls on bars closing 15:30-15:50 New York, so every 1 / 3 / 5 /
10-minute move ends by the 16:00 close. Same rules for P1-P8 (RSI(6), Bollinger, NEW0, MACD, EMA stack, VWAP cross, volume spike, candles).
P9 replaced (an opening range means nothing at the close), two settings: R30 = high / low of 15:00-15:30, UP on the first close above it from
15:30, DOWN on the first close below it; DAYR = the day's high / low so far (from 09:30, excluding the current bar), UP on a close above it,
DOWN on a close below it; at most one call each way per day. 10 tries; confirmed pass needs the 5% / 10 level. 2024-25 still closed.

## CLOSING HALF-HOUR RESULTS (2026-11-27 13:02 AEST; `open30_screen_v1.py <ind> ... close` -> `optB_out_v1/close30_<ind>_v1.json`)
Mean in the called direction at 10 min (share of random as good), 2016-19 | 2020-23: RSI(6) -0.001% (0.544) | +0.008% (0.083); Bollinger +0.002% (0.264;
5 min 0.047) | +0.005% (0.246); NEW0 +0.002% (0.363) | -0.008% (0.844); MACD -0.001% (0.664) | +0.000% (0.495); EMA stack +0.001% (0.404) | -0.012% (0.919);
VWAP -0.003% (0.726) | -0.001% (0.559); volume spike +0.001% (0.397) | -0.006% (0.740); candles -0.004% (0.978) | +0.012% (0.001); 15:00-15:30 range
+0.001% (0.396) | -0.006% (0.831); day range +0.002% (0.354) | -0.002% (0.535). ALL FAIL. Audit trigger: none.
Observation only: candles beat random in 2020-23 in both windows (opening 0.002, closing 0.001) and lost in 2016-19 in both: a change between periods.
Pages C1-C9b and scoreboard C10 (links on the scoreboard). 2024-25 read pending only for Bollinger (opening), per Page 0.

## FINAL 2024-25 READ, Bollinger opening (the only candidate) (2026-11-27 13:03 AEST; `open30_screen_final_read_v1.py` -> `optB_out_v1/open30_boll_final_read_v1.json`)
2016-19 and 2020-23 reproduce exactly (n 1,604 / 1,551; +0.010% / +0.012% at 10 min). 2024-25: 783 calls, hit 49.9% at 10 min, +0.001% at 5 min (random as
good 0.478), -0.004% at 10 min (0.778). FAILS. The opening and closing half-hour screens end with NO indicator edge (20 settings).
Owner 27 Nov: no more page-by-page review; results reported in chat from here.
