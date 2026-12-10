# PREREG design N1 (rebuild step R3): the tree, taught on real money results. One design, no variants

**Status:** plan on paper, for Antigravity's audit and the owner's go (R4). Claude, 2 Dec 2026, about 23:45 AEST (train2 clock). **Nothing is fitted until the owner says go.**
**Rests on:** `SPEC_2026-12-02_next-design-target-exits-hygiene-bar_v1.md` (exits, target, checks, hygiene, entry bar), `PREREG_2026-12-02_reserved-year-reads_v1.md` (the one read and its bar), `PLAN_2026-12-02_next-design-mitigations_v1.md`.
**Data:** `ag_n1_dataset.npz` once Antigravity has built it (R1) and checks A to D have passed on it (R2). Allowed rows only: Dec 2018 to 22 Dec 2020, and 10 Jan 2022 to 19 Nov 2025. DIA, IWM, QQQ, SPY. Eight actions.

## 1. What N1 is, in one paragraph
The same kind of model as the frozen tree (gradient-boosted trees, one model per action), with the four things the autopsy found wrong put right: it is fitted on real cents with squared error; the exits are the four named styles without the built-in shortcut; the day-level inputs are coarse and every leaf must cover 30 days; the entry bar is fixed. Nothing else is new. No new inputs, no network, no search over settings. It answers one question: **taught honestly, do these inputs hold an edge?**

## 2. Inputs
- The 70 decision-bar values of book T (48 context, 12 one-minute, 10 five-minute), built by the new prep, minus the two duplicates (positions 64 and 66): **68 inputs.**
- Prior-day VIX, its 5-day change, the opening gap and the daily RSI each replaced by a band number 0 / 1 / 2. The two boundaries are the terciles of the TRAINING rows of the fit in hand (each fold its own), so no boundary is set with later data.

## 3. Target and loss
- Outcome of each action in real cents, capped per symbol as check A allows (the 99th percentile of the absolute outcome, or the wider cap, or none: whatever A passes on the new dataset, decided by A alone).
- **Fitted in volatility units, scored in cents.** The capped outcome is divided by the row's volatility unit (the one the old books used, `dec_vol` relative to its training median; known at the decision), fitted with squared error, and the prediction is multiplied back by the same unit to give predicted cents.
  - Why: a March 2020 day swings five times a calm day. In plain cents a handful of such days would decide where the trees split. Dividing by a number known at the decision gives every day a comparable say and takes nothing away: the prediction times the unit is still the expected cents. It involves no clip and no robust loss, so it cannot rebuild the old trap; check A is run on the scaled target as well (its mean against the unscaled mean times the unit must agree within 3 cents on average).
  - **For Antigravity to confirm:** that `dec_vol` uses nothing after the decision bar.
- Loss: squared error (`objective = regression`). No Huber, no asymmetric clip.

## 4. Settings, fixed here and not searched
`learning_rate 0.03, num_leaves 15, min_child_samples 1500, subsample 0.7 every tree, colsample_bytree 0.7, reg_lambda 5.0`, up to 2,000 trees with early stopping (patience 50) on the stop block. Five seeds; the score is their average. These are the frozen tree's settings except the loss, the leaf minimum (200 before) and the tree limit (400 before; the owner's "don't undertrain").
- **Leaf audit after every fit:** distinct training dates per leaf, every tree. If any leaf has fewer than 30, `min_child_samples` is multiplied by 1.5 and that fit repeated (at most three times; if it still fails the design stops and says so). Never adjusted for any other reason.

## 5. The entry rule (SPEC section 5, restated)
Score = the largest of the eight predicted cents (average of seeds); the action is the one that gives it. Enter when the score is in the top 2% of the scores of the previous 60 scored sessions AND above 9 cents. One position at a time: no new entry until the exit minute of the open trade. No daily cap, no gap. SPY only. The first 20 sessions of any test stretch are warm-up: scored, not traded. The share of each action among the entries is logged.

