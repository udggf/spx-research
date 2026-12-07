# PREREG: busy-hour forms U1, U2, D3 on the kept-back years (written 8 Dec 2026 ~07:44 AEST, before any number)

Follows `PREREG_2026-12-08_hourly-busy-lower-bar_v1.md` (three passes on the screening years). Owner's word for these years: 8 Dec 2026,
"I gave u approval". Years: 3 Jan 2017 - 31 Dec 2018 and 2 Jan 2024 - 19 Nov 2025. 2021 and 20 Nov 2025 onward stay closed.
This is the second use of these years for the busy idea (first: the card at 3 points, LEAN, 31 trades).

## Rule, fixed (nothing chosen after seeing these years)
Busy = rv60 above the frozen per-slot cutoff (`hbz_cuts_v1.json`). Net = the card's score. U1 buy net >= 1; U2 buy net >= 2; D3 sell net <= -3.
Shares close t+1 to close t+61, 9c cost. Each form judged apart.

## Bars (per form)
- PASS: after cost > 0 in 2017-18 AND in 2024-25; pooled score >= 2.0; at least 40 pooled trades.
- LEAN: after cost > 0 in both; score >= 1.0. TOO FEW: under 20 pooled trades. FAIL: anything else.
Beside it: each year, slot, percent right, the same forms in mid / quiet hours.

## Said now
- 2017 had no busy hour at the 3-point bar; it will have few here too. 2024-25 is inside the card's build years for the weights.
- The down side lost on the whole card in 2017-18 (-16c at 3 points), so D3 is the form most at risk.

## What follows
- A PASS: that form at real option quotes (single call / put, quote days on file to Dec 2023) and its own forward paper record.
- FAIL: where it won and lost; the lead stays at "screening years only".
