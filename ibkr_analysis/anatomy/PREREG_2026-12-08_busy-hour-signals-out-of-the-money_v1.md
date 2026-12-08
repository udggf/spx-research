# Plan: the filed busy-hour buy and RSI-down signals priced as out-of-the-money options (v1), written 17:14 AEST 8 Dec 2026 before any number

Owner, 8 Dec: "I need out of money as well". Label: IDEA, seen data (every signal here has been priced in the money already; the buy side also at the money). A description, not a pass / fail of either lead, and no forward record follows from it alone.
Not a repeat: the 6 Dec lottery result priced 1-5 cent tickets with no signal (-52% to -58%); the push carrier's strike rescue was another signal. These two signal lists have never been priced out of the money.

- Signals: the 327 filed 1-point busy-hour buys (`hbq_trades_v1.csv` SPY 2017-23, `hbs_trades_v1.csv` SPX 2022-25) as calls; the filed RSI-down signals (`rdp_trades_v1.csv`) as puts. No new signal, no kept-back day.
- Strikes: the filed in-the-money strike (parity check against the filed result, must be exact), at the money, and 1, 2, 3 steps out (SPY $1 a step; SPX the listed strike nearest 0.25% a step). Entry at the first valid ask in minutes t+1..t+3, exit at the bid 60 minutes later, missing or empty bid = $0, commission in: the filed method unchanged.
- Shown per strike and side: priced count, mean % a trade, win %, median, day-unit score, the four periods, share of trades that at least doubled / made 5x, median ask.
- Reading rule: a step out "CARRIES" only if its mean is above the in-the-money mean, its score is not lower, and it is positive in at least 3 of 4 periods with 10+ trades; otherwise "NO BETTER". The historical SPY files hold only a few strikes each side, so missing strikes are counted and shown, not filled.
- One run, `bho_train2_v1.py`, result `bho_result_v1.json`.
