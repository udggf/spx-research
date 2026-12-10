# PREREG: two roan-maverick repositories, their fixed strategies traded as written (v1)

Written 8 Dec 2026 23:43 AEST, before any number, under `BRIEF_github-repo-assessment_v1.md`. Label: IDEA / SCREEN on seen years.
Sources read as text, not run; both MIT. Not covered before (the cycle log has only the same author's Order-Flow-Board, a live screen).

## Step 1, repository A: github.com/roan-maverick/ai-trading-strategy-agents
An LLM "swarm" that writes strategies in a small rule language, backtests them (next-open fills, 5 + 5 bps a side) and keeps those that
pass a 7-test gate. The machine itself is NEITHER (any strategy it finds is a product of searching many rules; its gate is its own). It
ships three fixed STRATEGIES (`examples/strategies/rsi_dip.json`), tested here with its own indicator code (`dsl/indicators.py`) and fill
rules (`backtest/engine.py`): signal at a bar's close, fill at the next bar's open; stop checked against the bar's low / high (a gap fills at
the open); an exit signal at a close exits at the next open; an opposite entry flips.
- A1 RSI(2) dip-buy in an uptrend: long when Wilder RSI(2) < 10 and close > SMA(200); exit RSI(2) > 70; 8% stop.
- A2 fair-value fade: z = (close - rolling 60-bar regression fair value) / 60-bar std of that residual; long z < -2, exit z > 0; short z > 2,
  exit z < 0; at most 30 bars held.
- A3 Donchian 55/20 with trend filter: long when close > previous bar's 55-bar high and ADX(14) > 20; exit close < previous bar's 20-bar low.
Bar sizes: daily (its default, held across days) and 60 / 15 minutes in both forms (as designed across days; same-day: no entry after
15:30, flat at the close). A2 long and short apart.

## Step 1, repository B: github.com/roan-maverick/tradingview-indicator-for-ai-agents ("AI Agent Lens", Pine v6)
A TradingView indicator that sends one JSON packet per closed bar to an AI agent. It holds one STRATEGY of its own: long and short
confluence scores (0-100: EMA 20/50/200 trend, RSI 14 + MACD histogram momentum, DMI/ADX 14 strength, bar direction x relative volume, and
the previous completed 4-hour bar's close vs its EMA 50). A LONG setup fires when the long score crosses up through 70, the regime is not
TREND_DOWN (close < EMA 200, EMA 200 falling over 5 bars, ADX >= 20) and not HIGH_VOLATILITY (ATR 14 at or above the 90th percentile of its
last 100 values); SHORT the mirror. Entry at the signal bar's close; stop 1.5 x ATR 14; target 2 = 3R (target 1 at 1.5R is a label only,
nothing is sold); the stop is checked first; an opposite setup closes and reverses; no time exit. The higher-timeframe and previous-day
values use the [1] + lookahead_on pattern (no leak); swing pivots are not in the score. Re-coded on closed bars; the stop / target fill at
the level, or at the bar's open if the bar opens beyond it.
Bar sizes: 5, 15, 60 minutes, both forms; daily (the 4-hour factor is then neutral, 10 points each, as the source does). Long and short apart.
The rest of the packet (candle anatomy, regime, levels) is NEITHER: the agent prompt decides from it, with no fixed rule.

## Trade, fixed (brief step 2a)
SPY, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025, holdout guard on, regular session; indicators run on the continuous 2016-10 .. 2020-12
series and on the 2022-01 .. 2025-11 series (2021 is never opened), so slow indicators (SMA 200, EMA 200) warm up inside the data; a
trade belongs to the period of its entry day. Cents per US$680 share, 9c cost a trade. A long held across days must beat simply holding
SPY for the same bars (excess over the period's mean bar return x bars held, reported).

## Reading: A 4 x 5 = 20 cells, B 2 x 7 = 14 cells, 34 tries
PASS: 60+ trades, after cost above zero in each period, day-unit score (svs8 H.score, entry day) 2.5+. LEAN: each period above zero,
score 1.5+. TOO FEW under 60. Checks before the real run: signals on the first two thirds of the bars equal the full run's; both engines
on driftless synthetic bars average zero.

## Expected, written first
A1 on daily is the known short-term dip-buy: positive, but in our records the daily dip-buy is mostly 2020 and close to holding; on 15 /
60 minutes RSI(2) fires too often and drowns in cost. A2 fading 2 sigma: loses or about zero, as every fade today. A3: few daily trades,
about holding. B: a 70-point "everything agrees" score fires after the move, like every close-beyond rule tonight: about zero before cost,
negative after; shorts lose. Expect 0 PASS, at most one LEAN (A1 daily).

## Files
`rm_train2_v1.py` (one run; refuses if `rm_result_v1.json` exists; result read-only).

## RESULT (8 Dec 2026, one run): 1 PASS, 2 LEAN, 25 NO, 3 TOO FEW (+ 3 cells under 20 trades)
- Checks: driftless engines +2.3c (se 6.5): unbiased; look-ahead cut: identical for every signal.
- **PASS: B "AI Agent Lens" LONG, 60-minute, as designed (held across days): 322 trades, +129c before / +120c after cost (+0.177% a
  trade), 33% right (3R target, 1.5 ATR stop), score 2.57, periods +19 / +182 / +154c, 16.4 hourly bars held (~2.5 days); +49c a trade
  over simply holding SPY for the same bars.**
- LEAN: A3 Donchian 55/20 + ADX, 15-minute, as designed: 332 trades, +76c after (+0.112%), score 1.77, periods +90 / +138 / +37c, 51 bars
  held, +19.6c over holding.
- LEAN: B Lens SHORT, 60-minute, same-day: 173 trades, +94c after (+0.138%), 57% right, score 2.05, periods +181 / +159 / +41c.
- Near: A3 60m as designed +270c, score 1.97 but 2017-18 -4c; Lens long daily +406c but 51 trades and -91c against holding (it is SPY's
  rise); Lens long 15m as designed +20c, score 1.43.
- Failed as expected: A1 RSI(2) on 15 / 60 minutes (about zero or below after cost; daily only 53 trades), A2 fair-value fade (shorts
  -58c to -267c; longs about zero), every Lens 5-minute cell, Lens long same-day.
- 34 tries: one score of 2.57 is close to what the best of 34 can reach by chance, so step 2 (brief) decides: by year, a chance test
  (random entries, same year / side / bars held, 2,000 draws, p < 0.01), neighbour settings, and overlap with the RSI-down signal.
