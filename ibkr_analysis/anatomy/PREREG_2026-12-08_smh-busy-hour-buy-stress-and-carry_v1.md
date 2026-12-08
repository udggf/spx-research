# Chips (SMH) busy-hour buy: stress checks, clean day count, and whether SPY carries it (written 8 Dec 2026, 21:20 AEST, before any run)

Owner, 8 Dec 2026 evening: "keep trying smh". Seen-data lead from tonight (SMH CARRIES in shares: +70c on 253; its new days +65.5c on 57). FITTED: SMH was one of six funds looked at. Each check can fail.
Shares, 2019-20 and 2022 - 19 Nov 2025, 9c. Nothing frozen is edited.

## Checks (`xs_train2_v1.py`, one run)
0. **Units.** SMH's move column against the move recomputed from SMH's own minute bars (close of t+61 minus close of t+1, in cents). Reported: ratio and correlation. If the ratio is not 1 the cents in tonight's fund file
   are restated in SMH's own cents and as % of SMH's price; the 9c cost is then also shown as 0.02% of price (SPY's cost in proportion).
1. **Clean count.** Days a year with a buy, no day twice: SPY part 4, + DIA, + SMH (no QQQ / IWM in between). SMH-ONLY trades = SMH buys on days with no SPY buy and no DIA buy.
2. **Chance.** All SMH card buys, and the SMH-only trades, each against random draws of the same number of SMH busy hours within each year (10,000 draws): p = share of draws with a mean at least as high.
3. **Years.** SMH-only trades by year (8 or more to count): positive in all counted years but at most one, with 3 or more counted.
4. **Carry.** In SMH-only hours, what SPY itself did over the same next hour (mean in SPY cents, % of hours up). This says whether a SPY call could carry the trade (SPY quotes are on hand; SMH option quotes are not).
Reading, written first: SMH-ONLY HOLDS if its mean is above zero in both periods, check 2's p for SMH-only is at or under 0.05, and check 3 passes. WORTH PRICING AS SPY CALLS if also SPY rose in 55% or more of those hours with a mean above +20c.
Otherwise the SMH lead is lowered to "re-trades SPY's days" and no quote pull is proposed.
