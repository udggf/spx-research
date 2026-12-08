# Does the big-tech veto reach option money? Card v3 buys already priced as calls (written 8 Dec 2026, 20:45 AEST, before any run)

Owner, 8 Dec 2026 evening: "nothing survived for part 5?". The one survivor tonight is a veto on card buys in SHARES. A part of Model V1 has to pay as single options. Seen data, FITTED, no new pricing.

## Rule (`btc_train2_v1.py`, one run)
- Trades: the calls in `bho_trades_v1.csv` (real quotes, in the money as filed; at the money beside) from 2019 on whose signal hour is also a card v3 BUY (an up vote of the four, none of the three down votes).
- Split: big tech not lagging (small zero or above) against lagging (small below zero), as pool 8.
- Checks: gap in points of return a trade; 10,000 shuffles within calendar year (p); thirds of big7's raw value (dose, must rise from lagging to leading); gap by year (8 or more calls each side to count).
- Reading, written first: REACHES OPTIONS if the gap is 3 points or more, p at or under 0.05, the dose is in order and the gap is positive in all counted years but at most one.
  Then it is a CANDIDATE veto for part 4, put to the owner. Otherwise SHARES ONLY: no part 5 and no change proposed.

## RUN 1 (8 Dec 2026, 20:46 AEST, `btc_result_v1.json`): by the written reading SHARES ONLY (dose not in order). But the run has a counting fault, found right after it:
`bho_trades_v1.csv` holds 67 signal hours of 2022-23 twice, priced once as SPY and once as SPX (it was built to compare the two). Run 1 counted both, so its 226 calls are fewer signals and
its p-value is too small. The same fault is in tonight's `btp` call split (the put rows are not doubled... to be checked in the rerun). Figures of run 1 are kept on file and not used.

## Addition 1 (written 20:46 AEST, before the rerun): the same rule on one call per signal hour
`btc2_train2_v1.py`: identical, except each signal hour is counted once: the SPY call where there is one, the SPX call otherwise. Same reading rule. Also printed: how many put rows are doubled.
