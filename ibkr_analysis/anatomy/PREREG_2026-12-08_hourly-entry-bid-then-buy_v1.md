# Hourly card entry, second look: bid first, buy anyway if not filled (written 8 Dec 2026 ~01:13 AEST = 7 Dec 15:13 UTC, before any number)

Improvement queue item 1. **This is a second look:** three entry forms were tried tonight (`PREREG_2026-12-08_hourly-entry_v1.md`, all FAIL because
the bid missed half the trades and the missed ones paid). This is the fourth form, the only one that misses no trade. Frozen record NOT touched.

## Rule
At a 3-point signal at minute t: rest a bid 0.03% under the close of t for bars t+1 .. t+5 (filled only when a bar trades strictly below the bid,
at the bid). Not filled: buy at the close of t+6. Out at the close of t+61 as the card. 9c cost per $680.

## Data
The frozen card's trades as listed by the entry test (`hen_trades_{build,check,early}_v1.csv`), the same three periods and bars. Shares only: a
share pass is needed before option quotes are priced for it.

## Bar
**PASS:** after-cost mean per trade at least 2 cents above buying at once in all three periods (same trades, same count). Else **BUY AT ONCE STAYS**.

## Beside the verdict
Filled share; gain on the filled trades; cost of the late entry on the unfilled trades; by up / down hour.

## One run
`hen2_train2_v1.py`, `hen2_result_v1.json`.

## Expected
PASS 20%. Known before the run: the filled half gained about 6-16c against buying at once; the unfilled half ran away, so the late entry will cost.

---
# RESULT (8 Dec 2026 ~01:14 AEST; one run, `hen2_result_v1.json`)

**BUY AT ONCE STAYS.** After-cost cents per trade, buying at once -> bid then buy: 2022-25 14.1 -> 11.2 (-2.8); 2019-20 9.6 -> 2.7 (-6.9);
2017-18 9.1 -> 8.9 (-0.2). Bar was +2 in all three.

## Why
The bid filled on 50% / 44% / 36% of trades and saved 8.7 / 5.9 / 16.5 cents on those. The other half were the trades that moved up at once:
buying them five minutes late cost 14.4 / 17.0 / 9.5 cents each. In hours that ended up, the rule lost 4.8 / 11.2 / 3.2c a trade; in hours that
ended down it gained 1.2 / -2.1 / 4.7c. So a resting bid takes a few cents off the losers and gives back more on the winners, whichever way the
unfilled trades are handled (skipped: first test; bought late: this test).

**The entry question is closed: buy at the close of t+1.** Four forms tried on 8 Dec; no further entry forms without a new idea of why price
should dip after a signal.
