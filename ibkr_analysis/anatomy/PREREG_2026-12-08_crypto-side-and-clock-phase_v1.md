# PREREG: Up vs Down, and the window's clock phase (8 Dec 2026, ~08:00 AEST, Claude) - written before any split below is scored

**Owner, 8 Dec:** pasted a deep-research report, then "Go". Two of its ideas can be tested on data we already hold:
(1) traders over-buy "Up", so "Down" may be cheaper; (2) scheduled trading bunches at :00 / :15 / :30 / :45, and windows opening at :00 may behave differently.

## What is known before the test
- The 574 either-model trades of 16 Nov - 4 Dec (four coins, bought at the recorded pre-open ask, held to the actual settlement), `exit_paths_v1.json`
  on train2: HOLD total +76.2, Sharpe 12.0 (never-ahead test). 374 bought Up, 200 bought Down (counted before this was written; no returns looked at).
- Live pilot, 7 - 8 Dec: 10 of 11 real orders bought Up. Too few to read.
- Nothing has been split by side or by open minute on these trades before.

## Data and fixed settings
- Same trades, same cost as the never-ahead test: return per $1 = win / (ask + 0.07 ask (1 - ask)) - 1. Days, weeks and Sharpe as in
  `crypto_never_ahead_v1.py` (daily, annualised, every calendar day, days without trades 0).
- The forward rows from 5 Dec on are NOT read here; they stay for the 14 Dec read.

## Rules, fixed now
- S1: buy Down only (skip every Up trade). S2: buy Up only.
- S3: Up trades need 2c more room: skip an Up trade unless its ask is at most (the larger clearing model cap - 0.02); Down unchanged.
  (Caps recomputed from the two models' side chances as the live rule: floor((p - 0.0175 - 0.03) * 100) / 100, at most 0.60.)
- P1: skip windows opening at :00. P2: trade only windows opening at :00.

## Reading
- Reported per side and per open minute (:00 / :15 / :30 / :45): trades, win rate, mean return a trade, total, and mean (win - ask) as the
  calibration gap.
- A rule is WORTH A FORWARD READ only if all hold: Sharpe at least 1.0 above HOLD's; total at least 50% of HOLD's; better than HOLD in at least
  two of the three weeks; and its Sharpe beats at least 95% of 2,000 random skips of the same number of trades (seed 0), so that a split is not
  just a smaller sample that happened to land well.
- If one qualifies, the best by Sharpe is read again on the forward rows at the 14 Dec read; nothing changes in the live pilot without the owner.
  If none qualifies: recorded as no gain, and the next idea is named.
- Five rules on one sample: the best will look better than it is.

## Expected, written first
- Side: Up and Down differ by less than chance can tell apart; no S rule qualifies. Chance one qualifies ~15%.
- Phase: no clear :00 effect after costs; no P rule qualifies. Chance ~10%.

## RESULT (8 Dec 2026, ~08:15 AEST): NONE OF THE FIVE QUALIFIES - one near miss (P1, skip :00 opens)
`crypto_side_phase_v1.py` (train2). HOLD +76.2, Sharpe 12.0, weeks [19.3, 42.8, 14.2]. (9 of 574 trades: neither recomputed cap clears the
recorded ask, a small mismatch in the stored chances; they are kept as traded.)
- By side: Up 374 trades, won 61.0%, +0.165 a trade, +61.5; Down 200, won 56.5%, +0.074 a trade, +14.7. The research's "Down is cheaper" is not
  seen here; Up did better. S1 (Down only) +14.7, Sharpe 3.5; S2 (Up only) +61.5, 10.6; S3 (Up needs 2c more room) +38.9, 7.9. None qualifies.
- By open minute: :00 133 trades, won 48.1%, -0.064 a trade, -8.5; :15 won 58.4%, +16.1; :30 won 63.0%, +31.4; :45 won 67.4%, +37.2.
- P1 (skip :00 opens): +84.7 (111% of HOLD), Sharpe 13.8, weeks [32.4, 26.1, 26.2], better in 2/3, but beats only 91% of random skips of the same
  size (bar 95%): NOT qualified. P2 (only :00) -8.5, Sharpe -2.9.
- Against what was written first: side as expected (no rule); phase failed narrowly, with a larger :00 gap than expected.
- Reading: windows opening on the hour lost money in this sample while the other three phases won, and the order :00 < :15 < :30 < :45 is a
  steady slope, which a quarter-hour effect alone does not predict. Three weeks are too few to tell it from chance at the written bar.
  **Next:** read the :00 split on the forward rows (5 Dec on) at the 14 Dec read, rule P1 unchanged and written here first: P1 counts as
  confirmed only if :00 windows again earn less a trade than the other three together AND P1's Sharpe beats HOLD's on those rows.
