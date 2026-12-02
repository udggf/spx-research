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
