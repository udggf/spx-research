# Do wicks matter only in COMBINATION with momentum? (5 Dec 2026, written before any real learned-wick result was read)

**Owner, 5 Dec, about 00:10 AEST:** "Dont ask me if wick fail expexted the interaction is what we interested in". If the learned wick test (LW) fails, this follows without asking. This overrides the line in LW's section 9 that closes new tests on the same bars; every result here is therefore a lead from data already used, and would need new days to confirm.

## Question
Given the same inputs, does a model that may combine wicks with momentum predict better than one that must treat them separately?

## Models (LightGBM, all LW settings, six calendar folds, 15 training symbols, mirroring)
- Inputs, identical for both: LW's B0 and B1 columns (momentum, volatility, structure, EMAs, levels, candle bodies and ranges) plus the 66 plain upper / lower wick columns (1m, 5m, 15m, 1h, daily, and the forming bars). Columns that already mix a wick with momentum or a level (`b2_cp_*`, `b2_5_*`, `b2_15_*`, `b2_in*`) are left out of both.
- **A (separate):** no branch of any tree may use a wick column together with any other column (LightGBM `interaction_constraints`).
- **J (joint):** no restriction.

## Test
- Rows: SPY's 27,070 push moments, out of fold. Statistic: LW's C(J, A) (section 15, same-fold g, same bootstrap and seed).
- **X1, average move:** LW's label (SPY's move from 1 to 16 minutes after, in u15, clipped at 4).
- **X2, which side first:** +1 if price first reaches +0.5u15 within the 15 minutes after the entry minute, -1 if it first reaches -0.5u15, 0 if neither or both in the same minute.
- **Pass, each:** C >= 0.0009 and one-sided p < 0.005 (two tests), C > 0 in E1, in E2 and on the seven stocks' push moments pooled. X1 is primary.

## Controls (scrambled outcomes; must behave before X1 is read)
- **Power:** the planted combined effect `planted_x` (a 0.15u reversal when price is stretched, continuation when it is not): C(J, A) must meet the C and p bars. If it does not, a fail cannot speak against the combination.
- **False alarm:** the weak graded effect on baseline inputs `planted_b0`: p > 0.05.
- If a control misbehaves, X1 and X2 are reported as unusable.

## Reading
- Pass: wicks carry information in combination with momentum. A lead only: new days must confirm it before any v3 filter.
- Fail with the power control passed: no combined effect of the planted kind and size (0.15u, common) on SPY push moments. Rarer or smaller ones are not excluded.
- Code: `wx_train_train2_v1.py`, `wx_gates_train2_v1.py`; independent audit by Fable before X1 is read.

