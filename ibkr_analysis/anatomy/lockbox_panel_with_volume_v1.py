"""Lockbox 1-minute panel WITH volume (24 Nov 2026, after the owner opened the lockbox).

Why: `spy_1m_lockbox.parquet` inside a100_lockbox.zip was exported for the A100 kit with prices only (a100_export_v1.py keeps
d, m, open, high, low, close). The frozen matrix builder needs volume. This script rebuilds the same 2024-01-01 .. 2025-11-02 rows
from the one-source raw file the export itself used (`hf_spy_stock_1m_pre20251103.parquet`), with exactly the export's convention
(New York time, m = minutes after midnight, 09:30-15:59), and proves it is the same data:
  1. 2023 (not sealed): the rebuilt rows must equal the frozen 2016-23 panel's 2023 rows, prices AND volume.
  2. Lockbox period: the rebuilt rows must be the same (d, m) rows as the zip's file, with equal prices (the zip stores float32).
Only if both hold is the file written. Token-guarded like the other lockbox tools; reads nothing after 2025-11-02.

OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I lockbox_panel_with_volume_v1.py --owner-opened lockbox_2024_25 <raw parquet> <frozen 2016-23 panel>
    <zip's spy_1m_lockbox.parquet> <out file>
"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

TOKEN = "lockbox_2024_25"
END = "2025-11-02"


def refuse(msg):
    print("REFUSED:", msg); sys.exit(2)


def main():
    tok = sys.argv[sys.argv.index("--owner-opened") + 1] if "--owner-opened" in sys.argv else None
    if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
        refuse(f"needs --owner-opened {TOKEN} AND OWNER_OPENED_HOLDOUT={TOKEN}; only the owner opens the lockbox, once")
    i = sys.argv.index("--owner-opened"); raw, frozen, zipfile_px, out = sys.argv[i + 2:i + 6]
    lo = pd.Timestamp("2023-01-01", tz="America/New_York").tz_convert("UTC")
    hi = (pd.Timestamp(END, tz="America/New_York") + pd.Timedelta(days=1)).tz_convert("UTC")
    dset = ds.dataset(raw); tstype = dset.schema.field("ts").type
    A = dset.to_table(filter=(ds.field("ts") >= pa.scalar(lo, type=tstype)) & (ds.field("ts") < pa.scalar(hi, type=tstype))).to_pandas()
    ts = A.ts.dt.tz_convert("America/New_York")
    A = pd.DataFrame({"d": ts.dt.strftime("%Y-%m-%d"), "m": (ts.dt.hour * 60 + ts.dt.minute).astype("int32"),
                      "open": A.open.values, "high": A.high.values, "low": A.low.values, "close": A.close.values, "volume": A.volume.values})
    A = A[(A.m >= 570) & (A.m <= 959)].sort_values(["d", "m"]).reset_index(drop=True)
    assert A.d.max() <= END, "read past the lockbox end"
    # check 1: 2023 against the frozen panel
    FZ = pd.read_parquet(frozen); FZ["d"] = FZ.d.astype(str); FZ = FZ[FZ.d >= "2023-01-01"].sort_values(["d", "m"]).reset_index(drop=True)
    A23 = A[A.d <= "2023-12-31"].reset_index(drop=True)
    same23 = len(A23) == len(FZ) and (A23.d.values == FZ.d.values).all() and (A23.m.values == FZ.m.values).all()
    d_px = max(float(np.nanmax(np.abs(A23[c].to_numpy(float) - FZ[c].to_numpy(float)))) for c in ("open", "high", "low", "close")) if same23 else float("nan")
    d_vol = float(np.nanmax(np.abs(A23.volume.to_numpy(float) - FZ.volume.to_numpy(float)))) if same23 else float("nan")
    print(f"check 1 (2023, not sealed): rebuilt {len(A23):,} rows, frozen panel {len(FZ):,}; same rows {same23}; largest price difference {d_px:.3e}; largest volume difference {d_vol:.3e}")
    # check 2: the lockbox period against the zip's price-only file
    L = A[A.d >= "2024-01-01"].reset_index(drop=True)
    Z = pd.read_parquet(zipfile_px); Z["d"] = Z.d.astype(str); Z = Z.sort_values(["d", "m"]).reset_index(drop=True)
    sameL = len(L) == len(Z) and (L.d.values == Z.d.values).all() and (L.m.values == Z.m.values).all()
    d_l = max(float(np.nanmax(np.abs(L[c].to_numpy(np.float32) - Z[c].to_numpy(np.float32)))) for c in ("open", "high", "low", "close")) if sameL else float("nan")
    print(f"check 2 (lockbox period): rebuilt {len(L):,} rows ({L.d.min()} .. {L.d.max()}, {L.d.nunique()} sessions), zip file {len(Z):,}; same rows {sameL}; "
          f"largest price difference at the zip's float32 precision {d_l:.3e}; rows with missing volume {int(L.volume.isna().sum())}")
    ok = bool(same23 and d_px < 1e-6 and d_vol == 0 and sameL and d_l == 0)
    if not ok:
        refuse("the rebuilt panel is not provably the same data; nothing written")
    L = L.astype({c: FZ[c].dtype for c in ("open", "high", "low", "close", "volume")}); L["m"] = L.m.astype(FZ.m.dtype)
    os.makedirs(os.path.dirname(out), exist_ok=True); L.to_parquet(out, index=False)
    print(f"PASS: written {out} ({len(L):,} rows, columns {list(L.columns)})")


if __name__ == "__main__":
    main()