## 6. The stages
**Stage 0. A null run (the pipeline must find nothing where there is nothing).** One fold (test year 2024) fitted on outcomes whose days have been shuffled within each symbol (each day's outcomes moved to another day as a block), same code end to end. Its trades must show a mean before cost within two standard errors of zero. If it shows an edge, something leaks and everything stops.

**Stage 1. Walk-forward inside the allowed rows. This is a GATE, not evidence.**
| Fold | Train | Stop block (early stopping) | Test |
|---|---|---|---|
| 1 | Dec 2018 to Jun 2020 | Jul to 22 Dec 2020 | 10 Jan to Dec 2022 |
| 2 | Dec 2018 to 22 Dec 2020, Jan to Jun 2022 | Jul to Dec 2022 | 2023 |
| 3 | all allowed rows to Jun 2023 | Jul to Dec 2023 | 2024 |
| 4 | all allowed rows to Jun 2024 | Jul to Dec 2024 | Jan to 19 Nov 2025 |
- Five sessions are dropped at each adjacent boundary: the last five sessions of Train before the stop block, and the last five sessions of the stop block before the test year. Test years are left whole (they have their own 20-session warm-up). Fold 1 needs no drop before its test (the reserved year already separates them).
- **Gate G, all four:** at least 30 counted SPY trades in each test year; the mean of all test trades together is above the 9-cent cost; at least 3 of the 4 years have a mean above zero; and the day-clustered t of that mean (before cost) is at least 1.5. The fourth was added on Antigravity's audit: with few trades a model with no edge would clear the first three about one time in six; with the fourth, about one in twenty, and a real 20-cent edge still passes about 97 times in 100.
- **If G fails, the reserved years are NOT read.** The design is closed, the two years stay untouched for whatever comes next, and the write-up names the next test.
- **What G is worth:** little by itself. These are the years the old tree was studied on and the fixes were drawn from. G only stops a design that has learned nothing from spending the one clean read.

**Stage 2. The final models.** Train: all allowed rows to 12 May 2025 (the last five sessions before the stop block are dropped, as in Stage 1). Stop block: 20 May to 19 Nov 2025. Five seeds, eight actions, leaf audit, model files hashed and logged with the dataset hash, the tercile boundaries, the cap and the number of trees. From this point nothing can change.

**Stage 3. The one read of the two reserved years**, exactly as `PREREG_2026-12-02_reserved-year-reads_v1.md`, on the owner's separate go.
- Stated now: the final models have seen 2022 to 2025, so the 2021 window is unseen days but not a walk forward in time. The Dec 2025 to Nov 2026 window is both.

## 7. What is reported at each stage
Trades, mean cents before and after cost, day-clustered t, winners %, average winner and loser, break-even win rate, action shares, the number of trees each model kept, and the plain reversal benchmark on the same sessions beside it. At Stage 1 also by year.

## 8. What I expect, said before any fit
- **More likely than not, gate G fails.** In real cents the old outcomes show no pay-off in any band of the 5-minute band position, which was the tree's main input; 29 checks of the owner's reads found nothing that works alone; and what the frozen tree appeared to earn was made by its scoring. A tree fitted honestly on noisy outcomes usually stops after a few dozen trees with predictions close to zero, and then few scores clear 9 cents.
- **Why run it anyway:** it has never been done. Every A-line model so far was scored the old way. This is the first honest answer to whether these 68 inputs hold an edge, it costs a few hours of train2 CPU and nothing else, and a fail closes the "these inputs with a tree" family cleanly while keeping both reserved years.
- **If G fails, the next test is already named:** the plain reversal rule (the benchmark: fade a strong 15-minute move, no model) is the only thing that stayed positive on data it was not built on (about +12 cents on May to Oct 2026 and about +13 on Jul 2024 to Apr 2026, neither firm). Its own plan would read it once on 2021, the year nothing has been tested on, with a bar written first. Beside it: the owner's reversal entry in his own words, coded and tested alone.
- **If G passes:** Stage 2, then the owner's go for the read.

## 9. What N1 does not do
No search over settings, no second loss, no added inputs, no network arm, no filter by regime, no change after any result. Any of those is a new design with its own plan.

## 10. Cost
train2 CPU only, `nice -n 10`, 6 threads: about 6 fits of 8 actions and 5 seeds (null, four folds, final), a few hours at most. No Modal, no data purchase.

## 11. For Antigravity
Audit before any fit: (1) is fitting in volatility units and scoring in cents free of a built-in answer, and is `dec_vol` causal? (2) are the fold boundaries and the five-session gaps enough to stop outcomes leaking across blocks (the runner can hold to the close; nothing holds overnight)? (3) is gate G placed right: strict enough to protect the reserved years, not so strict it blocks a real edge of 20 cents? (4) the null run: is a day-block shuffle within symbol the right null? (5) anything in sections 2 to 6 that is still chosen with results in view.

## 12. Changes after Antigravity's audit of this plan (2 Dec 2026, about 22:35 AEST). Where this section differs from the text above, this section rules
Its verdict: sound in structure, four small fixes. `dec_vol` confirmed causal (the average daily range of the prior 14 days over the prior close, known at the previous close). All accepted:
1. **Divide first, cap second.** The outcome is divided by the volatility unit, and any cap is applied to the result, in volatility units (one symmetric bound: the 99th percentile of the absolute scaled outcome, or the 99.8th, or none, whichever check A passes; the RULE is chosen by check A on all allowed rows, the NUMBER is computed on each fit's own training rows). Capping in cents first would have clipped crash days hard and left calm-day shocks uncapped.
2. **Check A on the scaled target, in two parts.** A1 (the cap): for each action and symbol, the mean of the capped outcome turned back into cents minus the mean of the real outcome, within 3 cents. A2 (the scaling): for each action, in the low, middle and high third of the volatility unit, the cents implied by the best constant in volatility units minus the real mean of that third; it fails only if a gap is both larger than 3 cents and larger than two day-clustered standard errors. **If A2 fails, the volatility third is added to the inputs** (so the tree can correct for it); the loss is not changed.
3. **Logged, not tuned:** the median volatility unit of the days traded against all days. A score that is a prediction times the unit will clear a flat 9-cent bar more easily on volatile days, where the option also costs more than 9 cents; the report shows how much the trades lean that way.
4. **Stage 0, the null run, rebuilt.** Day blocks of the SCALED outcome are shuffled within each symbol and turned back into cents with the unit of the day they land on; and on each day calls and puts are swapped at random, so both sides have a true mean of zero. Two checks on 2024: (a) with the 9-cent bar: fewer than 30 trades passes at once; 30 or more must have a mean within two standard errors of zero; (b) without the 9-cent bar (top 2% only, used in this null run and nowhere else): the mean must be within two standard errors of zero. (b) is there so the entry rule and the trade simulator are exercised even when an honest model finds nothing.
5. **Leaf audit:** distinct training dates per leaf are counted on the fit's full training rows; if any action fails, the row minimum is raised for ALL eight actions of that fit, so calls and puts never get different settings.
6. **Stated explicitly:** early stopping uses squared error on the scaled outcome in the stop block, never a trading result. The 60-session bar of the entry rule uses sessions strictly before today.
7. Stage 2 gap, Stage 1 gaps and the fourth gate condition are corrected in the text above.

## 13. RESULT (2 Dec 2026, 22:28 AEST by the train2 clock): Stage 0 PASS, Stage 1 gate G NO PASS. The reserved years are not read; no final models
`n1_fit_train2_v1.py` (read by Antigravity before the gate: matches the plan), dataset sha256 c6ec53c8b21172f1. Logs and numbers on train2 `~/mm/ag_work/n1_out/` (`null.log`, `gate.log`, `n1_gate_results_v1.json`, `n1_gate_trades_v1.csv`).

**Stage 0 (null run):** with the 9-cent bar 15 trades (fewer than 30 = pass); without it 76 trades, +4.5 cents, t 0.27. PASS.

**Stage 1 (walk-forward, SPY trades, real cents):**

| Test year | Counted sessions | Trees kept (median by action) | Rows a leaf after the leaf audit | Trades | Mean a trade |
|---|---|---|---|---|---|
| 2022 | 226 | 1 for every action | 3,375 | 0 | - |
| 2023 | 230 | 1 to 26 | 2,250 | 2 | -75 cents |
| 2024 | 232 | 1 to 26 | 3,375 | 7 | +3.5 cents |
| 2025 to 19 Nov | 202 | 1 to 10 | 2,250 | 4 | -303 cents |
| All four | 890 | | | **13** | **-102.9 cents (t -0.98)** |

- **Gate G: none of the four conditions is met** (30 trades in each year: no; mean above the 9-cent cost: no; 3 of 4 years positive: no; t at least 1.5: no).
- **Why it barely trades:** fitted on real cents with squared error, the trees stop after a handful of rounds (often one), so the predicted cents are close to zero almost everywhere. Only 13 moments in four years had a prediction above 9 cents, most of them just above it (9.0 to 9.4) and on high-volatility days (median volatility of traded days 0.0149 against 0.008 to 0.018 for all days), which is the limit Antigravity named in its audit (a prediction times the volatility unit clears a flat bar more easily on volatile days). All 13 were puts.
- **Beside it, the plain reversal benchmark on the same sessions** (`n1_benchmark_gate_train2_v1.py`): 1,791 trades, -1.4 cents a trade (t -0.3); 2022 -24.0 (t -2.9), 2023 +0.1, 2024 -3.3, 2025 +23.3 (t 1.6). By day and net of 9 cents a trade the tree is at -1.6 cents a day and the benchmark at -21.0; the paired difference (+19.4, t 2.0) only says that not trading loses less than trading a rule with no edge. It is not evidence for the tree.
- **The leaf audit did its work in every fit** (smallest leaf 15 to 25 days at 1,500 rows, raised until every leaf covered 30 or more).

**Reading.** This is the outcome section 8 named as the more likely one. Taught honestly, these 68 inputs do not let a tree predict a move larger than the cost: what the frozen tree appeared to earn came from how it was scored. The "these inputs with a tree" family is closed. **Both reserved years (2021; 2 Dec 2025 to 2 Dec 2026) are untouched** and remain for whatever comes next.

**Next test (already named in section 8, adjusted for tonight's other results):**
- The plain reversal rule is NOT the next candidate after all: on 2022 to Nov 2025 it is zero before cost and its good months were 2025 only.
- The additive scorecard is the open line from this session: step 1 showed the right shape in both periods (two agreeing factors +13 cents against +4 to +7 for one) and was short of independent factors, not refuted. Its next version needs factors from families other than candles and volume, added in one batch with the plan first.
- From the owner's four books: five claims not yet tested as stated (spring / upthrust by trend, low-volume retest, no-supply test bar, reversal candle with volume at a level, wide move on low volume), one batch, no model, on the owner's go.
