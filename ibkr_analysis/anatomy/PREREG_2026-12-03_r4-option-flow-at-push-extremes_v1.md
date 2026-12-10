# PREREG R4: does same-day option buying confirm a push? (3 Dec 2026, before any run)

Owner: "yep". Claude (A-line). Gemini pick 5 (Hu 2014). Same push extremes and outcome as R1. Data: `~/mm/in/opra_0dte/<date>.parquet` (same-day SPY option trades with the prevailing bid and ask, near the money; only days that have a same-day expiry, to 29 Dec 2023). No model fitted; no reserved period.

**Option flow over the 15 minutes before the decision:** each trade signed +1 if at or above the ask (or above the mid), -1 if at or below the bid (or below the mid), 0 at the mid. Direction: calls +, puts -. Flow = sum(sign x direction x size) / sum(size), from -1 to +1.
**Confirmed:** flow on the side of the push (push sign x flow > 0). **Unconfirmed:** the rest.

**Pass:** on 2022-2023 the push-direction trade is better when confirmed than unconfirmed, weekly bootstrap one-sided p at most 0.05, with the same sign on Dec 2018 - 2020.

## RESULT (19:40 AEST 3 Dec 2026): NO PASS
- 849 push moments to 2023; 567 on days with same-day option trades (median 326 trades in the 15 minutes before).
- Dec 2018 - 2020: confirmed -6.2 +- 20.9 cents (90) against unconfirmed +29.3 +- 19.4 (143): the wrong way.
- 2022-2023: confirmed +26.3 +- 16.2 (146) against +23.1 +- 17.4 (188): D +3.2, p 0.45.
- Same-day option buying in the push direction does not separate continuation from snap-back at SPY push extremes.
