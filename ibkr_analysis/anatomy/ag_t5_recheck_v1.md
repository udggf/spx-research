# Antigravity Task 5 Recheck: Bot Check (40) & Location-Gate Test (29 Nov 2026)

- **Part A Verdict:** **Claude's conclusion stands** — all 40 Bot Check calls, flags, and counts match frozen v3/v3.1 cleanly, zero pre-save leaks, the wait gate is not robust on 3–5 holds, and collecting more entry-cloning clicks should stop (focus any zero-owner-time work on exits instead).
- **Part B Verdict:** **Claude's conclusion stands (code & statistical review)** — on SPY 60m direction the location gate clearly fails (`-1.5` pts on `n=372`), and fixing his single-entry permutation bug cannot turn a negative effect into a pass; **real-exit P&L** stays untested because real-trade read permission was left blank.

> Pre-reg (before code/reading Claude): [ag_t5_prereg_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/ag_t5_prereg_v1.md). Independent script & results: [ag_t5_recheck_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_t5_recheck_v1.py), [ag_t5_results_v1.json](file:///D:/0dte/ibkr_analysis/anatomy/ag_t5_results_v1.json). **No real-trade files were opened** (permission line blank). Frozen bots and `s045–s079` untouched.

---

## 1. Checks A1–A5 & B1–B4

| Check | Verdict | Evidence |
|---|---|---|
| **A1** Recompute all Bot Check claims | **Right** | Exact match: `33/40` agrees (`12` under `20s`, med `26s` vs `71s` disagrees), `7` disagrees (`5` bot-trades where you held, `2` bot-holds where you bought, `0` opposite flips). Bot's `30` trades won `15/30` (`50.0%`, `-0.017%`); the `5` you held won `1/5` (`-0.111%`; `1/3` unedited, `-0.112%`); your `27` trades won `15/27` (`55.6%`, `+0.005%`). |
| **A2** Real frozen v3 & v3.1 flags on page | **Right** | Recomputed `v3(date, t)` + `FROZEN_2026-11-28_bot-v3.json` + `gate()` from scratch: **0 mismatches across all 40 moments**, including all 4 swapped-in charts (`b000–b002`, `b011`). |
| **A3** Really fresh & zero pre-save leak | **Right** | **0 date overlaps** with `replay_desk` (118), `spx_desk s000–s079` (80), `teachback` v1/orig/r2 (30 each), `live_key` (50), and `0` duplicates inside `b000–b039`. Code review confirms `botcheck_data_v1.py:16-22` and both swap scripts excluded 470-set dates. **0 bars** in `botcheck_src` violate `m + w <= t`; `pages/botcheck/index.html:200-205,270-276` only draws `next` after `save()` locks the answer. |
| **A4** Wait-gate rule & "not robust" | **Right** | Restricting to bot-trades (`n=30`) is the only sensible reading (`wait=[]` on bot-holds). Kept flag flips on 2 edits **and** also flips if `b007` (`also_ok="buy"`) is scored as Buy (`no solid candle` drops to `+10.0` pts, `level in the way` becomes `+15.9` pts). Every Fisher p-value across all codings is `p >= 0.12` (noise). On SPY 60m, v3.1 `no flags` (`3/6 = 50.0%`) did no better than `any flag` (`12/24 = 50.0%`). |
| **A5** Stop copy-bot work? | **Right** *(mostly)* | Right to stop entry-click cloning: v3's 30 fresh trades were `50.0%`, and high confidence (`>= 0.55`) actually did *worse* (`5/13 = 38.5%`, `-0.039%`) than low (`10/17 = 58.8%`). **Cheap zero-owner-time lever:** don't label more entries; test **exits** (Task 3's `E2` doubled Fixed-60) on existing historical option quotes, and only score `s045–s079` if you want closure on the 3 frozen bots. |
| **B1** Flag code unchanged & causal | **Right** | `location_gate_470_v1.py:21-42` copies our Task 4 Check 7 `np_state` verbatim (`72/72` exact match). Outcome (`lines 11-17`) enters strictly at close of `t - 1` (causal). |
| **B2** Entry minute & `time_key` alignment | **Right** *(causal, 1 loader bug)* | `moomoo` `time_key` is bar end; subtracting 1 min (`candle_shape_copy_v1.py:11`) makes bar `m` cover `[m, m+1)`. Truncating a `10:05:xx` fill to `t=605` and reading bar `t-1=604` (closes `10:05:00`) is **strictly causal**. However, upstream loader `owner_real_trades_decompose_v1.py:27-31` merges repeat same-day trades in the same moomoo contract into one row (`groupby("code")`). |
| **B3** Is "FAIL" right? (day-clustered perm) | **Right** *(verdict)* / **Wrong** *(perm code)* | `location_gate_470_v1.py:52` shuffled single entries instead of whole days as pre-registered. Still, **FAIL is mathematically certain**: active `48.5%` vs inactive `50.0%` (`-1.5` pts, wrong sign; `disagrees 43.3%`; `2026: 29% vs 43%`; day-bootstrap `P(diff>0)=39.2%`). A wider day-clustered null cannot flip `-1.5` pts into a `+10` pt pass. *(Exact day-perm needs `YES` permission.)* |
| **B4** SPY 60m vs his real exits | **Unclear** | Confirmed FAIL on SPY 60m direction (same metric that gave `79% vs 50%` on 70 desk calls vanished to `48.5% vs 50.0%` on 372 real entries). **Unclear** on actual exits/options: if active HTF reactions have larger intraday swings, fast-exit P&L could still differ — testable in 10 seconds only if you reply `YES` to read `his`/`ret` totals. |

---

## 2. Bugs & Flaws Found in Claude's Code

1. **`location_gate_470_v1.py:52` (Pre-reg deviation / bug):** `rg.permutation(act)` shuffles individual rows instead of whole days (`PREREG:20`). Verdict unchanged (`-1.5` pts).
2. **`location_gate_470_v1.py:12,22-23` (Dead-order guard):** `point_outcomes(d, t)` indexes `store.BY[d]` before line 23 checks `d not in store.di`. Didn't crash only because `E` pre-filtered `E.date.isin(di)`.
3. **`owner_real_trades_decompose_v1.py:27-31` & `:23` (Upstream loader bug):** `D.groupby("code")` collapses multiple same-day round-trips of the same moomoo option into one row (`et = first`, `hold = last - first`), dropping re-entry minutes; line 23 assumes `create_time` is naive NY time (`tz_localize`, fragile at DST).
4. **`botcheck_analysis_v1.py:31-34` (Missing sensitivity):** Tested `b007` only as `Hold`, ignoring `also_ok: "buy"` in `b007.json` (scoring it as Buy flips the kept flag too). Minor: line 8 opens each JSON file twice.
5. **`botcheck_data_v1.py:4`, `pages/make_botcheck.py:2`, `PLAN:8` (Stale docs):** Say *"No outcome is ever shown"*, though `make_botcheck.py:71-79` reveals 5–60m SPY moves after saving. Also `PLAN:12-13` omitted *"while the bot trades"* from the gate rule text.
6. **`botcheck_data_v1.py:47-56` (Reason box mismatch):** Top-3 "Why" bullets show only the **logistic-half** weights (`W`), omitting kNN's 50% vote (call, confidence, and wait flags are unaffected).
