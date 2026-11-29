# Option selector, stage A: choose the contract for each trade by repricing every option under that trade's likely outcomes

Filed 2026-11-26 08:31 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: build "a Greek option analyzer ... that tells us at this
decision, if we are determined to stick with this direction, this strategy, which one we should buy rather than strike price ... without
prejudice ... based on the context of each decision point". Research, not advice. Long options and defined-risk spreads only.

## Why this is not the test already run
The delta / gamma / vega tests used ONE fixed rule for every trade. The selector decides per trade, from that trade's own context:
today's SPY price, each contract's own implied volatility (skew and term structure included), its own bid-ask spread, the expected size
and length of the move, and the expected change in volatility. Every Greek enters through the repricing.

## Method (fixed)
- **Trades:** Dip-buy calls v2.0, real-quote period 2014-01-02 .. 2025-12-23 (the engine's entries and exits). Exit day unchanged.
- **Outcomes ("scenarios") for a trade of trigger A / B / C:** every trade of the SAME trigger in **1994-2013** (share prices only, no
  look-ahead into the test years): its SPY return to its own exit, its calendar days held, and its VIX ratio (VIX at exit / at entry).
  The return is scaled by (VIX today / VIX at that past entry). If a trigger has fewer than 15 past trades, all triggers are pooled.
- **Candidates** (end-of-day quotes, `spy_oi_by_strike_kaggle.parquet`): every call with 7-60 days to expiry, delta 0.10-0.90, ask at
  least $0.05; and every call debit spread on one expiry with the long leg's delta 0.20-0.80 and the short strike about 1%, 2%, 3% or 5%
  of SPY above the long one (nearest listed strike).
- **Repricing:** under each scenario, each leg is valued by Black-Scholes at the new SPY price, the remaining time, and its OWN implied
  volatility times the scenario's VIX ratio (rate 2%); exit at that value less the leg's half-spread today (sells) or plus it (buys back);
  entry at today's ask (bought legs) and bid (sold legs); $0.007 a share per leg each way. Return on the money paid.
- **Three selectors (cells):**
  - **SEL-EV:** the call with the highest expected return across the scenarios.
  - **SEL-SR:** the call with the highest expected return divided by its spread of results across the scenarios (return per unit of risk).
  - **SEL-EV+S:** the highest expected return among calls AND call spreads.
- **Realised result:** the chosen contract bought at the real ask on the entry day and sold at the real bid on the trade's exit day
  (or the last day on or before expiry), as in the Greek tests. BASE = today's contracts.

## Reading (fixed)
- A selector **BEATS** today's contracts only if the paired difference (selector minus BASE, same trades) is > 0 with a one-sided bootstrap
  bound > 0 at 98.33% (three cells), > 0 in both halves (2014-19, 2020-25), and > 0 without the 2 best differences.
- Also reported: mean / sd of each selector against BASE ("steadier" if higher in both halves), what it tends to pick (delta, days,
  spread or single call), and how well its expected return matched the realised one (a selector whose forecasts do not line up with
  results is not trusted, whatever its mean).
- Stage B (same-day options, on the owner's 2025-26 full chain) is only worth building if stage A shows the method adds something.

---

## v1 RESULT (26 Nov 2026 08:32 AEST, clock-read; `option_selector_v1.py` -> `optB_out_v1\option_selector\`): NO SELECTOR BEATS TODAY'S CONTRACTS
| | Return | Winners | mean / sd | Predicted | Picks | vs BASE |
|---|---|---|---|---|---|---|
| BASE (today) | +28.5% (98) | 65% | 0.30 | +47.4% | delta 0.49, 8 days | - |
| SEL-EV | +21.3% | 49% | 0.15 | +78.4% | delta 0.12, 9 days | -7.2 (bound -22.7) |
| SEL-SR | +12.3% | 69% | 0.18 | +30.9% | delta 0.60, 37 days | -15.6 |
| SEL-EV+S | +18.5% | 49% | 0.14 | +79.2% | delta 0.13; spreads 16% | -9.9 |
- **Why it failed:** the 1994-2013 outcomes are too optimistic for 2014-25 (BASE was forecast at +47%, it made +28.5%), and the
  forecast lines up only loosely with what happened (correlation 0.22-0.28). An optimistic, noisy forecast makes the selector chase
  cheap far out-of-the-money calls (the largest forecast error wins the "max").

## v2 (filed 2026-11-26 08:33 AEST, clock-read, AFTER v1's result and BEFORE v2 is run): calibrate the outcomes, then judge on unseen years only
- **One change:** each scenario's SPY return is multiplied by a factor a (0.25, 0.50, 0.75 or 1.00), chosen on **2014-2019 only** as the
  factor that makes BASE's mean forecast closest to BASE's mean realised return in 2014-19. (It is chosen on BASE, never on the selectors'
  own results.) Everything else is v1.
- **Reading on 2020-2025 only**: a selector BEATS BASE only if the paired difference is > 0 with a 98.33% bound > 0, > 0 in 2020-22 and in
  2023-25, and > 0 without the 2 best. If none does, stage A is closed: per-trade selection does not add to today's contracts, and
  stage B (same-day) is not built.

## v2 RESULT (26 Nov 2026 08:34 AEST, clock-read; `option_selector_v2.py`): STAGE A CLOSED
Calibration on 2014-19 (BASE only; realised +7.1% on 42 trades): forecast -47.1% (a 0.25), -28.2% (0.50), **+2.9% (0.75)**, +51.1% (1.00) -> a = 0.75.
Read on 2020-2025 (56 trades):

| | Return | Winners | mean / sd (2020-22 / 2023-25) | Picks | vs BASE (halves) |
|---|---|---|---|---|---|
| BASE (today) | **+44.5%** | 71% | 0.47 (0.42 / 0.60) | delta 0.44, 7 days | - |
| SEL-EV | +37.3% | 73% | 0.33 | delta 0.73, 7 days | -7.2 (+6.8 / -24.5), bound -23.9 |
| SEL-SR | +17.3% | 84% | 0.52 (0.49 / 0.54) | delta 0.89, 31 days | -27.2 |
| SEL-EV+S | +29.2% | 71% | 0.25 | spreads 70% of the time | -15.2 |
- No selector beats BASE; none is steadier in both halves. Calibrated, the selector swings from far out-of-the-money calls (v1) to
  in-the-money ones; both are worse than today's contracts. Its forecasts still line up only loosely with results (correlation 0.24-0.43).
**Reading.** With the outcome forecasts available (past trades of the same trigger, scaled by VIX), choosing the contract per trade does
not beat today's simple contracts on 2014-25 real quotes. The limit is the forecast of each trade's move, not the method. Stage B
(same-day) is not built. A selector is worth revisiting only with a better per-trade forecast of the move and of the volatility change.
