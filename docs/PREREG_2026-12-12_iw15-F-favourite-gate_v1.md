# PREREG 2026-12-12 - 15m in-window arm F: MODEL-GATED FAVOURITE (develop on October prints; judge ONCE at REAL asks on our own recordings), v1

Written after the step 2 judge failed (`RESULT_2026-12-12_iw15-step2-judge_v1.md`) and before any October number for F is read. Origin (disclosed): on the judge
rows, inside favourite trades (G4) the model's chance had information beyond the fill price in Oct (b 0.46 [0.32, 0.60]) and Nov (0.41 [0.19, 0.63]).
1-15 Nov is SPENT and is not used for F.

## Arm F (same simulation, model, fill and fee as step 2; `iw15_step2_v1.py explore`)
- Side X with estimated ask a_X in [0.75, 0.92], q_X(s - d) >= a_X + fee(a_X) + m, true at n and n - 5, one entry per market, all markets.
- October search (the only one): m in {0, 0.01, 0.02, 0.03, 0.05} x s window in {[60, 600], [300, 840], [600, 885]} at d = 2 (d = 5 shown).
- Pick: highest October daily Sharpe among cells with >= 60 trades AND d = 5 c/share > 0. If no cell has October c/share >= +1c, F is reported as failed
  on development and NOT taken to recordings; the next fix is named instead.

## Judge (once) on our full-window recordings at REAL asks (step 3 machinery, `iw15_step3_v1.py` - to be written before the recordings are read)
- Data: ct-bookstream v3, 15m tokens, from 11 Dec 2026 14:00 UTC, judged once >= 7 recorded days exist (about 18 Dec), all days at once.
- Model chance from Binance 1 s (spot1s_full, after the daily fetch covers the days); decision n uses bars <= n - 1 - d.
- Fill: order reaches the book at n + 0.15 s (150 ms taker hold) + measured VPS->engine latency (0.10 s assumed); fills at the best ask at that moment if it is
  <= the ask seen at decision (else the next level is not taken: unfilled), size >= 6 shares at that level; fee as step 2. Outcome = official result (Gamma).
- Bar: >= 50 fills, mean >= +2c a share, day-block 2.5% > 0 is NOT required (too few days) but the information term b at the fill must be > 0 with lower 95% > 0.
  Pass -> the owner decides on a minimum-stake live pilot (his switch). Fail -> reported with numbers and the next fix.
