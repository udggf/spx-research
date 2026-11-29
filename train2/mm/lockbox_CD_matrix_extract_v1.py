"""CD's lockbox inputs from the holdout build, with a column-level prefix check (24 Nov 2026, after the owner opened the lockbox).

Why: minute_matrix_holdout_v1.py writes nothing unless EVERY 2016-2023 cell of EVERY block equals the delivered matrix. On the lockbox
build two things differed, neither in a column CD uses (see diag_holdout_prefix_mismatch_v1.py):
  - L4_B_supdist_prev on 2016-10-14: 0 against 1.3e-14 (floating-point noise in a Playbook B input);
  - L3c_STx_daily_pend at 15:59 on 2023-12-29: the last minute of the delivered data (an end-of-data flag).
This script applies the SAME exact-equality check to the columns CD's frozen model reads (blocks base, L1, L2, L3a, L4) and writes
the 2024-25 rows of those columns only if all of them reproduce 2016-2023 cell for cell. Token-guarded.

OWNER_OPENED_HOLDOUT=lockbox_2024_25 python -I lockbox_CD_matrix_extract_v1.py --owner-opened lockbox_2024_25 <built full dir> <matrix v1 dir> <out dir>
"""
import os
import sys

import numpy as np
import pandas as pd

TOKEN = "lockbox_2024_25"
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
NEED = {"base": ["t", "B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar"]}
for blk in ("L1", "L2", "L3a", "L4"):
    NEED[blk] = [c for c in FIXED if c.startswith(blk + "_")]


def refuse(msg):
    print("REFUSED:", msg); sys.exit(2)


def main():
    tok = sys.argv[sys.argv.index("--owner-opened") + 1] if "--owner-opened" in sys.argv else None
    if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != tok:
        refuse(f"needs --owner-opened {TOKEN} AND OWNER_OPENED_HOLDOUT={TOKEN}")
    i = sys.argv.index("--owner-opened"); built, v1, out = sys.argv[i + 2:i + 5]
    total_bad = 0
    for blk, cols in NEED.items():
        bad = 0; rows = 0
        for y in range(2016, 2024):
            A = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet"), columns=["date", "minute"] + cols)
            B = pd.read_parquet(os.path.join(v1, blk, f"{y}.parquet"), columns=["date", "minute"] + cols)
            assert (A.date.astype(str).values == B.date.astype(str).values).all() and (A.minute.values == B.minute.values).all()
            rows += len(A)
            for c in cols:
                a, b = A[c].to_numpy(float), B[c].to_numpy(float)
                bad += int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
        total_bad += bad
        print(f"PREFIX {blk:4s} 2016..2023, the {len(cols)} columns CD reads: {rows:,} rows, mismatched {bad} {'PASS' if bad == 0 else 'FAIL'}", flush=True)
    if total_bad:
        refuse(f"{total_bad} mismatched cells in columns CD reads; nothing written")
    n = 0
    for blk, cols in NEED.items():
        os.makedirs(os.path.join(out, blk), exist_ok=True)
        for y in ("2024", "2025"):
            X = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet"), columns=["date", "minute"] + cols)
            X = X[X.date.astype(str) >= "2024-01-01"]; X.to_parquet(os.path.join(out, blk, f"{y}.parquet"), index=False); n += len(X)
            if blk == "base":
                print(f"  {y}: {len(X):,} rows, {X.date.astype(str).nunique()} sessions, {X.date.astype(str).min()} .. {X.date.astype(str).max()}")
    print(f"PASS: CD's lockbox inputs written to {out} ({n:,} block-rows; every column CD reads reproduces 2016-2023 cell for cell)")


if __name__ == "__main__":
    main()
