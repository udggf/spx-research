# Stress checks on the big-tech sort of card v3's share signals (written 8 Dec 2026, 20:37 AEST, before any run)

The put lead failed its stress checks tonight. The share-side sort from pool 8 (v3 BUY: small at or above zero +98c against below zero +22c; v3 SELL: at or below zero +69c against above zero +48c)
has not been stressed. Same idea, each check can fail. Busy hours, 2019 on (no stock bars before), shares, next hour in cents signed the trade's way. Seen data.

## Checks, for BUY and SELL apart (`bss_train2_v1.py`, one run)
1. Chance: gap as written in pool 8 (buy: small >= 0 minus small < 0; sell: small <= 0 minus small > 0); 10,000 shuffles of small within calendar year; p. Bars: 0.05 one look, 0.0036 beyond the search.
2. Dose: thirds of big7's raw value among the signals; buy passes if most leading > middle > most lagging; sell the reverse.
3. One stock: gap with each stock left out; passes if always above zero and never under half.
4. Years: gap by year (8 or more signals on each side to count); passes if positive in all counted years but at most one, with 4 or more counted.
Reading: SURVIVES = 2, 3, 4 pass and p <= 0.05; else FAILED with the checks named, and "EARN A PLACE" in the pool 8 file is lowered to match.

## RESULT (8 Dec 2026, 20:38 AEST, one run, `bss_result_v1.json`): BUY side SURVIVES the stress (not beyond the search); SELL side FAILED.

**BUY (card v3 buys from 2019, 230 trades; shares before cost).**
- With big tech not lagging: +123.8c (152). Lagging: +30.9c (78). Gap 92.9c.
- Chance: p = 0.023. Beyond one look; NOT beyond tonight's search (bar 0.0036 for fourteen looks).
- Dose: PASS, in order: most lagging third +43c, middle +89c, most leading +145c.
- One stock: PASS: the gap is +71 to +92c with any one stock left out.
- Years: PASS by the rule (3 of 4 counted): 2020 +157c, 2022 +116c, 2024 +19c, **2025 -32c** (21 against 10 trades). 2019 and 2023 had too few lagging buys to count.
**SELL (348 trades).** Gap 27.9c, p = 0.28; flips sign with Amazon left out; 2020 -61c. FAILED: no sell-side sort. "EARN A PLACE" in the pool 8 file now reads: buy side only.

- Where this leaves the big-tech vote: one use survives being attacked: do not take a card BUY when big tech is lagging SPY over the last hour (it removes a third of the buys, the ones making +31c).
  It has an ordered dose and does not hang on one stock, which chance results usually fail. It is still a seen-data result at p = 0.02 after a search, and the most recent year went the other way.
- Open contradiction to settle next: on the priced calls the split flipped by period, but those were the frozen 1-point buys, not card v3's buys.
**Next:** the priced calls that are also v3 buys, split by big tech, with the dose and year checks; then reading R6 (v3 BUY with big tech not lagging) read forward from the rows already being stored.
