# PREREG: a 1-minute / 5-minute scorecard on the crypto trades, built like the SPY hourly card (8 Dec 2026, ~10:45 AEST, Claude) - written before any data is read

**Owner, 8 Dec:** "1m 5m as part of scorecard backtest scorecard idea it worked in spx spy". The SPY hourly card (`HANDOVER_2026-12-07_hourly-card-step4_v1.md`):
votes read from the market's own bars (RSI turn, Bollinger turn, contraction breakout, solid candle, hourly turn, heavy volume), added with fixed points.

## What is known before the test
- The live pilot's M2 model is already a scorecard blend; its inputs include 1-, 5-, 15- and 60-minute moves, RSI and volume ratios (as numbers,
  not as the card's turn / band / breakout votes). The 574 trades (16 Nov - 4 Dec): HOLD +76.2, Sharpe 12.0, worst day -13.4, drop 18.5.
- None of the votes below has been computed on crypto before.

## Data
- Binance 1-second files on train2 (`~/mm/crypto1s/{coin}/{day}.parquet`: ts, high, low, volume; price = (high + low) / 2). Bars are aligned to END
  at the decision time (5 s before each window opens), so every vote uses only seconds before the decision.
- Label for building the points: the new rule's result by our proxy (average price of the window's last 60 s >= average of its first 60 s), which
  agreed with the official result in 933 of 936 markets.
- Build: BTC and ETH, every 15-minute window of 2025 (points fitted here). Check: BTC and ETH, Jan - Oct 2026 (not fitted). Not used: 2021 - 2022
  (reserved), 2024 (sealed), Nov - Dec 2026 except the 574 trades.

## The votes (each +1 Up, -1 Down, 0 none), fixed now
1. RSI turn (5-minute bars, RSI 14): the previous bar's RSI below 30 and this bar's higher: +1; above 70 and lower: -1.
2. Bollinger turn (5-minute bars, 20 bars, 2 standard deviations): the previous close outside the band and this close back inside: +1 from below, -1 from above.
3. Contraction breakout: the last 60 minutes' range in the lowest fifth of the coin's 60-minute ranges over the previous 24 hours, and the last
   5-minute close above the high of the 55 minutes before it: +1; below their low: -1.
4. Solid 5-minute candle: body at least 70% of the bar's range: the body's sign.
5. Hour turn: the last 60 minutes moved the opposite way to the 60 minutes before: the last 60 minutes' sign.
6. Heavy volume: the last 5-minute bar's volume at least twice the average of the 12 before it: the bar's sign.
7. 1-minute run: the last three 1-minute bars all moved the same way: that way.

## Points and score
- Points = a logistic regression of the label on the seven votes, fitted on the build year, rounded to 0.1 (as the SPY card's fixed points).
- Score S = sum of points x votes. For a trade, s = S if it bought Up, -S if Down. T = the 80th percentile of |S| over build windows with S != 0.
- Reported first: the card's hit rate on the check months (Jan - Oct 2026) when |S| >= T, and the share of windows it acts on. If that hit rate is
  at or below 50.5%, the card is recorded as having no direction information, and C1 / C2 are still scored and reported.

## Rules on the 574 trades
- C1: skip a trade when the card disagrees strongly (s <= -T).
- C2: stake 1.5 when the card agrees strongly (s >= T), 0.5 when it disagrees strongly, else 1; rescaled to an average stake of 1.

## Reading
- C1 by the loss-cut bar used today: Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; worst drop no larger; better in two of three
  weeks; beats 95% of 2,000 random skips of the same size. C2: Sharpe at least 1.0 above HOLD's at equal average stake, total at least 90%, two of
  three weeks. A pass goes to the 14 Dec forward read; nothing in the pilot changes without the owner.

## Expected, written first
- The 15-minute direction is hard to call; the card's check-month hit rate 50 - 52%. The models already hold most of what the votes say. Chance C1 or
  C2 passes ~10%.

## RESULT (8 Dec 2026, ~11:15 AEST): C1 and C2 do NOT qualify - but the card itself calls direction on unseen months (56% where it acts)
`crypto_1m5m_scorecard_v1.py` (train2; output `research/card_1m5m_v1.out`). Build 70,080 BTC + ETH windows (2025), check 10,176 (Jan - Oct 2026).
- Points (rounded to 0.1): RSI turn +0.1, Bollinger turn +0.1, contraction breakout -0.1, solid 5-minute candle -0.1, hour turn 0.0, heavy volume -0.2,
  1-minute run 0.0. A REVERSAL card: it leans against a heavy or solid last 5 minutes and with RSI / band turns. T = 0.20.
- **Direction, check months (never fitted): acts on 10.2% of windows, right 56.2% (1,035 windows; about 4 standard errors above 50%).** Build: 9.6%,
  55.0%. All non-zero scores: 52.6% / 52.7%.
- On the 574 trades: card strongly agrees 69 (won 67%, +27.3% a trade), strongly disagrees 12 (won 83%, +56.2%), neither 493 (58%, +10.3%).
- C1 (skip strong disagreement): +69.5 (91%), Sharpe 10.7, drop 19.4, 0/3 weeks, 2% of random: no. The 12 it would skip won 10.
- C2 (stake 1.5 / 0.5): +78.4 (103%), Sharpe 12.5, worst day -13.1, drop 18.1, better in 3/3 weeks: misses the Sharpe bar (+0.5 against +1.0): no.
- Against what was written first: C1 / C2 as expected; the card's own hit rate (56%) is above the 50 - 52% written first.
- Reading: the card says something about direction that holds on unseen months, but on our trades it mostly agrees with what the models already
  buy. **Next (new prereg before any price is read):** the card as its OWN trade source - buy its side at the recorded ask when it acts, on the
  windows where our models do not trade - if recorded asks exist for those windows.

## ERRATUM AND RERUN (8 Dec 2026, ~16:55 AEST): the label was wrong; the corrected card is weaker
The RESULT above used the 60 s AFTER the open as the start average; Chainlink's twap60 at t0 is the 60 s BEFORE it. Rerun with that fix only:
`crypto_1m5m_scorecard_v2.py` (output `research/card_1m5m_v2.out`).
- Points: RSI turn 0.0, Bollinger turn +0.1, contraction breakout -0.1, solid 5m 0.0, hour turn 0.0, heavy volume -0.1, 1-minute run +0.1; T = 0.10.
- Check months: acts on 30.9% of windows, right 54.4% (3,147). (The wrong-label run's 56.2% on 10% does not stand.)
- On the 574 trades: agrees 112 (won 57%, +7.4%), disagrees 78 (65%, +27.8%), neither 384 (59%, +12.1%). C1 +54.6 (72%), Sharpe 9.8: no. C2 +67.5
  (89%), 10.6: no.

## ERRATUM 2 (8 Dec 2026, ~19:15 AEST, from the independent review of M3): the "check months Jan - Oct 2026" were 1 Jan - 26 Feb 2026 only
No 1-second files exist on train2 for Mar - Oct 2026 and the builder skipped missing months silently, so every "check" figure in this file comes from
about 53 days (Jan - Feb 2026), with a 9-month gap to the trading period. The figures stand for those days; they are a smaller check than stated.
