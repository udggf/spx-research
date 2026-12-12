# PREREG 2026-12-12 (~05:40 UTC) - v1.3 dip rule, Up vs Down bets (owner: "losing bets are all down bets ... Test Up vs Down") - measurement, v1
Live: Down 8 filled, 3 won; Up 6 filled, 5 won (3 of the 5 Down losses in the 13:15 window). Prompted by the live record.
Check: dip-rule fills (PMData spent, Zenodo OOS, 11 Dec OOS) split by side: n, won, mean price, won - price (pts), c/share; also the share of all windows that ended Up per set (market drift).
Reading: "Down is worse" only if Down's (won - price) is below Up's by >= 5 pts on BOTH out-of-sample sets AND pooled. Otherwise no side effect. No bot change from this.

## RESULT (12 Dec ~05:41 UTC): no side effect - Down was slightly BETTER than Up in every set
| set | Down: n, won vs price, c/share | Up: n, won vs price, c/share | windows ended Up |
|---|---|---|---|
| 11 Dec (OOS) | 17, 82.4% vs 0.650 (+17.4 pts), +16.9c | 32, 75.0% vs 0.648 (+10.2), +9.8c | 57.0% |
| Zenodo (OOS) | 25, 72.0% vs 0.672 (+4.8), +4.3c | 10, 70.0% vs 0.673 (+2.7), +2.1c | 39.0% |
| PMData (spent) | 331, 70.4% vs 0.670 (+3.4), +2.9c | 290, 68.3% vs 0.655 (+2.7), +2.2c | 47.9% |
| pooled | 373, 71.0% vs 0.669 (+4.2), +3.65c | 332, 69.0% vs 0.655 (+3.5), +2.96c | |
Live today: Down 8 filled / 3 won (3 of the 5 Down losses in one window, 13:15), Up 6 / 5. Read as the day's market path, not a Down weakness of the rule.
