# PREREG: more trades in busy hours - a lower card bar, and the down side (written 8 Dec 2026 ~07:45 AEST, before any number)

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
