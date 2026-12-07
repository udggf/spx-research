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

## RESULT (8 Dec 2026, ~10:10 AEST): NONE QUALIFIES - shrinking shared windows LOWERS Sharpe, because those windows did best
`crypto_same_window_sizing_v1.py` (train2). Windows by trades: 1: 306, 2: 98, 3: 16, 4: 6. phi_same +0.55 (175 pairs), phi_opp -0.43 (7 pairs).
- K1 (Carbon's formula) +51.2 (67% of HOLD), Sharpe 8.8, worst day -11.9; K2 (1/k) +49.3, 8.4; K3 (1/sqrt k) +60.3, 10.2. HOLD +76.2, 12.0,
  worst day -13.4. Every rule better than HOLD in 0 of 3 weeks. None qualifies.
- Why (descriptive, after the rules): by trades in the window, k = 1: 306 trades, won 55%, +5.4% a trade; k = 2: 196, 55%, +5.6%; k = 3: 48, won 88%,
  +61.3%; k = 4: 24, won 100%, +80.6%. Windows where three or four coins cleared together carried 48.7 of the 76.2 total. Only 22 such windows,
  results that move together, one sample: it may be luck.
- :00 by UTC hour (descriptive; note 16 UTC sits in both of the first two lines): 00 / 08 / 16 UTC 18 trades, won 44%, -17.3% a trade, -3.1;
  15 / 16 UTC 14, 50%, -5.9%, -0.8; other :00 hours 107, 49%, -4.5%, -4.8. The :00 losses are spread over the hours, not held in the funding /
  expiry / fixing hours: Carbon's explanation is not supported here.
- Against what was written first: phi as expected; sizing failed harder than expected, for the opposite reason (shared windows were the best).
- **Next, written here before the forward rows are read (14 Dec read):** on the forward rows from 5 Dec, (a) do windows where 3 or more coins
  clear again win more a trade than single-coin windows? (b) K+ rule: stake x2 on every trade in a window with k >= 3, scored by Sharpe against
  flat stakes at equal average stake. Confirmed only if (a) holds and K+ beats flat on Sharpe. Live note: open orders count at full cost against the
  daily stop, so after losses the stop can block the 3rd / 4th coin of exactly these windows; to be read from the ledger's BLOCKED rows.
