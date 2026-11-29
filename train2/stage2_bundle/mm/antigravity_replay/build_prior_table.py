"""Build canonical PRIOR_TABLE_v1.parquet (Section 7 of MINUTE_MATRIX_COLUMNS_v1.md).

Fixes audit item #2 from AUDIT_2026-11-22_wave1b-and-engine-fixes_v1.md:
  - Keys `code` on `pattern` + `regime` + `direction` (e.g. `ab_cd_bearish__bull__down`),
    NEVER on chapter number.
  - Joins `our_setup` (17 rows, 9 unique setups) from anatomy/PATTERN_PRIORS_bulkowski_chart_v1.csv
    and resolves the exact matching `L4s_*` column name(s) in `l4s_columns`.
  - Every row carries explicit author's-claim provenance; NOT broadcast into minute rows.
  - Extensible schema for Bulkowski Candlestick Charts (Task C1) via `nison_code`.
"""
from __future__ import annotations

import os
import re

import pandas as pd

SRC_CSV = r"D:\0dte\ibkr_analysis\anatomy\research\books2\BOOKS2_BULKOWSKI3_PATTERN_STATS.csv"
PP_CSV = r"D:\0dte\ibkr_analysis\anatomy\PATTERN_PRIORS_bulkowski_chart_v1.csv"
L4S_SAMPLE = r"D:\0dte\ibkr_analysis\minute_matrix\v1\L4s\2016.parquet"
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PARQ = os.path.join(THIS_DIR, "PRIOR_TABLE_v1.parquet")
OUT_CSV = os.path.join(THIS_DIR, "PRIOR_TABLE_v1.csv")


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(s).strip().lower()).strip("_")


def main() -> None:
    df = pd.read_csv(SRC_CSV)
    pp = pd.read_csv(PP_CSV)

    # Map exact L4s columns per our_setup prefix
    l4s_cols = [c for c in pd.read_parquet(L4S_SAMPLE).columns if c.startswith("L4s_")]

    def _matching_l4s(setup_name: str) -> str:
        if not setup_name or pd.isna(setup_name):
            return ""
        pref = f"L4s_{setup_name}_"
        hits = sorted(c for c in l4s_cols if c.startswith(pref))
        return ",".join(hits)

    # Join our_setup strictly on (chapter, pattern, regime, direction)
    pp_map = pp[["chapter", "pattern", "regime", "direction", "our_setup"]].drop_duplicates()
    merged = df.merge(pp_map, on=["chapter", "pattern", "regime", "direction"], how="left")
    assert len(merged) == len(df), f"Row count changed on merge: {len(merged)} vs {len(df)}"

    # Key `code` strictly on pattern + regime + direction (never chapter number!)
    codes = [
        "__".join(_slug(x) for x in (r["pattern"], r["regime"], r["direction"]) if pd.notna(x) and str(x).strip())
        for _, r in merged.iterrows()
    ]
    assert len(codes) == len(set(codes)), "Duplicate codes generated!"

    our_setup_clean = merged["our_setup"].fillna("").astype(str)
    l4s_mapped = [ _matching_l4s(s) for s in our_setup_clean ]

    out = merged.drop(columns=["our_setup"]).copy()
    out.insert(0, "source", "bulkowski_chart_3rd_ed_2021")
    out.insert(1, "code", codes)
    out.insert(2, "tf", "daily")
    out.insert(3, "our_setup", our_setup_clean)
    out.insert(4, "l4s_columns", l4s_mapped)
    out.insert(5, "nison_code", "")  # Populated when Bulkowski Candlestick Charts (Task C1) is appended
    out.insert(6, "provenance", "author's claim; US stocks; book published 2021 with data through 2020; unverified on SPY minutes")

    n_mapped = int((out["our_setup"] != "").sum())
    n_setups = int(out.loc[out["our_setup"] != "", "our_setup"].nunique())
    n_l4s_linked = int((out["l4s_columns"] != "").sum())
    assert n_mapped == 17 and n_setups == 9 and n_l4s_linked == 17, (n_mapped, n_setups, n_l4s_linked)

    out.to_parquet(OUT_PARQ, index=False)
    out.to_csv(OUT_CSV, index=False)
    print(f"Built fixed PRIOR_TABLE_v1.parquet: {len(out)} rows x {len(out.columns)} cols | "
          f"unique codes: {len(set(codes))} | mapped rows: {n_mapped} ({n_setups} setups, {n_l4s_linked} linked to L4s_*)")
    print(out.loc[out["our_setup"] != "", ["code", "our_setup", "l4s_columns"]].to_string(index=False))


if __name__ == "__main__":
    main()
