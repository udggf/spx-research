"""Which 2016-2023 cells differ between the lockbox build and the delivered minute_matrix v1? (reads only rows <= 2023-12-31)
python -I diag_holdout_prefix_mismatch_v1.py <built full dir> <matrix v1 dir>"""
import os
import sys

import numpy as np
import pandas as pd

built, v1 = sys.argv[1], sys.argv[2]
for blk in ("L4", "L3c"):
    tot = 0
    for y in range(2016, 2024):
        A = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet")); B = pd.read_parquet(os.path.join(v1, blk, f"{y}.parquet"))
        assert (A.date.astype(str).values == B.date.astype(str).values).all() and (A.minute.values == B.minute.values).all()
        for c in A.columns:
            if c in ("date", "minute", "asof"):
                continue
            a, b = A[c].to_numpy(float), B[c].to_numpy(float)
            bad = ~((a == b) | (np.isnan(a) & np.isnan(b)))
            if bad.any():
                tot += int(bad.sum()); d = A.date.astype(str).values[bad]; m = A.minute.values[bad]
                print(f"{blk} {y} column {c}: {int(bad.sum())} cells; dates {sorted(set(d))[:6]}{' ...' if len(set(d)) > 6 else ''}; minutes {int(m.min())}..{int(m.max())}; "
                      f"built {np.unique(a[bad])[:5]} vs delivered {np.unique(b[bad])[:5]}; largest |difference| {float(np.nanmax(np.abs(a[bad] - b[bad]))) if np.isfinite(a[bad] - b[bad]).any() else float('nan'):.6g}")
    print(f"{blk}: {tot} mismatched cells in 2016-2023")
