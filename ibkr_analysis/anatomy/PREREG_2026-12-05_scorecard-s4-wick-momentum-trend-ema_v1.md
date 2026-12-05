# Scorecard S4: wick + momentum, timeframe trend, rejection wicks, round-number and level touches, EMA - each as a vote, then counted together (5 Dec 2026; owner: "before you do code, remember how we did scorecards, do the same for wick momentum, timeframe trend, rejection, EMA"; written before any code or result)

Method exactly as S1 / S2 (`PREREG_2026-12-02_scorecard-s2-more-families_v1.md`): equal points, nothing fitted, each vote +1 (up) / -1 (down) / 0, all from finished candles up to the decision.

## Votes (decisions at every 5-minute candle close, 09:35 - 15:00 New York)
- **T trend:** the 1-hour (2 sessions + today) and weekly-window (5 sessions) trends both up -> +1, both down -> -1 (option-money tree inputs `tr_h1`, `tr_w`).
- **R rejection wicks:** higher-timeframe rejection wicks (`rj_w` or `rj_h4`, the larger in size) beyond their own 70th percentile of size -> their sign (lower wicks at the bottom = +1).
- **N round number:** in the last 15 minutes a 5-minute candle touched a $5 round number and closed back away with a wick of at least 40% of its range -> vote away from the number.
- **L look-back level:** the same for the prior day / 2-day / week high or low and the first 15 minutes' high or low.
- **M momentum candle:** the last 5-minute candle's body at least half its range -> its direction.
- **WM wick then momentum:** N or L fired on the candle before, and the last candle is an M candle on the same side -> that side (the combination the owner asked for).
- **E EMA:** the last candle closed back across the 5-minute 20 EMA (previous close on the other side), or its wick pierced the 20 EMA and it closed back -> the side it closed on.
- **A learned answers (step A):** the 5-minute "break holds" model's out-of-sample answer (2023-2025 only) above 0.5 at a break -> the break's side; the "level holds" answer above 0.6 at a touch -> away from the level. Measured where it exists only.

## Build, gate, measures (as S2)
- **Build:** Dec 2018 - Dec 2020 and Jan 2022 - Dec 2023. **Gate:** Jan 2024 - 19 Nov 2025. Calendar 2021 and later dates closed.
- **A vote's lean:** mean of (vote x SPY move over the next 60 minutes) in cents, and the same at 15 minutes; t with day clusters. A vote is **kept** if its build lean at 60 minutes is above zero.
- **Score** = sum of kept votes. Reported: the table of agreeing votes (1, 2, 3, 4+) with means and t in both periods, how the votes move together (correlations), and each vote's lean by year.
- **Pass (as S2):** in the gate, the largest agreement group with at least 300 moments on 60 days beats one vote by a day-clustered t of at least 2, and means do not fall as agreement rises. The scorecard then feeds the setup-first plan test (`PREREG_2026-12-05_setup-first-plan-test_v1.md`): its kept votes and agreement count become the setup's confluence condition, replacing the hand-picked "2 of 3".
- **Expected:** single votes a few cents; agreement helps a little, as in S1 / S2 (two votes about +12 cents there).
