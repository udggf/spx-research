# Claude's audit of Antigravity's Stage 4 P1 (0DTE synchronized straddle), 23 Nov 2026 ~14:50 AEST
**Files:**
- `PREREG_STAGE4_P1_0dte-straddle_v1.md`;
- `stage4_P1_0dte_straddle_v1.py` (sha af732037c6e56337..., identical on train2);
- `stage4_P1_dryrun_train2_v1.log` + `P1_dryrun_report_v1.json`;
- `cboe_vol_daily_to2023_v1.parquet` (max date 2023-12-29).

**Verdict: PASS. It may run (owner "Gi"; mutual audit done).** Two minor notes, neither blocking.

## Checked and fine
- **Seal:**
  - option files by expiry year 2016-2023 only;
  - rows filtered to expiry <= 2023-12-31 AND trade date <= 2023-12-31 before anything else;
  - the CBOE and flow extracts are <= 2023-12-29;
  - `spy_daily_to2023.csv` is checked.
- **0DTE only:** trade date == expiry. 1,207 sessions (71 in 2016 .. 248 in 2023), matching the expected Mon / Wed / Fri -> daily
  expiries history.
- **Synchronized prints:**
  - call AND put at the locked strike K must each have volume >= 5 in bar m (input `IM_m` from the bar-m closes) AND in bar m + 1
    (entry = the bar-m+1 opens);
  - prices > 0;
  - nothing forward-filled;
  - 3,102 / 3,613 candidate rows survive (61% in 2016 .. 100% from 2021).
- **Strike:** nearest to SPY's bar-m close, ties to the lower one, locked; it moved by the m + 1 open on only 1.0% of rows.
- **Label:**
  - exit at the official close's intrinsic, abs(S_close - K), with S_close read ONLY under `--run-real` (the dry run asserts the
    outcome columns are absent);
  - haircut max($0.06, 2.5% P_ent);
  - short-vol / long-vol heads exactly as pre-registered.
- **Inputs:** 28, all known at bar m. Flow buckets complete by m + 1; CBOE = previous close; `R_volratio` uses the previous 20
  sessions; efficiency ratios use closes up to m.
- **Weights:** raked on training rows only, to equal year / time / class mass. `class_weight=None` in both members, so there is no
  LightGBM imbalance issue. Robust scaling on training rows only.
- **Validation and gates:**
  - the same purged CPCV, 28 splits;
  - kill test (a): the m + 2 entry with a 2x haircut, on the m + 2-synchronized subset;
  - kill test (b): each half >= 0.58;
  - pass: pooled >= 0.60, the interval's lower end > 0.54, >= 6 / 8 years > 0.53, plus both kill tests;
  - all as pre-registered.

## Minor notes (not blocking)
- **N1:** the strike candidate set uses strikes that had a call and a put print at any time that day, including after bar m. It can
  only change which rows are DROPPED, not any input or label (the selected strike must print at m and m + 1 anyway). Expected effect:
  negligible. A stricter version would build the set from prints at or before bar m.
- **N2:** 2016-19 has 933 rows vs 2,169 in 2020-23. The intervals for the early half will be wide, and kill test (b) may fail on noise
  in 2016-19 even if the effect is real. Read that half with care.

## Reminder
A pass is a first look on TRADE prints plus a haircut. A money test needs OPRA bid / ask quotes (paid; the owner's decision), and the
2024-25 lockbox is the clean confirmation.
