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
