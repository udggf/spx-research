# PREREG 2026-12-12 - 15m in-window IMPROVEMENT 3: entry price-band x time-band grid, v1

Written before improvements 1 and 2 have produced any number and before any grid cell is scored. Item 3 of "NEXT IMPROVEMENTS" (HANDOVER_15m_inwindow_v1.md).

## Model and data
- Model: per improvement 2's coded verdict (`iw15/imp2_gates_v1.json`): v2 ensemble if both gates pass, else v1; walk-forward monthly (WF-M, cut on the 1st of the
  scored day's month) = the live refit rule. Grids `iw15/grid_pmd6_imp2_wfm_v1.parquet` or `iw15/grid_pmd6_imp1_wfm_v1.parquet`.
- Books: PMData compact states `rec/quotes_pmd6.parquet` (all 6 days are SPENT; this is selection + a weak check, never a judge).
- DEV (selection) = 8 Sep, 22 Sep, 6 Oct, 20 Oct. CHECK = 3 Nov, 17 Nov. JUDGE = our recordings 12-18 Dec (addendum 4 days), once, as a named secondary.

## Rule (program `iw15_imp3_grid_v1.py`, selection `iw15_imp3_select_v1.py`)
Entry logic unchanged from cell P (side ahead, model >= ask + fee + 0.03 held 5 s, first fillable signal, fill only if the ask has not risen at n + 0.25 s,
one entry per market, fees 0.05 BTC / 0.01 others, d2 primary, d5 robustness). Only these vary (120 cells, fixed now):
- ask band [lo, hi]: lo in {0.45, 0.50, 0.55, 0.60, 0.65, 0.70}, hi in {0.60, 0.70, 0.80, 0.90}, hi >= lo + 0.05 (20 bands);
- decision window s in [s_lo, s_hi]: (60,300), (60,600), (300,600), (300,840), (60,840), (600,840).
Parity first: cell (0.55-0.80, 60-600) must reproduce the step-3 simulator's arm A trades on the same grid exactly, else nothing is selected.

## Selection (owner's rule: highest Sharpe)
Eligible on DEV: >= 150 filled d2 trades AND d5 mean > 0. Choose the highest per-trade Sharpe (mean / sd of per-trade P&L at d2; with 4 days a daily Sharpe is
meaningless - stated); tie -> higher total P&L. 120 cells on 4 days: the chosen cell's DEV number is optimistic by construction (selection bias, stated).

## Check and consequence
- CHECK (Nov, spent): chosen cell d2 >= 50 fills and mean > 0 c/share -> it enters the 19 Dec recording judge as a named SECONDARY entry rule, with the model from
  improvement 2's verdict (cut 1 Dec), same bar as addendum 4 (>= 50 fills, >= +2c a share, info b lower 95% > 0, d5 > 0). Primary (frozen model_cut20261201, cell A)
  is judged first and unchanged. Among rules passing the bar, highest daily Sharpe on 12-17 Dec is the live candidate; number of rules compared is disclosed.
- CHECK fails, or the chosen cell IS cell A -> no new rule goes to the judge; stated, with the dev table.
