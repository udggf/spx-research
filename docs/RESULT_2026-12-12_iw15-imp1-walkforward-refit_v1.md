# RESULT 2026-12-12 - 15m in-window IMPROVEMENT 1: walk-forward refits on the spent PMData days (DIAGNOSTIC) - reading: MARKET, not model ageing

PREREG `PREREG_2026-12-12_iw15-imp1-walkforward-refit_v1.md` (commit 51d6420, before any fit). Driver `iw15_imp1_run_v1.sh`, report `iw15_imp1_report_v1.py`.
Logs: `imp1_run_v1_log.txt`, `imp1_report_v1_log.txt` (train2 `iw15/imp1_*`). Trades: train2 `iw15/imp1_wfm_trades_v1.parquet`, `iw15/imp1_wfd_trades_v1.parquet`.
Models (Binance rows only, 560 rounds): monthly cuts 1 Sep / 1 Oct / 1 Nov (sha bd0b1d2e / 273b47ba / 14c871c2), daily cuts 8 Sep ... 17 Nov (6 models), all in train2 `iw15/model_cut<date>/`.

## Arm A d2 (primary), c a share after fees (fills)
| | ref (cut 5 Sep) | WF-M (monthly) | WF-D (daily) |
|---|---|---|---|
| Sep | +6.87 (363) | +5.67 (374) | +6.39 (369) |
| Oct | +1.76 (399) | +1.55 (413) | +2.26 (400) |
| **Nov** | **-2.98 (377)** | **-3.29 (379)** | **-2.05 (375)** |
| all 6 days | +1.82 (1,139) | +1.30 (1,166) | +2.18 (1,144) |
WF-M all: 66.6% won at 0.648, Sharpe 1.88, boot [-1.50, +4.22], info b 0.25 [-0.34, 0.85]. WF-D all: 67.6% at 0.649, Sharpe 3.19, boot [-0.38, +4.79], b 0.35 [-0.15, 0.85].
Arm B d2: ref +1.45, WF-M +1.63, WF-D +1.63 (Nov: -3.24 / +0.18 / -2.35; ~158 fills, noise-sized). d5 arms: within +-0.6c of ref overall.

## Reading rule (fixed before fitting) -> **MARKET (not ageing)**
- WF-M Nov - ref Nov = -0.31c (<= +1.0) and WF-D Nov - ref Nov = +0.93c (<= +1.0) -> MARKET.
- Secondary: under WF-M, early-in-month days (8 Sep, 6 Oct, 3 Nov; 2-7 days after the cut) average about -0.2c vs late days (22 Sep, 20 Oct, 17 Nov) about +2.9c:
  the opposite of what ageing predicts. Day-to-day swings (-4c to +8c) are larger than any model-freshness effect.
- Even the freshest possible model (cut at 00:00 of the traded day) loses -2.05c in November.

## What it means
- The Sep -> Nov fade is not fixed by refitting. Either makers now price the same Binance information inside the window (market catching up), or the
  six days are noise around a ~+1.5-2c mean (day-level sd ~4c). The monthly refit rule (addendum 4) stays as a hygiene rule but is not an edge source.
- No model swap for w15 comes from this (diagnostic on spent data; the live model is already the 1 Dec refit).
- Why it failed as a fix: the cell's loss days are days where the side that is ahead at 0.55-0.80 reverses more than the Binance-only model expects; a fresher
  fit of the same inputs does not see that. Next fixes in order: item 2 (new in-window inputs + ensemble; run by the parallel session,
  `PREREG_2026-12-12_iw15-imp2-features-ensemble_v1.md`), item 3 (entry band / time band chosen on Sep-Oct only), item 4 (fill model from live w15 logs).
