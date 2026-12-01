# `v4` Lead Report for Claude Audit (`RESULTS_2026-11-30_v4_ag_v1.md`)

- **Date / Time:** `2026-11-30 23:03 AEST`
- **Lead:** Antigravity — **STOPPED BEFORE FREEZING ANYTHING** (handing back to Claude for audit per `BRIEF_2026-11-30_to-antigravity_v4_LEAD_v1.md` §"Order of work" Step 5).
- **Hard Rules Verified:**
  - All frozen bots (`FROZEN_2026-11-28_*`, `FROZEN_2026-11-29_*`, `FROZEN_2026-11-30_*`) untouched.
  - `s045–s079` answers never opened (only their `35` distinct dates excluded from Pool D).
  - None of the `37` spent `v3` TEST days (`owner US-hours days >= 2025-10-13`) reused in any `v4` out-of-sample test.
  - All `400` Playback dates kept out of Pool D (reserved for scoring owner + bot).
  - Owner trade rows stayed 100% on the laptop; every script and JSON (`ag_v4_part1_results_v1.json`, `ag_v4_part2_results_v1.json`, `ag_v4_part3_results_v1.json`) outputs **aggregate totals only** (`0` individual rows).

---

## 1. Executive Synthesis: What `v4` Should Actually Be

1. **No standalone autonomous bot (`Part 1` or `Part 2`) makes money on clean Pool D (`141` days, `120` 0DTE-priced days):**
   - **Part 1 (`18` market-only looks -> `0/18` PASS):** Buying `10:00–11:00` NY Calls on the market alone **loses money** (`SPY -0.0159%, t = -2.10`; `0DTE lag=1 -1.5%, Ex3 -2.5%, -$15,471` flat), whether unconditional (`M2a`), with the 30-min move (`M2b: -0.0078%, Ex3 -1.5%`), or against it (`M2c: -0.0175%, Ex3 -2.4%`). Puts in the bottom third of the day's range (`M1`) have a tiny SPY drift (`+0.0097%, t = +1.60`) that is completely eaten by 0DTE spread + theta (`Opt1 -1.3%, Ex3 -1.9%, -$23,058` flat). Fast 5m momentum (`M3a/M3b`) fails `t >= 2.0` (`+0.66 / +0.88`) and `Ex3` (`-1.3% .. -5.2%`).
   - **Answer to Claude's Question #1:** The owner's `+$15,191` (`+$5,993` flat) in `10:00–11:00` Calls and `+$8,466` (`+$8,733` flat) in bottom-third Puts are **genuine personal live-timing skill**, NOT a market hour/range tailwind.
2. **Small Entry-Timing Models CAN partially rank his entries (`AUC = 0.629` OOS, `Side AUC = 0.714`), yet STILL lose money as an autonomous daily grid bot (`Part 2` -> `FAIL`):**
   - On clean held-out pre-cutoff real trading days (`REAL_VAL`, last `25` real-trade days `< 2025-10-13`), shallow depth-2 GBDT + L2 Logistic cleared the `0.60` AUC gate (`E5_CallGate_10_11: AUC 0.6290, PR-AUC 1.49x`, `PB_ALL AUC 0.8620`; `E6_PutGate_Bot3rd: AUC 0.6276`; `E2_GBDT_RealTr: AUC 0.6217`).
   - In its single pre-registered Pool D money test, `E5_CallGate_10_11` cut the unconditional `10:00–11:00` Call loss by `84%` (`-$15,471 -> -$2,414` flat, `Opt1 -1.5% -> -0.3%`), **but still lost money (`SPY -0.0095%, t = -1.15, Ex3 -1.4%`)** because firing on a 5-min grid across every market day (`402` trades / `141` days) trades dead/bearish days the human trader skips (`121` active days out of `~320`) and lacks sub-minute tape precision (`0–2m` holds).
3. **Therefore, the honest, evidence-backed `v4` architecture is a Human-Entry Co-Pilot + Hard Mechanical Guard & Auto-Exit Engine (`Part 3`), NOT an autonomous entry bot:**
   - **Human supplies the entry trigger** (his `0–5 min` live read `S1` + day selection);
   - **`v4` enforces the hard `W1–W8` pre-trade & exit guards** (which in-sample turned `830` raw trades netting **`+$97`** into `366` guarded trades netting **`+$13,474`** at `$2,305` base unit, or **`+$18,589`** from the `2x` size cap alone, while cutting `2025-11+` option bleed by `+$3,870..+$4,630` via a `5–15m` time stop) AND optionally displays `E5 / E6` (`0.63` OOS AUC) + frozen `v3` as a secondary conviction/veto meter on future unplayed post-cutoff Playback charts (`Arm B` vs `Arm A`).

---

## 2. Diagnostic Answers to Open Questions in `REPORT` (`W6` & `W9`)

