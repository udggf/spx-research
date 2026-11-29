# Does classic TA work better at some times? (plan fixed before results)

Filed 2026-11-26 16:18 AEST (clock-read: 06:17 UTC), BEFORE any result. Owner, 26 Nov 2026: "what about the ta do they work better
during sometimes?" Research, not advice. Same select-then-hold design and placebo as the pattern atlas.

## Indicators (computed here from SPY 1-minute closes, regular hours, bars continuous across days, completed bars only)
On 5m, 15m and 1h bars: RSI(14), RSI(2), MACD histogram (12, 26, 9) in bp of price, stochastic %K(14), Bollinger %B (20, 2) and band
width, CCI(20), rate of change (10 bars), distance from EMA 8 / 20 / 60 / 120 / 250 (bp), EMA stack score (+1 for each of the four
neighbouring pairs in up order, -1 in down order). Daily (previous completed days): RSI(14), RSI(2), Bollinger %B (20, 2), distance from
EMA 20 / 50 / 200, rate of change (10 days). 49 indicators.

## "Times" (conditions, fixed)
- clock: 10:00-10:55, 11:00-12:25, 12:30-13:55, 14:00-15:00 New York;
- weekday: Monday .. Friday;
- VIX at the previous close: < 15, 15-20, 20-25, >= 25;
- month timing: options-expiry week (the week of the third Friday), first 3 trading days of the month, last 3, other days;
- and "all moments" as the comparison.
18 conditions x 49 indicators x 3 horizons (next 15 min, 60 min, to 15:55) = 2,646 cells.

## Reading rule (fixed now)
Score = AUC of "higher indicator value -> SPY up" within the condition. A cell is **selected** if it has >= 30 days in 2016-19 and
|AUC - 0.5| >= 0.02 there (direction set by that sign); it **holds** if it has >= 30 days in each later period and stays on the same side
by >= 0.01 in BOTH 2020-23 and 2024-25. **Placebo**: indicator values moved by decision slot to a random other day of the same period,
30 draws. "TA works better at some times" needs the held share among CONDITIONED cells above the placebo's 95th draw, and above the
held share of the same indicators over all moments. Lockbox build base (2016-2025-10-31); 2024-25 seen before for other questions.

---

## RESULT (26 Nov 2026 16:21 AEST, clock-read 06:21 UTC; train2 `~/mm/route4`, `ta_by_time_v1.py` -> `optB_out_v1\ta_by_time_v1.json`): PASSES THE FAMILY RULE (first today)
Conditioned cells: 603 checkable, **139 held in both 2020-23 and 2024-25 = 23.1%; placebo (30 draws) mean 11.1%, 95th draw 18.8%.**
All-moments cells: 7 checkable, 1 held (14.3%; placebo mean 2.1%, 95th 19.2%). So classic TA does work better at some times than by
luck, and better than over all moments. The size stays small: held cells are AUC 0.53-0.56 (a few 0.59-0.61 on 58 days in 2024-25),
far below the owner's 0.60 bar for a money test.
Where it held (checkable / held): **Friday 86 / 49**, **VIX 20-25 at the previous close 74 / 33**, Wednesday 49 / 18, 11:00-12:25 30 / 18.
Nothing held at VIX < 15 (51 / 0), Thursday (30 / 0), 10:00-10:55 (16 / 0); VIX >= 25 had too few 2024-25 days to check.
- **VIX 20-25, to 15:55:** price above its short averages / high RSI / high stochastic -> SPY more often keeps rising to the close
  (e.g. RSI14 on 15m 0.553 / 0.536 / 0.615; stochastic 15m 0.558 / 0.541 / 0.549; 86 / 267 / 58 days). = intraday momentum on
  moderately volatile days, the same side as the published finding that intraday momentum is stronger when volatility is high.
- **Friday, next 60 min:** price above its averages / EMA stack up -> more often up over the next hour (EMA120 distance 15m
  0.536 / 0.560 / 0.536; EMA stack 15m 0.547 / 0.550 / 0.529; 200 / 197 / 92 days). No known mechanism yet.
Caveats: the held cells are many versions of one or two signals (trend / momentum indicators move together); 2024-25 was seen before
for other questions; nothing here is near 0.60. Next step, if wanted: one plain rule for each of the two, pre-registered, scored
one vote a day and in bp, then a forward paper record.
