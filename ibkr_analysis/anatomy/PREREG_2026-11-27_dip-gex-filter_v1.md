# Does daily GEX at entry separate the bigger dip-buy bounces? (filed 2026-11-27 01:46 AEST, clock-read, BEFORE it is run)
Owner 27 Nov: "Go" (offer: daily GEX as a filter for dip-buy; free data). Research, not advice.
Trades: dip-buy calls v2.0 (triggers A fear / B deep / C ordinary, the Part BA engine `optB_partBA_sizing_v1.py`, one position at a time),
entries 2011-05-03 .. 2025-12-23: real end-of-day quotes 2014-2025 (ask in, bid out, 0.7% a side), Black-Scholes estimates 2011-2013.
Also the SPY move entry close -> exit close (shares view, no option pricing).
GEX: SqueezeMetrics daily SPX `gex` (`market_data\hf_gemini\batch4\squeezemetrics_dix_gex.csv`); entry at day D's close uses the value
dated D-1 (D's value is published after D's close). Groups fixed now: G- = previous-day gex < 0; also "low" = previous-day gex in the
lowest third of its trailing 252-day values (more trades than the sign alone).
Reading: GEX is useful as a dip-buy filter only if the G- (or low-third) trades have a higher mean call return AND a higher mean SPY move
than the other trades in BOTH 2011-2018 and 2019-2025, with a permutation p < 0.05 on the pooled call-return difference. Reported per
trigger too (GEX < 0 days are mostly high-VIX days, i.e. trigger A, so the split may only repeat what VIX already does: shown by trigger).
No rule changes from this test; a pass goes to forward paper as an observation.

## RESULT (2026-11-27 01:47 AEST, clock-read; `dip_gex_filter_v1.py` -> `optB_out_v1/dip_gex_filter_v1_trades.csv`): FAIL BY THE FIXED RULE
- 123 dip-buy v2.0 trades with a GEX value (May 2011 - Dec 2025); previous-day GEX < 0 on 20, lowest third on 48.
- GEX < 0: call +74.7% vs -3.9% (2011-18, only 5 trades) but +30.7% vs +49.2% (2019-25): call return NOT higher in both halves. Pooled +20.9 points, p 0.18.
- Lowest third: call +44.2% vs -11.2% (2011-18) but +40.0% vs +50.0% (2019-25). Pooled +28.0 points, p 0.055.
- SPY move (shares) WAS bigger in the group in both halves for both definitions (GEX < 0: +2.90 / +2.02% vs +0.29 / +1.05%; low third
  +0.91 / +1.69% vs +0.37 / +0.84%): low GEX marks bigger bounces, but the calls bought on those days cost more and did not capture it in
  2019-25 (the same "options already price the bigger moves" finding as the GEX straddle test).
- By trigger: GEX < 0 is mostly trigger A (15 of 20), so the split largely repeats the VIX >= 30 rule. No rule change.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