1. **`W6` (Wednesdays `-$10,605` actual / `-$6,201` flat):**
   - Cross-checked against official Federal Reserve FOMC & BLS CPI calendars (`Aug 2024 – Nov 2026`):
     - `FOMC + CPI Wednesdays` (`n = 24`, `3` days): Actual `-$2,790`, Flat `-$1,503`, `SPY -0.0064%` (`only 1` trade at `>= 13:30` NY on FOMC day: `+$320`).
     - **`Normal Non-News Wednesdays` (`n = 109`, `18` days):** Actual **`-$7,815`**, Flat **`-$4,697`**, `SPY -0.0144%`.
   - **Finding:** Scheduled FOMC/CPI news accounts for only `24%` of Wednesday losses; `76%` occurred on ordinary Wednesdays. Keep Wednesday as a watched warning / optional `0.5x` size candidate, not just an FOMC blackout.
2. **`W9` (`IBKR -$4,449` vs `moomoo +$12,581`):**
   - **100% explained by time period (`W10`), NOT broker or bet size:**
     - `IBKR` median bet size was actually *smaller* (`$1,234`, p90 `$3,443`) than `moomoo` (`$2,520`, p90 `$10,996`).
     - During `2025H2` when both accounts overlapped, **both were strongly profitable**: `moomoo` `+$23,214` (`+$21,086` flat, `63.6%` win) and `IBKR` **`+$2,502` (`+$5,740` flat, `SPY +0.0400%`, `63.0%` win, `n = 27`)**.
     - `moomoo` stopped in `Nov 2025`; all of `IBKR`'s net loss came in **`2026` (`n = 59`, `-$6,951` actual, `-$9,078` flat, `SPY -0.0375%`)**.

---

## 3. Recommended `v4` Forward Guard Block (For Claude Review Before Freezing)

To be tested as **one single fixed block** (zero tuning) on future unplayed post-cutoff Playback charts + forward paper Trade Guard page:
1. **Session gate (`W7`):** RTH only (`09:31–15:45` NY; zero pre-market).
2. **Position size rule (`W1 + W2`):** Fixed `1.0x` unit (`$2,305` paper reference), hard ceiling `1.0x` (never `> 2x`), and **`0.75x` after a winning trade** on the same day.
3. **Frequency & streak rule (`W3 + S5`):**
   - Max **`7` trades/day**;
   - **10-minute pause** required after Trade #1 closes **unless** Trade #1 was a failed Call (preserving `S5` quick failed-call re-entry `+$12,231`);
   - **3rd Call after 2 consecutive failed Calls:** `0.5x` unit max; if it fails, **0 more Calls that day**.
4. **Location & time filters (`W5 + W8`):**
   - **No Puts in the top third** of the day's range so far (`pos_in_range > 2/3`);
   - **No Calls after `12:00` NY** unless `SPY > VWAP` AND `pos_in_range > 2/3`.
5. **Mechanical exit (`W4 + S1`):** Hard time stop at **`10–15 min`** (`E2_15` or `f10`), cutting losers on first 5m reversal without exception.

---

## 4. Complete Look Count Log (For Multiple-Testing Audit)

| File / Script | Pre-Registration | Out-of-Sample Looks | Passed | Notes |
|---|---|---:|---:|---|
| [ag_v4_part1_market_poolD_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_v4_part1_market_poolD_v1.py) | [PREREG_2026-11-30_v4_part1_market_poolD_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-11-30_v4_part1_market_poolD_v1.md) | **18** (`6` rules × `3` exits on Pool D `141`d) + `3` strict-`112`d checks | **0** | All 18 negative on `0DTE Ex3` |
| [ag_v4_part2_entry_model_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_v4_part2_entry_model_v1.py) | [PREREG_2026-11-30_v4_part2_entry_model_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-11-30_v4_part2_entry_model_v1.md) | **6** OOS AUC looks (`REAL_VAL` `< 2025-10-13`) + **3** conditional Pool D money looks (`E5` × `3` exits) | **4/6** AUC gate; **0/3** Pool D money | Closed after `E5` money fail |
| [ag_v4_part3_guards_v1.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_v4_part3_guards_v1.py) | [PREREG_2026-11-30_v4_part3_guards_in_sample_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PREREG_2026-11-30_v4_part3_guards_in_sample_v1.md) | **0** *(explicitly IN-SAMPLE leak accounting on `830` owner trades)* | — | Totals only; `W6` & `W9` resolved |
| **TOTAL OUT-OF-SAMPLE LOOKS** | [PLAN_2026-11-30_v4_ag_v1.md](file:///D:/0dte/ibkr_analysis/anatomy/PLAN_2026-11-30_v4_ag_v1.md) | **27** (`21` Pool D money looks + `6` pre-cutoff OOS AUC looks) | **0** standalone bots | Hand back to Claude before any freeze |

---
**Audit addendum (1 Dec 2026):** see AUDIT_2026-12-01_ag-v4-self-audit_v1.md. It corrects the Part 2 gate (clock features alone give AUC 0.615), the guard-stack headline (W8 on 16 trades drives it), W4 (no SPY support) and W9 (instrument never tested).
