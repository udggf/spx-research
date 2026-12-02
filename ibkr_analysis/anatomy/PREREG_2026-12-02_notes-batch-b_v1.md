# PREREG NB-B: the owner reads, Batch B. The fused gates one at a time, plus the fair re-check of the hourly-candle read

**Status:** plan, committed before the run. Claude, 2 Dec 2026, about 20:55 AEST (train2 clock). Identification checks ("is the read right?"). No model, no rule, no book touched.
**Owner:** "Go batch b". Catalogue: `OWNER_NOTES_CATALOGUE_2026-12-02_v1.md` (R2b, R5, R9, R12, R13, R15) and the re-check of R3 that Antigravity asked for.
**Rules in force:** `PLAN_2026-12-02_next-design-mitigations_v1.md`. Both reserved years are excluded by `holdout_2021.py` (`keep` on the decisions and on the price bars, then `refuse`).

## Data and statistic (the same for every check)
- SPY, every 5-minute decision 09:45 to 15:40, from `ag_a12_dataset.npz`, rows allowed by `keep`: Dec 2018 to 22 Dec 2020, and 10 Jan 2022 to 19 Nov 2025.
- Outcome: SPY move from the next minute close to 30 and 60 minutes later, and to 15:55, in cents at $680, signed by the side the read gives.
- Each read against a NAMED, MATCHED base (the same situation without the thing the read adds). Difference of means over all rows of both groups, day-clustered standard error. No pairing on days.
- **VALID READ:** |t| at least 2 at 60 minutes over all rows, the same sign in both periods (2019-2020; 2022 to Nov 2025), and in the direction he states. A |t| of 2 or more the other way is reported as OPPOSITE. Otherwise NOT SHOWN. The 30-minute and to-close figures are printed beside it; a read that shows only at 30 minutes is reported as such and is not a pass.
- **Ten judged checks.** At this bar about one in two batches of ten gives one false pass. Sizes are reported beside the 5.7-cent cost: a valid read is not a profitable rule.
- No threshold is revisited after the result.

## The checks, as coded (his words in quotes)
"Short-timeframe turn" is the TF1 state: the 1-minute and 5-minute midlines both sloping one way (beyond 0.5) and price on that side of the 1-minute midline. "Higher frames" are the 15-minute, 1-hour, 4-hour and daily band positions; "stretched" is 0.70 of the band or beyond, as the models count it.

1. **R3 up, fair base** ("the 1h candle changing colour from a low"). Read: the last hour closed down and the forming hour has moved up at least 0.15 of an hourly range (the flip flag). Base: the last hour closed down and no flip. Side: up.
2. **R3 down, fair base.** The mirror: last hour closed up, forming hour down 0.15; base: last hour closed up, no flip. Side: down.
3. **R2b bullish** ("opened lower then pushed higher"). Read: the day opened at least 0.2% below the prior close and price is now at least 0.25 of a daily range above the open. Base: the same gap down, price not that far above the open. Side: up.
4. **R2b bearish** ("opened higher, now lower"). The mirror, base alike. Side: down.
5. **R5a, what the turn adds to the stretch** ("higher frames stretched and 1m / 5m turn"). Read: at least 2 higher frames stretched one way and a short-timeframe turn the other way. Base: the same stretch without that turn. Side: against the stretch.
6. **R5b, what the stretch adds to the turn.** Read: as in 5. Base: the same short-timeframe turn with no higher frame stretched against it. Side: the turn.
7. **R9 solid against star** ("a confirming candle must be solid; a star does not confirm"). Situation: price in the far half of its 5-minute band (0.5 or beyond) and the decision 1-minute candle closes back the other way. Read: that candle is solid (body at least 60% of its range and at least its own 20-bar median body). Base: it is a star (body 30% of its range or less). Side: the candle direction.
8. **R12 entering into a stretch** ("never enter into a stretch; wait for a pullback"). Direction = the 5-minute midline slope (beyond 0.5). Read: price at 0.85 or beyond of BOTH the 1-minute and the 5-minute band in that direction. Base: the same direction, not stretched on either. Side: the direction. **His read is right if the difference is negative.** Printed beside it, not judged: the stretch against a pullback (price back at or through the 1-minute midline, same direction).
9. **R13 everything stretched** ("if all timeframes are stretched, do not enter"). Situation: at least 3 of the 4 higher frames stretched one way. Read: the 1-minute and 5-minute bands are stretched the same way too (0.85). Base: they are not both stretched. Side: against the stretch (the reversal he would otherwise look for). **His read is right if the difference is negative.** Printed beside it, not judged: all 4 of 4.
10. **R15 lower lows stopped** ("oversold and still breaking down: wait until the lower lows stop"). Situation: at least 1 higher frame stretched down and price in the lower half-band of the 5-minute (-0.5 or beyond); the mirror for tops. Read: the last 5 one-minute lows did not undercut the low of the 15 bars before them. Base: they did. Side: against the stretch.

## What a result changes
- A read that passes goes to Antigravity for audit, then to the list of reads to be encoded the way he states them (plan item 4). Nothing is built from it before that.
- A read that fails is not dressed up. Its gate stays out of the next design unless the owner gives a wording that differs from the coding above; a new wording is a new check with its own plan.
