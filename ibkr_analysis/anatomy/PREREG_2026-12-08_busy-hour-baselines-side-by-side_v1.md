# PREREG: what carries the busy-hour edge - busy hours themselves, fading the last hour, or the card (written 8 Dec 2026 ~09:42 AEST, before any number)

Owner: "Do it". From the Fable audit (finding 11) and the 2021 first-quarter read, where every busy hour bought made +27c, fading the
last hour about +50c, and the card's direction lost.

## Data
Every decision row 10:35 .. 14:35 in four periods already read for the card: 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023,
2 Jan 2024 - 19 Nov 2025. No new days are opened. Busy = the last hour's realised volatility above the frozen slot cutoff. Outcome close
t+1 to close t+61, cents per $680; cost 9c a trade.

## Six rules, each on busy hours (and, beside, on the other hours)
1. EVERY: buy every busy hour.
2. FADE: buy after a down hour, sell after an up hour (last hour = close t against close t-60).
3. DIP: buy only after a down hour.   4. RIP: buy only after an up hour.
5. CARD 2: buy when the card's net score >= 2 (the frozen rule; numbers known).
6. CARD ANY: trade the card's side whenever |net| >= 1.

## Reported
Per period and pooled: trades, mean before and after cost, right %, day-unit score after cost, and the mean in units of the hour's own
volatility. Per regime (prior close against the 200-day average; prior VIX against 20; as in `hbr_train2_v1.py`, daily closes of 2021
enter the 200-day average as look-back only). Rules 1-4 minus the all-hours mean of the same period, so a rising market is not counted
as an edge.

## Words
- STEADY: mean after cost above zero in all four periods AND pooled score >= 2.5. Otherwise NOT STEADY.
- Said now: every period here has been read for nearby cells and the 2021 quarter has shown rules 1 and 2 positive, so STEADY is a
  screen result, not a confirmation. Six rules: about one in thirty would reach it by chance.

## What follows
A STEADY rule other than the card's becomes the base of the next design (single calls for buys, single puts for sells, priced at real
quotes on the option days on file, rule first) and gets its own forward paper record. If only the card is steady, the card stays the base.
If none is steady, the busy hour marks size, not direction, and the next design is a volatility one (a single option bought for the move).
