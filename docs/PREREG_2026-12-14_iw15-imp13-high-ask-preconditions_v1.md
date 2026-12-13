# PREREG 2026-12-14 (~22:40 UTC 13 Dec) - IMPROVEMENT 13: preconditions for entries at asks >= 0.70 (owner's research answer), screening on used data, v1

Source: owner's deep-research answer (pasted 14 Dec; saved RESEARCH_2026-12-14_owner-high-price-preconditions_v1.md). Written before any split below is computed.
Fee note: the research assumes a 7% taker fee. Our account's cash reconciliation (12 Dec: 14 buys, $0.31 total gap) matches 0.05 BTC / 0.01 others, so our fee schedule stands.
## Universe
Simulated fills with price >= 0.70 of (a) cell A (d2) and (b) the dip rule, on: DEV = PMData 6 days (WF-M grid); CHECK = our recordings 11 + 12 Dec (model_cut20261201).
All of these days have been read before: this is a SCREEN, not a judge. Program `iw15_imp13_precond_v1.py`.
## Preconditions (each splits the fills into pass / fail; thresholds from the research answer, fixed now)
- P1 lead: |z| >= 1.15 (z = our TWAP-adjusted distance in remaining sd, at the decision input second).
- P2 time: decision second s <= 480 (not the "minute 9-11 stuck at 0.70-0.78" zone).
- P3 spread: our token's ask - bid <= 0.01 at the entry second.
- P4 BTC alignment (ETH/SOL/XRP fills only): BTC's own distance D has the same sign as our side AND BTC |z| >= 0.5.
- P5 not lifting a stale ask: Binance move of our coin over the last 2 s is >= 0 in our direction.
- P6 orderly volatility: sd of 1 s returns over the last 5 min / over the last 60 min in [0.7, 1.6].
- P7 raw buffer: |D| >= 15 bp (BTC, ETH) or >= 30 bp (SOL, XRP).
## Reading (fixed now)
A precondition becomes a FRESH-WEEK candidate (19-25 Dec, judged once, with C1/C2/imp9 under Bonferroni) only if, for the dip rule: pass - fail >= +3c a share on DEV
AND pass - fail > 0 on CHECK, with >= 40 fills on each side in DEV and >= 15 on each side in CHECK. Seven splits on used data: one or two will pass by chance (stated).
No live change from this screen.

## RESULT (13 Dec ~22:45 UTC, one run; log in the commit message / train2 iw15/imp13_precond_v1.parquet) - NO precondition meets the pre-set rule
Dip-rule fills at >= 0.70: DEV 197 (+2.80c), CHECK 87 (+4.16c). pass | fail c/share (fills):
| | DEV pass | DEV fail | diff | CHECK pass | CHECK fail | diff | |
|---|---|---|---|---|---|---|---|
| P1 z >= 1.15 | -7.3 (7) | +3.2 (190) | -10.5 | -13.3 (3) | +4.8 (84) | -18.0 | almost never true at these prices: not usable |
| **P2 s <= 480** | +5.5 (161) | **-9.2 (36)** | +14.7 | +4.8 (70) | +1.6 (17) | +3.1 | same sign both; DEV fail side 36 < 40 -> misses the rule narrowly |
| P3 spread <= 1c | +2.8 (165) | +2.7 (32) | +0.1 | +5.4 (62) | +1.1 (25) | +4.3 | no effect on DEV |
| P4 BTC aligned (alts) | +0.9 (80) | -4.7 (41) | +5.5 | -9.1 (35) | +18.9 (27) | -28.0 | flips sign: rejected |
| P5 2 s move >= 0 | -1.2 (80) | +5.5 (117) | -6.7 | +8.4 (36) | +1.2 (51) | +7.3 | flips sign: rejected |
| **P6 vol ratio 0.7-1.6** | +4.9 (160) | **-6.1 (37)** | +11.0 | +5.1 (76) | -2.3 (11) | +7.4 | same sign both; too few on the fail side (37, 11) |
| P7 raw buffer | +11.3 (10) | +2.3 (187) | +8.9 | +12.8 (10) | +3.0 (77) | +9.8 | same sign; only 10 pass: too rare to be a rule |
Cell A (all entries, not only dips): no precondition is consistent on both sets.
Reading: by the rule none is a candidate. Two are consistent in direction and the closest: P2 (no entries at >= 0.70 after second 480: the research's "minute 9-11 trap",
DEV -9.2c on 36 late fills) and P6 (skip disorderly volatility). They are named as DESCRIPTIVE splits for the 19 Dec judge days and the fresh week (not judged; a later PREREG
may promote one if the judge days agree). Seven splits on used data: this level of agreement can be chance.
