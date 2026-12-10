# PREREG F1-RA: an independent re-check of the next-day call after a dip signal, and whether weighting the stake can be improved

**Status:** plan, committed before the run. Claude (A-line session), 2 Dec 2026, about 23:05 AEST by the server clock. Arithmetic on the 0DTE session's own per-trade files, read-only. No new quote is bought, no model, no forward book touched.
**Owner:** "All approved, try optimise weight allocation as well" (to the proposal of an independent re-check of this lead, since his plan now rests on it).
**The lead belongs to the 0DTE session** (cycles 29, 30, 33, 40, 47 in `CYCLE_LOG_0dte_v1.md`). This is a second pair of eyes, as Antigravity gives my work, not a new claim.

## What has already been done (so nothing here is called new)
- The lead in three stretches: 2022-26 +42.8% a trade (t 2.0, 62 trades, SPX; cycle 29, audited by Antigravity); 2016 to Apr 2022 +24.1% (t 2.0, 84 trades, SPY; cycle 30); 2013-15 +14.9% (t 0.85, 34 trades; cycle 47).
- **Sizing was already tested** (cycle 40, the account test): best growth about 30% a year at 10% of the account a signal at the money, or 20% one percent in the money; larger stakes lower the growth. Chosen on the whole history, which flatters it.
- Splits seen and not confirmed: first signal of a sell-off against later ones (strong in 2022-26, absent on the 84-trade line of 2016-22); by trigger (the three triggers do not rank the same way in the two periods).

## Part A. Re-check from the trade files
Files (train2, read-only): `~/mm/conf_v1/c47/cycle47_sessions_v1.csv`, `c30/cycle30_sessions_v1.csv`, `cycle29_sessions_v1.csv`. One common form across the three: the at-the-money call of the next listed expiry, bought at the close of the signal day, sold at 15:55 the next session (c47 and c30: column `r1601` on signal rows; c29: column `f1`).
1. Recompute for each period: trades, mean, t, winners, median, mean without the best 3, the same call on all other days, Welch t against it, by trigger, by year. **A figure that differs from the log by more than 0.2 of a point is a discrepancy and is reported as such.**
2. Three numbers the log does not have for the pooled 180 trades: the t with trades grouped into sell-off episodes (signals within 5 sessions of each other count as one); the mean without the best 5 and the best 10 trades; a resampling of whole episodes (5,000 draws) for the chance that the pooled mean is above zero and above 10%.
3. What it cannot check: the option prices themselves. Antigravity audited the pricing of the 2022-26 file; the two older files were reviewed inside the 0DTE session only. Re-pricing them from the raw quotes is a larger job, named at the end.

