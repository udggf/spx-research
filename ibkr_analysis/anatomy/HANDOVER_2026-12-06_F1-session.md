# Handover 6 Dec 2026: F1 work for its own session (owner: "leave f1 to another conversation")

Start here. Rules: global CLAUDE.md (never give up on 0DTE/1DTE; failures with numbers and the next test), prereg before every run, an independent read-only reviewer
agent before reading any result (Qwen/Kimi external calls were refused by the permission checker on 6 Dec), reserved windows never read (calendar 2021; 2 Dec 2025 -
2 Dec 2026), buying options only, short phone-friendly replies without tables. Repo: D:\0dte\ibkr_analysis\anatomy. Server: train2 ~/mm/conf_v1 and ~/mm/ag_work.

1. F1 on QQQ / DIA - `PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md` (Amendments 1-2). train2 `~/mm/conf_v1/f1qd_after_cost.sh` runs pull -> score -> pooled by
   itself (cap US$0.25 a fund; status `~/mm/conf_v1/f1qd/status.log`). On "pooled done": read `~/mm/conf_v1/f1qd/f1qd_pooled_v1.json` - main verdict (night-level pooled
   P2 mean > 0, Welch t >= 1 vs control, each fund's P2 > 0) and the secondary deep + fear (A, B) vs ordinary (C) split. Record the RESULT in the prereg and the cycle log.
   Owner: "i dont want to expand just yet" - report only; do NOT add QQQ / DIA to the F1 forward record.
2. F1 daily-chart filters - `PREREG_2026-12-06_f1-daily-chart-filters_v1.md`, script `f1filt_train2_v1.py` (ran once, output unread in `~/mm/conf_v1/f1filt/`). Get a fresh
   review (known weak spot: the look-ahead test spoils H / Lo / Clf but `feats` also uses the precomputed DH / DL / DC / LH; check that cycle33's `date` is the signal day;
   duplicates around late April / early May 2022). Fix, amend, rerun, read per the prereg, record.
3. Then, prereg first: (a) a gap-aware exit (09:36 next session: sell if the open gapped against the call, else hold to 15:55; build 2016-2022 on cycle 39's quotes, check
   2022-26 on cycle 38's); (b) the smoother longer-expiry form (cycle 36) as an account test at 10-35% stakes against the next-day call (cycle 40 code).

Facts: F1 = dip-buy v2.0 signal day (triggers fear / deep / ordinary), at-the-money next-expiry call bought 16:01, sold 15:55 next session. 180 trades +28.8% a trade (t 2.9).
By trigger: fear +58% (37), deep +33% (50), ordinary +15% (93; about +2% before 2022). The 10:30 exit FAILED out of period (cycle 39): 15:55 stays. Best stake about 10% of the
account (+31% a year, worst drop -41%); 50% and above ruin it ($5,000 -> $86 at 50%, $29 at 100%; `~/mm/conf_v1/cycle40_sizing_extended_v1.json`).

## Review of `f1filt_train2_v1.py` (arrived after the hand-off; apply before reading its result)
No filter looks ahead by reading; choice, pass, build-only median and half-day list are correct. Fix first:
1. The look-ahead test cannot fail: DH / DL / DC / LH are precomputed from unspoiled arrays and Cl is never spoiled; NaN spoiling is skipped by nan-functions. Move the derived
   arrays into `derive(H, Lo, Cl)`, spoil rows i+1: with RANDOM values, re-derive, compare on every row; add a positive control (spoil row i -> features must change).
2. Guard the exit session X too: drop trades unless `HO.keep(X)` and X <= 20251119 (e.g. 19 Nov 2025 -> 20 Nov; 22 Dec 2020 -> 23 Dec), counted.
3. Count signal days with no bars. 4. Remove half days from the reference windows (or set their LH / DL to NaN). 5. Cut the file seam explicitly (cycle 30 <= 20220428,
   cycle 33 >= 20220429). 6. Report trades with no filter value (LATESELL has none from 10 Jan to about late Oct 2022; FLOOR until about 8 Feb 2022).

## Added 6 Dec 2026 (from the 0DTE session's rare-setup scoreboard, information only)
- A dip-family lead seen AFTER a NOT FOUND result (`PREREG_2026-12-06_rare-setup-scoreboard_v1.md`, RESULT section): S5 + C7 = three lower daily closes in a row, then
  a gap-down open (open <= previous close - 0.5 x the 20-day sd of daily returns), decided at that day's close. UP = +0.5 ATR20 before -0.5 ATR20 within 2 sessions:
  65% on 40 SPY cases 2010-2017, 62% on 351 fund-days across SPY / QQQ / DIA / IWM / XLE / XLF / XLK / SMH 2018-2025 (base 50%), SPY 77% on 39. Picked from 12 printed
  lines after the result, and 2018-2025 is the data that made it look good: only new days can test it. Possible extra F1 trigger days if the F1 session wants it.
