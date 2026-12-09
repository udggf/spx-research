# Morning summary, 10 Dec 2026

## Overnight tests (each: rules first, rehearsed, one run; details in the PREREG files and CYCLE_LOG)
- **Chan method from the trend-workbench repo**: ported (59 of their own test cases reproduced), independent review GO, one run:
  **FAIL on every reading**. Their 12-bar check beats its own baseline ("the prior move continues") but not always-up:
  50.3 / 53.3 / 51.2% right on 5m / 15m / 1h against 52.8 / 55.2 / 56.2% for always-up. Per call -0.17 / +0.81 / -1.82 bp. Their trade
  plans -0.04 / -0.03 / -0.49R. Why: in SPY short moves step back, so "prior move continues" is an easy baseline to beat; nothing is
  left against always-up or in money.
- **Market breadth** (free daily file, share of S&P 500 stocks above their 50- / 200-day averages): **NOT RESOLVED** on all four
  readings (gaps -7.7 to +9.1 bp, noise 10-15 bp). A faint lean that very broad days are slightly weaker; not usable. One code fault
  stopped the first run before any number; fixed under the bug clause and run once.

## Earlier last night (for the record)
Audit of the method (code sound, pass bar flawed; fixed); the gamma rule's one read on 2024-25: direction PASS (55.5% vs 51.1% on
shuffled days) but up side only and no money in it; full free factor screen (46 factors): no payable edge, only ES leading SPY by a
minute (+0.2 bp, real but a tenth of what an option costs); ORB post method: FAIL.

## Running by itself
- train2 recorders each session: option snapshots of today + next three expiries (forward rules A / U / B, judged at 400 trades),
  the buyer/seller trade recorder, and the morning whole-chain open-interest snapshot (for our own dealer-gamma measure).
- Storage: 10 archives (17 GB) moved to `D:\0dte\train2_archive\` with checksums; the rest (not v2) resumes at 4 am. v2, crypto1s,
  ctouch and the venvs stay on train2 (the crypto session's answer). The weatherbot session has not replied (cloud).

## Needs you
1. Weekly: download DIX.csv from squeezemetrics.com/monitor/dix into `D:\0dte\gex_live\rec\optsnap\` (I copy it to train2).
2. Optional: install OpenBB on train2 yourself (the permission check blocked me):
   `python3 -m venv ~/obb_venv && ~/obb_venv/bin/pip install openbb-core openbb-cboe openbb-fred` - then I add a daily SPX chain recorder.
3. Optional: a free QuantConnect account would give SPY / SPX open-interest history back to 2012, so our own gamma measure could be tested
   on past years instead of waiting for forward data.
4. If train2 restarts, OpenD needs your login again (tmux session `opend`).

## Next tests
The gamma measures from the dealer-gamma research (written and rehearsed before any recorded day is scored); the forward record's first
monthly count; any new input you bring (repo or research) goes through the same rules-first, rehearsed, reviewed, one-run path.
