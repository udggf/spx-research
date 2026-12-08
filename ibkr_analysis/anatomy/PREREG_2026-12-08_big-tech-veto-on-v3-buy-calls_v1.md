# Does the big-tech veto reach option money? Card v3 buys already priced as calls (written 8 Dec 2026, 20:45 AEST, before any run)

Owner, 8 Dec 2026 evening: "nothing survived for part 5?". The one survivor tonight is a veto on card buys in SHARES. A part of Model V1 has to pay as single options. Seen data, FITTED, no new pricing.

## Rule (`btc_train2_v1.py`, one run)
- Trades: the calls in `bho_trades_v1.csv` (real quotes, in the money as filed; at the money beside) from 2019 on whose signal hour is also a card v3 BUY (an up vote of the four, none of the three down votes).
- Split: big tech not lagging (small zero or above) against lagging (small below zero), as pool 8.
- Checks: gap in points of return a trade; 10,000 shuffles within calendar year (p); thirds of big7's raw value (dose, must rise from lagging to leading); gap by year (8 or more calls each side to count).
- Reading, written first: REACHES OPTIONS if the gap is 3 points or more, p at or under 0.05, the dose is in order and the gap is positive in all counted years but at most one.
  Then it is a CANDIDATE veto for part 4, put to the owner. Otherwise SHARES ONLY: no part 5 and no change proposed.
