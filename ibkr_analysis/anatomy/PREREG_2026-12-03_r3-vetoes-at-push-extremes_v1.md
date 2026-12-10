# PREREG R3: three vetoes from the Gemini report, at push extremes (3 Dec 2026, before any run)

Owner: "go". Claude (A-line). Same events and outcome as R1 (SPY push extremes; outcome = the push-direction target trade, cents). No model fitted; no reserved period.

**Vetoes (fixed):**
1. **Fed window:** decision between 13:55 and 15:20 on an FOMC decision day (`a16_inputs/fomc_decision_days.txt`). CPI / jobs days are left out: no clean calendar on file outside the folder we do not touch.
2. **Isolated push:** at most 3 of the 9 equity peers (QQQ, IWM, DIA, SMH, XLF, XLE, NVDA, AAPL, MSFT) moved the same way over the last 5 minutes by at least 1 of their own standard deviations (the A15 five-minute columns). Reported beside it: **co-jump**, 6 or more of 9.
3. **Failed breakout:** on the last 1-minute bar (against the 15 before) or the last 5-minute bar (against the 3 before): new high beyond the prior bars, close back at or inside the prior high, wick in the push direction at least half the range, body at most 0.3 of the range (mirror for a down push).

**Pass, for each veto separately:** on 2022-2024 the push-direction trade is worse when the veto fires than when it does not, weekly bootstrap one-sided p at most 0.017 (0.05 / 3), with the same sign in 2019-2020. 2025 reported apart.

## RESULT (19:20 AEST 3 Dec 2026): NO PASS for all three
- Fed window: pushes there CONTINUED more in 2019-2020 (+150.5, n 5) and 2022-2024 (+67.1 +- 32.5, n 21); only 2025 reversed (-231.2, n 7). Too few moments, signs flip.
- Isolated push: no difference (2022-2024 +19.1 vs +17.4; 2019-2020 -1.8 vs +10.2, p 0.30).
- Failed breakout: the opposite of the claim in every period (2022-2024 +53.6 vs +15.7; 2025 +64.9 vs -5.9): pushes after a swept high with a rejection wick kept going.
- With three bar-based reversal tests failed (R1, R2, R3), the bar-only route to spotting snap-backs on SPY is exhausted; remaining untested lines need option flow or quotes.
