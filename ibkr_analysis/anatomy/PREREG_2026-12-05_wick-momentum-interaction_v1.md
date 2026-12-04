# Do wicks matter only in COMBINATION with momentum? (5 Dec 2026, written before any real learned-wick result was read)

**Owner, 5 Dec, about 00:10 AEST:** "Dont ask me if wick fail expexted the interaction is what we interested in". If the learned wick test (LW) fails, this follows without asking. This overrides the line in LW's section 9 that closes new tests on the same bars; every result here is therefore a lead from data already used, and would need new days to confirm.

## Question
Given the same inputs, does a model that may combine wicks with momentum predict better than one that must treat them separately?

## Models (LightGBM, all LW settings, six calendar folds, 15 training symbols, mirroring)
- Inputs, identical for both: LW's B0 and B1 columns (momentum, volatility, structure, EMAs, levels, candle bodies and ranges) plus the 62 plain upper / lower wick columns (1m, 5m, 15m, 1h, daily, and the forming bars). Columns that already mix a wick with momentum or a level (`b2_cp_*`, `b2_5_*`, `b2_15_*`, `b2_in*`) are left out of both.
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
