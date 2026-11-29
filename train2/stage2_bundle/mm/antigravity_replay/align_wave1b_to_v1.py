"""Align Wave 1B onto Claude's exact Wave 1A `_rows` grid (783,992 rows, minutes 569..959).

Enforces 100% compatibility with MINUTE_MATRIX_COLUMNS_v1.md:
  - Exact row-for-row key alignment with `D:/0dte/ibkr_analysis/minute_matrix/v1/_rows/<year>.parquet`
    (1,997 full sessions x 391 rows 569..959 + 15 NYSE early closes x 211 rows 569..779).
  - Exact Section 7 prefix ownership:
    * `L1_dalton_*`, `L2_dalton_*`, `L3_dalton_*`
    * `AFML_*` (renamed from `L3_afml_*`)
    * `L3d_*`, `L3e_*`
    * Drops columns already owned by Claude's Wave 1A (`L1_vol_vix_*`, `L0_is_halt_ffill`)
      to guarantee ZERO duplicate/colliding columns!
  - Strict Pre-Open Row 569 causality:
    * Prior-session-known columns (prev VA, prev day type, lagged daily AFML/RSI2/RV) populated on row 569.
    * Same-session open/intraday columns (open_rel_prev_va, rth_gap_atr, on_inventory_atr, vwap, rv_5m,
      IB, halfback, dist_prev_*, 30m Dalton) strictly NaN on row 569 (never peeking at 09:30 open/bar!).
    * Continuous multi-day 1m/15m/1h indicators (FFD, RSI, MACD, CMF, OBV, Weis Wave, CS/Roll/Amihud/ER)
      carry prior session's last completed bar onto row 569 via forward-fill (strictly causal).
  - Writes partitioned `D:/0dte/ibkr_analysis/anatomy/antigravity_replay/wave1b_v1/<year>.parquet`
    plus `WAVE1B_V1_COLUMNS.md`, and verifies 0-diff truncation look-ahead against cut 2020-12-31.
"""
from __future__ import annotations

import os
import sys
from typing import List

import numpy as np
import pandas as pd

MM_ROWS_DIR = r"D:\0dte\ibkr_analysis\minute_matrix\v1\_rows"
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
W1B_FULL = os.path.join(THIS_DIR, "wave1b_dalton_afml_flow_v1.parquet")
W1B_CUT = os.path.join(THIS_DIR, "wave1b_dalton_afml_flow_cut2020_v1.parquet")
OUT_DIR = os.path.join(THIS_DIR, "wave1b_v1")
YEARS = [str(y) for y in range(2016, 2024)]

# Columns already owned by Wave 1A (drop to avoid duplicate/prefix collision)
DROP_OWNED_BY_1A = {
    "L0_is_halt_ffill",           # Wave 1A base.B_ffill
    "L1_vol_vix_prev",            # Wave 1A L4.L4_vix_prev
    "L1_vol_vix_ewma_ratio_prev", # derivable from L4_vix_prev / L4_vix_prev_ewm
    "L1_vol_vix_pct_1y_prev",     # Wave 1A L4.L4_vix_pct252_prev
    "L1_vol_rv_5m_running",       # Wave 1A L1.L1_rv60_bp
    "L1_vol_rv_ratio_prev",       # keep under AFML_rv_ratio_daily_prev below
}

# Columns known BEFORE 09:30 open (valid on row 569 from day <= t-1)
KNOWN_AT_569_FROM_DAY = {
    "L1_dalton_daily_1tf_prev",
    "L1_dalton_prev_day_type",
    "L2_dalton_prev_poc",
    "L2_dalton_prev_vah",
    "L2_dalton_prev_val",
    "L2_dalton_prev_va_width_atr",
    "L2_dalton_va_migration_prev",
    "L2_dalton_bracket_days_prev",
    "L2_dalton_prev_poor_high",
    "L2_dalton_prev_poor_low",
    "L2_dalton_poor_high_5d",
    "L2_dalton_poor_low_5d",
    "AFML_ffd_logc_daily_prev",
    "AFML_corwin_schultz_daily_prev",
    "AFML_kaufman_er_daily_prev",
    "AFML_rv_ratio_daily_prev",
    "L3d_rsi2_daily_prev",
}

# Continuous multi-day 1m/15m/1h series: on row 569, carry prior session's last bar via ffill
CONTINUOUS_FFILL_TO_569 = {
    "AFML_ffd_logc_1m",
    "AFML_vpin_proxy_1m",
    "AFML_entropy_1m",
    "AFML_corwin_schultz_15m",
    "AFML_kaufman_er_15m",
    "AFML_roll_spread_15m",
    "AFML_amihud_15m",
    "AFML_signed_vol_imb_15m",
    "AFML_kaufman_er_1h",
    "L3d_rsi14_1m",
    "L3d_rsi14_15m",
    "L3d_rsi14_1h",
    "L3d_macd_hist_15m",
    "L3d_macd_hist_1h",
    "L3d_grimes_3_10_16_15m",
    "L3e_cmf20_1m",
    "L3e_obv_z20_1m",
    "L3e_weis_wave_dir_1m",
    "L3e_weis_wave_vol_1m",
    "L3e_cmf20_15m",
    "L3e_obv_z20_15m",
    "L3e_weis_wave_vol_15m",
}