## Amendment 1 (5 Dec 2026, about 00:30 AEST; after Fable's audit `fable_out/FABLE_2026-12-05_wick-momentum-audit.md`; no real learned-wick or interaction result exists yet)
**The audit's main point:** J against A measures wicks combined with ANY other column (volatility, range, time of day), not with momentum. Changes:
- **Momentum columns (MOM):** every B0 or B1 column that changes when the chart is turned upside down (direction, stretch, trend, bodies, levels), taken from the audited mirror map. Columns that do not change (volatility, ranges, volume, clock, calendar) are not momentum. The list is saved with the run.
- **Three arms, same settings:** J (free); **M** (wicks may combine with the non-momentum columns, never with MOM; groups `REST` and `wicks + non-MOM`); R (no wick columns).
- **X1 is C(J, M):** what is gained when wicks may combine with momentum.
- **Pass, all of:** C(J, M) >= 0.0009 and p < 0.005; C(J, M) > 0 in E1, in E2 and on the seven stocks; C(J, R) > 0 with p < 0.05; the same on real outcomes with the wick columns taken from other days gives p > 0.05 for C(J, M); trip-wires (absolute R^2 of J or M above 0.5%) hold a pass. If C(M, R) is below zero with p < 0.05 the result is unusable.
- **Controls, scrambled outcomes:** planted_x (wick x RSI): C(J, M) must meet the full pass rule on C, p and signs, else a fail says nothing. Must stay silent (p > 0.05): `noise`; `planted` (a plain additive wick effect of 0.15u); `planted_v` (the same combined plant keyed on volatility instead of RSI); `planted_b0`, also C <= 0.00045. Bootstrap SD of C on noise at most 0.00036.
- **X2 (which side first) is report-only:** it cannot pass or fail.
- **What a fail covers:** only what the 66 wick columns add beyond the other inputs, which already show much of a large wick.
- **Code checks:** the momentum list and both constraint groups are checked against the fitted trees; NaN never passes; both arms must come from the same code and data (hashes stored).
- **Where it runs:** Modal machines, same data, parameters and seeds (owner's approval of 4 Dec, at most $22 in total). The first check is that a run on Modal reproduces an arm already trained on train2.

## Amendment 2 (5 Dec 2026, about 01:15 AEST; after Fable's re-audit `fable_out/FABLE_2026-12-05_wick-momentum-reaudit.md`). The real interaction result has not been read
- **Known at this time:** the first learned-wick test failed on real outcomes (about zero for every model, with or without candles). No bar changed because of it.
- **Wiring:** the real verdict now requires every control to be good, checks fingerprints of the data and code behind each arm, requires the R arm to reproduce the first test's B1 run exactly, and reports C(J, M) minus the same from day-shuffled wicks. A control that misbehaves makes the result unusable.
- **Controls, first results (scrambled outcomes):** noise C(J, M) -0.000022 (p 0.99, bootstrap SD 0.00001), `planted` -0.00008 (p 0.83) while the models had learned it (C(M, R) 0.0022), `planted_b0` -0.00004 (p 0.80): silent. **planted_x (wick with RSI): +0.0010, p 0.00005, positive in both eras and on the stocks: found, so power is there.**
- **`planted_v` (wick with volatility) was uninformative:** silent (p 0.39), but the models had learned that plant only weakly (C(M, R) 0.00037, below the registered 0.0009). Its planted size is doubled to 0.30u (`planted_v3`), same pass rule. This makes the control harder, not easier.
- **What "momentum" means here:** the 198 other inputs split into 118 directional ones (the momentum list: trend, stretch, bodies, levels) and 80 that do not change when the chart is turned upside down (volatility, ranges, volume, time, calendar).

## Amendment 3 (5 Dec 2026, about 01:20 AEST; written before the real interaction result was trained or read)
- **`planted_v3` (wick with volatility, 0.30u) is NOT silent:** the models learned it well (C(M, R) 0.0063), and C(J, M) came out at +0.00042 with p 0.0007. The rule said silent controls need p > 0.05. Under the registered rule this makes the real result **unusable**, and that flag stands.
- **What it shows:** when a strong wick effect exists that does not involve momentum, the free model J still beats M slightly, by about 7% of that effect. J is helped by having fewer restrictions. The bias points one way only: it can make J look better, never worse.
- **So a fail is still informative** (a true zero or a too-small gain cannot be created by this bias), while a pass could not be taken at face value and would be reported as "held for a new test", not as a pass. Nothing else changes: the bars stay at C >= 0.0009 and p < 0.005.
- No further changes to the design after this point.

## RESULT (5 Dec 2026, one real run, about 01:25 AEST): FAIL
- **X1, average move:** C(J, M) +0.00009 (needed +0.0009), p 0.039 (needed < 0.005). E1 +0.00001, E2 +0.00013, seven stocks +0.00002. Against the version with no wicks: C(J, R) +0.00002 (p 0.42).
- Wicks from other days give +0.00001; the gain above that placebo is +0.00008 (p 0.07). Out-of-fold R^2 of both models is about zero.
- **X2, which side is reached first (report-only):** C(J, M) -0.000004. Nothing.
- **Controls:** the registered "unusable" flag stands, because the wick x volatility control was not silent (amendment 3). That error can only favour the joint model, so the fail is not affected; a pass would have been.
- **Power:** the planted wick x RSI effect (0.15u) was found with C +0.0010 and p 0.00005, so a common combined effect of that size is not in these data. Smaller, rarer or differently shaped combinations are not excluded.
- R reproduced the first test's B1 run exactly, so data, labels and fits line up end to end. Modal cost of the whole test: about $4.05 of the $22 allowed.
