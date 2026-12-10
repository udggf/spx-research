[fable] thread lwfix | input 9181 tokens | this call up to about $2.49 | spent $24.90 of $199.00 cap
**Decision: fix Gate 1, then run once.** Not unchanged, and not abandoned. C-net is withdrawn, Gate 2 becomes report-only, and PX stays as registered inside the same single run.

## Why

- **v1 cannot pass.** Under the 0.15u plant the expected B2 − B0 difference is −0.049 (−0.1672 vs −0.1178) and the bar is −0.05, so it is a coin flip at best. I estimate v1 needs about 0.20u for 80% power.
- **Running unchanged** gives an empty fail that still triggers section 9's closure.
- **Squared-error gain is not safe as it stands.** Under noise its mean is not zero: it favours whichever model predicts closer to zero, which early stopping decides. That may be the 3.0 on SPY rows.
- **C is not a wick test.** With wicks shuffled it still scored 8.7, from B1's body and range columns. Only B2 vs B1 answers the wick question.
- **C-net** missed a plant the trees read almost perfectly, so its real-data result would mean nothing.
- **Power must be measured, not inferred.** Section 11 used the noise-run SD (0.031), but section 12's p-values imply about 0.018 once both models share signal.

## Replacement text

**5. Gate 1, v2** (v1 and section 12 stay in the file)
- Rows: every out-of-fold row of the 15 training-pool symbols (about 1.4 million).
- Scaled score: z = f(x) divided by the RMS of f over all rows of the same test fold (the same scored year in the walk-forward). The scale is fixed, not recomputed in resamples or subsets.
- K(model) = mean of y × z, in u: the average signed 15-minute move per unit of score. D = K(larger) − K(smaller).
- Named tests: **W-tree**, B2 vs B1, is the wick verdict. **C-tree**, B2 vs B0, is full candles against none. **S-tree**, B1 vs B0, runs only if C passes and W fails. C-net is not run on real outcomes.
- p-values: 5-session blocks within era, whole sessions with all symbols together, 20,000 resamples, seed 20261204; p = (1 + resamples with the quantity ≤ 0) / 20,001.
- Pass: (1) K(larger) > 0, p < 0.01; (2) D > 0, p < 0.01; (3) D > 0 in each of E1, E2, SPY rows alone, the seven stocks pooled, the walk-forward, and the rebuilt-highs-and-lows run.
- No size floor. D is also reported as the plant size that gave the same D in rehearsal.
- v1's G test is computed with its thresholds unchanged and printed beside v2. It has no say in the verdict.

**Readings**
- W passes: wick columns improved prediction over a baseline that already holds bodies, ranges, highs and lows. This may be new information or the same information in an easier form; the test cannot separate them. It buys section 10 only.
- C passes, W fails: candle bars help; wicks add nothing detectable.
- W fails: no wick effect as large as the detectable effect (8.4 item 2), and as common and simple as the plant, exists beyond the baseline. Section 9's closure applies in those words. Smaller, rare (under about 1% of moments) or interaction-only effects are not excluded.

**6. Gate 2 is report-only.** Print the skipped-minus-kept gap with a 90% interval and the registered comparisons. There is no pass and no "useless" verdict; section 9's "real but useless" line is deleted. (The gap's standard error is about 20 cents. With 819 scored entries the skip set is 123, not 136, so 80% power needs about 49 cents.)

**8.3–8.4. Rehearsals, scrambled outcomes only**
1. Noise (existing run, recomputed): W and C fail. Size check: with models fixed, give each test-fold session a freshly drawn donor session of its era, 2,000 times. Condition (2) is met in at most 2% of draws, for W and C, on all rows and on SPY rows alone.
2. Plants of 0.05u and 0.075u (two new rounds) and 0.15u (existing run, recomputed), same wick condition, c = 0.45. Power = share of 500 such re-draws, plant re-added, that meet (1), (2) and the E1, E2, SPY and seven-stock signs. Required: at least 80% at 0.075u for W and C. The smallest size with 80% power for W is written into section 11 as the detectable effect.
3. Shuffled controls at 0.075u: B2 retrained with its B2-only columns swapped as in v1; W fails (2). B2 retrained with every non-B0 column swapped; C fails (2).
4. Baseline-only plant (one new round): ±0.075u placed on B0's distance from the high and from the low (at least c2 and larger than the other; c2 set count-only so the share of rows matches the wick plant). W and C fail (2). This checks that a pass means "beyond the baseline".
5. Antigravity audits the statistic's code and this amendment.
6. If any item fails, LW is not run. There is no third version.

Cost: three rounds plus two B2-only retrains, about 6 to 8 hours.

**10.** The forward verdict is W's conditions (1) and (2) at p < 0.05 on reserved data, one look. Length is fixed beforehand for 80% power at half the screen's D; if that exceeds the data available, wait.

## Smallest detectable effect, and whether it matters

- **Estimate: 0.05u to 0.075u**, for a step effect on the planted wick condition. W scored z = 18.9 at 0.15u on squared error, and K should be close. z falls somewhere between linearly and quadratically with size, so roughly 2 to 6 at 0.05u and 5 to 9 at 0.075u; 80% power needs about 3.2. Rehearsal item 2 replaces this estimate.
- **In cents:** I don't have SPY's u. PX5 pairs 0.10u with 12 cents, which suggests about 120 cents; the detectable effect is then 6 to 9 cents. Please confirm.
- **Alone, that does not pay.** It is break-even at best against 9 cents, and worse if the option moves less than SPY. So the test is powered for about the smallest effect that could matter, and a fail would be economically conclusive for common effects.
- **As an N6 filter it is worth at most about a cent.** Even the 0.15u plant improved the skip bucket by only 0.05u over the no-wick model. That is about 6 cents on 15% of entries, under 1 cent per opportunity, against a trade SD of 202 cents. Neither 907 entries nor 23 forward skips a year can confirm that. The N6 half of the question cannot be tested honestly now.

I expect a fail. The run is still worth it, because v2's fail would mean something.

## Guarding against moved goalposts

- Append, don't edit. v1 and section 12 stay; the amendment is timestamped and hashed before any real-outcome code runs, and the auditor confirms no such run exists.
- List every statistic tried on rehearsal data: the two diagnostics and K.
- v2 is stricter where it counts: fewer named tests, Gate 2 can no longer pass, p < 0.01 and every replication condition kept, SPY-alone and the baseline-only control added.
- v1's result is still printed.
- The rehearsal bars are fixed above, before the new rounds run.
- One amendment only.
- A pass still buys only the forward test.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+9177 cache write, 0 cache read) out 70393 | $2.9075 | total $27.81 of $199.00 | saved /home/replay/fable/out/lwfix_01.md
