"""Lockbox (2024-25) L3f order-flow inputs for C2f - PREPARED 23 Nov 2026, run ONLY after the owner opens the lockbox (once).
Same guard as minute_matrix_holdout_v1.py: both --owner-opened lockbox_2024_25 AND environment OWNER_OPENED_HOLDOUT=lockbox_2024_25,
checked BEFORE any flow row past 2023-12-31 is read (pyarrow filters at read, so sealed rows never enter memory otherwise).

Input rows: a parquet of (date, minute) C2 decision rows for the holdout period, produced from the holdout MarketWorld exactly as
C2's rows (the scorer makes it). Output: the 12 L3f inputs at those rows, from l3f_orderflow_v1.FlowState (the code that built the
2016-23 table), with 60 calendar days of history before the holdout for the 20-session activity median.

--selftest: pretend holdout = 2023 (history from 2022-11-01, reads nothing past 2023-12-31). It must reproduce the 2023 rows of
stage3_L3F_out_v1/L3F_C2_rows_inputs_v1.parquet exactly (the table the C2f fast gate and full test use).

python -I lockbox_C2f_inputs_v1.py --selftest <flow universe parquet> <L3F_C2_rows_inputs_v1.parquet> <out dir>
OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I lockbox_C2f_inputs_v1.py --owner-opened lockbox_2024_25 <flow universe parquet>
    <holdout C2 rows parquet> <out dir>
"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

LOCKBOX = ("2024-01-01", "2025-11-02")  # the flow file ends 2025-10-31; the Massive holdout starts 2025-11-03 (separate token)


def refuse(msg):
    print("REFUSED:", msg); sys.exit(2)


def read_flow(path, first_date, last_date):
    """Read only SPY / QQQ / IWM rows whose New York date lies in [first_date, last_date]; the filter is applied inside pyarrow."""
    lo = pd.Timestamp(first_date, tz="America/New_York").tz_convert("UTC")
    hi = (pd.Timestamp(last_date, tz="America/New_York") + pd.Timedelta(days=1)).tz_convert("UTC")
    t = ds.dataset(path).to_table(filter=(ds.field("ts") >= pa.scalar(lo, type=pa.timestamp("us", tz="UTC")))
                                  & (ds.field("ts") < pa.scalar(hi, type=pa.timestamp("us", tz="UTC")))
                                  & ds.field("symbol").isin(["SPY", "QQQ", "IWM"])).to_pandas()
    ny = t.ts.dt.tz_convert("America/New_York")
    t["date"] = ny.dt.strftime("%Y-%m-%d"); t["mod"] = ny.dt.hour * 60 + ny.dt.minute
    t = t[(t.date >= first_date) & (t.date <= last_date)].drop(columns="ts")
    assert t.date.max() <= last_date, "read past the allowed date"
    return t


def main():
    self_test = "--selftest" in sys.argv
    if self_test:
        flow_path, ref_path, out = sys.argv[2], sys.argv[3], sys.argv[4]
        hold = ("2023-01-01", "2023-12-31")
        ref = pd.read_parquet(ref_path); rows = ref[ref.date.str[:4] == "2023"][["date", "minute"]].reset_index(drop=True)
    else:
        tok = sys.argv[sys.argv.index("--owner-opened") + 1] if "--owner-opened" in sys.argv else None
        if tok != "lockbox_2024_25" or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
            refuse("needs --owner-opened lockbox_2024_25 AND OWNER_OPENED_HOLDOUT=lockbox_2024_25; only the owner opens the lockbox, once")
        i = sys.argv.index("--owner-opened")
        flow_path, rows_path, out = sys.argv[i + 2], sys.argv[i + 3], sys.argv[i + 4]
        hold = LOCKBOX
        rows = pd.read_parquet(rows_path)[["date", "minute"]]
        if rows.date.min() < hold[0] or rows.date.max() > hold[1]:
            refuse(f"holdout rows outside {hold}")
    hist_start = (pd.Timestamp(hold[0]) - pd.Timedelta(days=60)).strftime("%Y-%m-%d")
    FL = read_flow(flow_path, hist_start, hold[1])
    fs = FlowState(FL, max_date=hold[1])
    X = fs.feats(rows.date.values, rows.minute.values - 570)
    res = pd.concat([rows, pd.DataFrame(X, columns=FLOW_COLS)], axis=1)
    os.makedirs(out, exist_ok=True)
    name = "selftest_2023" if self_test else "lockbox_2024_25"
    res.to_parquet(os.path.join(out, f"L3F_C2_rows_inputs_{name}_v1.parquet"), index=False)
    print(f"{name}: {len(res):,} rows, missing share {float(res[FLOW_COLS].isna().mean().mean()):.4f}")
    if self_test:
        exp = ref[ref.date.str[:4] == "2023"].reset_index(drop=True)
        diff = np.nanmax(np.abs(res[FLOW_COLS].values - exp[FLOW_COLS].values))
        same_nan = bool((np.isnan(res[FLOW_COLS].values) == np.isnan(exp[FLOW_COLS].values)).all())
        ok = bool(diff <= 1e-12 and same_nan and (res[["date", "minute"]].values == exp[["date", "minute"]].values).all())
        print(f"SELFTEST {'PASS' if ok else 'FAIL'}: max |diff| vs the 2016-23 table's 2023 rows = {diff:.3e}, NaN pattern equal {same_nan}")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
