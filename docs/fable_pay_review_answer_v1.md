**1. One enhancement: a time cap, not a price rule**

Rule: v1.3 enters only when the decision second s is in [60, 300]. Everything else stays unchanged.

- **Why time.** In your table s 60-300 earns +7.8c on 352 fills and s 300-600 earns -1.2c on 353. Item 3 showed the same pattern on cell A (early windows beat later ones in every band), although mostly on the same days. It also has a mechanism: slow information matters early, and later the price has absorbed it.
- **Why 300.** It is the grid boundary fixed before this table existed and the edge of S2's window, so it is not tuned here.
- **Why not a price-scaled edge.** Your own table shows q minus price does not rank outcomes (+2.9, +4.6, +0.5). Any k in q >= ask + fee + k*ask would be fitted to noise.
- **Why not an ask cap or cutting 60-65.** The price buckets are non-monotone, with the loss sitting between two winning buckets. The 60-65 hole exists only in the data where the rule was found (-13.3c on 137 fills) and reverses on the 16 out-of-sample fills. It has no mechanism and is most likely a few bad days.
- **What to expect.** The 9c early-late gap is about 2.5 standard errors before day clustering and was picked from several splits. I would expect a real gain of 2-3c at most, at the cost of half the fills.

**2. Honesty and where to judge**

- **Tonight (12 Dec).** Checking is honest if the rule is committed before the run, but one day gives roughly 60 early fills and about ±6c of noise. Register it as a diagnostic with a kill rule only: drop the idea if early minus late is below -5c. It cannot confirm anything.
- **13-17 Dec.** Do not add it as a third secondary. Report the early/late split there as descriptive and unjudged. S2 already uses s 60-300, so that judge speaks to it partly.
- **19-25 Dec.** This is the confirmatory test. Suggested bar: early-window v1.3 at least +2c a share, day-block lower 95% bound above 0, and early minus late above 0.
- **Cost.** Live and shadow logs already record s, so the test is free.

**3. Immediate safety-only ask cap: no**

- **It is not a safety problem.** Risking $4 to win $1 at an 80% win rate is what a 0.78 price means. The table shows those bands at +2.4 to +3.2c, with lower variance per share than the 0.55-0.60 band.
- **Loss is already bounded.** The worst case per order is $4 against $2.75, and the $120 daily cap limits the day.
- **A cap is a strategy change.** It removes the region S2 is registered to test and makes live fills stop matching the judged rule.
- **Real safety controls.** These remain the daily cap and the 10 s markout stop (mean at or below -1.5c over the first 40 fills).

If the owner wants less money per order, the honest lever is fewer orders per day.