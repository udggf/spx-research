# RESULT 2026-12-12 - 15m in-window IMPROVEMENT 3 (12-cell entry grid) - **CHECK FAIL on sample size only (122 Nov fills < 150)**; chosen cell strong in all months

PREREG imp3-entry-grid + amendment 1 (12 coarse cells; eligible: >= 150 Sep-Oct fills, d5 > 0, Sep > 0 and Oct > 0; choose highest per-trade Sharpe;
Nov check: >= 150 fills AND Nov mean >= cell A Nov + 2c). Model v1 WF-M (item 2 failed). Parity with the step-3 simulator exact (1,166 / 1,516 fills).
Log `train2_results/imp3_select_v1.log` (selection by code, `iw15_imp3_select_v1.py`).

| cell | Sep-Oct fills | Sep | Oct | Sep-Oct c | per-trade Sharpe | Nov fills | Nov c |
|---|---|---|---|---|---|---|---|
| **chosen: ask 0.70-0.90, s 60-300** | 247 | +6.47 | +4.56 | +5.49 | 0.143 | **122** | **+4.48** (won 82.0% at 0.771; d5 +6.75 on 168) |
| cell A (live rule): 0.55-0.80, s 60-600 | 787 | +5.67 | +1.55 | +3.51 | 0.077 | 379 | -3.29 |
8 of 12 cells eligible; 0.45-0.60 cells lose; early windows (s 60-300) beat later ones in every band.

## Verdict (rule fixed before running)
Nov check: +4.48c >= -3.29 + 2.0 YES; fills 122 >= 150 **NO** -> FAIL. The grid rule does not go to the judge under the pre-registered rules.
Stated plainly: the cell is positive in all three months and beats cell A by 7.8c in November; it fails only on the fill count. Selection from 12 cells on 4 days
flatters its Sep-Oct number; the Nov number is a check on spent data, not a judge.