## Part B. Can weighting the stake beat a flat stake? Judged out of period
- Trades in date order, 2013 to 2026, growth compounded trade by trade: each trade multiplies the account by (1 + stake x return), return in fractions of the premium paid, floor -100%.
- **The allocations tried (84, all written here):** base stake 5, 7.5, 10, 12.5, 15, 20 or 25% of the account a signal; by trigger: equal / fear dip (A) doubled / ordinary dip (C) halved / ordinary dip skipped; by place in the sell-off: equal / first signal halved and later ones at 1.5 times / first signal skipped. No stake above 50% of the account (the owner's ceiling).
- **Leave one period out, three times:** pick the allocation with the highest growth on two periods, apply it unchanged to the third. Beside it, the same with the base stake only (seven choices, equal weights), which tests whether "10%" itself holds up.
- **Baseline:** flat 10% a signal, equal weights (cycle 40's best).
- **"WEIGHTING HELPS" only if** the picked allocation grows the account more than the baseline in at least 2 of the 3 held-out periods AND over the three together. Otherwise the answer is: keep the flat stake.
- Reported, flagged as flattered: the best allocation on all 180 trades at once, with its worst drop.
- Not modelled: whole contracts (a small account skips signals), the in-the-money form (covered by cycle 40; its trades do not exist for every period), tax.

## What I expect, said first
- Part A: the log's figures reproduce. The pooled mean is real in sign; grouped by episode the pooled t falls to somewhere between 1.5 and 2.2.
- Part B: **weighting will most likely NOT help out of period** (about one chance in four that it does). The triggers do not agree across periods, and 180 trades are too few to learn weights from. The base stake picked on two periods will land between 7.5% and 15%.
- Goal case, as the owner's rule asks: this cannot turn the lead into ten times a year; cycle 40 already showed about 30% a year at the best flat stake. The value of this run is to know how far the one surviving lead can be trusted, and whether a simple flat stake is the right way to hold it.

## RESULT (2 Dec 2026, about 23:15 AEST by the server clock)
Script `f1ra_recheck_allocation_train2_v1.py`, numbers `f1ra_results_v1.json` (train2). The 0DTE session's files were read only.

### Part A. The figures reproduce exactly
| Period | Trades | Mean a trade | t | Winners | Median | Without best 3 | Same call on other days | Welch t |
|---|---|---|---|---|---|---|---|---|
| 2013-2015 | 34 | +14.9% | 0.85 | 50% | +2.5% | -6.3% | -5.9% (630) | 1.17 |
| 2016 to Apr 2022 | 84 | +24.1% | 1.99 | 49% | -5.6% | +14.5% | -3.6% (1,507) | 2.24 |
| May 2022 to Nov 2026 | 62 | +42.8% | 2.01 | 48% | -29.4% | +22.3% | -5.0% (1,067) | 2.21 |

No discrepancy with the log in any figure. One signal day without a price in the first and third files, as the log states.

**The 180 trades together (new):**
- Mean +28.8% a trade; t 2.94 plain, 3.32 with trades grouped into 111 sell-off episodes. Resampling whole episodes: the mean is above zero in every draw and above +10% in 99% of them; 5th to 95th percentile +15% to +44%. (I expected the grouped t to fall to 1.5 to 2.2. It did not: I was wrong on that.)
- **It leans on a few trades:** the median trade loses 6.5%; 49% win; the 10 best trades make 67% of the total gain; without the best 5 the mean is +17.8%, without the best 10 it is +9.9%.
- By trigger: A +58.3% (37), B +32.7% (50), C +15.0% (93). C, half of all trades, made +2.6% and +2.0% in the two older periods and +38.3% in the newest.
- First signal of a sell-off +14.0% (111); later signals +52.6% (69).

### Part B. Weighting the stake by trigger or by place in the sell-off does NOT help out of period
| Held out | Picked on the other two | Picked: growth a year (worst drop) | Flat 10%: growth a year (worst drop) | Flat stake picked on the other two |
|---|---|---|---|---|
| 2013-2015 | 20% base, A doubled, first halved | +21.5% (-48%) | +13.7% (-28%) | 20%: +16.3% |
| 2016 to Apr 2022 | 25% base, A doubled, first skipped | +23.7% (-84%) | +27.5% (-47%) | 20%: +41.6% |
| May 2022 to Nov 2026 | 25% base, C skipped | +41.7% (-83%) | +50.5% (-37%) | 20%: +71.7% |

- **By the written rule: WEIGHTING DOES NOT HELP.** The picked weighting beats the flat 10% stake in 1 of 3 held-out periods and loses over the three together (total growth 3.47 against 3.76), with drops of 48% to 84%.
- **Why:** the weightings that look best on two periods (skip the ordinary dip; skip or halve the first signal; double the fear dip) are not the ones that are best on the third. With every one of the 180 trades at once the best weighting shows +77% a year: that figure is fitted to the same trades it is scored on and the leave-one-out test says not to believe it.
- **The size of the flat stake is a real choice, and it is a trade between growth and drops, not a free gain.** On all 180 trades, growth a year by flat stake: 5% +17.7%, 7.5% +25.2%, 10% +31.7%, 12.5% +37.1%, 15% +41.1%, 20% +45.2%, 25% +43.7%. Growth peaks near 20% and held up out of period in all three folds, but the 0DTE session's account test (cycle 40, whole contracts, 2016-2026) found a worst drop of about 81% at 20% against 41% at 10%. This run does not model whole contracts, so its growth figures are a little flattering.
- **Note on 2021:** the 19 dip-call trades of 2021 are in the 0DTE session's file from cycle 30 and were already public in the log; nothing of the A-line's reserved 2021 minute data was opened.

### What this says about the lead
- The arithmetic is right, and pooled over three separate stretches it is the strongest thing on file (t about 3; positive in each stretch; clearly above the same call on other days).
- It is a lumpy bet: half the trades lose, the middle trade loses, and a handful of very large winners carry it. That is why the stake matters more than any weighting.
- Unchecked by anyone outside the 0DTE session: the option prices in the two older files. **Next test, named:** re-price a random 30 of the 118 older trades from the raw quotes with separately written code, and compare trade by trade.

## Amendment 1 and re-run (2 Dec 2026, about 23:25 AEST): the 2022-2026 leg read from the right file
The 0DTE session replied after the first run: the `f1` column of `cycle29_sessions_v1.csv` is the original trade entered at 15:55, before the signal's 16:00 close is known (Antigravity had caught this). The right 2022-2026 leg is `cycle33_sessions_v1.csv`, rows `grp == "DIP"`, column `ATM` (entry at the 16:01 ask), the file cycle 40 used. I had read the flawed column. Re-run with the right file; nothing else changed.
- **2022-2026 leg:** 62 trades, +43.7% a trade (t 1.99), winners 47%, median -41.0%, without the best 3 +21.2%; other days -4.7% (1,065); Welch t 2.17. (First run with the 15:55 entry: +42.8%, t 2.01.)
- **Pooled 180 trades:** +29.1% a trade, t 2.92 plain, 3.29 by episode (110 episodes); without the best 5 +17.3%, without the best 10 +9.5%; the 10 best are 69% of the gain; median -6.5%; first signal +14.5% (110), later +52.1% (70); triggers A +58.3% (37), B +33.3% (50), C +15.2% (93); episode resampling: above zero in every draw, above +10% in 98.9%. These match the 0DTE session's own pooled figures (+29.1%, t 2.92, +17.3%, +9.5%).
- **Part B:** unchanged in every conclusion. Picked weighting beats flat 10% in 1 of 3 held-out periods; totals 3.49 against 3.78; WEIGHTING DOES NOT HELP. Flat stake on all 180: 5% +17.8% a year, 10% +31.9%, 15% +41.2%, 20% +45.1%, 25% +43.5%.
- **Two cautions from the 0DTE session, which I accept:** the three legs are not one form (2013-2022 is the next listed expiry on SPY, 1 to 5 sessions out; 2022-2026 is the next-session expiry on SPX), and 2022-2026 is where the lead was found, so a pool that includes it is biased upward. Without that leg: 118 trades, +21.4% a trade, t 2.16 (its figure).
