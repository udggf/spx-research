# Forward paper reading R5: busy-hour RSI-down sell confirmed by big tech lagging (written 8 Dec 2026, 20:32 AEST, before any forward session is stored)

Owner, 8 Dec 2026 evening: "go build it". Lead from `PREREG_2026-12-08_small-weight-votes-pool8_v1.md` and `PREREG_2026-12-08_big-tech-vote-on-priced-options_v1.md`
(seen years, FITTED: RSI-down puts with big tech lagging +8.5% a trade on 154, against +3.5% with big tech leading). Paper only, shares, free data, no orders. Nothing frozen is edited;
Model V1 is not changed; the hourly-card, busy-hour, v2 and DIA recorders are read, never written.

## What is recorded (own folder `bt_fwd/`, own files)
- Nightly, free one-minute bars (public Yahoo chart endpoint, the SPY fetch's own download function) for AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA and QQQ; only complete sessions are stored.
- For each session from 8 Dec 2026 and each card slot (10:35, 11:35, 12:35, 13:35, 14:35): big7 = mean one-hour return of the seven stocks minus SPY's; qqq = QQQ's minus SPY's
  (closes on the minute grid, a missing minute filled from the last close within 5 minutes; SPY from the stored forward SPY bars).
- small = +0.5 if big7 is above its upper cut, -0.25 if below its lower cut, -0.25 if qqq is below its lower cut. Cuts are the ones filed on 7 Dec (`hov_result_v1.json`), frozen in `bt_frozen_v1.json`.
- A stored row is never rewritten. A session missing any of the nine symbols waits; if it ages out of the 7-day window it is logged LOST and its trades are left out of R5 and counted.

## Readings (look script `bt_fwd_look_train2_v1.py`, writes nothing to any recorder)
- **R5:** busy hour, 1-hour RSI vote down (the R1 rule), small below zero -> sold at the close of t+1, bought back at t+61, less 9c.
- **R5b (beside):** the same signal with small zero or above. Expectation written now: R5 is above R5b; if R5b is the better one at the verdict count the big-tech confirmation is withdrawn.
- First look at 15 R5 trades, verdict on the first 45: HOLDS if the after-cost mean is above zero and the day-unit score is 1.5 or more, else FAILS. No figure is shown before 15.
- Said now: at about 22 trades a year the verdict is roughly two years away and, by the power screen, even 45 trades cannot establish it. The reading exists so the evidence starts counting today.
- Option money: forward PUT quotes are not approved (the US$10 covers calls). Shares only until the owner says otherwise.

## Checks before the first session counts
1. Coding parity: the forward measure function, fed the history files for Oct-Dec 2023, must reproduce `hov_train2_v1.measures` on every card row (big7, qqq, small) exactly.
2. Feed check (OPEN): Yahoo against moomoo for the eight symbols needs a moomoo pull covering days Yahoo still has; none exists tonight. Until it is done the reading is labelled "feed unchecked".

## BUILT (8 Dec 2026, 20:34 AEST; 0 forward sessions stored, no forward figure exists)
- Coding parity PASS (`bt_parity_v1.json`): 315 card rows on 63 days of Oct-Dec 2023, big7 and qqq identical to `hov_train2_v1.measures` (largest difference 0.0), small identical on every row.
- First fetch: the eight symbols, 27 Nov - 7 Dec 2026 stored (bars only; no session before 8 Dec is ever recorded).
- Frozen: `bt_frozen_v1.json` (cuts, slots, weights, script hashes; read-only). The recorder refuses to run if its own file differs from the frozen hash.
- Record step run once: "nothing new" (correct: the first session is tonight's). Look script: "no stored forward rows yet".
- Schedule: one new line, 22:59 and 23:59 UTC on weekdays, after the hourly-card (22:45) and busy-hour (22:50) jobs; 52 lines before, 53 after, none changed.
- Feed check still OPEN: the moomoo stock files end 26 Nov and Yahoo's window starts 27 Nov, so there is no day both have. Needs a moomoo quote pull of the eight symbols for days from 27 Nov.
