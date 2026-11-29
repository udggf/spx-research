# Improving the dip signal with information from outside SPY's chart (pre-registered)

Filed 2026-11-26 08:49 AEST (clock-read), BEFORE any result. Owner, 26 Nov 2026: spend research on the signal ("knowing when to buy
the dip"), "we have tried previously on direction and it failed". Research, not advice.

## What has been tried (not repeated)
About 60 parts on SPY's own chart (moving averages, candles, layers, regime modules, settings grids) and, from outside it, bonds (IEF) and
the VIX level. Part K used VIX term structure, VIX9D, dealer gamma, VVIX, SKEW, the put/call ratio and credit (HYG) as SKIP filters:
none useful. **Never tried on the dip: market breadth, the dark-pool index (DIX), put-buying pressure in SPY options, and the
option-expiry week; and none of the gauges was ever read as a GRADE (better dips vs worse dips), only as a skip.**

## Sample
Every day on which Dip-buy calls v2.0 signals (trigger A fear, B deep or C ordinary, the engine's own definitions), 1994-2025, each with
its own share return (dividend-adjusted close) from the signal close to its own exit (A: 5 trading days; B / C: the first close above
SMA5, at most 10 days). Signal days may overlap (no one-position rule) so that more days are graded; the bootstrap resamples whole
calendar months to respect that.

## Gauges (values known at the signal day's close)
| | Gauge | Data | First half / second half |
|---|---|---|---|
| G1 | DIX, SqueezeMetrics dark-pool buying index | May 2011 - Jan 2026 | 2011-2018 / 2019-2026 |
| G2 | Breadth: share of 177 US stocks whose own 2-day RSI sum is below 35 that day (a broad flush vs a narrow dip) | 2015-2023 | 2015-2019 / 2020-2023 |
| G3 | Put-buying pressure in SPY options: (put volume at the ask - put volume at the bid) / put volume, that day | Jun 2014 - Oct 2025 | 2014-2019 / 2020-2025 |
| G4 | Option-expiry week: the signal day is in the week of the month's third Friday | 1994-2025 | 1994-2009 / 2010-2025 |

## Reading (fixed)
- G1-G3: tercile cut points are set on the FIRST half's signal days and applied unchanged to the second half. Difference = mean share
  return of the top tercile minus the bottom tercile. G4: expiry-week days minus other days.
- A gauge is **USEFUL** only if the difference has the same sign in both halves AND the pooled two-sided 98.75% month-bootstrap interval
  (four gauges) excludes zero.
- For a useful gauge only, reported (no verdict): what skipping its bad tercile, and putting 1.5 times the stake on its good tercile, would
  have done to Dip-buy calls v2.0 on the 2014-25 real-quote trades.
- A useful gauge is a forward-paper candidate, never a rule change before the v2.0 review.

---

## RESULT (26 Nov 2026 08:51 AEST, clock-read; `dip_signal_outside_v1.py` -> `optB_out_v1\dip_signal\`): NO GAUGE IS USEFUL
474 signal days 1994-2025 (A 148, B 108, C 218), mean share return to exit +1.13%.

| Gauge | Days | Better group | Worse group | Top minus bottom: 1st half / 2nd half | 98.75% interval | Useful |
|---|---|---|---|---|---|---|
| G1 DIX (dark-pool buying) | 212 | high +1.37% | low +0.69% | +1.19 / **-0.45** | -0.63 .. +1.81 | no (flips) |
| G2 breadth (broad flush) | 115 | broad +1.38% | narrow +1.10% | +1.29 / **-0.58** | -2.18 .. +1.81 | no (flips) |
| G3 put-buying pressure | 150 | heavy +1.49% | light +1.09% | +0.25 / +0.40 | -0.50 .. +1.39 | no (too small) |
| G4 option-expiry week | 474 | other weeks +1.30% | expiry week **+0.52%** | -0.57 / -1.01 | -1.71 .. +0.28 | no (near miss) |

- **G1 and G2 change sign between halves:** their first-half effect did not carry forward.
- **G3** points the same way in both halves (heavy put buying on the dip day, bigger bounce), but it is small and not clear of zero.
- **G4 is the closest:** dips in the week of the monthly option expiry bounced about 0.8 points less, in both halves (1994-2009 and
  2010-2025), but the interval still includes zero. A mechanism exists (dealer hedging that is released after expiry). Observation only;
  no rule change.
**Reading.** Outside information does not sharpen the dip signal either. Together with Part K (seven stress gauges as skips) and the
~60 chart-based parts, the conclusion is that v2.0's signal is about as good as daily data can make it. Forward paper is what is left.
