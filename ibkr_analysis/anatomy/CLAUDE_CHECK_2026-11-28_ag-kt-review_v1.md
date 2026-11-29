# Claude's check of Antigravity's knowledge-transfer review (ag_kt_review_v1 / ag_kt_proposal_v1), 28 Nov 2026
Checked independently (own code, not AG's scripts):
1. **Step 7 exit "skill" artefact: CONFIRMED.** moomoo SPX / SPY option contracts: 581 flat-to-flat round trips, 114 contracts with more than one
   round trip, which `owner_real_trades_decompose_v1.py` glued into one position each (first deal -> last deal). AG's second point (the SPY move
   counted from the close of bar m-1, i.e. before his entry inside minute m) is also right in principle. The "exit timing skill" claim is withdrawn.
2. **Step 6 chosen setting is ~all buys: CONFIRMED.** Confirm set 4,085 marks on 515 days, 99.5% Buy; always-buy on the same marks = the same
   +0.0089%; day-clustered t = 1.65. The "beats placebo" line in PREREG_2026-11-27_copy-bot-optimise_v1 is withdrawn (FAIL verdict unchanged).
3. **Full-screen calls are more copyable: CONFIRMED.** Copy model v1 leave-one-out, 3-class: all 120 55.8% (baseline 49.2%); m069+ only (4h / D
   on screen, 51 calls) 62.7% (baseline 45.1%, +17.6 points); m000-068 52.2% (baseline 55.1%, no better than guessing).
Not re-checked: AG's step-2 delay numbers, the learning-curve extrapolation (~8,700 labels to 75%), the power numbers (140-202 option trades).
