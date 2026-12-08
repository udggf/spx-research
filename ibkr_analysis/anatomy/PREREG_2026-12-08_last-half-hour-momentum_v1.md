# Plan: last-half-hour momentum, shares stage, to MEASURE its edge against its noise (v1), written 18:08 AEST 8 Dec 2026 before any number

Source: the ideas round of today (`research/CARBON_2026-12-08_many-trades-ideas.md`). Its answer: nothing meets 300 trades a year and an edge of a tenth of the noise for an option buyer; five closest candidates, all with asserted numbers. Three are in our record already (dealer-gamma breakout: GEX direction FAIL; fading a sharp move: closed; overnight call: tested). The closing-auction imbalance needs a feed we do not hold. The one not in the record: the day's move to 15:30 continues to 16:00 (published; the noise-band momentum rule of 24 Nov was a different rule). Its edge is asserted (0.06-0.18 of the noise before cost), so it is measured before anything else. Label: IDEA.

- Data: SPY minute bars, 2019-20 and 10 Jan 2022 - 29 Dec 2023 only. 2017-18, 2021 and every day from 2 Dec 2025 not loaded.
- Signal at 15:30: r = close of minute 15:30 / previous session's 16:00 close - 1. Trade when |r| is above 0.75 x the standard deviation of the previous 20 daily close-to-close returns; side = sign of r. One try. Also shown: every day (no threshold).
- Outcome: shares from the close of 15:31 to the 16:00 close, cents per $680, signed. Before cost and after 9c.
- Rule: goes on to same-day SPX options held to settlement (own plan) only if the before-cost mean / standard deviation is 0.10 or more AND positive in both periods. Otherwise CLOSED, with where it won and lost. About 100 trades a year, so even a pass is not confirmable inside 24 months on its own; that is stated now.
- One run, `lhm_train2_v1.py`, result `lhm_result_v1.json`.

## RESULT, 18:08 AEST 8 Dec: CLOSED by the rule (`lhm_result_v1.json`, one run)
- 2019-20: 185 trades (94 a year), +7.2c before cost on 401c of noise, ratio 0.018, right 49%. 2022-23: 205 trades, +26.6c on 168c, ratio 0.158, right 56%, score 2.27. The rule needed 0.10 in both.
- Where it won and lost: 2022-23 was carried by DOWN days continuing into the close (+42.5c, right 60%, score 2.25; up days +13.5c). In 2019-20 down days bounced instead (-36.2c) and up days continued (+40.9c). The largest moves (1.5x the bar) lost in 2019-20 (-24.7c) and were ordinary in 2022-23 (+18.0c).
- Mechanism: late-day continuation is a bear-market effect in this sample (2022's selling ran into the close), not a general one; in 2020 the same down days drew buyers before the bell. A rule that flips sign with the market's regime has no edge unless the regime is named in advance, and "down day while the market is weak" gives about 20-30 trades a year: not testable.
- The idea AI's stated edge (0.06-0.18 of the noise) appeared in one period of two. 2017-18 not read. No option pricing run.
