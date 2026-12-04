# Round-number touch and reject on SPY (from the Gemini reversal report, idea 8), written before any count or outcome

**Question:** when SPY reaches a $5 level (a 50-point S&P level) and closes back away from it within the same minute bar, does it keep moving away over the next 15 minutes, more than at ordinary price levels?

**Rules, fixed here (no search):**
- Data: SPY 1-minute kept days (Nov 2018 - 22 Dec 2020; 10 Jan 2022 - 19 Nov 2025), end minutes 10:00 - 15:00. Reserved dates stay closed.
- Levels: multiples of $5. Upward approach (mirrored for down): the level is the first one above the previous minute's close; the bar's high comes within 2 cents of it and at most 10 cents beyond it; the bar closes at least 2 cents below it; the highest high of the 15 minutes before was at least 0.05% below it.
- Outcome: SPY's move from 1 to 16 minutes after the bar, in the direction away from the level, in volatility units (u15), clipped at 4.
- **Control:** the same rules on 2,000 shifted level grids (the $5 levels moved by a random amount between $0.75 and $4.25, seed 20261204).
- **Pass, all of:** the mean is at least +0.15u; at most 1% of the shifted grids have a mean as high; the mean is positive in both eras; at least 200 events.
- Expected: fail. The report takes the effect from currency order books, not from SPY. A pass only starts an option-cost test; it is not a trade.
- One run. Code: `rn_run_train2_v1.py`.
