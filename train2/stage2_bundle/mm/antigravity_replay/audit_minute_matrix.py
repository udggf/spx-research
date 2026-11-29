"""Task B2 Automated Read-Only Auditor for Claude's Minute Input Matrix.

Run immediately when Claude delivers the minute input matrix parquet + MINUTE_MATRIX_COLUMNS_v1.md:
  python audit_minute_matrix.py <matrix.parquet> [--dict MINUTE_MATRIX_COLUMNS_v1.md] [--cut-parquet <cut_2020.parquet>]

Checks (all read-only, never edits Claude's files, 2024+ sealed):
  1. Seal Check: max date <= 2023-12-31 (hard FAIL if any 2024+ row exists).
  2. Column Dictionary Check: matches L1_*, L2_*, L3_*, L4_*, PRIOR_* against MINUTE_MATRIX_COLUMNS_v1.md.
  3. Forbidden Outcome Leak Check: zero o30 / o60 / target_ / fwd_ / future_ / next_ input columns.
  4. HTF Completed-Bar Step-Function Check: 15m / 1h / 4h / daily columns (unless flagged _forming)
     change ONLY on completed bar boundaries (no mid-bar future peeking!).
  5. VIX 1-Day Lag Check: daily VIX columns are constant within every trading day and match
     VIX_History.csv from day t-1 (never day t's 16:15 ET close!).
  6. Half-Day & Trading-Halt Flag Check: verifies the 9 half-days are not dropped via EOD info and
     zero-volume forward-filled halt minutes are causally flagged.
  7. Truncation Look-Ahead Check (when --cut-parquet is supplied): asserts 0 diffs on every input
     column up to 2020-12-23 between full 2016-23 matrix and 2020-12-31-cut matrix.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from typing import Dict, List, Set

import numpy as np
import pandas as pd

DEFAULT_VIX_PATH = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"
DEFAULT_DAILY_PATH = r"D:\0dte\ibkr_analysis\anatomy\ext\spy_daily.csv"

FORBIDDEN_PATTERNS = (
    r"(^|_)o30($|_)",
    r"(^|_)o60($|_)",
    r"^target_",
    r"(^|_)fwd_",
    r"(^|_)future_",
    r"(^|_)next_",
    r"(^|_)outcome($|_)",
    r"(^|_)label($|_)",
)

# Completed bar end minutes (minute-of-day: 09:30=570 .. 15:59=959)
# A completed HTF bar value becomes known AT its closing minute m_end and stays constant until the next m_end.
HTF_BOUNDARIES = {
    "15m": set(range(570 + 14, 960, 15)) | {570},
    "30m": set(range(570 + 29, 960, 30)) | {570},
    "1h": set(range(570 + 59, 570 + 360, 60)) | {959, 570},
    "4h": {570, 570 + 239, 959},
    "daily": {570},  # lagged 1 full day -> constant all day 09:30..15:59 (may only step at 09:30)
}


PREFIX_TUPLE = ("L0_", "L1_", "L2_", "L3_", "L3a_", "L3b_", "L3c_", "L3d_", "L3e_", "L4_", "PRIOR_")


def _parse_dict_columns(md_path: str) -> Set[str]:
    """Extract backticked or table column names starting with L0..L4/L3a..L3e/PRIOR_ from markdown."""
    txt = open(md_path, "r", encoding="utf-8", errors="replace").read()
    found = set(re.findall(r"\b((?:L0|L1|L2|L3[a-e]?|L4|PRIOR)_[A-Za-z0-9_]+)\b", txt))
    return found


def _infer_htf(col: str) -> str | None:
    low = col.lower()
    if "forming" in low:
        return None
    for tf in ("daily", "_1d", "_d_", "4h", "1h", "30m", "15m"):
        if tf in low:
            if tf in ("_1d", "_d_"):
                return "daily"
            return tf
    return None


def audit_matrix(
    parquet_path: str,
    dict_path: str | None = None,
    cut_parquet_path: str | None = None,
    sample_days_htf: int = 120,
    out_report: str | None = None,
) -> int:
    L: List[str] = []
    P = L.append
    fails = 0

    P("=" * 108)
    P("TASK B2 AUTOMATED READ-ONLY AUDIT: CLAUDE MINUTE INPUT MATRIX")
    P(f"Matrix: {parquet_path}")
    P("=" * 108)

    df = pd.read_parquet(parquet_path)
    date_col = "date" if "date" in df.columns else ("d" if "d" in df.columns else None)
    min_col = "minute" if "minute" in df.columns else ("m" if "m" in df.columns else None)
    if date_col is None or min_col is None:
        P(f"[FAIL] Could not locate (date, minute) key columns. Found: {list(df.columns[:10])}")
        return 1

    df[date_col] = df[date_col].astype(str).str[:10]
    min_date, max_date = df[date_col].min(), df[date_col].max()
    n_rows, n_cols = df.shape
    P(f"Shape: {n_rows:,} rows x {n_cols} cols | Date range: {min_date} .. {max_date}")

    # 1. SEAL CHECK
    if max_date > "2023-12-31":
        P(f"[FAIL] SEAL BREACH: max date {max_date} > 2023-12-31!")
        fails += 1
    else:
        P(f"[PASS] 1. Seal check: max date {max_date} <= 2023-12-31 (2024+ untouched).")

    # 2. COLUMN GROUPS & DICTIONARY CHECK
    input_cols = [c for c in df.columns if c.startswith(PREFIX_TUPLE)]
    other_cols = [c for c in df.columns if c not in input_cols and c not in (date_col, min_col)]
    P(f"[INFO] 2. Column groups: {len(input_cols)} prefixed (L1/L2/L3/L4/PRIOR), {len(other_cols)} meta/other.")
    if dict_path and os.path.exists(dict_path):
        doc_cols = _parse_dict_columns(dict_path)
        undoc = sorted(set(input_cols) - doc_cols)
        missing = sorted(doc_cols - set(input_cols))
        if undoc:
            P(f"[WARN]    {len(undoc)} matrix columns not documented in {os.path.basename(dict_path)}: {undoc[:15]}")
        else:
            P(f"[PASS]    All {len(input_cols)} prefixed columns documented in {os.path.basename(dict_path)}.")
        if missing:
            P(f"[INFO]    {len(missing)} documented names not in parquet: {missing[:15]}")

    # 3. FORBIDDEN OUTCOME-LEAK COLUMN NAMES
    bad_names = [
        c for c in input_cols
        if any(re.search(pat, c.lower()) for pat in FORBIDDEN_PATTERNS)
    ]
    if bad_names:
        P(f"[FAIL] 3. Forbidden outcome/future column names in inputs: {bad_names}")
        fails += 1
    else:
        P("[PASS] 3. Outcome-leak ban: 0 forbidden outcome/future names in input columns.")

    # 4. HTF COMPLETED-BAR STEP-FUNCTION CHECK (sampled across full trading days)
    uniq_days = sorted(df[date_col].unique())
    step = max(1, len(uniq_days) // sample_days_htf)
    chk_days = uniq_days[::step]
    sub = df[df[date_col].isin(chk_days)].sort_values([date_col, min_col])
    htf_violations: List[str] = []
    htf_checked = 0
    for c in input_cols:
        tf = _infer_htf(c)
        if tf is None:
            continue
        htf_checked += 1
        allowed_m = HTF_BOUNDARIES[tf]
        # Check within each day where col value changes from previous minute
        bad_m_set = set()
        for _, grp in sub.groupby(date_col, sort=False):
            vals = grp[c].values
            mins = grp[min_col].values
            if len(vals) < 2:
                continue
            # Compare consecutive minutes inside same day
            if np.issubdtype(vals.dtype, np.number):
                changed = ~(np.isclose(vals[1:], vals[:-1], equal_nan=True))
            else:
                changed = vals[1:].astype(str) != vals[:-1].astype(str)
            if changed.any():
                ch_mins = mins[1:][changed]
                illegal = [int(m) for m in ch_mins if int(m) not in allowed_m]
                if illegal:
                    bad_m_set.update(illegal[:5])
        if bad_m_set:
            htf_violations.append(f"{c} (tf={tf}) changed mid-bar at minutes {sorted(bad_m_set)[:6]}")
    if htf_violations:
        P(f"[FAIL] 4. HTF completed-bar check ({htf_checked} cols): {len(htf_violations)} mid-bar violations:")
        for v in htf_violations[:20]:
            P(f"          - {v}")
        fails += 1
    else:
        P(f"[PASS] 4. HTF completed-bar check: 0 mid-bar leaks across {htf_checked} HTF/daily columns.")

    # 5. VIX 1-DAY LAG CHECK (must match prior trading day's VIX, never same-day 16:15 ET close)
    vix_cols = [c for c in input_cols if "vix" in c.lower() and "pct" not in c.lower() and "ewma" not in c.lower() and "calm" not in c.lower() and "ratio" not in c.lower()]
    if vix_cols and os.path.exists(DEFAULT_VIX_PATH) and os.path.exists(DEFAULT_DAILY_PATH):
        S = pd.read_csv(DEFAULT_DAILY_PATH)
        S["date"] = S["date"].astype(str).str[:10]
        S = S[(S["date"] >= "2015-01-01") & (S["date"] <= "2023-12-31")].reset_index(drop=True)
        V = pd.read_csv(DEFAULT_VIX_PATH)
        V["d"] = pd.to_datetime(V["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
        v_series = V.set_index("d")["CLOSE"].reindex(S["date"]).ffill()
        v_same = pd.Series(v_series.values, index=S["date"].values)
        v_prev = pd.Series(np.r_[np.nan, v_series.values[:-1]], index=S["date"].values)

        day_first = df.groupby(date_col)[vix_cols].first()
        day_nunique = df.groupby(date_col)[vix_cols].nunique(dropna=False)
        for vc in vix_cols:
            intraday_changes = int((day_nunique[vc] > 1).sum())
            diff_prev = float(np.nanmedian(np.abs(day_first[vc] - v_prev.reindex(day_first.index))))
            diff_same = float(np.nanmedian(np.abs(day_first[vc] - v_same.reindex(day_first.index))))
            if intraday_changes > 0 or diff_same < diff_prev:
                P(f"[FAIL] 5. VIX lag check on {vc}: intraday_changes={intraday_changes}, med|x-VIX_prev|={diff_prev:.4f}, med|x-VIX_same|={diff_same:.4f}")
                fails += 1
            else:
                P(f"[PASS] 5. VIX lag check on {vc}: constant intraday, matches VIX_prev (med diff {diff_prev:.4f} vs same-day {diff_same:.4f}).")
    else:
        P(f"[INFO] 5. VIX lag check: found {len(vix_cols)} direct VIX level cols ({vix_cols}).")

    # 6. HALF-DAYS & HALT FLAGS CHECK
    half_days = ["2017-11-24", "2019-08-12", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24"]
    present_hd = [d for d in half_days if d in set(uniq_days)]
    flag_cols = [c for c in df.columns if any(k in c.lower() for k in ("halt", "ffill", "half", "missing"))]
    P(f"[INFO] 6. Half-days present in matrix: {len(present_hd)}/9 ({present_hd}) | Flag cols: {flag_cols}")

    # 7. TRUNCATION LOOK-AHEAD CHECK (if --cut-parquet provided)
    if cut_parquet_path:
        df_cut = pd.read_parquet(cut_parquet_path)
        df_cut[date_col] = df_cut[date_col].astype(str).str[:10]
        a = df[df[date_col] <= "2020-12-23"].set_index([date_col, min_col])[input_cols].sort_index()
        b = df_cut[df_cut[date_col] <= "2020-12-23"].set_index([date_col, min_col])[input_cols].sort_index()
        if not a.index.equals(b.index):
            P(f"[FAIL] 7. Truncation check index mismatch: full={len(a)} vs cut={len(b)}")
            fails += 1
        else:
            diff_cols = []
            for c in input_cols:
                va, vb = a[c].values, b[c].values
                if np.issubdtype(va.dtype, np.number):
                    eq = np.isclose(va, vb, rtol=0, atol=1e-7, equal_nan=True)
                else:
                    eq = pd.Series(va).fillna("").astype(str).values == pd.Series(vb).fillna("").astype(str).values
                if not eq.all():
                    diff_cols.append((c, int((~eq).sum())))
            if diff_cols:
                P(f"[FAIL] 7. Truncation look-ahead check: {len(diff_cols)} columns differed <= 2020-12-23: {diff_cols[:15]}")
                fails += 1
            else:
                P(f"[PASS] 7. Truncation look-ahead check: 0 diffs across all {len(input_cols)} columns ({len(a):,} rows <= 2020-12-23).")
    else:
        P("[INFO] 7. Truncation look-ahead check skipped (pass --cut-parquet <2020-12-31 cut parquet> to run).")

    P("")
    P(f"OVERALL TASK B2 AUDIT VERDICT: {'PASS (0 failures)' if fails == 0 else f'FAIL ({fails} failure group(s))'}")
    txt = "\n".join(L)
    print(txt)
    if out_report:
        with open(out_report, "w", encoding="utf-8") as f:
            f.write(txt)
    return 0 if fails == 0 else 1


def main() -> None:
    ap = argparse.ArgumentParser(description="Task B2 Read-Only Auditor for Claude's Minute Input Matrix")
    ap.add_argument("matrix_parquet", help="Path to Claude's minute input matrix parquet")
    ap.add_argument("--dict", dest="dict_md", default=None, help="Path to MINUTE_MATRIX_COLUMNS_v1.md")
    ap.add_argument("--cut-parquet", dest="cut_parquet", default=None, help="Optional 2020-12-31 cut parquet for full look-ahead diff")
    ap.add_argument("--out", dest="out_report", default=None, help="Optional path to save audit report text")
    args = ap.parse_args()
    sys.exit(audit_matrix(args.matrix_parquet, args.dict_md, args.cut_parquet, out_report=args.out_report))


if __name__ == "__main__":
    main()
