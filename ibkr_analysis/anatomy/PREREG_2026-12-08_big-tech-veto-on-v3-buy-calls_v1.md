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

## RESULT of addition 1 (8 Dec 2026, 20:47 AEST, one run, `btc2_result_v1.json`): SHARES ONLY by the written reading. Right direction and right dose, too few calls to tell.

162 card v3 buys from 2019 priced as calls, one per signal hour (all: +7.9% a trade in the money, score 2.25).
- Big tech not lagging: 108 calls, +11.5% a trade, 61% winners, score 2.51. Lagging: 54 calls, +0.8%, 52% winners. Gap 10.7 points (at the money 16.1).
- Chance: p = 0.11 (at the money 0.10). FAILS the 0.05 bar.
- Dose: in order, lagging third +5.2%, middle +9.2%, leading +9.4% (at the money +7.4 / +10.6 / +13.4).
- Years: only two years have 8 calls on each side: 2022 +21.0 points, 2024 -11.6. FAILS (three needed).
- No put row is doubled, so tonight's put results stand. The call split in `PREREG_2026-12-08_big-tech-vote-on-priced-options_v1.md` did count the 67 doubled hours; its call figures are
  superseded by this file (its conclusion, "calls: no filter", was on the wider 1-point set and is not re-argued here).
- Mechanism: the veto removes the buys that go nowhere (winners 52% against 61%), which is the share finding again; but with 54 calls on the vetoed side and single calls swinging -60% to +150%,
  a 10-point gap is inside what shuffling gives one time in nine.
- **Part 5: nothing qualifies.** What stands is a CANDIDATE veto on part 4's buys, alive in shares (p 0.02, ordered dose), pointing the same way in calls without reaching the bar. No change to Model V1 is proposed.
**Next:** forward reading R6 (card v3 BUY, big tech not lagging, against lagging) from the rows already stored nightly, own look file; morning hand-check of the first forward session.
