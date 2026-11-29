# PREREG 2026-11-29: does Antigravity's "location gate" hold on the owner's real entries? (v1)

Filed 2026-11-29 15:49 AEST (Python zoneinfo clock), before any code was run. Owner asked: check whether the Location Gate effect
(ag_nison_recheck_v1.md, Check 7) "holds cleanly on the 470 set ... real or just small-sample noise / an artifact in N1/N2/N3".
Frozen bots, s045-s079 and Bot Check are untouched. Laptop only; the real-trade file is read only through the existing 470-set loader
(`candle_shape_copy_v1.py`, dates / entry minute / direction), never printed.

## Claim under test (Antigravity, n = 70 desk calls, 62 option-priced)
His Buy / Sell calls go the right way more often when an N1/N2/N3 signal is active (either direction: "agrees" 83%, "disagrees" 75%) than
when none or both fire ("none_or_mixed" 50%).

## Method
- Flag: Antigravity's own Check 7 code, reused exactly (`np_state`; functions from `ag_nison_recheck_v1.py`, store `ag_bot_core_v1`).
  "Active" = agrees or disagrees; "inactive" = none_or_mixed.
- Outcome: SPY 60 min later in his direction, from the close of minute t-1 (as Antigravity). No option pricing (real entries have no
  desk quote cut).
- Sets: (A) reproduction on Antigravity's 70 full-screen calls (must reproduce its numbers, else stop and report);
  (B) **the test**: his real US-hours entries in the 470 set (src != desk), which Antigravity could not open and which played no part in
  finding the effect.
- Pass (B): right-way rate active minus inactive >= +10 points, one-sided p < 0.05 by a day-clustered permutation of the active flag
  (10,000 shuffles within the set), and both "agrees" and "disagrees" individually above inactive. Otherwise the gate is not supported.
- Also reported (not a pass condition): how often the flag is active; a per-year split if n allows.

## RESULT (2026-11-29 ~16:10 AEST; location_gate_470_v1.py -> .out)
- (A) Reproduction: Antigravity's flag recomputed with its own functions matches its Check 7 rows 72 of 72.
- (B) His real US-hours entries, n = 372 on 121 days (flag active on 53%): active 48.5% right way vs inactive 50.0% (-1.5 pts);
  agrees 53.5%, disagrees 43.3%; permutation p = 0.65; day-bootstrap P(diff > 0) = 39%. 2025: 52% vs 51%; 2026: 29% vs 43%.
- **FAIL. The location gate does not hold on his real entries.** The 70-call effect (79% vs 50%) was most likely small-sample noise:
  it was one of several splits looked at, had no pass bar, and the "disagrees" bucket winning as much as "agrees" had no mechanism.
- Caveat: real entries are scored on SPY 60 min in his direction, not on his own exits or option prices.
- Deviation: the permutation shuffled single entries, not whole days as registered; the day-block bootstrap covers the clustering. Both are far from a pass, so the verdict does not depend on it.
