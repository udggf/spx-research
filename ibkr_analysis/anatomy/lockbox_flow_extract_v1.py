"""Order-flow extract for the lockbox period, so lockbox_CD_scorer_v1.py can run where the model's packages are (train2).
PREPARED 24 Nov 2026. Run for real ONLY after the owner opens the lockbox (once); it refuses without the token.

It reads SPY / QQQ / IWM rows of the universe file for the lockbox period plus 60 days of history (the date filter is applied
inside pyarrow, so no later row is loaded) and writes them with New York date / minute columns, the format FlowState reads.

--selftest: the 2023 window (2022-11-02 .. 2023-12-31, reads nothing later) must equal the delivered 2015-23 extract on that window.

python -I lockbox_flow_extract_v1.py --selftest <universe parquet> <delivered 2015-23 extract> <out dir>
OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I lockbox_flow_extract_v1.py --owner-opened lockbox_2024_25 <universe parquet> <out dir>
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lockbox_C2f_inputs_v1 import LOCKBOX, read_flow, refuse  # noqa: E402

TOKEN = "lockbox_2024_25"


def main():
    if "--selftest" in sys.argv:
        uni, ref_path, out = [a for a in sys.argv[1:] if not a.startswith("--")][:3]
        first, last = "2022-11-02", "2023-12-31"
        FL = read_flow(uni, first, last)
        ref = pd.read_parquet(ref_path); ref = ref[(ref.date >= first) & (ref.date <= last)]
        key = ["symbol", "date", "mod"]
        a = FL.sort_values(key).reset_index(drop=True); b = ref.sort_values(key).reset_index(drop=True)
        cols = [c for c in b.columns if c in a.columns and c not in key and np.issubdtype(b[c].dtype, np.number)]
        same_rows = len(a) == len(b) and (a[key].astype(str).values == b[key].astype(str).values).all()
        diff = float(np.nanmax(np.abs(a[cols].to_numpy(float) - b[cols].to_numpy(float)))) if same_rows else float("nan")
        ok = bool(same_rows and diff <= 1e-12)
        print(f"selftest window {first} .. {last}: {len(a):,} rows read (last date {a.date.max()}), delivered extract {len(b):,} rows; {len(cols)} numeric columns compared; "
              f"largest difference {diff:.3e}")
        print(f"SELFTEST {'PASS' if ok else 'FAIL'}")
        sys.exit(0 if ok else 1)
    tok = sys.argv[sys.argv.index("--owner-opened") + 1] if "--owner-opened" in sys.argv else None
    if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
        refuse(f"needs --owner-opened {TOKEN} AND OWNER_OPENED_HOLDOUT={TOKEN}; only the owner opens the lockbox, once")
    i = sys.argv.index("--owner-opened"); uni, out = sys.argv[i + 2], sys.argv[i + 3]
    first = (pd.Timestamp(LOCKBOX[0]) - pd.Timedelta(days=60)).strftime("%Y-%m-%d")
    FL = read_flow(uni, first, LOCKBOX[1])
    assert FL.date.max() <= LOCKBOX[1]
    os.makedirs(out, exist_ok=True); fp = os.path.join(out, "flow_lockbox_2024_25_v1.parquet"); FL.to_parquet(fp, index=False)
    print(f"written {fp}: {len(FL):,} rows, {FL.date.min()} .. {FL.date.max()}, symbols {sorted(FL.symbol.unique())}")


if __name__ == "__main__":
    main()
