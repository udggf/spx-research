# Antigravity: independent code audit of the learned wick check (LW) and the re-entry test (PX), BEFORE the real run

The preregistration is `PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md` (section 8 step 5: independent code audit before any real outcome is read). Claude wrote all the code; you audit it. Read-only: do not change files, jobs or crontabs; do not run anything with `real` mode; do not create `lw_out/REAL_RUN_ALLOWED`. Reserved dates and folders as always (2021 and 20 Nov 2025 - 2 Dec 2026; `spy_bbo1s`; `gex`). If a check needs a run, use a copy in `~/mm/ag_work/ag_audit_tmp/`, `nice -n 10`, rehearsal modes only.

## Files (train2 `~/mm/ag_work/`, same in `D:\0dte\ibkr_analysis\anatomy\`)
- `lw_daily_closes_train2_v1.py` (the only script that reads reserved-window 1-minute files: close only, continuous split adjustment) -> `lw_out/daily_<SYM>.parquet`, `daily_report.json`
- `lw_features_train2_v1.py` (B0 / B1 / B2 features, mirror map, `--seq` candle sequences) -> `lw_out/feat_*.parquet`, `seq_*.npy`, `lw_mirror_map.json`, `lw_columns.json`
- `lw_common.py` (registered push moments, u, label), `lw_dry_train2_v1.py` (dry run + truncation test) -> `lw_dry_v1.json`, `lw_trunc_v1.json`
- `lw_train_train2_v1.py` (LightGBM rungs, folds / walk-forward, noise / planted / planted_shuf / real modes), `lw_net_train2_v1.py` (N0 / N2), `lw_gates_train2_v1.py` (Gate 1 / Gate 2)
- `px_train2_v1.py` (PX dry / real) -> `px_dry_v1.json`
- Rehearsal chains `lw_chain1.sh`, `lw_chain2.sh` and their logs `lw_out/chain1.log`, `chain2.log` (may still be running; results `gates_noise.json`, `gates_planted.json`, `gates_planted_shuf.json` when done)

## Check, in order
1. **Look-ahead and leakage** (highest priority; a learned model finds any leak): every feature and sequence uses only 1-minute bars labelled <= m; 15m / 1h closed only after their scheduled end; daily data from days before the moment's day (prior-day levels, daily ATR, daily EMAs, the k scale factor); VIX prior day; no reserved 1-minute bar opened outside `lw_daily_closes`; folds, the 20-session purges, the inner early-stopping split and the walk-forward; cross-symbol same-day rows never split across train and test; the noise permutation; the planted effect only on rehearsal outcomes.
2. **Mirroring**: `lw_mirror_map.json` against the definitions (every one-sided feature has its partner; signs right; RSI and close location centred), the sequence mirror in `lw_net`, and the score f(x) = [pred(x) - pred(mirror(x))] / 2.
3. **Definitions vs the preregistration**: B0 / B1 / B2 boundaries (nothing wick-related in B0 / B1), levels L_up / L_dn, forming bars, couplings, inside-bar features, label and u, model settings, Gate 1 (bucket within fold, ties, bootstrap, conditions 1-3), Gate 2 (scoring of entries, coverage, own-threshold comparison; note the p < 0.05 skipped-vs-kept bootstrap is not yet implemented), PX (P, events, exclusions, strata, D, conditions, closes-only).
4. **Plain bugs**: indexing, merges and ordering (feature rows vs sequence rows vs labels), NaN / inf handling, era boundaries, the split adjustment.
5. **Rehearsals**: are the truncation test (500 rows), the noise rehearsal and the planted-effect rehearsal (with the shuffled control) sufficient as implemented? Anything that would make them pass falsely?

## Output
Write `AG_AUDIT_2026-12-04_lw-px-code_v1.md` in `~/mm/ag_work/n6_docs/`. First line: "CLEAN", "FIX BEFORE RUN: <list>", or "DO NOT RUN: <reason>". Then findings with file:line, severity, and the exact fix. Plain words, no tables, under three pages.
