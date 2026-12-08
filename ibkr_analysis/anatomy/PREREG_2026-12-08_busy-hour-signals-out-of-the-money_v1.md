# Plan: the filed busy-hour buy and RSI-down signals priced as out-of-the-money options (v1), written 17:14 AEST 8 Dec 2026 before any number

Owner, 8 Dec: "I need out of money as well". Label: IDEA, seen data (every signal here has been priced in the money already; the buy side also at the money). A description, not a pass / fail of either lead, and no forward record follows from it alone.
Not a repeat: the 6 Dec lottery result priced 1-5 cent tickets with no signal (-52% to -58%); the push carrier's strike rescue was another signal. These two signal lists have never been priced out of the money.

- Signals: the 327 filed 1-point busy-hour buys (`hbq_trades_v1.csv` SPY 2017-23, `hbs_trades_v1.csv` SPX 2022-25) as calls; the filed RSI-down signals (`rdp_trades_v1.csv`) as puts. No new signal, no kept-back day.
- Strikes: the filed in-the-money strike (parity check against the filed result, must be exact), at the money, and 1, 2, 3 steps out (SPY $1 a step; SPX the listed strike nearest 0.25% a step). Entry at the first valid ask in minutes t+1..t+3, exit at the bid 60 minutes later, missing or empty bid = $0, commission in: the filed method unchanged.
- Shown per strike and side: priced count, mean % a trade, win %, median, day-unit score, the four periods, share of trades that at least doubled / made 5x, median ask.
- Reading rule: a step out "CARRIES" only if its mean is above the in-the-money mean, its score is not lower, and it is positive in at least 3 of 4 periods with 10+ trades; otherwise "NO BETTER". The historical SPY files hold only a few strikes each side, so missing strikes are counted and shown, not filled.
- One run, `bho_train2_v1.py`, result `bho_result_v1.json`.

## RESULT, 17:14 AEST 8 Dec (`bho_result_v1.json`, one run; parity with the filed in-the-money results exact on 327 calls and 335 puts). Label stays IDEA, seen data.
Mean % a trade, score in brackets:
- Calls (busy-hour buy, 327): in the money +5.7 (2.16) | at the money +9.1 (2.20) | 1 step out +7.8 (1.51) | 2 steps +0.0 (0.01) | 3 steps -12.4 (-1.58).
- Puts (RSI-down, 335): in the money +5.9 (2.13) | at the money +8.4 (1.92) | 1 step out +7.7 (1.34) | 2 steps +3.5 (0.49) | 3 steps -4.9 (-0.58).
- By the rule: calls at the money CARRIES (higher mean, score not lower, positive in all 4 periods; note the at-the-money call figures were already on file, so this is not a new find). Every out-of-the-money step, calls and puts: NO BETTER.
- Where it won and lost: SPX signals (2022-25) made +16 to +17% as calls and +27 to +31% as puts at every step out, with the score falling as the strike moves out (calls 2.46 -> 1.05, puts 2.20 -> 1.07). SPY signals (2017-23) lost out of the money: calls +2.3 / -10.9 / -30.7%, puts +0.6 / -6.5 / -17.0% at 1 / 2 / 3 steps. 2017-18 and 2019-20 are negative at 2 and 3 steps on both sides.
- Mechanism: the signals are worth about 50-80 SPY cents an hour on average. An option 2-3 strikes out costs 36-70 cents and needs the move to arrive inside the hour; win rate drops from 51-57% to 32-38% and the median trade loses 22-39%. The mean is then carried by a few large winners (at least double in 10-12% of trades, 5x in 1-2%, best +1,500% and +2,040%), which is why the mean can stay positive while the score collapses. In 2017-20 those large hours were too rare to cover the decay; in 2022-25 they were not. Fixed costs also weigh more: 1.3c commission and a 1c spread are 5-6% of a 40c option.
- What it means for the owner's ask: out of the money does not improve either signal. If a cheaper option is wanted, at the money is the furthest step that kept its score; one step out keeps the mean with a third less score.
- Limits: seen signals; SPX and SPY cover different years, so "SPX better" cannot be told from "2022-25 better"; SPX steps are 0.25%, SPY steps $1 (0.2-0.4%).
- Next test: split the same table by year within 2022-23 where both SPY and SPX signals exist, to tell instrument from period (description, same file, no new pricing), then the power screen for "at the money instead of in the money" as a forward reading.

## Addition 1, 17:24 AEST 8 Dec, written before the split (owner: "Yeah, do it. All approved.")
Instrument or period? From `bho_trades_v1.csv` only, no new pricing: (a) per instrument and year, mean % per strike step; (b) where the same signal hour (day, minute) was priced on both SPY and SPX, the paired difference SPX minus SPY per step with its day-unit score. Reading: if the paired difference is within +/-5 points and its score under 1.5 at every step, the gap is the PERIOD; if SPX is ahead by more with score 1.5+, the INSTRUMENT; fewer than 20 pairs = CANNOT TELL. Puts have SPX signals only in 2024-25, so (b) can only exist for calls.
**Result of addition 1, 17:25 AEST (`bho2_result_v1.json`): the gap is the PERIOD, not the instrument (calls; puts CANNOT TELL, 0 pairs).**
- 67 call signals priced on both, 2022-23. SPX minus SPY: in the money +0.4, at the money +0.2, 1 step +0.2, 2 steps +1.5 (scores under 1.1). On the same signal the two pay the same (SPY +3.2 / +4.5 / +2.6 / -2.4%, SPX +3.5 / +4.7 / +2.8 / -0.9%).
- 3 steps out: SPX -7.9% against SPY -13.8%, difference +5.9, score 2.40. By the rule that one step is INSTRUMENT: fixed costs weigh less on the dearer SPX option. Both still lose.
- Where SPX's large numbers came from: 16 call signals on 12 Tuesdays and Thursdays between May and Nov 2022, when SPX had a same-day expiry and SPY did not yet. They made +42% in the money and +166% three steps out (13 Oct 2022 +844%, 8 Nov 2022 +1,498%). Plus 2025 (calls +16%, puts +17 to +48%). 2023 and 2024 lose out of the money on SPX too (calls -17 to -37% and -10% at 2-3 steps).
- So: out of the money paid in 2022's violent reversal days and in 2025, and lost in every calmer year on either instrument. It is a bet on the size of the hour, not a better way to carry the signal.
- Next test: power screen for "at the money instead of in the money" as a forward reading (arithmetic on these filed figures), then the reading is added to the look scripts only if it is testable.
- busy-hour buy, at-the-money call: 327 trades, score 2.20 -> needs 736 trades = 18.4 years at 40 a year
- RSI-down, at-the-money put: 335 trades, score 1.92 -> needs 991 trades = 23.6 years at 42 a year
- Power screen: NOT testable in 24 months for either; no forward reading added. At the money stays a description.
