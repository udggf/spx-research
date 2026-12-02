# Review: why cycles A11 to A15 failed, and what we can change

Written 2 Dec 2026, about 10:55 AEST, by Claude, on the owner's word: "Pause have a review what we can try change for failures then commit". Runs are paused. Nothing in this file has been run; every change below needs its own plan committed before a run.

## 1. Where we stand

Five runs of the context-switch model (A11 to A15), all on SPY, all scored against the same four bars.

| Cycle | What it was | Walk-forward 2022 to Oct 2025 (cents a trade, t) | Nov 2025 to Apr 2026 (cents a trade) | Real 1DTE quotes (a trade) |
|---|---|---|---|---|
| A11 | Antigravity's design, every minute | +10.73, t 0.60 | -9.80 | -4.62% |
| A12 | 5-minute decisions, within-day target (flawed, withdrawn) | +7.31, t 0.78 | -4.80 | -2.12% |
| A13 | A12 with 40 passes | -2.15, t -0.25 | +5.03 | -1.17% |
| A14 | Clean target, 9-cent cost, risk-adjusted | +14.53, t 1.69 | +3.77 | -1.73% |
| A15 arm B | A14 + cross-market inputs, rolling threshold, volatility scaling | +15.29, t 2.25 | +1.30 | -1.41% |
| A15 arm A | Same without the cross-market inputs | +3.50, t 0.41 | +49.06 | +5.55% |

The bars need +12 cents with t of 3.0 on the walk-forward years, and a profit with t of 2.0 on real option quotes. No run has met either.

## 2. The failures, with the evidence

| # | Failure | Evidence |
|---|---|---|
| F1 | The newest six months do not pay | Nov 2025 to Apr 2026 is flat or negative in A11, A12, A14 and A15 arm B. |
| F2 | Too few trades for the noise | One trade swings about 240 to 280 cents. With about 1 trade a day over 4 years, a true +10 cents shows t of about 1.2. A t of 3 needs about 7 times as many trade-days. |
| F3 | Cost is about 9 cents of SPY move a trade | Measured on real quotes: 1.3% of the 1DTE premium (spread 0.65%, commission 0.47%). The $5 in-the-money strike was no cheaper. The gross edge is 7 to 15 cents. |
| F4 | The inputs hold little information | The score's rank correlation with real outcomes is 0.01 to 0.09. Only the top tenth of scores paid. |
| F5 | The result moves a lot between near-identical designs | A15 arm A is A14 with two small changes; the walk-forward mean went from +14.53 to +3.50. In the newest months the two A15 arms swap places. |
| F6 | The profit leans on wide-range days | With every trade sized by the day's normal range, A15 arm B drops from +15.29 cents (t 2.25) to +7.86 (t 1.41). |
| F7 | The same years have been read six times | Each new design was chosen after seeing the last result on 2022 to April 2026. A t of 2.25 here is worth less than on fresh days. |
| F8 | The shuffled model loses about 20 cents on Fold 4 in four of five runs | -19, -39, +8, -21, -19 cents. Not explained yet. It does not help a pass, but it means the leak check is noisy. |
| F9 | The option test is short | Real minute quotes exist only for Nov 2025 to Oct 2026; 123 days are open, the rest are the sealed months. |

## 3. What we can change

Ranked by what I would do first. "Cost" is Modal spend unless stated. Estimated spend so far on A11 to A15 is about US$3 to US$4 (not read from the bill); the limit set for this work was about US$8.

| Rank | Change | Fixes | What it is | Cost | My honest odds that it changes the verdict |
|---|---|---|---|---|---|
| 1 | **Freeze the design after one more round** | F7 | Stop choosing designs on 2022 to April 2026. After the next round, one design is frozen and judged only on new days: forward paper, and the sealed months if it earns them. | None | Does not raise the result; it makes the result believable. |
| 2 | **20 seeds, and trade only when the seeds agree** | F5, F8 | Same model, 20 seeds an arm instead of 4. Measure the seed-to-seed spread. Enter only when most seeds pick the same side and exit. Run 20 shuffled models to see whether the -20 cents is noise. | US$1.5 to 2.5 | Medium for a steadier result; low for a pass. |
| 3 | **Pool more symbols** | F2, F4, F5 | Train one model on SPY, QQQ, IWM and DIA together (minute history for all years is already on train2). Test on each. About 4 times the training rows and three more test sets. | Under US$2, plus a data build | Medium. It is also the cleanest check of whether the edge is real: a real one should show on QQQ too. |
| 4 | **Free new information: the event calendar and the VIX curve** | F4, F1 | Known-in-advance days and times (Fed, inflation, jobs reports, option expiry, month end) and the daily VIX term structure (9-day, 30-day, 3-month). All free, all known before the open. | Under US$1 | Low to medium. Event days are where the wide-range days come from (F6). |
| 5 | **Weight recent years more** | F1 | Train on a rolling 3 years, or weight recent rows more, so the model follows the market as it changes. | Under US$1 | Low to medium. It is the only change aimed straight at the newest-months problem. |
| 6 | **A plain tree model beside the neural one** | F5, F4 | Gradient-boosted trees on the same 90 context inputs, on train2's CPU. Steadier, and it shows which inputs carry the signal. | None | Low for a pass; high for understanding. |
| 7 | **Measure what a mid-price fill would really get** | F3 | A forward recorder that logs the quote at each paper entry and exit, to see how often a limit order at the mid price would have filled. If it fills, cost falls from about 9 cents to about 3. | None, but it needs live quotes and weeks of days | Unknown. It is the only item that attacks the cost. |
| 8 | **Price the option-chain history** | F4, F9 | Ask Databento for a free cost quote on SPY 0DTE / 1DTE quotes by minute for 2022 to 2025. The pull itself is paid and is the owner's decision. | Quote is free | Unknown until the quote is in. |

## 4. What I would not try again

- **More indicators of the same kind on SPY alone.** Six runs say the price, volume and indicator inputs are near their limit.
- **More passes or a bigger model.** A13 showed the model is at its best by pass 3 to 7 and then over-fits.
- **Any target that subtracts a same-day average.** A12's flaw.
- **Deeper in-the-money strikes to cut cost.** A14 measured it: no cheaper.
- **Cross-market minute returns as the new information.** A15: helped in the older years, hurt in the newest months.
- **Order flow and dealer gamma as direction inputs.** Cycle 22 and the GEX test already failed.

## 5. My recommendation

One round, then freeze:

1. **Round A16:** items 2, 3 and 6 together, written as one plan. That is 20 seeds with the agreement rule, the four-symbol pool, and the tree model as a control. Items 4 and 5 go in as two extra arms only if the Modal estimate stays under US$3.
2. **Freeze** the best arm by a rule written before the run (highest day-by-day t on the walk-forward years, and it must be above zero in the newest months).
3. **Start the forward paper recorder** on the frozen arm, with the quote logging of item 7 built in. New days are the only evidence that F7 cannot spoil.
4. **Get the free Databento quote** (item 8) so the owner can decide on it with a number.

What a pass would need, in plain terms: a gross edge of about 15 cents a trade is the best we have seen, and 9 of it goes to cost. For real money either the cost has to fall (item 7) or the edge has to be larger on the trades we take (item 2's agreement rule, item 3's extra data).

## 6. Open decisions for the owner

- Which items to run in A16, and the Modal ceiling for it.
- Whether the sealed months (May to Oct 2026) stay locked until a design passes all four bars, as now.
- Whether to ask for the Databento quote.
