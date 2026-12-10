# Put rule from the two steadiest down votes: 1-hour RSI and daily Bollinger turning low (written 8 Dec 2026, 21:23 AEST, before any run)

Owner, 8 Dec 2026 evening: "keep trying the put rule". From tonight: in busy hours the Bollinger-down vote was right in 7 of 7 years and the RSI-down vote in 6 of 7. IDEA, seen years
(2017-2020, 2022 - 19 Nov 2025), FITTED (both votes were chosen on these years). No new pricing, no pull. Nothing frozen is edited.

## Forms (fixed now; busy hours; no card up vote of the four showing)
- **R (reference):** RSI vote down. This is the filed RSI-down signal (card v3 SELL).
- **P1:** RSI vote down AND Bollinger vote down, same hour.
- **P2:** Bollinger vote down (with or without RSI).

## Shares (`ppr_train2_v1.py`, one run): sold at the close of t+1, bought back at t+61, less 9c
Per form: trades, trades a year, mean, right %, day-unit score, by year (8 or more trades to count), and chance: 10,000 random draws of the same number of busy hours within each year, p = share with a mean at least as good.
SHARES PASS = mean above zero, p at or under 0.017 (three forms), positive in all counted years but at most one with 5 or more counted.

## Puts already priced (the 335 RSI-down puts of `bho_trades_v1.csv`, real quotes, in the money; one put per signal hour)
- P1 = those puts whose hour also has the Bollinger vote down. Return a trade, winners, score, by year; against the remaining RSI-down puts with 10,000 shuffles within year (p).
- P2 cannot be priced from this file where RSI is not down; only its share result is read.
- PUT RULE CANDIDATE (P1) = shares pass AND puts mean 5% or more, score 2.0 or more, positive in all counted years but at most one with 4 or more counted.
  BETTER THAN RSI ALONE only if the shuffle p is at or under 0.05 as well. Otherwise the wording says exactly which part failed.
- Said first: P1 will be a small rule (a few to ten trades a year). It can add put days; it cannot be confirmed quickly.

## RESULT (8 Dec 2026, 21:24 AEST, one run, `ppr_result_v1.json`): P1 is NOT A CANDIDATE (shares p, put score, put years). The combination adds nothing; the RSI-down signal alone remains the put side.

**Shares (sold for the next hour, after 9c; chance = random busy hours of the same years).**
- **R, RSI vote down:** 398 trades (51 a year, 24 days a year), +64.7c, 58% right, score 3.63, **p = 0.0001**; 6 of 7 counted years positive (2023 -21c). SHARES PASS.
- **P1, RSI and Bollinger down together:** 61 trades (8 a year, 4 days a year), +61.5c, score 2.29, p = 0.058; only 3 years have 8 or more trades. No better per trade than R and seven times rarer. FAILS (p, years).
- **P2, Bollinger down:** 147 trades (19 a year), +42.8c, score 1.88, positive in 7 of 7 years, p = 0.040 against a bar of 0.017 for three forms. FAILS on chance; steady but small.
**Puts already priced (real quotes, in the money).**
- P1: 48 puts, +5.2% a trade, 50% winners, score 1.03; only 2020 (-2.0%) and 2025 (+22.4%) have 8 or more.
- The other RSI-down puts: 287, +6.0%, 52% winners, score 1.95; 6 of 7 years positive (2018 +4.1, 2019 +5.3, 2020 +5.7, 2022 +10.6, **2023 -7.3**, 2024 +4.7, 2025 +15.3%).
- Gap P1 minus the rest: -0.8 points, p = 0.57. Adding the Bollinger vote does not improve the put.
- Mechanism: the two votes are not independent readings. Bollinger-low is a slow, daily condition that is on for whole stretches; inside those stretches the hour's RSI roll-over is what times the fall.
  Requiring both just keeps a sixth of the same trades.
- Where the put side stands: RSI-down in a busy hour clears chance strongly in shares and is positive in 6 of 7 years as real puts at about +6% a trade, 2023 (the steady grind up) the losing year.
  It is still a seen-data candidate: the vote was chosen on these years, and the reviews' power figure (about 800 puts to establish) stands.
**Next:** the put side's missing piece is a forward record in option money (shares only today). That needs the owner's yes to a Databento amount for forward PUT quotes, as the calls had;
at about 50 puts a year and the call book's cost per trade, a US$5 cap would last well over a year. Until then R1 / R3 keep recording in shares.
