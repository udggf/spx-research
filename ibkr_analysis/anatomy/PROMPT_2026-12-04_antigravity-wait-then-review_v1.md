# Antigravity: at 1:30am AEST, read tonight's wick result and review it if it failed

The owner is asleep. Do not ask questions; do the steps.

**Step 1, wait until 1:30am AEST (15:30 UTC), then until the run has finished.** Run this in a terminal and leave it running; it ends by itself:

```powershell
$t = ([datetime]'2026-12-04T15:30:00Z').ToUniversalTime(); while ([datetime]::UtcNow -lt $t) { Start-Sleep -Seconds 60 }; while ($true) { $s = ssh -o ConnectTimeout=20 train2 "grep -c -E 'CHAIN6_END|STOPPED' ~/mm/ag_work/lw_out/chain6.log"; if ("$s" -match '^[1-9]') { 'DONE'; break }; Start-Sleep -Seconds 600 }
```

If your terminal limits how long a command may run, run it again each time it stops until it prints DONE. Do not start, stop or change any job on train2 while you wait.

**Step 2, look at the outcome** on train2 in `~/mm/ag_work/lw_out/`:
- `chain6.log` says STOPPED or `started=no`: the real run did not start. Write that in one line and stop.
- `gates_real.json` has a test with `pass` true, "HELD" or `information_only` true: write "not a plain fail" and which test, and stop.
- Otherwise the test failed. Go to step 3.

**Step 3, review.** Read `D:\0dte\ibkr_analysis\anatomy\PROMPT_2026-12-05_antigravity-wick-fail-review_v1.md` and do what it says, with its rules and its output file.