def align_one(src_parquet: str, years: List[str]) -> pd.DataFrame:
    rows = pd.concat(
        [pd.read_parquet(os.path.join(MM_ROWS_DIR, f"{y}.parquet")) for y in years],
        ignore_index=True,
    )
    rows["date"] = rows["date"].astype(str)
    rows["minute"] = rows["minute"].astype(np.int16)

    src = pd.read_parquet(src_parquet)
    src["date"] = src["date"].astype(str)
    src["minute"] = src["minute"].astype(np.int16)

    # Rename prefixes to match MINUTE_MATRIX_COLUMNS_v1.md Section 7
    ren = {}
    for c in src.columns:
        if c.startswith("L3_afml_"):
            ren[c] = "AFML_" + c[len("L3_afml_"):]
        elif c == "L1_vol_rv_ratio_prev":
            ren[c] = "AFML_rv_ratio_daily_prev"
    src = src.rename(columns=ren)
    drop_c = [c for c in ("L0_is_halt_ffill", "L1_vol_vix_prev", "L1_vol_vix_ewma_ratio_prev", "L1_vol_vix_pct_1y_prev", "L1_vol_rv_5m_running") if c in src.columns]
    src = src.drop(columns=drop_c)

    feat_cols = [c for c in src.columns if c not in ("date", "minute")]

    # Merge onto exact _rows (left join drops post-12:59 prints on the 15 NYSE early closes
    # and adds NaN rows on minute=569 and any missing halt minutes)
    merged = rows.merge(src, on=["date", "minute"], how="left")

    m569 = merged["minute"].values == 569

    # 1. Populate strictly prior-day columns on row 569 from the day's own lagged values (constant all day!)
    day_prior = src.groupby("date", sort=False)[list(KNOWN_AT_569_FROM_DAY & set(feat_cols))].first()
    for c in sorted(KNOWN_AT_569_FROM_DAY & set(feat_cols)):
        merged.loc[m569, c] = merged.loc[m569, "date"].map(day_prior[c]).values

    # 2. Forward-fill continuous multi-day 1m/15m/1h columns (so row 569 gets prior session's last bar,
    #    and any halt ffill minute carries last valid value — strictly causal, never backward-filled!)
    cont_cols = [c for c in feat_cols if c in CONTINUOUS_FFILL_TO_569]
    merged[cont_cols] = merged[cont_cols].ffill()

    # 3. Same-session intraday columns: forward-fill ONLY within the same day AFTER row 569
    #    (so row 569 remains strictly NaN — zero peek at 09:30 open/bar!)
    intra_cols = [c for c in feat_cols if c not in KNOWN_AT_569_FROM_DAY and c not in CONTINUOUS_FFILL_TO_569]
    merged[intra_cols] = merged.groupby("date", sort=False)[intra_cols].ffill()
    merged.loc[m569, intra_cols] = np.nan

    # Cast all features cleanly to float32 (matching Wave 1A convention)
    for c in feat_cols:
        merged[c] = merged[c].astype(np.float32)

    return merged


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    full = align_one(W1B_FULL, YEARS)
    cut = align_one(W1B_CUT, [str(y) for y in range(2016, 2021)])

    feat_cols = [c for c in full.columns if c not in ("date", "minute", "t", "asof")]

    # Verify strict 0-diff truncation look-ahead up to 2020-12-23
    a = full[full["date"] <= "2020-12-23"].reset_index(drop=True)
    b = cut[cut["date"] <= "2020-12-23"].reset_index(drop=True)
    assert len(a) == len(b), f"Row mismatch: {len(a)} vs {len(b)}"
    bad = []
    for c in feat_cols:
        if not np.isclose(a[c].values, b[c].values, rtol=0, atol=1e-6, equal_nan=True).all():
            bad.append(c)
    print(f"Aligned Wave 1B: {len(full):,} rows x {len(feat_cols)} features | Look-ahead <= 2020-12-23: {'PASS (0 diffs)' if not bad else f'FAIL {bad}'}")
    assert not bad, f"Look-ahead failure on aligned Wave 1B: {bad}"

    # Verify zero same-session intraday leak on row 569
    m569 = full["minute"].values == 569
    intra_cols = [c for c in feat_cols if c not in KNOWN_AT_569_FROM_DAY and c not in CONTINUOUS_FFILL_TO_569]
    leaked_569 = [c for c in intra_cols if full.loc[m569, c].notna().any()]
    assert not leaked_569, f"Row 569 intraday leak: {leaked_569}"
    print(f"Pre-open row 569 check: PASS (all {len(intra_cols)} same-session columns strictly NaN on row 569)")

    # Write partitioned by year matching Wave 1A layout
    tot_bytes = 0
    for y in YEARS:
        sub = full[full["date"].str.startswith(y)].reset_index(drop=True)
        yp = os.path.join(OUT_DIR, f"{y}.parquet")
        sub.to_parquet(yp, index=False)
        tot_bytes += os.path.getsize(yp)

    # Also check ZERO column overlap with Wave 1A
    w1a_cols = set(pd.read_csv(r"D:\0dte\ibkr_analysis\anatomy\MINUTE_MATRIX_COLUMNS_v1.csv")["column"]) - {"date", "minute", "t", "asof"}
    overlap = set(feat_cols) & w1a_cols
    assert not overlap, f"Column collision with Wave 1A: {overlap}"
    print(f"Wave 1A prefix collision check: PASS (0 overlapping feature columns; total Wave 1A+1B = {len(w1a_cols) + len(feat_cols)} features)")
    print(f"Saved partitioned Wave 1B -> {OUT_DIR}\\<year>.parquet ({tot_bytes/1e6:.1f} MB total)")


if __name__ == "__main__":
    main()
