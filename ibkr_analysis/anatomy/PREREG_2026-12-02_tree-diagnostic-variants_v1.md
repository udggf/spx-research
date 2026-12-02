# PREREG TD1: turning two arguments of the autopsy into measurements (diagnostic re-fits of the frozen tree)

**Status:** plan, committed before the run. Claude, A-line, 2 Dec 2026, about 21:20 AEST. **Owner:** "ok carry on in meantime of our autopsy" (while Antigravity audits it).
**What this is:** a diagnostic on SPENT data. The frozen tree's recipe is re-fitted with one thing changed at a time, to see whether the two causes the autopsy ARGUED for are real. It designs no book: nothing here is started as a forward ledger, and whichever variant looks best on the spent months is partly luck by construction. The running books are not touched; the re-fits are written to their own folder (`~/mm/ag_work/tree_diag/`).

## 1. The two arguments being tested (the autopsy's claims 4 and 6, the ones marked least certain)
- **Claim 4: "it learned win rate, not profit, because of how it was scored in training."** The autopsy blamed the floor on losses (-150). On reflection the stronger suspect is the fitting method: a Huber loss with a width of 75 treats every miss larger than 75 as if it were 75, whatever the floor is. So the floor and the Huber loss are separated here.
- **Claim 6: "a quarter of it memorises kinds of days."** Four inputs that are the same all day (VIX, its 5-day change, the opening gap, the daily RSI) take 22% of the gain. If they are memory, removing them should cost nothing on unseen months.

## 2. The re-fits (same data, same 70 inputs unless stated, same 5 seeds, train to 31 Oct 2025, early stopping and quantile on Nov 2025 - Apr 2026 by the recipe's own rule)
| Variant | Floor / ceiling on the target | Fitting loss | Inputs |
|---|---|---|---|
| V0 | -150 / +250 (as trained) | Huber 75 (as trained) | all 70 |
| V1 | -1000 / +1000 | Huber 75 | all 70 |
| V5 | -150 / +250 | squared error | all 70 |
| V2 | -1000 / +1000 | squared error | all 70 |
| V3 | -150 / +250 | Huber 75 | 66 (the four day-level inputs removed) |
| V4 | -1000 / +1000 | squared error | 66 |
V0 must reproduce the saved model's sealed-month result (179 trades, +2.61 cents) or the run stops.

## 3. What is measured, on the sealed months (May-Oct 2026, 127 days, no cap, no gap) and on the tuning months (Nov 2025 - Apr 2026)
- At its trades: number, winners, average winner, average loser, the ratio loser / winner, mean, day-clustered t, which exits it chose.
- Over all decisions: winners and average result by tenth of its score, and the rank correlation of score with result.

## 4. How it is read (fixed now)
- **Claim 4 is SUPPORTED** if a squared-error fit (V5 or V2) both (a) brings the loser / winner ratio at its trades from about 1.9 down to 1.4 or less, and (b) raises the rank correlation of score with result on the sealed months above V0's 0.04 by at least 0.02. If only V1 does it, the floor is the cause; if only V5 / V2, the Huber loss. If neither, the claim is **NOT SUPPORTED** and the autopsy is corrected.
- **Claim 6 is SUPPORTED** if V3's sealed-month mean is within 5 cents of V0's or better (the day-level inputs added nothing on unseen months). If V3 is more than 5 cents worse, they carried something and the claim is **NOT SUPPORTED**.
- **No variant is called better.** Six variants on 127 spent days cannot rank models. A variant that changes the SHAPE of the trades (ratio, score against result) says something about cause; its mean result says almost nothing.

## 5. Cost
- None. About 50 minutes of train2 CPU at low priority.
