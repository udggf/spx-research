# Does skipping expensive options help N6's trades? (from Antigravity's idea 3, written before the run)

**Data already seen:** the 896 N6 trades that have option prices (2022 - 19 Nov 2025). A pass is a lead only; new days must confirm it. The frozen N6 does not change.

- **Size expected:** 0.8 x u15, the typical 15-minute SPY move at that clock time over the prior 20 sessions, in dollars.
- **Break-even move:** (value the option loses to time over 15 minutes + 1 cent spread + 1.4 cents fees) / 0.5. The time loss uses the entry price P and T minutes to 16:00: P x (1 - sqrt((T - 15) / T)), T at least 20. Next-day options use T + 390.
- **EdgeRatio** = size expected / break-even move. Low = the option is expensive for the move it can expect.
- **Filter:** skip the lowest 20% of EdgeRatio within each test fold. Results use option dollars per contract at trade prices, less the fees already in `A_usd`.
- **Pass, all of:** skipped trades average below zero; skipped below kept, one-sided p < 0.05 (5-session blocks within year, 20,000 draws, seed 20261205); value per opportunity (kept dollars / all trades) above unfiltered and above skipping the 20% with the lowest volatility ratio `u`.
- Shown: the same on the 405 trades with real bid and ask.
- One run. Code: `ce_run_train2_v1.py`.

## RESULT (5 Dec 2026, one run): FAIL, near miss
- 896 priced trades. The 20% with the dearest options averaged -$2.89 a contract, the rest +$4.65. One-sided p 0.088 (needed 0.05). Value per opportunity +$3.72 against +$3.14 unfiltered and +$2.96 when skipping calm days instead.
- On the 405 trades with real bid and ask: skipped -$9.07, kept +$0.59 (p 0.06), so even the kept trades barely break even.
- Seen data, so at most a lead: about 60 cents more a trade. Not pursued further on its own.
