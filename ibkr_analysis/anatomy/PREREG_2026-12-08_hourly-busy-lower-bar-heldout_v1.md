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

## RESULT (8 Dec 2026 ~07:45 AEST, one run, `hbh_result_v1.json`): U2 PASS, U1 LEAN, D3 FAIL
Build check held (16 / 15 trades at 3 points). Busy hours only, shares after cost:
- U2 (buy, net >= 2): 58 trades (15 a year), +45.5c, 60% right, score 2.11. 2017-18 +68.8c (27, all 2018); 2024-25 +25.1c (31).
  Years 2018 +69, 2024 +9, 2025 +35c. Four of five slots positive; 14:35 loses (-23.8c, 14).
- U1 (buy, net >= 1): 180 trades (47 a year), +24.0c, 58% right, score 1.21. 2017-18 +18.5c (81); 2024-25 +28.4c (99). Every year positive,
  but 10:35 (-58.7c, 28) and 12:35 (-18.0c, 35) lose; 11:35 (+83c) and 13:35 (+77c) carry it.
- D3 (sell, net <= -3): FAIL. 2017-18 -10.0c (60); 2024-25 +47.2c (82). 10:35 loses heavily (-141c, 12). As said beforehand, the down side
  does not hold in 2017-18, a rising market where selling a busy hour meant selling a dip that bounced.
- Outside busy hours the same signals again earn nothing (U1 mid -29.0 / +1.8c, quiet -3.9 / -8.7c).
- Size against the screening years: about half (U1 +24c against +57c; U2 +45c against +76c) and about half as many trades a year, because
  2017, 2018, 2024 and 2025 had fewer busy hours than 2020 and 2022.
- All four periods together: U1 positive in each (+78.8, +43.7, +18.5, +28.4c; 556 trades in about 7.8 years, about 70 a year, about +47c);
  U2 positive in each (+122.3, +43.7, +68.8, +25.1c; 193 trades, about 25 a year, about +69c).
- Next: U2 and U1 as single calls at real quotes (quote days on file, 2017 - Dec 2023), own prereg; the buy side only.
