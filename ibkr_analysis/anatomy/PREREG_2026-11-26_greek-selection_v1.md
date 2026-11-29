# Choosing the dip-buy call by its Greeks instead of by price distance (pre-registered)

Filed 2026-11-26 08:19 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: "Are we utilising greek to optimise option
selection?" ... "Well we should be don't you think?" Research, not advice.

## What is fixed and what changes
- **Trades:** Dip-buy calls v2.0, real-quote period 2014-01-02 .. 2025-12-23, the engine's own entries and exits
  (`optB_partBE_exit_model_v1.py`: trigger A fear sold 5 trading days later; B deep and C ordinary sold at the first close above SMA5).
  Same entry day, same exit day for every cell below. Only the CONTRACT changes.
- **Prices:** SPY end-of-day quotes with the provider's own Greeks (`spy_oi_by_strike_kaggle.parquet`: delta, theta, vega, implied
  volatility). Bought at the ask on the entry day, sold at the bid on the exit day (or the last day on or before expiry); $0.007 a share
  each way. A contract with an ask under $0.05 or bid above ask is not eligible.
- **BASE (today's rule):** A 1.05 x close, B 1.02 x, C at the money; first expiry with at least 30 / 7 / 7 days.

## Cells (fixed; 4 against BASE)
- **D30 / D50 / D70:** the strike whose delta is nearest 0.30 / 0.50 / 0.70, on BASE's expiry.
- **CPD, cheapest exposure:** among all calls with delta 0.25-0.85 and 7-60 days to expiry, the one with the lowest expected cost per unit
  of delta: [ (ask - bid) + |theta| x H ] / delta, where H = the calendar days the trigger usually holds (fixed now: A 7, B 5, C 5).
  It counts the spread and the time decay of the hold. Vega is reported, not used (the size of the volatility drop is not known in advance).

## Reading (fixed)
- Measure: return on the premium paid (the account risks a fixed share of itself on premium, so this is what it sees). Also reported:
  mean / standard deviation (a steadier contract could be sized up), the call's delta and vega at entry, and results by trigger.
- **A cell BEATS today's rule only if** the paired difference (cell minus BASE, same trades) is > 0 with a one-sided bootstrap bound > 0
  at 98.75% (four cells), > 0 in both halves (2014-19, 2020-25), and > 0 without the 2 best differences.
- A cell that does not beat BASE on return but has a clearly higher mean / sd in both halves is reported as "steadier" (no verdict).
- BASE must reproduce the v2.0 real-quote result within a few points first, or nothing is read.

---

## RESULT (26 Nov 2026 08:19 AEST, clock-read; `greek_selection_v1.py` -> `optB_out_v1\greek_selection\`): NO GREEK RULE BEATS TODAY'S CONTRACTS
BASE reproduces v2.0: 98 trades priced, +28.5% a trade (reference +26.2% on 100; the 2-trade and pricing-detail gap is within the 6-point check).

| Cell | Return on premium | Winners | mean / sd | Typical delta | vs BASE (paired) | Spread of results by trigger (sd A / B / C) |
|---|---|---|---|---|---|---|
| **BASE (today)** | **+28.5%** | 65% | 0.30 | A 0.26, B 0.15, C 0.52 | - | 87% / 137% / 68% |
| D30 | +30.7% | 63% | 0.32 | 0.30 | +2.2 pts (bound -6.3; 2014-19 -3.7) | 101 / 103 / 91 |
| D50 | +23.0% | 68% | 0.33 | 0.50 | -5.5 | 59 / 75 / 70 |
| D70 | +16.0% | 76% | 0.32 | 0.70 | -12.5 | 38 / 56 / 51 |
| CPD cheapest delta (deep in the money, ~50 days) | +6.9% | 75% | 0.37 | 0.84 | -21.4 | 24 / 17 / 16 |

- **None beats BASE**, and none is "steadier" in both halves (all are weaker than BASE in 2014-19 on mean / sd).
- **The Greeks only move the trade along one line: leverage against steadiness.** Lower delta = more return on premium and a wider
  spread of results; higher delta = more winners and steadier results but less return. Risk-adjusted (mean / sd) every choice lands
  at 0.30-0.37, so on this sample no strike is clearly better per unit of risk.
- The "cheapest exposure" contract (deep in the money, ~50 days, delta 0.84, almost no time decay or volatility exposure) wins 75% of
  the time and swings only 16-24% a trade, but makes +6.9%: to earn what BASE earns it would need about four times the premium,
  which the 15 / 10 / 5% sizes and the 50% ceiling do not allow without changing the risk.
- Today's rule already sits at a sensible point: the fear trigger at delta 0.26 and the deep trigger at 0.15 are the leveraged bets that
  carry the result; ordinary dips at 0.52.
**Reading. Keep today's contracts.** Choosing by delta is a tidier way to say the same thing and could keep the bet size even across
calm and panicky markets, but on 98 trades it does not add return or reduce risk per unit of return.
