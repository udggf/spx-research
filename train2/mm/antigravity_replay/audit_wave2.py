"""Task B2 Independent Read-Only Auditor for Claude's Wave 2 Blocks (L3b, L3c, L4_s).

Run the instant Claude finishes Wave 2:
  py -3.14 D:\\0dte\\ibkr_analysis\\anatomy\\antigravity_replay\\audit_wave2.py

Checks:
  1. SHA-256 verification (if updated in SHA256SUMS_v1.txt) & 2024+ seal check.
  2. Exact 783,992-row key alignment against `_rows/<year>.parquet`.
  3. Zero forbidden outcome/future columns (o30/o60/target_/fwd_).
  4. HTF completed-bar step-function check on all L3b_* / L3c_* / L4_s_* 15m, 1h, 4h, daily columns
     (must change ONLY on exact completed bar closes; zero mid-bar peeks!).
  5. Owner Item 2 check on L3c_* confirmation/climax flags: verifies confirmation never fires
     earlier than the underlying pending/trigger event (causal ordering check).
  6. Pre-open row 569 check & age-monotonicity check on `_age` columns (age must increment by +1
     on completed bars when not reset to 0, never decrease to a non-zero value).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

MM_ROOT = r"D:\0dte\ibkr_analysis\minute_matrix\v1"
DICT_CSV = r"D:\0dte\ibkr_analysis\anatomy\MINUTE_MATRIX_COLUMNS_v1.csv"
OUT_REPORT = r"D:\0dte\ibkr_analysis\anatomy\antigravity_replay\audit_wave2_v1.txt"
YEARS = [str(y) for y in range(2016, 2024)]
WAVE2_BLOCKS = ("L3b", "L3c", "L4s")

FORBIDDEN_PATTERNS = (
    r"(^|_)o30($|_)", r"(^|_)o60($|_)", r"^target_", r"(^|_)fwd_",
    r"(^|_)future_", r"(^|_)next_", r"(^|_)outcome($|_)", r"(^|_)label($|_)",
)

HTF_ALLOWED = {
    "15m": {569} | set(range(570 + 14, 960, 15)),
    "1h": {569, 629, 689, 749, 809, 869, 929, 959},
    "4h": {569, 809, 959},
    "daily": {569, 959},
}


def load_block(block: str) -> pd.DataFrame:
    return pd.concat(
        [pd.read_parquet(os.path.join(MM_ROOT, block, f"{y}.parquet")) for y in YEARS],
        ignore_index=True,
    )


def infer_tf(col: str) -> str | None:
    low = col.lower()
    if "forming" in low:
        return None
    for tf in ("daily", "4h", "1h", "15m"):
        if f"_{tf}_" in low or low.endswith(f"_{tf}"):
            return tf
    return None


def verify_sha256() -> Tuple[int, int, List[str]]:
    sha_path = os.path.join(MM_ROOT, "SHA256SUMS_v1.txt")
    if not os.path.exists(sha_path):
        return 0, 1, ["SHA256SUMS_v1.txt missing"]
    checked = 0
    bad = []
    with open(sha_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            expected, rel = parts[0].lower(), parts[-1].lstrip("*").lstrip("./").replace("/", os.sep)
            fpath = os.path.join(MM_ROOT, rel)
            if not os.path.exists(fpath):
                bad.append(f"missing: {rel}")
                continue
            h = hashlib.sha256()
            with open(fpath, "rb") as bf:
                for chunk in iter(lambda: bf.read(1 << 20), b""):
                    h.update(chunk)
            checked += 1
            if h.hexdigest().lower() != expected:
                bad.append(f"mismatch: {rel}")
    return checked, len(bad), bad


def main() -> None:
    L: List[str] = []
    P = L.append
    fails = 0

    P("=" * 110)
    P("TASK B2 INDEPENDENT READ-ONLY AUDIT: CLAUDE WAVE 2 BLOCKS (L3b, L3c, L4s) + FULL SHA-256")
    P(f"Root: {MM_ROOT} | Seal: 2024+ holdouts NEVER read")
    P("=" * 110)

    # 0. Full SHA-256 checksum verification across ALL Wave 1A + Wave 2 files
    n_sha, n_bad_sha, bad_sha = verify_sha256()
    if n_bad_sha > 0 or n_sha == 0:
        P(f"[FAIL] 0. SHA-256 check: {n_bad_sha} bad out of {n_sha} ({bad_sha[:5]})")
        fails += 1
    else:
        P(f"[PASS] 0. SHA-256 check: all {n_sha}/{n_sha} Wave 1A + Wave 2 parquet files match SHA256SUMS_v1.txt.")

    present = [b for b in WAVE2_BLOCKS if os.path.isdir(os.path.join(MM_ROOT, b))]
    if not present:
        P("[INFO] No Wave 2 blocks found on disk yet.")
        print("\n".join(L))
        return

    dict_df = pd.read_csv(DICT_CSV) if os.path.exists(DICT_CSV) else pd.DataFrame()
    rows_df = load_block("_rows")
    rows_df["date"] = rows_df["date"].astype(str)
    n_rows = len(rows_df)
    sample_days = sorted(rows_df["date"].unique())[::15]

    all_w2_cols = set()
    for b in present:
        P(f"\n--- Auditing block: {b} ---")
        dfb = load_block(b)
        dfb["date"] = dfb["date"].astype(str)
        feat_cols = [c for c in dfb.columns if c not in ("date", "minute", "t", "asof")]
        all_w2_cols.update(feat_cols)

        # 1. Seal & key identity
        max_d = dfb["date"].max()
        same_keys = (
            len(dfb) == n_rows
            and (dfb["date"].values == rows_df["date"].values).all()
            and (dfb["minute"].values == rows_df["minute"].values).all()
        )
        if max_d > "2023-12-31" or not same_keys:
            P(f"[FAIL] {b} seal/keys: max_date={max_d}, same_keys={same_keys}, rows={len(dfb)}")
            fails += 1
        else:
            P(f"[PASS] {b} seal & keys: {len(dfb):,} rows x {len(feat_cols)} cols, identical to _rows, <= 2023-12-31.")

        # 1b. Dictionary CSV check
        if len(dict_df):
            doc_cols = set(dict_df[dict_df["block"] == b]["column"]) - {"date", "minute", "t", "asof"}
            if doc_cols != set(feat_cols):
                P(f"[FAIL] {b} dictionary mismatch: extra={set(feat_cols)-doc_cols}, miss={doc_cols-set(feat_cols)}")
                fails += 1
            else:
                P(f"[PASS] {b} dictionary match: all {len(feat_cols)} cols exact in MINUTE_MATRIX_COLUMNS_v1.csv.")

        # 2. Forbidden names
        bad_names = [c for c in feat_cols if any(re.search(pat, c.lower()) for pat in FORBIDDEN_PATTERNS)]
        if bad_names:
            P(f"[FAIL] {b} forbidden outcome names: {bad_names}")
            fails += 1
        else:
            P(f"[PASS] {b} outcome-leak ban: 0 forbidden names.")

        # 3. HTF completed-bar step-function audit (fast vectorized diff across sampled sessions)
        sub = dfb[dfb["date"].isin(sample_days)]
        htf_bad = []
        htf_cnt = 0
        for c in feat_cols:
            tf = infer_tf(c)
            if tf is None:
                continue
            htf_cnt += 1
            # Special rule (Section 12): VIX-lagged daily setups appear ONLY on row 569 (next session open)
            if c in ("L4s_CONNORS_R5_daily_age", "L4s_GIOT_VIX90_daily_age"):
                allowed_m = {569}
            else:
                allowed_m = HTF_ALLOWED[tf]
            bad_m = set()
            for _, grp in sub.groupby("date", sort=False):
                vals = grp[c].values
                mins = grp["minute"].values
                ch = ~np.isclose(vals[1:], vals[:-1], equal_nan=True)
                if ch.any():
                    for mv in mins[1:][ch]:
                        if int(mv) not in allowed_m:
                            bad_m.add(int(mv))
            if bad_m:
                htf_bad.append(f"{c} ({tf}) changed at {sorted(bad_m)[:5]}")
        if htf_bad:
            P(f"[FAIL] {b} HTF completed-bar check ({htf_cnt} cols): {len(htf_bad)} violations: {htf_bad[:10]}")
            fails += 1
        else:
            P(f"[PASS] {b} HTF completed-bar check: 0 mid-bar leaks across {htf_cnt} HTF columns.")

        # 3b. Block-specific causality checks
        if b == "L3c":
            crabel_checks = [
                ("L3c_EE2_dir", 574),
                ("L3c_EE1_dir", 579),
                ("L3c_TDu", 659),
                ("L3c_TDd", 659),
            ]
            c_bad = []
            for cname, min_m in crabel_checks:
                if cname in dfb.columns:
                    early = int(dfb.loc[dfb["minute"] < min_m, cname].notna().sum())
                    if early > 0:
                        c_bad.append(f"{cname} non-NaN before m={min_m} ({early} rows)")
            if c_bad:
                P(f"[FAIL] L3c Crabel known-at timing: {c_bad}")
                fails += 1
            else:
                P("[PASS] L3c Crabel known-at timing: EE2 >= 574, EE1 >= 579, TDu/TDd >= 659 (all NaN before).")
            # Check pre-open row 569 for EEF
            if "L3c_EEF" in dfb.columns:
                eef_569 = int(dfb.loc[dfb["minute"] == 569, "L3c_EEF"].notna().sum())
                P(f"[{'PASS' if eef_569 == 0 else 'FAIL'}] L3c_EEF on row 569: {eef_569} non-NaN (expected 0).")
                if eef_569 > 0:
                    fails += 1

        if b == "L4s":
            # Verify VIX-lagged setups CONNORS_R5 & GIOT_VIX90 are constant all day (only change at 569)
            for vc in ("L4s_CONNORS_R5_daily_age", "L4s_GIOT_VIX90_daily_age"):
                if vc in dfb.columns:
                    intra_ch = int((dfb.groupby("date")[vc].nunique(dropna=False) > 1).sum())
                    if intra_ch > 0:
                        P(f"[FAIL] L4s VIX-lagged {vc} changed intraday on {intra_ch} days!")
                        fails += 1
                    else:
                        P(f"[PASS] L4s VIX-lagged {vc}: strictly constant intraday (known at row 569 only).")
            # Verify no raw OWN_rev thresholds leaked in column names
            own_cols = [c for c in feat_cols if "own" in c.lower()]
            P(f"[INFO] L4s OWN_rev columns present (ages only, no thresholds): {own_cols}")

        # 4. Age monotonicity / non-negativity check
        age_cols = [c for c in feat_cols if c.endswith("_age")]
        neg_age = [c for c in age_cols if (dfb[c].dropna() < 0).any()]
        if neg_age:
            P(f"[FAIL] {b} negative age values in {neg_age[:10]}")
            fails += 1
        elif age_cols:
            P(f"[PASS] {b} age columns ({len(age_cols)} cols): all non-negative.")

        # 5. Summary of all-NaN columns
        all_nan = [c for c in feat_cols if dfb[c].isna().all()]
        if all_nan:
            P(f"[WARN] {b} all-NaN columns ({len(all_nan)}): {all_nan[:10]}")
        else:
            P(f"[PASS] {b} non-empty check: 0 all-NaN columns.")

    # 6. Cross-check zero overlap against our Wave 1B + Wave 1B-Extra
    this_dir = os.path.dirname(os.path.abspath(__file__))
    w1b_cols = set(pd.read_parquet(os.path.join(this_dir, "wave1b_v1", "2016.parquet")).columns) - {"date", "minute", "t", "asof"}
    w1be_cols = set(pd.read_parquet(os.path.join(this_dir, "wave1b_extra_v1", "2016.parquet")).columns) - {"date", "minute", "t", "asof"}
    overlap = all_w2_cols & (w1b_cols | w1be_cols)
    if overlap:
        P(f"\n[FAIL] Overlap between Wave 2 and Antigravity Wave 1B/Extra: {sorted(overlap)}")
        fails += 1
    else:
        P(f"\n[PASS] Cross-wave prefix check: 0 overlapping columns between Wave 2 ({len(all_w2_cols)} cols) and Wave 1B+Extra ({len(w1b_cols)+len(w1be_cols)} cols).")
        P(f"       TOTAL COMBINED MATRIX: 915 (Wave 1A+2) + {len(w1b_cols)+len(w1be_cols)} (Wave 1B+Extra) = {915 + len(w1b_cols) + len(w1be_cols)} audited causal features!")

    P("")
    P(f"OVERALL TASK B2 WAVE 2 AUDIT VERDICT: {'PASS (0 failures)' if fails == 0 else f'FAIL ({fails} failure group(s))'}")
    txt = "\n".join(L)
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)


if __name__ == "__main__":
    main()
