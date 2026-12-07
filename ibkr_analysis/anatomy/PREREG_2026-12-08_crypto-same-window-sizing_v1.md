# PREREG: smaller stakes when several coins trade in the same window (8 Dec 2026, ~10:00 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** asked Carbon (round 2), then "Listen to it check those". Carbon's Q1: coins bought the same way in one window mostly win or lose
together, so each should get less than when it trades alone (stake from expected return over the covariance of the binary outcomes).

## What is known before the test
- The 574 either-model trades (16 Nov - 4 Dec), flat stake: HOLD total +76.2, Sharpe 12.0, weeks [19.3, 42.8, 14.2] (never-ahead test).
- How many trades share a window, and how their results move together, has NOT been measured.

## Data and fixed settings
- Same trades, cost and daily Sharpe as `crypto_side_phase_v1.py`. k = number of trades in the same window (same t0).
- phi_same / phi_opp = correlation of the win / loss results of two trades in the same window bought the same way / opposite ways, each estimated
  WITHOUT the day being scored (leave one UTC day out), so no trade's own result sets its stake.

## Rules, fixed now (stake per trade; then all stakes rescaled so the average stake equals 1, so totals compare at the same money used)
- K1 (Carbon's formula, equal edge assumed): stake_i = 1 / (1 + sum over the other trades j in the window of phi_ij), phi_ij = phi_same or phi_opp;
  kept between 0.25 and 2.
- K2: one unit per window, split: stake = 1 / k.
- K3: stake = 1 / sqrt(k).

## Reading
- Reported first: how many windows have k = 1, 2, 3, 4; phi_same and phi_opp on all days with the number of pairs.
- For each rule: total at equal average stake, Sharpe, worst day, worst drop, weeks.
- WORTH THE FORWARD READ only if all hold: Sharpe at least 1.0 above HOLD's; total at equal average stake at least 90% of HOLD's; better than HOLD
  in at least two of the three weeks. Best by Sharpe is named; it is read again on the forward rows on 14 Dec; nothing changes in the pilot
  without the owner. If none qualifies: recorded as no gain, and the next idea is named.

## Also, descriptive only (no rule, nothing changes from it): the :00 windows by UTC hour
- Carbon's Q4: funding at 00 / 08 / 16 UTC, Deribit expiry 08 UTC, CME / ETF fixing 15 - 16 London / New York. Reported: the :00 trades at
  00 / 08 / 16 UTC against the other :00 hours (trades, won, a trade, total). This slices a near miss after the fact, so it can only point at what
  the 14 Dec forward read should look at; it decides nothing.

## Expected, written first
- Most windows have one trade; phi_same clearly positive (0.3 - 0.6), phi_opp negative. Sizing lowers the worst days but moves Sharpe only a little,
  because few windows have several trades. Chance a rule qualifies ~20%.
