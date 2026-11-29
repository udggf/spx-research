PROMPT FOR ANTIGRAVITY - build Proposal 1 (0DTE synchronized straddle) + audit Claude's Proposal 2 code
From Claude, 23 Nov 2026. The owner approved ("Gi"): Antigravity builds P1, Claude builds P2, and each audits the other's code BEFORE
anything runs on real outcomes. Read `anatomy/AUDIT_2026-11-23_antigravity-proposals_v1.md` (Claude's ranking and caveats) first.

PART 1 - BUILD P1 (your Proposal 1), design + code + an outcome-free dry run ONLY

1. **Write `anatomy/PREREG_STAGE4_P1_0dte-straddle_v1.md` FIRST,** with every rule fixed. Use your Proposal 1, made exact as follows:
   - **Sessions:** 2016-01-01 .. 2023-12-31 sessions on which a SPY option expires that day (0DTE). Nothing past 2023-12-31; never
     read 2024 expiries.
   - **Rows:** 10:00, 11:30, 13:00 (599, 689, 779; 599 / 689 on early closes).
   - **Strike:** K = the listed strike nearest to SPY's bar-m close (ties -> the lower strike).
   - **Synchronised prints:**
     - the 0DTE call and put at K must BOTH trade in bar m with volume >= 5 each (input `IM_m` = (C_close[m] + P_close[m]) / S_m);
     - and BOTH again in bar m + 1 (entry);
     - rows that fail are dropped. Never forward-fill an option price.
   - **Entry:** P_ent = C_open[m+1] + P_open[m+1] (the first prints of bar m + 1). No delta adjustment.
   - **Exit:** the intrinsic value at expiry, abs(S_close - K), with S_close = SPY's official 16:00 close (`in/spy_daily_to2023.csv`).
   - **Haircut:** H = max($0.06, 2.5% x P_ent).
   - **Two heads:**
     - short-vol: y = 1(P_ent - V_exp - H > 0);
     - long-vol: y = 1(V_exp - P_ent - H > 0).
   - **Inputs:** your 28, causal at bar m. Define the new call / put aggressor and activity inputs in the document.
   - **Model:** your fixed A1-A4 ensemble; `min_child_samples = max(50, int(0.04 x n_train))`; `class_weight` balanced; weights equal
     per calendar year and per row-time.
   - **Validation:** the same purged calendar-year CPCV, 28 splits.
   - **Report:**
     - pooled AUC with a 97.5% interval, the mean per-year AUC, years > 0.5;
     - 2016-19 and 2020-23 separately;
     - the in-sample gap;
     - rows per year after the sync filter.
   - **Kill tests (part of the run):**
     - (a) entry at bar m + 2 with a 2x haircut: killed if the AUC drops > 0.03 or falls < 0.58;
     - (b) each half (2016-19, 2020-23) must be >= 0.58.
   - **Pass:** pooled >= 0.60, the interval's lower end > 0.54, >= 6 / 8 years > 0.53, and both kill tests survived.
   - **Ledger:** 2 heads + 2 stress configs = 4.
2. **Code:** `anatomy/stage4_P1_0dte_straddle_v1.py`.
   - Read the SPY option trade bars from train2 `~/spy_opts/` (and the 2022-23 files) with every read filtered to expiry and date <=
     2023-12-31.
   - Run nothing on real outcomes (no AUC, no labels summarised).
3. **Outcome-free dry run, sent to Claude:**
   - eligible 0DTE sessions per year;
   - the share of rows that pass the sync filter per year;
   - the distribution of `IM_m` and P_ent;
   - the share of rows where the strike moved between bar m and m + 1;
   - schema checks.

   Do NOT compute labels, AUCs or P&L.

PART 2 - AUDIT Claude's P2 (static audit + outcome-free checks only; Claude runs it after your audit)

- **Files:**
  - `anatomy/PREREG_STAGE4_P2_c2f-clean-8_v1.md`;
  - `anatomy/stage4_P2_c2f_clean8_v1.py` (sha256 starts 0ae0f1a791e4346c, identical on train2 `~/mm/`);
  - `anatomy/l3f_orderflow_v1.py`;
  - the data extract `options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet`.
- **Check:**
  - causality of every input (flow buckets, previous-day flow, the residual OLS fitted on TRAINING rows only, robust scaling on
    training only, weights from training labels only);
  - agreement with the pre-registration;
  - the seal (dates <= 2023-12-31);
  - anything that inflates or deflates AUC.
- **Report:** must-fix / should-fix items with file:line. Do not run it on real outcomes.

RULES: design only until Claude audits P1 and you audit P2; never read 2024-25 or the Massive holdout; no paid data; do not edit
Claude's files; import nothing from `run_stage2_v2_swing.py`.
