# PREREG: more trades in busy hours - a lower card bar, and the down side (written 8 Dec 2026 ~07:41 AEST, before any number)

Owner, 8 Dec 2026: "10 trade a year is too little" (the busy-hours lean: the frozen card at 3 points, busy hours only, about 10 trades a year).

## Idea
If the card earns after a busy hour, a weaker card signal may be enough in those hours, and the down signal (a put) may work there too.
The frozen card (`hc_frozen_v1.json`, recorder, record) is NOT changed; this is a new test in its own files.

## Rule, fixed now
- Rows: every decision slot 10:35 .. 14:35 on the SCREENING years only: 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023.
- Net score: exactly the card's (votes and weights of `svs8_result_v1.json`). Busy: rv60 above the frozen cutoff per slot (`hbz_cuts_v1.json`).
- Four tries, all in busy hours only:
  U2 buy when net >= 2; U1 buy when net >= 1; D3 sell when net <= -3; D2 sell when net <= -2.
  Shares: close t+1 to close t+61, 9c cost. Up and down are judged apart.
- Check first: net >= 3 in busy hours must give back the 25 and 46 trades of the description (else stop, the build is wrong).

## Bars (per try)
- PASS: after cost > 0 in both periods; pooled day-unit score (`H.score` on after-cost cents) >= 3.0; at least 30 trades a year pooled.
- LEAN: after cost > 0 in both; score >= 2.2; at least 30 trades a year.
- FAIL: anything else. Reported beside: each year, percent right, by slot, and the same tries in mid / quiet hours (description).

## Said now
- 4 tries on years already used for the busy description; this is a second look, so the bar is 3.0, not 2.0.
- Busy hours cluster on volatile days, so several trades can sit on one day; the score counts by day.
- A pass in shares is not money: the option terms come after.

## What follows
- PASS / LEAN: that one form, unchanged, on 2017-18 and 2 Jan 2024 - 19 Nov 2025 (their second use for the busy idea; said here), then options.
- All FAIL: say where each won and lost; next route to more trades is the same card on QQQ, and 2a (pooled rare events).

## RESULT (8 Dec 2026 ~07:43 AEST, one run, `hbl_result_v1.json`): U2 PASS, U1 PASS, D3 PASS, D2 LEAN
Build check held (25 / 46 trades at 3 points). Busy hours only, shares after cost:
- U1 (buy, net >= 1): 376 trades, 95 a year, +57.5c, 62% right, score 3.20. 2019-20 +78.8c (148); 2022-23 +43.7c (228).
  Years +62 / +84 / +40 / +64c (2019, 2020, 2022, 2023). Every slot positive (+37 to +79c).
- U2 (buy, net >= 2): 135 trades, 34 a year, +75.7c, 67% right, score 3.26. +122.3c (55) / +43.7c (80). Every year and slot positive.
- D3 (sell, net <= -3): 273 trades, 69 a year, +64.6c, 60% right, score 3.20. +74.4c (132) / +55.5c (141). Years +31 / +95 / +72 / +15c.
- D2 (sell, net <= -2): 361 trades, 92 a year, +47.5c, score 2.51; 2023 loses (-39.9c, 53) and 11:35 loses.
- The same signals outside busy hours earn nothing: U1 mid -4.5 / -16.6c, quiet -4.2 / -3.3c; D3 mid +8.7 / +0.4c, quiet -12.5 / -54.6c.
  So the hour type does the work: the card's direction is worth trading only after a busy hour.
- Limits: trades are heaviest in 2020 and 2022 (113 and 194 of U1's 376): a fixed movement cutoff means quiet years give few trades.
  2022-23 is inside the card's build years; 2019-20 is not, and it is the stronger half. Shares only; options not priced yet.
- Next (as written): U1, U2 and D3, unchanged, on 2017-18 and 2 Jan 2024 - 19 Nov 2025.
