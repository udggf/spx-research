# PREREG R4: does same-day option buying confirm a push? (3 Dec 2026, before any run)

Owner: "yep". Claude (A-line). Gemini pick 5 (Hu 2014). Same push extremes and outcome as R1. Data: `~/mm/in/opra_0dte/<date>.parquet` (same-day SPY option trades with the prevailing bid and ask, near the money; only days that have a same-day expiry, to 29 Dec 2023). No model fitted; no reserved period.

**Option flow over the 15 minutes before the decision:** each trade signed +1 if at or above the ask (or above the mid), -1 if at or below the bid (or below the mid), 0 at the mid. Direction: calls +, puts -. Flow = sum(sign x direction x size) / sum(size), from -1 to +1.
**Confirmed:** flow on the side of the push (push sign x flow > 0). **Unconfirmed:** the rest.

**Pass:** on 2022-2023 the push-direction trade is better when confirmed than unconfirmed, weekly bootstrap one-sided p at most 0.05, with the same sign on Dec 2018 - 2020.
