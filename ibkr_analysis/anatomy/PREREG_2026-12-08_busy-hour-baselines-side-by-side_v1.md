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

## RESULT (8 Dec 2026 ~09:42 AEST; one run; `hbb_result_v1.json`; 9,851 decision rows, 2,451 busy)

**The plain busy-hour rules earn nothing. The card's direction carries the whole effect.** (before cost, busy hours)
- 1 EVERY: -1.7c on 2,451 (periods -10.8 / -10.5 / +4.8 / +4.6). NOT STEADY.
- 2 FADE: -2.2c (-11.5 / +5.6 / -1.9 / -6.7). NOT STEADY.   3 DIP: -3.6c.   4 RIP: +0.5c. NOT STEADY.
- 5 CARD 2 (buy at net >= 2): +75.7c on 193 trades, 117 days, right 65% (+77.8 / +131.3 / +52.7 / +34.1), score 3.77. STEADY. Positive in all
  four regimes (+65.6 to +150.7c). Outside busy hours +5.1c.
- 6 CARD ANY (the card's side at |net| >= 1, buys and sells): +56.6c on 1,379 trades, 648 days, right 58% (+43.0 / +74.7 / +51.6 / +49.7),
  score 5.39. STEADY. Regimes +35.9 to +68.1c. Outside busy hours +1.1c. In units of the hour's own volatility it is the same in every
  period (0.16 - 0.18), so it is not an artefact of bigger moves in some years.
- All-hours mean -1.0 / -0.8 / +2.8 / +1.5c: no market drift to subtract.

**Mechanism.** A busy hour by itself says nothing about the next hour's direction: buying it, fading it, buying its dip or its rise all
come out near zero in every period and regime. The 2021 first quarter (+27c for every busy hour, +50c for fading) was that quarter's
rising market, not a rule. What separates is the card: when it has a side in a busy hour that side is right 58-65% of the time and the
hour is large, so the cents are large; in quiet hours the same side is right about 51% and earns nothing.

**The limit on this (Fable audit, finding 1).** The card's weights were fitted on these same periods, in cents, so they lean on busy
hours. STEADY here is a screen. The one clean quarter (2021 Q1) had 1 + 13 buys and they lost. The next run refits the weights without
the period being tested.
