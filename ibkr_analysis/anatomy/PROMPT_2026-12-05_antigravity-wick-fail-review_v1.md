# Antigravity: the learned wick test failed. Find out why, and what to try next

Use this only if the real run failed: `lw_out/gates_real.json` on train2 (`~/mm/ag_work/`) exists and no test in it has `pass` true. Written before the result was known.

**The owner's questions, in his words:** "If the wick model is falling ask antigravity to check why and imfix improve try new ideas is it because descdiptions provided are not right? The assessment of momentumn is incorrect or training sample label was wrong to begin with"

## Answer these three first, each with evidence from the data
1. **Descriptions:** do the inputs describe candles and wicks the way a chart reader sees them (length, body, position, direction, across 1m / 5m / 15m / 1h / daily, forming bars included)? Draw a sample of real bars by hand from the 1-minute data and compare them with the stored inputs.
2. **Momentum:** is momentum measured well enough for a wick to be read against it (RSI, EMA stack 8 / 20 / 60 / 120 / 250, runs, levels, how stretched price is)? Is anything important missing or badly scaled? The rehearsal `gates_planted_x.json` (if present) shows whether the models can learn a wick that matters only together with momentum.
3. **Labels:** the target is the SPY move from 1 to 16 minutes after the decision, in volatility units, clipped at 4. Is that the right target for what a wick signals? Consider the horizon, the starting minute, the path (which side is hit first), and the gap between the SPY move and what a same-day option earns.

Then: did the model fail because the information is absent, because the test could not see it, or because the target is wrong? Say how sure you are.

## Then propose new ideas
- At most three, ranked. For each: what changes (inputs, momentum description, label or rows), why it answers the failure above, the first test, its pass rule, and the smallest effect it could detect.
- State how many ideas you tried on real outcomes to get there. This history has now been read once, so anything found in it is a lead, not a result. Say how each idea would be confirmed on data nobody has used: new days from now on, or reserved days if the owner releases them.
- Check the closed lines first (`CYCLE_LOG_0dte_v1.md`, the preregistrations, `wm_out/`) and do not repeat them.

## Files (train2 `~/mm/ag_work/`, same in `D:\0dte\ibkr_analysis\anatomy\`)
- `PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md` (sections 11 to 17), `lw_common.py`, `lw_features_train2_v1.py`, `lw_train_train2_v1.py`, `lw_gates_train2_v1.py`.
- Results: `lw_out/gates_real*.json`, `gates_real_final.log`, `oof_real_*.parquet`, `lw_out/feat_*.parquet`.
- If `gates_real.json` is missing or shows a pass, stop and say so.

## Rules
Read-only on existing files, jobs and crontabs. You may read real outcomes up to 19 Nov 2025 for this diagnosis. Reserved data stays closed: 2021, and 20 Nov 2025 - 2 Dec 2026; also `spy_bbo1s` and `~/mm/gex/`. New runs: a copy in `~/mm/ag_work/ag_audit_tmp/`, `nice -n 10`.

## Output
Write `~/mm/ag_work/AG_REVIEW_2026-12-05_wick-fail_v1.md`, then reply with six lines the owner can read on a phone: one line each for descriptions, momentum and labels, then the top idea, its test, and how sure you are.
