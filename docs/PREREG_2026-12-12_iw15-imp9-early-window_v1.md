# PREREG 2026-12-12 (~03:20 UTC) - IMPROVEMENT 9: v1.3 dip rule, enter only in s 60-300 ("pay too much, return too little" - Fable's choice), v1

Source: owner's request + Fable review `reviews/fable_pay_review_answer_v1.md` (thread iw15-design, $0.48). Written before the 12 Dec recordings are run (job starts 00:20 UTC 13 Dec).
Motivation (705 dip fills, mostly the PMData days where the dip rule was found): s 60-300 +7.8c (352) vs s 300-600 -1.2c (353); price-scaled edge rejected (edge does not rank outcomes);
price cap rejected (non-monotone, the 60-65 hole is in-sample only). Boundary 300 = item-3 grid boundary, fixed before this table. Expected real gain <= 2-3c, ~half the fills.

## Rule
v1.3 unchanged except: an entry is allowed only if the decision second s is in [60, 300]. (With "first fillable signal" entries this is exactly the subset of v1.3 trades with s <= 300.)
## Tests
1. **12 Dec tonight (kill check only):** split the dip-rule fills at s <= 300 vs s > 300. KILL the idea if (early c/share - late c/share) < -5c. Otherwise it stays a candidate. Cannot confirm (one day, ~+-6c).
2. **13-17 Dec judge:** the early/late split of S1 (dip) is REPORTED, descriptive and unjudged (not a third secondary; S2 already covers s 60-300 for its band).
3. **Confirmatory: fresh week 19-25 Dec, once:** early-window v1.3 >= +2c a share, day-block lower 95% > 0, AND early minus late > 0. Only then a live change is proposed.
## Live
No change to the live v1.3 now (Fable: the high-price bets are fair at their price; loss per order bounded at $4, $120/day cap, markout stop).

## AMENDMENT 1 (12 Dec ~03:40 UTC, before the 12 Dec run): no one-day kill
Gemini Carbon (reviews/carbon_pockets_answer_v1.md, $0.20): one day carries ~7-9c of noise, so a 1-day P&L kill is a coin flip that can kill a working rule.
Adopted: the 12 Dec early/late split is REPORTED ONLY (the job still prints it; the word KILL in its line is to be ignored). The confirmatory test stays 19-25 Dec, once.
