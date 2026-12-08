# NOTE: overnight weight on REAL recorded books, 15 Nov - 1 Dec 2026 (independent agent for Claude, 8 Dec; owner "Try all", review item 3)

- Simulator built from the bot's own decision functions, model distributions from the serve log, prices from the separate
  recorder's books 30 s after each real decision time; graded on Polymarket's own results.
- Validation: reproduces 100% of v2s's (12) and a35's (113) actual overnight paper trades; 92-93% of simulated trades are real
  ones; entry asks identical; a35's real overnight P&L +122 vs simulated +131.
- Found on the way: v2s runs at overnight weight **0.15**, not 0.20, since 14 Nov (`V2_STAGE_WEIGHTS=A=0.15,...`), and the
  weather book recorder stopped at the VPS reboot of 2 Dec 11:00 UTC (no books after that).

| Weight | Trades | Staked | Won | Wins / implied | P&L at ask | After 1c + 2% fee | Without biggest win | vs 0.20 (by-day t) |
|---|---|---|---|---|---|---|---|---|
| 0.15 | 13 | 77 | 31% | 4 / 3.8 | +4 | +0 | -27 | -5 (t -0.09) |
| 0.20 | 48 | 258 | 29% | 14 / 13.2 | +23 | +6 | -53 | - |
| **0.35** | 122 | 877 | 31% | 38 / 34.8 | +131 | **+79** | **+22** | +73 (t +0.52) |
| 0.50 | 154 | 1,219 | 32% | 49 / 46.0 | +16 | -50 | -103 | -56 (t -0.44) |

Rough resting-bid approximation (fill if a later recorded ask is at or below the bid within 60 min, 2% fee): 0.15 -20,
0.20 -37, **0.35 +144 (t +1.82 vs 0.20)**, 0.50 -9.

Reading: 0.35 is the only weight positive after costs and it keeps +22 without its biggest win, but 17 days give t 0.52: not
evidence. 0.50 is too high. Consistent with the replay (0.35 best by Sharpe, resting bids best at 0.35). Results files on the
VPS: /tmp/cl_stA/RESULT_stageA_weight_summary.csv, RESULT_stageA_weight_trades.csv.
