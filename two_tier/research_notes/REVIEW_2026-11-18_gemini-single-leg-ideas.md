# Review: Gemini "single-leg Call/Put 1-5 DTE enhancements" (pasted by owner 18 Nov 2026)

Numbers spot-checked in `ml/exit_sim_stage1.txt` and `ml/build_w.py`.

| Claim | Status |
|---|---|
| Blind calls +$10.23/contract (after May 2022 +$18.11), blind puts -$36.86 | CONFIRMED (exit_sim_stage1.txt header, slippage $0.02) |
| Strikes fixed at ATM and $2 ITM (`itm in (0, 2)`) | CONFIRMED (build_w.py L74) |
| Put loss cut to -$9.12 with "15-min close beyond 20-bar average" stop | CONFIRMED as an AVERAGE over policies (still a loss) |
| VRP / skew / GEX features exist in clean/extra but not in `base` | Plausible (matches build_clean.py); not re-run |
| Everything else (delta strikes, 15:45 entries, IV-scaled stops, event isolation, new targets) | UNTESTED hypotheses |

Reading:
- Blind calls being positive 2018-2023 is most likely SPY's upward drift (a bull sample), not timing skill; puts losing is the same drift plus put skew.
- +$10 a contract is thin: each extra $0.03 of slippage per side costs ~$6 a round trip, so at $0.05 the blind call edge is ~+$4 and at $0.08 ~-$2.
- The list holds ~20 variants; testing them all on the same 2018-2023 data is the overfitting the deflated-Sharpe gate is meant to catch.

Recommendation when the project resumes: run Gemini's "practical check 1" (slippage $0.05 / $0.08, by bdte and strike, cost <= $300) FIRST, deterministically, as a pre-registered gate. If blind calls do not stay positive at $0.05, close the single-leg line. The VRP idea (#4) is already the agreed second test; GEX the first.
