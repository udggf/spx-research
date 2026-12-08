# Part 4's traded bar moves from 2 points to 1 point: forward readings (written 8 Dec 2026, 14:57 AEST, before the first forward session; 0 sessions, 0 trades stored)

Owner, 8 Dec 2026: "If you deem its best i agree" (to the recommendation: 1 point as the traded bar, 2 points recorded beside). Earlier the same hour he had kept
2 points; this is his later word. Reasons and numbers: `TRADING_MODEL_V1.md` part 4 and `PREREG_2026-12-08_busy-hour-buy-spx-calls-2024-25_v1.md`.

Nothing frozen is edited: `hb_frozen_v1.json`, the recorder and `PREREG_2026-12-08_busy-hour-buy-forward-paper_v1.md` stay as filed. The recorder already stores
every busy 1-point trade (file `hb_fwd/hb_trades.csv`, flag U2 for the 2-point ones). Only which reading is the main one changes, and it changes before any trade exists.

## Readings from the New York session of 8 Dec 2026

- **Main, shares: 1 point (all stored trades).** First look at 15 trades, verdict at 45 trades: HOLDS if the after-cost mean is above zero and the day-unit score is
  1.5 or more (the bar first written for the 2-point reading, unchanged). At the past rate of about 49 trades a year: first look in about 4 months, verdict in about 11.
- **Main, calls: 1 point**, from the forward option book (`ob_fwd_options_train2_v1.py`): first look at 15 priced calls, verdict at 45: HOLDS if the mean is above zero
  and the day-unit score is 1.0 or more. This replaces "SPY 1 point: description at 30" in `PREREG_2026-12-08_part4-and-dia-forward-option-book_v1.md`; the wrapper's
  `look` groups were changed to match before any trade was priced.
- **Beside: 2 points**, shares and calls, with the first look at 15 and verdict at 45 exactly as first written. If at its verdict 2 points HOLDS and 1 point does not,
  that is put to the owner as a reason to move the bar back.
- The middle-slot reading ("v2") and card v2 stay as filed.

My expectation, written first: about 60-64% up-hours and +3% to +9% a call; a lean that needs the forward trades to become more.
