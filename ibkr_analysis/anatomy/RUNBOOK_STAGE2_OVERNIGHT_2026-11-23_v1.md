# Runbook: Stage 2 overnight run on train2 (launched 22 Nov 2026 23:42 AEST)
For Claude's hourly check-ins, or a fresh session if this one is lost.

**Owner's authority:** "One final review by yourself to make sure even if errors we can resume or you can kick in."
- You MAY fix crash-only bugs (code that changes no label, prediction, P&L, gate or design value), re-run `--verify-stage2`, and
  resume from the checkpoint.
- You may NOT change the PREREG, design constants, model, data, gates or hardware, re-choose anything, or open any holdout.
- Report every action in `SPEC_2026-11-21_trade-anatomy-v1.md`.

## The run
| What | Where |
|---|---|
| Host | `ssh train2` (`< /dev/null` on every ssh) |
| Code | `~/mm/antigravity_replay/a100_run_stage2_minute.py` (runner 25bc0a49..., engine 585bb2d7..., the same files as the laptop's `antigravity_replay\`) |
| Python | `~/mm/venv/bin/python` (torch 2.14.1+cpu, pinned libraries) |
| Output | `~/mm/stage2_minute_out/`; log `~/mm/stage2_minute.log` |
| Checkpoint | `~/mm/stage2_minute_out/checkpoint_split_oos_v1.pkl`, written right after split 28 / 28 |
| Expected | about 11-12 min per split, then 1-1.5 h of replays, benchmark, frozen refit and save. Finished about 06:30-07:15 AEST |

**Flags of the run** (use them again for a resume):

```
--run --hardware train2_cpu_mlp --stage1-summary ~/mm/stage1_filter_out/stage1_filter_summary_v1.json
--panel ~/mm/in/spy_1m_2016_2023_panel.parquet --daily ~/mm/in/spy_daily_to2023.csv --vix ~/mm/in/VIX_History_to2023.csv
--dividends ~/mm/in/spy_dividends_to2023.csv --wave1a ~/mm/out/full --wave1b ~/mm/antigravity_replay/wave1b_v1
--wave1b-extra ~/mm/antigravity_replay/wave1b_extra_v1 --exclude-csv ~/mm/LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv
```

## 1. Status (always first; prints no results)
```
ssh train2 'pgrep -f "[v]env/bin/python -u antigravity_replay/a100_run_stage2_minute.py" >/dev/null && echo ALIVE || echo NOT_RUNNING;
 echo "splits $(grep -c "Split .*/28 .*done" ~/mm/stage2_minute.log)/28";
 echo "log age $(( $(date +%s) - $(stat -c %Y ~/mm/stage2_minute.log) ))s";
 grep -c -E "Traceback|Error" ~/mm/stage2_minute.log; ls ~/mm/stage2_minute_out' < /dev/null
```

## 2. Decide
| Situation | Action |
|---|---|
| ALIVE, log age < 100 min | Healthy: one-line note, nothing else. |
| ALIVE, log age > 100 min | Possible hang: check CPU (`ps -o pcpu,etime -p <pid>`). If CPU is near 0 for over 100 min, treat it as a crash (kill it, then the next rows). |
| NOT_RUNNING and `stage2_summary_v1.json` exists | **Finished**: report (section 4). |
| NOT_RUNNING, no summary, NO checkpoint | Crash during the fits. Read the traceback (`tail -40` of the log; it holds no results), fix the crash-only bug, re-run `--verify-stage2 --hardware train2_cpu_mlp` (must pass 7 / 7 + 5b + 6b), move the old log to `stage2_minute_CRASH<n>_v1.log`, remove the output folder, relaunch with the same flags. |
| NOT_RUNNING, no summary, checkpoint EXISTS | Crash after the fits. Fix as above, then RESUME (section 3). Do not delete the checkpoint. |

## 3. Resume (only after a crash that came after the checkpoint)
```
ssh train2 'cd ~/mm && mv stage2_minute_out stage2_minute_out_crash1 && mv stage2_minute.log stage2_minute_CRASH1_v1.log &&
 setsid nohup nice -n 10 ~/mm/venv/bin/python -u antigravity_replay/a100_run_stage2_minute.py <SAME FLAGS> --out ~/mm/stage2_minute_out
 --resume-checkpoint ~/mm/stage2_minute_out_crash1/checkpoint_split_oos_v1.pkl > ~/mm/stage2_minute.log 2>&1 < /dev/null & disown' < /dev/null
```

The resume hard-stops unless the design matches exactly: stride, H, SL, TP, top_k, seed, hardware, events and learner columns.

## 4. Report when finished
1. Copy `~/mm/stage2_minute_out/` to `D:\0dte\ibkr_analysis\anatomy\stage2_minute_out_v1\` (leave out nothing).
2. Report, as it falls and with nothing re-chosen:
   - Gate 1: paths positive + Holm m = 3 (Stage-1 B 0.00636, E 0.05592, Stage 2);
   - Gate 2: random benchmark;
   - Gate 3: bootstrap;
   - OVERALL;
   - PBO, PSR / DSR (strict N = 428,558), HHI, the total without the 2 best days, cost speed;
   - trades a year, the first 10 trades, the frozen hash.
3. Log it in the SPEC. The holdouts stay sealed: they are opened only if all 3 gates pass AND the owner authorizes it in writing.
