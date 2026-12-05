# Air pockets: do thin price zones make the option-money tree better? (5 Dec 2026; written before any option result has been read)

**Idea (Gemini Carbon, 5 Dec, idea 4):** at prices where few shares traded in the last two days, few resting orders are waiting, so SPY can cross that zone quickly. Fast moves are what a bought same-day option needs.

## What is added
- For each minute, the shares traded at each price in the last two sessions and today so far (each minute's volume spread evenly from its low to its high, 5-cent steps).
- Two inputs: how thin the zone just **ahead** of price is (one typical 15-minute move wide, in the direction of the option) and the zone just **behind** it, each against the average thickness of the whole profile (log scale). A zone nobody traded in counts as very thin. Signed the same way for calls and puts.
- They join the 18 inputs of the option-money tree. **Nothing else changes:** same days, plans, costs, model, trading rule and rehearsals (`PREREG_2026-12-05_option-money-tree_v1.md`).

## Pass, all of
- every pass condition of the option-money tree, with the lower bound taken at 1% instead of 5% because it is a second look at the same days; and
- a higher average result per trade than the tree without the two inputs.
- Run once, after the option-money tree's own run, with its own two rehearsals. If only this version passes, it is a lead, not a pass, until the reserved year confirms it.

**Expected:** about 5%. If it fails, thin zones add nothing the tree can use and the idea closes in this form.

Files: `om_ap_train2_v1.py`, `om_test_train2_v1.py` (`OM_AP=1`).

## Amendment 1 (5 Dec 2026, about 15:00 AEST; before any option result is read)
- Outside audit found that the 5-cent price bins were anchored on the whole day's low, so a later low could shift the morning's bins. Bins now sit on a fixed 5-cent grid. The tree it is added to has the 32 inputs of the option-money plan's Amendment 6.

## RESULT (5 Dec 2026, one real run): FAIL
- 1,096 trades: -1.4% of the premium a trade (2024 -1.4%, 2025 -1.3%), lower bound (1%) -3.2%, at 5 cents -3.2%. Marginally above the tree without thin zones (-1.5%), which is noise. Thin price zones add nothing the tree can use. The idea closes in this form.
