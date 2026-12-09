# PREREG: the same three trend reads, target = direction to 15:55 (v1)

Written 9 Dec 2026 ~16:30 AEST, before any of these numbers is computed. Owner, 9 Dec: "Go" (after `btr` FAILED on the next 60 minutes;
direction into the close is the most predictable target in the index, 0.554).

## Everything as `PREREG_2026-12-09_better-trend-read_v1.md` except
- **Outcome** r = close of build minute 954 (the bar ending 15:55) / close m - 1, same day. Grid rows 600-900 as before.
- **Records**: a call settles at 15:55, so each reader's last-20 record uses calls from earlier days only (a call made today is not
  settled at any grid minute today).
- Script `btk_train2_v1.py` = `btr_train2_v1.py` with only those two changes (diff checked); result `btk_result_v1.json`.
Same rows, split (train 2016/2018/2020/2023, judged 2017/2019/2022, 2021 never loaded, 2024-25 not read), readers, reads A / B / C,
model settings, coverage rule, and words (PASS: B or C right 55.0%+ judged, on 15%+ of rows, lower bound 52%+, beats A by 1.5+ points,
53%+ each judged year; LEAN: 54%+, beats A by 1+, 53%+ in 2 of 3 years; FAIL otherwise).
Note: the ~61 grid rows of a day share one outcome, so the day-clustered bound is the honest one; n of calls overstates the evidence.

## Expectation, written first
FAIL, with a smaller gap to the 60-minute numbers than hoped: the model learns the year's drift again; G4 near 54%.

## What follows
PASS or LEAN: one read on 2024-25, then a money test on open years (rules first). FAIL: the owner's hand read as reader 10.
Name note (before the run): `btc_result_v1.json` already existed on train2 from an unrelated 8 Dec test, so the script refused; renamed to `btk_*`, nothing else changed.
