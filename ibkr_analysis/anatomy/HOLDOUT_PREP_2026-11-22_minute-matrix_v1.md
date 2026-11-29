# Holdout preparation for the minute matrix (22 Nov 2026, ~20:15 AEST) - nothing sealed was opened
Builder: `minute_matrix_holdout_v1.py`. It runs only after the owner opens a holdout, once.
- It rebuilds every block with the frozen code on 2016-2023 + the holdout, so path-dependent states and causal refits simply
  continue.
- It writes only the holdout rows.
- L4s (confidential source) means it runs on the laptop.

## What was prepared (owner: "stick to recommendation")
1. **Early closes 2024-26:**
   - 2024-07-03, 2024-11-29, 2024-12-24; 2025-07-03, 2025-11-28, 2025-12-24; 2026-11-27, 2026-12-24 (no July early close in
     2026: 3 July is a full holiday).
   - Source: `exchange_calendars` 4.13.3 (XNYS, installed on train2 in `~/cal_venv`). Its 2016-23 list equals our 15 dates
     exactly, and 2026 matches nyse.com/markets/hours-calendars.
   - Added to `minute_matrix_v1.HALF_DAYS`. No 2016-23 output changes.
2. **Guarded date override.** `LAST_DATE` stays 2023-12-31. The holdout builder lifts it only when BOTH hold:
   - `--owner-opened lockbox_2024_25 | massive_2025_26` is given;
   - the environment variable `OWNER_OPENED_HOLDOUT` is set to the same token.

   Otherwise it refuses before reading any holdout file. Tested: it refused, exit 2.
3. **Dividends 2024-01-01 .. 2026-07-09:**
   - 10 SPY ex-dates from SSGA's public distributions file. Fetched on train2 with `~/spy_div/div_fetch_train2_2024_2026.py`
     (584,303 bytes); the same download reproduces the frozen 2015-23 file exactly (36 rows).
   - Saved as `market_data\hf_gemini\batch3\spy_dividends_2024_20260709_v1.csv`.
   - The official daily file and VIX already run to 2026-11-20 and are cut at load.
4. **Holdout inputs (read from our own scripts, not the files):**
   - Lockbox = `spy_1m_lockbox.parquet` inside `a100_lockbox.zip`. It is in the panel format, from the same vendor as 2016-23;
     `a100_export_v1.py` checked the overlap matched exactly.
   - Massive = `~/anatomy_holdout/spy_1m_20251103_20260709_SEALED.parquet`, with the same `d` / `m` columns plus extended hours.
     The builder keeps 09:30-15:59 only.
   - The Massive build needs the lockbox panel too, so the series is continuous.

## Checks the builder runs
- **Prefix:** every 2016-23 row of every block must equal `minute_matrix\v1` cell for cell, or nothing is written.
- **Self-test** (2023 as a pretend holdout, history cut at 2022-12-31): PASS. All 8 blocks match, 0 mismatched cells, 2016-22
  and 2023. This also confirms the builder edits made after delivery (1m relative volume for L3c, the calendar extension) changed
  no delivered value.
- **Massive volume source:** it reports the median ratio of 1-minute RTH volume to official daily volume, history vs holdout,
  because Massive is a different vendor. **The owner decides any correction before scoring.** A volume-scale shift would bias the
  20-day relative-volume baselines in the first weeks of that holdout.

## Order when the time comes (owner's word each time)
1. A model is frozen, hashed and printed.
2. The owner opens the lockbox.
3. Run:

   ```
   OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I minute_matrix_holdout_v1.py --owner-opened lockbox_2024_25 ... --lockbox <file>
   ```

4. Score once.
5. The Massive holdout in the same way, with `--massive <file>`.
