# Chart patterns tested as TRADES (entry, stop at invalidation, target at the next level) - step 1: the fixed list
Filed 26 Nov 2026 23:02 AEST (clock-read), BEFORE any test of this kind is run. Owner 27 Nov: "Chart patterns are important though" ->
"we'll better do some research on books to see how others interpret it" -> "Yes". Step 1 = this list. Step 2 (the tests) waits for the owner.

## Why this test is different from the earlier ones
Every earlier candle / chart-pattern test (Layer 3b, 4A, 4F, pattern atlas, candles-when-needed, engulfing) scored DIRECTION over a fixed
time (1-6 candles, 15 / 60 min, to the close). Only the Crabel opening-range breakout and the round-3 setups (Williams, Raschke, Carter,
Fisher) had stops. Never tested: the books' own trade plan = enter on confirmation, stop where the pattern is proven wrong, target at the
next structure level, skip when the stop is too far. Also never applied: Nison's trend gate (new positions only WITH the major trend;
a bearish candle in a bull market means "sell longs", not "go short", pp. 32, 268). All past tests traded both directions.

## What the research found (two reports, 26 Nov 2026)
- **Our books** (Nison via the candlestick skill references with page cites; Bulkowski chart + candle encyclopedias; Crabel, Coulling,
  Weis, Grimes extracts in `research\books\` and `research\books2\`): complete plans (entry + stop + target) exist for spring / upthrust,
  box breakouts, ascending / descending triangles, flags, double bottoms / tops, head-and-shoulders and the change-of-polarity retest.
  Nison candles give entry + stop only: "candles give no price target" (pp. 10, 182, 249), the target comes from Western structure.
- **Outside evidence** (web; academic and practitioner):
  - No independent study shows classic candle / chart patterns traded with stops and targets making money after costs on liquid
    US indices out of sample (Marshall, Young & Rose 2006; Duvinage et al. 2013 intraday DJIA; Marshall, Cahan & Cahan 2008 on SPY
    5-minute; Bajgrowicz & Scaillet 2012). One positive DJIA result (Lu, Chen & Hsu 2015) depends on an averaging exit.
  - **A stop / target bracket alone creates no edge**: on prices without drift any bracket has about zero expectancy minus costs,
    whatever the reward:risk; only the hit rate changes. Bulkowski's own inside-day bracket on ETFs did WORSE than a random entry with
    the same bracket. An independent replication of the published opening-range breakout on SPX: +0.12R before costs, -0.08R after,
    no better than random direction.
  - Context measured to help: trend alignment, location at a level, prior-day NR4 / NR7, relative volume. Pattern edges shrank by
    decade (Bulkowski) and the first-half-hour effect weakened after 2013.
  - Already tested here: the noise-band intraday momentum rule (playbook H1, 24 Nov: +5.1% a year in shares, FAIL on years).
- **Honest prior:** the outside evidence points to "no edge"; this test is worth doing because the books' own plan was never tested
  here, not because a pass is likely.

## The fixed list (10 setups; nothing added after results)
SPY, own 1-minute bars aggregated to each timeframe, regular hours; daily bars for daily setups. Trend gate on every setup: LONG only when
SPY's adjusted close is above its 200-day average; SHORT only below it (Nison pp. 32, 268; Weis: springs in uptrends, upthrusts in downtrends).

| # | Setup | TF | Entry | Stop | Target | Source |
|---|---|---|---|---|---|---|
| P1 | Spring (long) / upthrust (short) at horizontal support / resistance (prior-day low / high, 20-bar range low / high) | 30m, 1h, daily | close back inside the range within 3 bars of the probe | beyond the probe extreme, on a close; variant: Crabel 1 tick beyond the probe bar's mid-range | pre-spring swing high (T1) and range top (T2); half off at T1 | Nison pp. 200-205, Weis, Crabel, Grimes |
| P2 | Flag / pennant (both ways) | 15m, 1h | close beyond the flag boundary in the pole's direction | flag low (high) | pole length from the flag bottom (Nison, conservative) | Nison pp. 255-259, Bulkowski |
| P3 | Rectangle (box) breakout | 15m, 1h, daily | close outside the box | A: box midpoint, B: far edge (Bulkowski's stop table as an A/B) | box height from the breakout; a close back inside voids it | Nison pp. 250-255, Bulkowski, Coulling |
| P4 | Ascending / descending triangle breakout (incl. descending breaking up) | 1h, daily | close beyond the boundary | opposite trendline at the breakout bar | widest height from the breakout | Nison pp. 260-261, Bulkowski |
| P5 | Double bottom / top, confirmed | 1h, daily | close beyond the centre peak / trough | below the right low (above the right high) | bottoms: full height; tops: half height | Bulkowski |
| P6 | Change of polarity: level tested >= 2 times, broken, retested from the other side WITH a hammer or engulfing at it | 15m, 1h, daily | candle close | close beyond the candle's low (high) | next level beyond | Nison pp. 206-211 (his worked example), Weis, Grimes |
| P7 | Hammer / bullish engulfing / morning star AT support after a decline (longs only, trend gate) | 15m, 1h, daily | close of the pattern (hammer: no confirmation, p. 34); engulfing / star: next open | close below the pattern low | next resistance level | Nison pp. 34, 43-44, 67-70, 188 |
| P8 | Rising window as support (daily) | daily | dip into the window, bullish close inside it | close below the window bottom | prior swing high | Nison pp. 127-131 (Bulkowski says windows hold only 16-33%: settles the disagreement) |
| P9 | Opening-range breakout after an NR4 / NR7 / inside day, Crabel's own management | 1m-5m | stop order at open +/- 1.0 x Stretch | getaway clock: profit within 10 min else out; then stop at the open | the close; hold 2-5 days only if a large profit at the close and the next day confirms | Crabel 4.36-4.38 (earlier test used only an opposite-level stop) |
| P10 | Busted breakout: a box / triangle break that fails and closes beyond the OPPOSITE boundary | 1h, daily | that close | beyond the failed breakout's extreme | 1R partial, rest at the opposite pattern target | Bulkowski 4B.35, Grimes |

Left out (the books rate them as warnings only, or Bulkowski's data shows them random or reversed): harami, tweezers, lone doji, hanging man,
shooting star alone, three methods, symmetrical triangle, measured move. Head-and-shoulders: too rare on SPY 15m-daily (identification test).

## Fixed operational defaults (not from the books; labelled as ours)
- Levels: the Layer 2 set (prior-day high / low / close, opening range, weekly high / low, swing levels of the same and higher timeframe).
- "Close" basis for every stop and every invalidation (Nison p. 9); the order fills at the next bar's open, so a gap past the stop costs.
- Stop buffer 0.05 x ATR(14) of that timeframe beyond the structural level.
- **R:R gate (Nison pp. 188, 243, 268):** skip if the target is less than 1.5 x the stop distance away.
- Time stop: 10 bars of the timeframe (Bulkowski 6-10 bars); intraday setups always flat by 15:55.
- One position per setup at a time. Cost 1 bp a round trip (0.01%), plus the gap-past-the-stop loss above.

## How it is scored (the control the outside research says is essential)
- Result per trade in R (risk units: +2R = target at twice the stop distance, -1R = stopped) AND in % of SPY.
- **Random control:** for every real trade, 200 random entries on the same timeframe, the same direction, the same time of day, the same
  trend state, with the SAME stop and target distances (in ATR units). The setup must beat its own random control, not zero, since
  SPY's upward drift makes random long brackets profit.
- **Pass, per setup:** mean R after costs > 0, AND above the random control's 95th percentile, in BOTH 2016-19 (find) and 2020-23
  (confirm), with >= 30 trades in each. 2024-25 reported (looked at before in other tests); Nov 2025 - Nov 2026 is used.
- **Multiple-testing check:** 10 setups x their timeframes are counted; the confirm-period result must also hold at 5% / N.
- **Money check:** a pass in shares is only an option trade if the average target move is >= about 1% of SPY (an option costs about
  0.4-0.9% of SPY to break even). Below that it stays a shares-only result.
- Anything that passes goes to forward paper; no real money from this test.

**Trial ledger:** +10 setups (counted as setup x timeframe when the tests run). No result exists yet.

## Amendment 1 - exact definitions for the code (filed 2026-11-26 23:06 AEST, clock-read, BEFORE any result; owner "Yes" to step 2)
Data: train2 `~/mm/in/lockbox_build/base/<year>.parquet` (SPY 1-minute RTH bars, B_open..B_volume), 2016-01-04 .. 2025-10-31; 15m / 30m / 1h
bars built from 09:30 (the last 1h bar is 15:30-16:00); daily bars from the minutes. 200-day gate on the dividend-adjusted daily close
(`~/fwdD/data/SPY_daily_current.csv` + dividends), state of the PREVIOUS close for intraday bars, of the same close for daily signals.
ATR = 14-bar average true range of the timeframe. Swing high / low = 3-bar pivot (higher / lower than 3 bars each side), usable 3 bars later.
Shapes: hammer = lower shadow >= 2 x body and upper shadow <= 25% of range (shooting star mirrored); engulfing = opposite-colour 2nd body
covering the 1st body and larger; morning star = long black (body >= 0.5 ATR), small middle body (<= 0.3 x the first) not above the first
close, white 3rd closing above the first body's midpoint (evening star mirrored). "After a decline" = close before the pattern below the
close 5 bars earlier.
Levels: intraday = prior-day high / low / close, prior-week high / low, opening range (first 30 min) high / low once complete, swing highs /
lows of the same timeframe in the last 100 bars; daily = daily swings in the last 250 bars + prior-week high / low. "At" = within 0.25 ATR.
- P1: support = the 20-bar range low ending 4 bars back (and prior-day low intraday); probe low below it by <= 1 ATR; signal = first close
  back above it within 3 bars of the probe. Stop A = probe low, B = probe bar mid-range. T1 = highest high of the 5 bars before the probe,
  T2 = the 20-bar range high; half the trade at each (T1 dropped if not above entry). Upthrust mirrored.
- P2: flag = 3-12 bars with range <= half the pole and its high not above the pole top; pole = highest high of the 3 bars before the flag
  minus the lowest low of the 5 bars before those, >= 3 ATR. Signal = close above the flag high. Mirrored down.
- P3: box = the 20 bars before the signal, height <= 4 ATR, >= 2 bars with highs within 0.2 ATR of the top and >= 2 with lows within 0.2 ATR
  of the bottom, first and last close within half the height. Signal = close above the top (below the bottom).
- P4: ascending = 20 bars, >= 2 highs within 0.2 ATR of the top, rising lows (lows' regression slope > 0 and second-half low > first-half low),
  signal close above the top; stop = lowest low of the last 5 bars; target = top + (top - first-half low). Descending mirrored (short); the
  descending-breaks-UP case: close above the highest high of the last 5 bars and above the highs' regression line, stop = lowest low of the
  last 5 bars, target = entry + the widest height.
- P5: two confirmed swing lows 5-40 bars apart within 0.5 ATR, centre peak >= 2 ATR above the higher low, a higher high in the 15 bars before
  the first low; signal = close above the peak within 15 bars after the second low. Stop = right low; target = peak + height (tops:
  half height, short).
- P6: >= 2 swing highs within 0.25 ATR in the last 100 bars = level; a close > level + 0.25 ATR = break; within 20 bars a bar trades back to
  within 0.25 ATR of the level, closes above it and is a hammer or bullish engulfing. Stop = candle low; target = next level above. Mirrored.
- P7: hammer / bullish engulfing / morning star, after a decline, pattern low at a level; stop = pattern low; target = next level above entry
  (> 0.1 ATR above). Longs only.
- P8: daily window (low > prior high); within 20 days the first day that trades into the window, closes at or above its bottom and closes
  above its open. Stop = window bottom; target = highest high since the window.
- P9: prior day NR4, NR7 or inside day. Stretch = 10-day average of min(high - open, open - low). Buy stop open + Stretch / sell stop open -
  Stretch from 09:31 (first triggered, gated by the 200-day state). Out at the 10th minute's close if never in profit by then; after that
  the stop is the day's open; exit at the close. Longs whose close profit is >= 2 x Stretch are held to the first daily close below the
  prior close (max 5 days).
- P10: a P3 box broken (close beyond one edge), at most 0.5 x height further, then within 10 bars a close beyond the OPPOSITE edge = signal
  the other way. Stop = the failed breakout's extreme; half at 1R, half at the opposite box target (edge -/+ height).
Fills: entry at the next bar's open; target = a limit (filled at the target, or at the open if the bar opens beyond it); stop = a CLOSE
beyond it, filled at the next bar's open (intraday: that close if it is the day's last bar); a bar that both touches the target and closes
beyond the stop counts as stopped. Intraday trades end at the day's last close. Daily trades: time stop at the 10th close.
Random control: 200 draws per real trade from bars of the same timeframe, same bar of the day, same trend state, same direction, with the
real trade's stop and target distances in ATR units and the same fill rules (P9: same entry minute on random days of the same trend state).
Pass: as above; p for the 5% / N check from a normal approximation to the 200 control means. N = number of setup x timeframe x stop lines.

## Amendment 2 (filed 2026-11-26 23:10 AEST, clock-read, after a 2016-only smoke run that checked the code; before the full run)
The smoke run (2016 only, output train2 `~/pat/smoke`, not a result) showed two mechanical faults:
1. A stop a few cents from the entry makes R explode (one line -24R). New rule: skip a trade whose stop distance is < 0.25 x ATR.
2. The 1.5 R:R gate removes the books' own plans P3B (box, stop at the far edge, target = box height) and P5 (double bottom / top,
   stop at the right low / high, target = height or half height) by construction, since their target is about one stop distance away.
   These lines run WITHOUT the R:R gate (all other lines keep it). N counts every line as before.
No other change. 2016 is part of the find period; the smoke run saw 2016 counts and means, which is disclosed here.

## RESULT (read 2026-11-26 23:12 AEST, clock-read; `patterns_as_trades_v1.py` on train2 `~/pat/full`, copy `patterns_as_trades_out_v1`): 0 OF 30 LINES PASS
- No line has mean R > 0 AND above its random control's 95th percentile in both 2016-19 and 2020-23 with >= 30 trades. N = 30, z needed 2.94.
- Pooled, all 29 bar-pattern lines 2016-23: 4,571 trades, 48.6% winners, mean -0.075R (-0.02% of SPY a trade) against -0.042R for random
  entries with the same stops and targets: the patterns did slightly WORSE than random entries.
- Largest lines: spring / upthrust 30m (1,023 trades, -0.08R both periods), 1h (662, -0.06 / -0.10R); flags 15m (502, -0.05 / -0.14R);
  ascending triangle 1h (247, -0.05 / -0.06R); hammer / engulfing / star at support 15m (186, -0.23 / -0.28R).
- Near misses, none repeating in both periods: box far-edge stop 1h (2020-23 +0.14R, z 2.4, but 20 trades and z 0.4 in 2016-19);
  Crabel ORB with his management (2020-23 +0.31R, z 1.5; 2016-19 -0.06R); hammer / engulfing at support 1h (2016-19 +0.55R on 21 trades,
  2020-23 -0.31R).
- Daily-chart lines (targets 1-8% of SPY, the only ones big enough for options) are all too rare (1-41 trades a period) and none beats
  its control; the daily spring / upthrust lost about 1% of SPY a trade.
- Reading: traded the books' way (confirmation, structural stop, target at the next level, trend gate, R:R gate), the patterns do not
  beat random entries on SPY 2016-23. This matches the outside studies. Nothing goes to forward paper. Chart-pattern rules are closed as a
  stand-alone edge; patterns stay in use only as filters on dip-buy (v1.1 / v1.2), where they did help.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
