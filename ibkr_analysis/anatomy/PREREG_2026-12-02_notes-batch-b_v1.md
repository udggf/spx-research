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

## RESULT (2 Dec 2026, about 21:10 AEST): no check passes the written rule; one finding goes the OPPOSITE way
106,272 decisions on 1,476 days (20 Dec 2018 to 22 Dec 2020; 10 Jan 2022 to 19 Nov 2025). Difference against the matched base at 60 minutes, cents.

| # | Check | Moments (days) | Read | Base | Diff (t) | 2019-2020 / 2022-Nov 2025 | 30 min diff (t) | Reading |
|---|---|---|---|---|---|---|---|---|
| 1 | R3 hourly candle turns up, fair base | 16,173 (1,397) | +11.0 | -1.2 | +12.2 (2.53) | -0.1 / +18.4 | +8.3 (2.88) | NOT SHOWN by the rule: nothing in 2019-2020. The nearest miss |
| 2 | R3 hourly candle turns down, fair base | 15,049 (1,394) | +3.1 | -3.6 | +6.7 (1.28) | +14.4 / +2.8 | +2.2 (0.78) | NOT SHOWN |
| 3 | R2b opened lower, pushed higher | 8,517 (270) | +1.1 | +2.2 | -1.2 (-0.09) | -6.5 / +2.8 | -5.5 (-0.85) | NOT SHOWN |
| 4 | R2b opened higher, now lower | 9,180 (318) | +8.1 | -6.1 | +14.2 (1.60) | +7.4 / +15.2 | +9.1 (2.02) | NOT SHOWN (same sign in both periods, under the bar) |
| 5 | R5a stretch + short-frame turn, against stretch without the turn | 433 (148) | -44.9 | +0.8 | -45.7 (-2.25) | -97.4 / -10.8 | -26.3 (-2.25) | OPPOSITE |
| 6 | R5b the same moments, against the turn without a stretch | 433 (148) | -44.9 | +2.0 | -47.0 (-2.29) | -96.4 / -13.1 | -26.8 (-2.29) | OPPOSITE (the same 433 moments as check 5: one finding, not two) |
| 7 | R9 solid candle against a star | 5,630 (1,448) | +1.6 | +1.6 | +0.1 (0.02) | +8.2 / -4.2 | -3.6 (-1.25) | NOT SHOWN |
| 8 | R12 entering into a stretch against not (he expects negative) | 2,940 (1,156) | -0.3 | -1.6 | +1.3 (0.25) | -16.4 / +10.1 | +2.5 (0.67) | NOT SHOWN |
| 8i | R12 stretch against a pullback to the 1-minute midline (not judged) | 2,940 | -0.3 | -0.9 | +0.6 (0.11) | -17.8 / +9.9 | +2.2 (0.58) | info: no difference |
| 9 | R13 everything stretched, 3 of 4 (he expects negative) | 1,500 (579) | +13.1 | +6.8 | +6.3 (0.83) | +36.8 / -9.8 | +2.6 (0.56) | NOT SHOWN |
| 9i | R13 all 4 of 4 (not judged) | 682 (308) | +17.8 | +25.8 | -8.0 (-0.64) | +43.6 / -31.5 | -1.8 (-0.25) | info: no difference |
| 10 | R15 lower lows stopped against still breaking | 13,078 (1,455) | +2.1 | -0.1 | +2.2 (0.79) | +0.7 / +2.9 | +1.4 (0.71) | NOT SHOWN |

**Reading.**
- **R3 (hourly candle turning up) survives the fair base overall** (+12.2 cents, t 2.5; 30 minutes t 2.9; to the close t 2.2) **but not the both-periods test:** it is zero in 2019-2020 and +18 cents from 2022. By the written rule it is NOT SHOWN. Batch A had passed it with 2021 inside its first period and an easier base; the 2021 figure cannot be looked at (reserved). It stays the best candidate among his reads and is the one to re-test on the reserved years inside a design, not alone.
- **R5 as coded loses:** when 2 or more higher frames are stretched and the 1-minute and 5-minute midlines have both turned against the stretch, the next hour went WITH the stretch by about 45 cents. Limits: 433 moments on 148 days, most of the size from 2019-2020 (the 2020 crash is in it), and the coding needs the 100-minute midline to have turned while the higher frames are still stretched, which is rare (0.46% of moments) and may be later than the turn he means. It agrees with step zero and MB1 (his reversal playbook did not hold).
- **The entry gates add nothing when taken alone:** solid against star (0.1 cents), entering into a stretch against not (+1.3; so the stretch entry the frozen tree makes 98% of the time is not worse than any other, and not better), everything stretched (not worse), lower lows stopped (+2.2).
- **Ten checks, no pass.** Together with Batch A (one pass that this batch weakened), sixteen of his reads coded as a condition at one moment do not identify the next hour. Section 3 of the catalogue already said why this could happen: his reads are sequences with memory and named levels, and these codings are snapshots. Batch C codes the sequence reads as he states them and is the next test.

**Audit (Antigravity, 2 Dec 2026): HOLDS.** Holdout isolation clean (106,272 rows, 1,476 days); the fair-base check of R3 reproduced (+12.23 cents, t 2.53; -0.11 in 2019-2020, +18.40 from 2022): NOT SHOWN stands.
