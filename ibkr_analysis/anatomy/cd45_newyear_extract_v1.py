"""Cycle 23 step 3 (laptop): CD's inputs for 2025 - Oct 2026 from the new build, written only if every column CD reads
(a) reproduces the delivered 2016-2023 matrix cell for cell and (b) reproduces the 24 Nov lockbox build on 2024-01-02 .. 2025-10-31.
No score is computed here. Usage: py -3.14 -X utf8 cd45_newyear_extract_v1.py <built full dir> <matrix v1 dir> <lockbox matrix dir> <out dir>"""
import os, sys, numpy as np, pandas as pd
built, v1, lock, out = sys.argv[1:5]
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
NEED = {"base": ["t", "B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar"]}
for blk in ("L1", "L2", "L3a", "L4"): NEED[blk] = [c for c in FIXED if c.startswith(blk + "_")]


def bad_cells(A, B, cols):
    assert (A.date.astype(str).values == B.date.astype(str).values).all() and (A.minute.values == B.minute.values).all(), "rows differ"
    return {c: n for c in cols if (n := int((~((A[c].to_numpy(float) == B[c].to_numpy(float)) | (np.isnan(A[c].to_numpy(float)) & np.isnan(B[c].to_numpy(float))))).sum()))}


tot = 0
for blk, cols in NEED.items():
    bad = {}; rows = 0
    for y in range(2016, 2024):
        A = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet"), columns=["date", "minute"] + cols); B = pd.read_parquet(os.path.join(v1, blk, f"{y}.parquet"), columns=["date", "minute"] + cols)
        rows += len(A)
        for c, n in bad_cells(A, B, cols).items(): bad[c] = bad.get(c, 0) + n
    tot += sum(bad.values()); print(f"PREFIX  {blk:4s} 2016..2023, the {len(cols)} columns CD reads: {rows:,} rows, mismatched {sum(bad.values())} {bad if bad else ''} {'PASS' if not bad else 'FAIL'}", flush=True)
for blk, cols in NEED.items():
    bad = {}; rows = 0
    for y in ("2024", "2025"):
        B = pd.read_parquet(os.path.join(lock, blk, f"{y}.parquet"), columns=["date", "minute"] + cols); B = B[B.date.astype(str) <= "2025-10-31"].reset_index(drop=True)
        A = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet"), columns=["date", "minute"] + cols); A = A[(A.date.astype(str) >= "2024-01-01") & (A.date.astype(str) <= "2025-10-31")].reset_index(drop=True)
        rows += len(A)
        for c, n in bad_cells(A, B, cols).items(): bad[c] = bad.get(c, 0) + n
    tot += sum(bad.values()); print(f"LOCKBOX {blk:4s} 2024-01-02..2025-10-31, same columns against the 24 Nov build: {rows:,} rows, mismatched {sum(bad.values())} {bad if bad else ''} {'PASS' if not bad else 'FAIL'}", flush=True)
if tot:
    print(f"REFUSED: {tot} mismatched cells in columns CD reads; nothing written"); sys.exit(2)
n = 0
for blk, cols in NEED.items():
    os.makedirs(os.path.join(out, blk), exist_ok=True)
    for y in ("2025", "2026"):
        X = pd.read_parquet(os.path.join(built, blk, f"{y}.parquet"), columns=["date", "minute"] + cols); X = X[X.date.astype(str) <= "2026-10-30"]; X.to_parquet(os.path.join(out, blk, f"{y}.parquet"), index=False); n += len(X)
        if blk == "base": print(f"  {y}: {len(X):,} rows, {X.date.astype(str).nunique()} sessions, {X.date.astype(str).min()} .. {X.date.astype(str).max()}")
print(f"PASS: CD's inputs for 2025 - Oct 2026 written to {out} ({n:,} block-rows)")
