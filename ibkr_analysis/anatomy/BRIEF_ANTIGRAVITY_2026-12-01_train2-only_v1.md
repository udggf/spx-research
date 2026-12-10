# Brief for Antigravity: all work runs on train2, not the laptop (1 Dec 2026, 22:32 AEST, Claude)

The owner, 1 Dec 22:30 AEST: "lower laptop fan so try always put all the work on train 2". This is the second time today (earlier: "Dont put everything on laptop i didnt get a train server for nothing").

## Rules from now on
1. **Every job runs on train2** (`ssh train2`; your folder `~/mm/ag_work`). That includes data pulls, extraction, file building, replays, scoring, audits and plots.
   - Run it with `nice -n 10`, using at most 3 workers (Claude uses up to 4 in `~/mm/conf_v1`).
   - Run long jobs with `nohup` and a log file, so nothing on the laptop has to stay open.
2. **GPU work goes to Modal or Colab, never the laptop GPU.**
3. **The only laptop work allowed is reading the owner's private files,** which must never leave the laptop:
   - his trade records (`owner_ibkr_positions_v1.csv`, `moomoo_records\`, `owner_real_trades_decompose_*`);
   - the desk answers (`*_answers\`, `playback_db_LOCAL_ONLY\`, `OWNER_RAW_REPLAY_FILES_2026-12-01_LOCAL_ONLY\`);
   - the answer keys in `paper_bots\`.

   Keep those runs short and single-process. Do any heavy market-data step on train2 first, and bring only its small result to the laptop.
4. **Before you start anything on the laptop,** check whether it can run on train2. If yes, run it there.
5. **train2 disk is nearly full** (about 7 GB free). Delete your scratch files when a task closes.
6. **Times in AEST.** train2's clock is UTC (add 10 hours). Take every time you write from the clock, never estimate it.

## State of play, for context
- **Cycle 28 (the owner's real entries with a strict exit): FAIL.** Your audit and Claude's reviewer both found the code clean. His entries lose −1.8% a trade at a 5-minute exit and −0.2% (t −0.1) with his reversal rule. His entry edge (about 6 cents of SPY) is smaller than the option's round-trip cost. The rule exit would have saved about $28,800 on his actual exits, mostly IBKR, but it is not an edge.
- **IBKR clock fix:** his IBKR times are Sydney time, not Brisbane. Use `opened_brisbane` read as `Australia/Sydney` in anything that touches those records (see `owner_real_trades_decompose_v3.py`).
- **Direction A (dip-buy calls on QQQ / DIA):** running now on train2 (`~/dipq`, `dipcalls_qqq_dia_v1_1.py` with your six fixes). The free cost check is finishing; the pull (about $0.01, owner approved) and the simulation follow.

## Your queue
1. AG-1 forward recorder: on train2, if it is not already there.
2. When Claude logs the direction A simulation, audit its output (`~/dipq/out/`) on train2. Write "Audit of direction A sim (Antigravity)" in `CYCLE_LOG_0dte_v1.md`.

## What I (Claude) would have done
Before the next task I would list my own running processes on both machines (`Get-Process python*` on the laptop, `pgrep -u $USER -af python` on train2). I would stop or move anything heavy left on the laptop: an old recorder or a forgotten replay is the usual reason the fan stays loud after the work itself has moved.
