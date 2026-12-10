# HANDOVER: 0DTE / 1DTE search session, 9 Dec 2026 07:46 AEST (for a fresh session; read this, not the old conversation)

## Read first
- Standing rules: user CLAUDE.md ("Never give up on 0DTE / 1DTE"), memory index MEMORY.md (notes: trading-model-v1, audit-protocol-2026-12-08,
  outside-ideas-assessed-individually, zdte-outside-indicator-links-2026-12-08, zdte-dix-dark-pool-lead-2026-12-09, holdout-years-stay-closed,
  single-options-only-no-spreads, no-tables-on-phone, short-plans-and-replies, card-cents-are-per-680).
- `CYCLE_LOG_0dte_v1.md` (last ~25 lines = 8-9 Dec), `TRADING_MODEL_V1.md`, `BRIEF_github-repo-assessment_v1.md` (what to do with a GitHub link).

## How work is done here
Folder D:\0dte\ibkr_analysis\anatomy (git root D:\0dte; always cd, the shell resets). Heavy work on train2:
`cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore <script>`. Laptop python only for compile checks:
`/d/0dte/gex_live/venv/Scripts/python.exe -I -m py_compile`. Clock: `ssh train2 'date -u -d "+10 hours" "+%H:%M"'` (AEST).
Every test: PREREG committed before any number; one run (script refuses if its result exists; result read-only; `scp` it back,
`git add -f`); RESULT with mechanism appended to the prereg; one line appended to the cycle log; commit only own files, message ending
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`. Never open 2021 or 2 Dec 2025 onward (guard in `holdout_2021.py`; other
symbols must be loaded only on days `HO.keep` allows). No paid pull without the owner's yes to a dollar figure. Never edit Model V1
files, recorders or reviewed scripts. Paper only, single options only, no trading actions. Replies: short, plain, no tables, percent first.

## State at hand-over
- Model V1 parts 1-4 and the part 5 CANDIDATE (busy hour + hourly RSI down = put) stand as filed; forward books run on train2.
- Closed 8-9 Dec (do not re-test): three GitHub repos of 8 Dec (Nebula, price-action zones, Williams fractal system and its votes),
  Donchian channel (151 Trading Strategies), QQQ as carrier for the put candidate, Lens candle / wick readings as card votes,
  round-strike first cross. Another session handled roan-maverick, TimesFM and opening-range tests the same night (see the log).
- DIX (dark pool index, `~/mm/in/squeezemetrics_dix_gex.csv`): HIGH = yesterday's DIX in the top third of its last 250 kept values.
  Shares open to close +0.064% after cost vs -0.036% other days (z 2.19); step 2 held 4/4 by the letter (2012-16 weak, z 0.75).
  Same-day calls: break-even on HIGH days (-1.2%), -8 to -20% on others: FAIL as a trade. As a label on busy-hour signals and on the
  overnight parts: SAME. Helper: `dix2_train2_v1.ranks(250)`; shift one row to get "yesterday's rank by today's date".

## Due / next
1. About 09:00-10:00 AEST 9 Dec: hand-check the first stored forward put against its quotes (precondition of the part 5 verdict) and
   the first forward session of the recorders (hc / hb / hv2 / DIA / ob / bt, the pb put book); run `fwd_sessions_check`; confirm the
   chain recorder pulled 7 Dec and `bt_fwd/bt_rows.csv` has the 8 Dec session.
2. Named next test: HIGH-DIX day as a two-session trade on the next-day SPY call quotes already held (`~/mm/in/opra_spy_01dte_cbbo1m`
   or `opra_e_overnight`: check coverage first): buy 09:35 day D, sell 15:55 day D+1; shares made +0.137% (score 2.34). Rules first.
3. Any GitHub link from the owner: follow the brief.
4. Open owner decisions (not urgent): confirmation bar, audit protocol draft, recorder rebuild, kept-back archive key, second reviewer.
   Owed to the reviewer: pinned files with md5s, identity-check script, timing proof with planted faults, grid dropout count, tries ledger;
   independent review of the 8-9 Dec scripts (the author never audits their own code).
