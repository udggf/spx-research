# Stress checks on the big-tech sort of card v3's share signals (written 8 Dec 2026, 20:37 AEST, before any run)

The put lead failed its stress checks tonight. The share-side sort from pool 8 (v3 BUY: small at or above zero +98c against below zero +22c; v3 SELL: at or below zero +69c against above zero +48c)
has not been stressed. Same idea, each check can fail. Busy hours, 2019 on (no stock bars before), shares, next hour in cents signed the trade's way. Seen data.

## Checks, for BUY and SELL apart (`bss_train2_v1.py`, one run)
1. Chance: gap as written in pool 8 (buy: small >= 0 minus small < 0; sell: small <= 0 minus small > 0); 10,000 shuffles of small within calendar year; p. Bars: 0.05 one look, 0.0036 beyond the search.
2. Dose: thirds of big7's raw value among the signals; buy passes if most leading > middle > most lagging; sell the reverse.
3. One stock: gap with each stock left out; passes if always above zero and never under half.
4. Years: gap by year (8 or more signals on each side to count); passes if positive in all counted years but at most one, with 4 or more counted.
Reading: SURVIVES = 2, 3, 4 pass and p <= 0.05; else FAILED with the checks named, and "EARN A PLACE" in the pool 8 file is lowered to match.
