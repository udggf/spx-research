# PREREG N4: the re-entry rule on a backward fold (written 07:50 AEST 3 Dec 2026 by the server clock, before any fit)

**Owner:** "Go" (3 Dec 2026, in reply to the test named in the N3 result). **Author:** Claude (A-line). Not audited by Antigravity before the run; flagged.

## 1. Why
The one-minute tree (N3) failed its gate. After the fact its trades split as: first entry of a day -55.9 cents (64 trades), every later entry of the same day positive (98 re-entries within 5 minutes of an exit +33.4; 40 later ones +150.6). The same pattern shows in the owner's own record. The split was found by looking, on 29 to 64 days, so it is a lead only. This test asks the one question: **does "skip the first trade of a day, take the rest" hold on years this tree has never been scored on?**

## 2. What is fitted (nothing new in the model)
- Exactly the N3 configuration: one-minute decisions (`ag_n1m_dataset.npz`), 68 inputs plus the 42 cross-market columns (`ag_n1m_xmkt.npz`), same parameters, same 5 seeds, same leaf audit (starting at 7,500 rows a leaf), same cap, same entry (top 2% of the previous 60 sessions strictly prior AND above 9 cents, one position at a time, first 20 sessions of the test stretch untraded).
- **One backward fold:** test 20 Dec 2018 to 22 Dec 2020; stop block (early stopping) 10 Jan to 30 Jun 2022; train 11 Jul 2022 to 19 Nov 2025 (five sessions left out between the stop block and the training rows, and the last five training sessions dropped as in every fold). Calendar 2021 and its margins lie between the test and everything fitted, so no outcome window overlaps. No reserved year is read.
- The fold runs backwards in time. That is allowed for a question of this kind (is the pattern there at all) but it is not a forecast test: a pass here would still need a forward or reserved-year confirmation before anything is booked.

## 3. The judged set (fixed now)
The simulation runs exactly as in the gate. **Judged set J = every trade that is not the first trade of its day** (the first trade is still simulated, so that the position clock is the same, but it is not counted). Cost 9 cents a trade.

## 4. Stage 0: one null run on the same fold (shuffled outcomes, the usual seed)
Passes if, on the judged set, the run without the bar has fewer than 30 trades or |t| at most 2.8, and the same with the bar. 2.8 is 2 times the 1.4 by which the day-clustered t of this pipeline was found to be generous (ten shuffles, N3 plan). If it fails: stop, report, no gate.

## 5. Pass rule (all five, on J, with the bar)
1. At least 30 judged trades in each of 2019 and 2020.
2. Pooled mean above the 9-cent cost.
3. Both years positive before cost.
4. Day-clustered t at least 2.1 (the 1.5 of gate G times 1.4).
5. The after-cost total stays positive without its two best days.

Reported beside it, deciding nothing: the first trades of a day, and J split into within 5 minutes of an exit and later.

## 6. What follows
- **Pass:** nothing is booked or frozen by me. I report it; the next step (a read of reserved calendar 2021 with this rule frozen, or forward paper) is the decision of the owner.
- **Fail:** the re-entry lead is closed for this tree; logged with the numbers and the next concrete test named.
- My expectation, said before the run: less likely than not to pass (the split rested on two very good days in 2025).
- Scripts: `n1_fit_train2_v1.py` stages `backnull` and `back` (added; the existing stages are untouched), output `n4_out/`.

## RESULT (08:45 AEST 3 Dec 2026 by the server clock): NO PASS. The re-entry lead does not hold on 2019-2020
- Stage 0 (shuffled outcomes, judged set): with the bar 22 trades (under 30); without the bar 150 trades, +42.5 cents, t 1.32 (limit 2.8). PASS.
- Backward fold, real outcomes, cents before the 9-cent cost:

| set | trades | days | mean | t |
|---|---|---|---|---|
| all trades | 212 | 45 | -48.4 | -1.58 |
| first trade of a day (not judged) | 45 | 45 | -61.0 | -0.71 |
| **judged: every later trade** | **167** | 34 | **-45.0** | **-1.41** |
| judged, 2019 | 42 | 12 | -24.6 | -1.81 |
| judged, 2020 | 125 | 22 | -51.8 | -1.22 |
| judged, within 5 minutes of an exit | 132 | 25 | -18.6 | -0.83 |
| judged, later the same day | 35 | 21 | -144.5 | -1.27 |
- Rule: 30 judged trades each year yes; pooled mean above cost NO; both years positive NO; t at least 2.1 NO; positive without the two best days NO (after-cost total -9,015 cents; -12,597 without them).
- Reading: on years this tree was never scored on, the later trades of a day lose like the first ones. The split seen in the N3 gate (first -56, later positive) was the two good days of April 2025, not a property of re-entries. **The re-entry lead is closed for this tree.** The fold ran backwards (fitted on 2022-2025, tested on 2019-2020), which also shows the tree does not carry across periods in that direction.
- The run was paused twice (SIGSTOP / SIGCONT) to give the server to the tree-opening runs the owner asked for; a pause does not change a result.
- Next concrete test, already running on the owner's go: design N5 (pre-train on chart inputs, other markets banded and capped), `PREREG_2026-12-03_design-n5-pretrain-capped-cross-market_v1.md`.
