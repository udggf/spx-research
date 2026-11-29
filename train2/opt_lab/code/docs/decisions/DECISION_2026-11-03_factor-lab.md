# Decision: a factor library, a factor lab and a factor_combo setup (3 November 2026)

**Status: asked for by the owner and built the same day** ("I often use technical indicators like Bollinger, RSI,
MACD, MA ... maybe we need to try combinations ... we may even do a factor analysis ... lower test to 50 [nights]
leaving us a lot more time for out-of-sample testing").

## The owner's daily RSI claim, checked first

"If SPY's daily RSI is 20 or less there is a 90% chance it rebounds." On 20 years of S&P 500 daily bars (1999-2018,
4,931 days; the data the dashboard repository's Strategy V1 study used): after RSI(6) at or below 30 the next day
rose 59-62% of the time (any day: 53%); after RSI(6) at or below 20, 59%; RSI(14) at or below 20 happened on only 10
days in 20 years. The "90%" matches how often the next day's high goes above today's close (91-93%), which any day
does 84% of the time. A real but modest tilt: it enters the library as daily factors, measured like every other.

## What was built

- `agent/factors.yaml`: the factor library, standard textbook settings proposed here, the owner's to change. Pinned by
  the release; every value required.
- `core/factors.py`: `FactorState`, fed SPY's bars in time order, keeps 39 yes/no factors from 18 families up to date:
  Bollinger, RSI level and change, MACD position and histogram, moving-average position and gap (converging or
  diverging), support-and-resistance trend on 15-minute and 1-hour charts, ADX strength, volatility direction, daily
  RSI, daily Bollinger, the previous day, price against the open and the previous close, the hour, the candle's
  formation. Causal; regular hours; a factor not known yet is None. No volume factors: SPY volume is not in the data.
- `tools/factor_lab.py`: discovery on the first 50 development nights, check on the other 120. Each factor and each
  pair across families (753 conditions, 1,506 tests at 15 and 30 minutes), measured as SPY's move after each minute
  less the drift, night by night, with a t across nights. The 20 strongest in discovery are checked in the same
  direction on nights they never saw; only a HOLDS counts. It prints how many would hold by luck.
- `factor_combo` setup (`core/decision/rule.py`): trades a combination the lab found, with the same `FactorState`,
  so the lab's finding and the setup's trades are the same thing. Through the signal screen (random comparison) and
  the bench (options, costs) like every setup; the sealed nights stay the owner's one final look.

## Files

`agent/factors.yaml`, `core/factors.py`, `tools/factor_lab.py`, `core/decision/rule.py` (`FactorCombo`),
`tests/test_factors.py`.
