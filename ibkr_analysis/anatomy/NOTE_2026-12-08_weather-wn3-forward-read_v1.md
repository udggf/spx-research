# NOTE: the overdue WeatherNext 3 forward checks, read 8 Dec 2026 (Claude, owner: "if lack precision we use weathernext3")

The weather project pre-registered three WN3 forward checks for a 28 Nov - 5 Dec review that never ran. Their rules were fixed in
the weather project (`docs/decisions/PREREG_2026-11-16_wn3-forward-check.md`, its addendum, `PREREG_2026-11-19_wn3-forward-money-score.md`);
read here unchanged on the logs the laptop task kept writing (`polymarket-weather-bot/reports/hipw3f_forward.csv`,
`v2wn3_forward.csv`, 15 Nov - 7 Dec, 22 days). Script: `weather_wn3_forward_read_v1.py` (train ~/wn3read).

## 1. HI+P+W3f vs HI+P at 14:00 (the judged check): NOT confirmed
| Cut | Rows / days | Delta log loss | P(no gain) | Brier W3f vs HI+P | Top-1 |
|---|---|---|---|---|---|
| 14:00 (judged) | 157 / 22 | -0.011 | 0.18 (bar < 0.10) | 0.127 vs 0.140 | 79.6% vs 77.1% |
| 11:00 (reported) | 162 / 22 | -0.025 | 0.08 | 0.062 vs 0.074 | 59.3% vs 58.0% |
Right direction on every measure, not strong enough at 14:00 over 22 days.

## 2. v2 + WN3 vs v2 at the morning cuts (descriptive addendum): clearly better probabilities, same forecast high
| Cut | Log loss v2 -> v2+WN3 | P(no gain) | Top-1 | Mean error of the forecast high |
|---|---|---|---|---|
| 01:10 | 1.328 -> 1.253 | 0.000 | 49% -> 49% | 1.20 -> 1.17 |
| 04:10 | 1.314 -> 1.216 | 0.000 | 49% -> 55% | 1.20 -> 1.16 |
| 06:10 | 1.317 -> 1.225 | 0.000 | 49% -> 50% | 1.20 -> 1.19 |
| 08:10 | 1.332 -> 1.249 | 0.000 | 52% -> 52% | 1.20 -> 1.20 |
(error in each station's own unit, °C or °F.) WN3 makes the bucket probabilities better shaped; it barely moves the forecast
high itself. Better at 7 of 9 stations; worse at KDAL and KLGA.

## 3. Money score: see the RESULT below (books from the separate recorder, `weather_wn3_money_v1.py` on the VPS).

## RESULT 3, money score (8 Dec 2026, `weather_wn3_money_v1.py` on the VPS, books from the recorder): NO INFORMATION
- 584 of 664 forward rows had a recorded book at the cut. The registered rule (log-odds blend toward the mid at weight 0.20,
  buy where decision - ask >= 3c, ask 5-75c) almost never fires: at 01:10 (primary) arm A 1 trade, arm B 2 trades; 04:10 4 / 5;
  06:10 3 / 3; 08:10 0 / 1. Totals B - A +$9 / +$9 / 0 / -1, nothing to judge on.
- So WN3's better probabilities (part 2) are untested for money on real books; with this rule they would hardly change any trade.
