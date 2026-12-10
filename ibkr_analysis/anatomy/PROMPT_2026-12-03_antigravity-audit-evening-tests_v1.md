# Antigravity: independent audit of Claude's unaudited 3 Dec 2026 work (forward code first)

Owner asked for this on 3 Dec 2026 evening. You are the auditor; Claude (A-line) wrote everything below and has not checked any of it independently. Read files only; do not change any file, job or crontab; do not fit anything.

**Where:** train2 `~/mm/ag_work/` (scripts, outputs in `n6_out/`, forward folders `n6_fwd/`, `jump_fwd/`). Same files in `D:\0dte\ibkr_analysis\anatomy\` (git, local). Each test has a PREREG file committed before its run; the RESULT section is appended at the end of each PREREG. `CYCLE_LOG_0dte_v1.md` has one entry per result.

**Hard rules:** do NOT open any data dated 1 Jan - 31 Dec 2021 or 20 Nov 2025 - 2 Dec 2026 except as the price-history lookback the code already uses (`holdout_2021.py` defines the windows). Do NOT open `~/mm/in/spy_bbo1s/`. Do NOT touch `~/mm/gex/`. If a check needs a re-run, run a copy with `nice -n 10`, write outputs to `~/mm/ag_work/ag_audit_tmp/`, and say so.

## Priority 1: the forward code that now runs every night (it writes the forward record)
- `n6_fwd_daily_train2_v1.sh`: Claude added two lines AFTER your re-audit (`AG_REAUDIT_2026-12-03_n6-part2-freeze_v1.md`): `&& n6_fwd_slices_train2_v1.py` after the score, and `jump_fwd_train2_v1.py forward`. Check the N6 scoring path is unchanged in effect (exit codes, the `||` message, ordering, nothing rescored).
- `n6_fwd_slices_train2_v1.py` (read-only summary of two slices of `n6_fwd/n6_forward_trades.csv`): is `u` in the ledger the same quantity as the `u` used for "volatile (above 1.3)" in `n6_open_model_train2_v1.py` section 3? Is `tm // 60` the New York hour?
- `jump_fwd_train2_v1.py` (rules: `PREREG_2026-12-03_forward-slices-and-jump-continuation_v1.md`): look-ahead (the z scale uses only the previous 20 sessions; the outcome only bars after the jump bar), the moomoo-to-Yahoo boundary (25 Nov 2026), early-close skips, a day computed once and never again, atomic writes, and whether its parity check (250 / 250 against `n6_out/vbj_jumps_v1.csv`) actually proves the forward path (the forward mode reads Yahoo bars; parity reads moomoo only). Is the 15-minute bar/time convention the same for Yahoo (bars labelled by end minute) and moomoo?

## Priority 2: the near-misses (a bug could have hidden a real effect)
- `daily_turn_signs_train2_v1.py` (C1 / C2 / C7; C7 check block p 0.051, C1 right way with few signals): definitions vs the prereg, the 15:30 price (`m == 930` is the bar ENDING 15:30?), percentile windows strictly before the day, the weekly sign-flip test (centred terms), block boundaries, daily-close source join at 2015 for C2.
- `volume_burst_jump_train2_v1.py` (V / B / J): V's volume detrending across the 2014/2015 file join (two sources; units?), B's drift-burst statistic (is T scaled right; is the per-day drift reset sensible; is the "first counter bar within 10 minutes" entry causal), J's slot scale and outcome indices (`C15[q+5] / C15[q+1]`). J showed continuation in 2022-2024 after the run: confirm the sign conventions.
- `late_selloff_f1_train2_v1.py` and V step 2: are the stored F1 returns (`~/mm/conf_v1/c30/cycle30_sessions_v1.csv` column `r1555`, `~/mm/conf_v1/cycle29_sessions_v1.csv` column `f1`) the same trade (15:55 entry, next-session 15:55 exit) in both files? Is the signal-day join right (date vs next session `x`)?

## Priority 3: the rest of the day's tests (all NO PASS)
Same checks (look-ahead, definitions vs prereg, units, test statistic, blocks) for: `n6_option_reprice_train2_v1.py`, `r1_reversal_scorecard_train2_v1.py`, `r2_confirmed_turn_train2_v1.py` (+ `r2_bulkowski_patterns_lib.py`), `regime_trend_day_train2_v1.py`, `r3_vetoes_train2_v1.py`, `r4_option_flow_train2_v1.py`, `r5_quick_exits_train2_v1.py`, `rev_vs_retrace_count_train2_v1.py`, `rev_hold_money_train2_v1.py`, `r6_break_entry_train2_v1.py`, `r7_stop_from_winners_train2_v1.py`, `tf_momentum_divergence_train2_v1.py`. A light pass is fine; go deep only where something looks wrong.

## Priority 4: the research we relied on (Gemini reports, unverified)
Spot-check against the original papers (abstracts or tables are enough) the numbers in these summaries that drove a test: `research/GEMINI_2026-12-03_multi-timeframe-divergence_SUMMARY.md` (Liu et al. 2023 semivariance; Schmidhuber 2021 turn point ~1.74; Baltussen et al. 2021 1-3 day reversal) and `research/GEMINI_2026-12-03_cross-market-reversal-predictors_SUMMARY.md` (Campbell-Grossman-Wang 1993 index volume interaction; Christensen-Oomen-Reno drift-burst reversal rates; Xiao-Yin-Zhao 2020 jumps). Say for each: confirmed, wrong, or could not find. Did any test misread the paper's definition?

## Output
Write `AG_AUDIT_2026-12-03_evening-tests_v1.md` in `~/mm/ag_work/n6_docs/` (Claude copies it into git). First line, one of: "CLEAN", "MINOR ONLY (no result changes)", or "A RESULT IS AFFECTED: <which>". Then per priority: findings with file:line, severity, and whether a re-run is needed. Under two pages. Plain words, no tables.
