"""
Batch 1 (Test 1): Hu, Pan, Wang & Zhu (2022, JFE, Table 9) HVIX Signal.
Pre-registered in PREREG_batch1_hvix.md BEFORE execution.

Re-runnable with:
    python -I run_batch1_hvix.py
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import numpy as np
import pandas as pd

from common_eval import (
    CUTOFF_DATE_PY,
    compute_multiday_spy_return_bp,
    evaluate_signal,
    extract_spy_daily_prices,
    format_report,
    load_cboe_daily,
    load_spy_1m,
)


def build_hvix_signal() -> pd.DataFrame:
    vix = load_cboe_daily("cboe_vix")
    # Locate VIX close column
    close_col = [c for c in vix.columns if c.lower() == "close"][0]
    v = vix[close_col].astype(float).to_numpy()
    dates = list(vix["date"])

    # Hu, Pan, Wang & Zhu (2022, JFE): mu_t^{0.3} = 0.7 * VIX_t + 0.3 * mu_{t-1}^{0.3}
    # Signal on day t: VIX_t - mu_{t-1}^{0.3} >= 3.0 VIX points
    mu = np.empty_like(v)
    diff = np.full_like(v, np.nan)
    mu[0] = v[0]
    for i in range(1, len(v)):
        diff[i] = v[i] - mu[i - 1]
        mu[i] = 0.7 * v[i] + 0.3 * mu[i - 1]

    out = pd.DataFrame({
        "date": dates,
        "vix_close": v,
        "vix_ewma_prev": np.concatenate([[np.nan], mu[:-1]]),
        "vix_ewma_diff": diff,
        "dir": np.where(diff >= 3.0, 1.0, 0.0),
    })
    out = out[out["date"] < CUTOFF_DATE_PY].copy()
    return out


def main() -> None:
    print("Batch 1: B1_HVIX_EWMA3 (Hu, Pan, Wang & Zhu 2022, JFE Table 9)")
    print("Strict date filter: < 2024-01-01")

    hvix = build_hvix_signal()
    spy_1m = load_spy_1m()
    daily = extract_spy_daily_prices(spy_1m)

    # 1-trading-day close-to-close (16:00_t -> 16:00_{t+1}), dividend-adjusted
    ret_1d = compute_multiday_spy_return_bp(
        daily,
        entry_col="p_close",
        exit_col="p_close",
        horizon_days=1,
        require_full_session=False,
    )
    df = daily.reset_index()[["date"]].copy()
    df["ret_bp"] = ret_1d.to_numpy()
    df = df.merge(hvix[["date", "vix_close", "vix_ewma_diff", "dir"]], on="date", how="inner")

    # Sanity check: date bounds and signal counts
    df_valid = df.dropna(subset=["ret_bp", "dir"]).copy()
    print(f"Date range in regression: {df_valid['date'].min()} to {df_valid['date'].max()}")
    assert df_valid["date"].max() < CUTOFF_DATE_PY

    res = evaluate_signal(
        name="B1_HVIX_EWMA3",
        df=df_valid,
        signal_col="dir",
        ret_col="ret_bp",
        is_continuous=False,
        n_tests_in_batch=1,
        start_year=2016,
    )
    print()
    print(format_report(res))

    # Extra diagnostic: strictly out-of-sample period post paper's May 2018 end (2018-06-01 .. 2023-12-28)
    oos_mask = df_valid["date"] >= pd.Timestamp("2018-06-01").date()
    from common_eval import ols_iso_week_clustered
    oos = df_valid[oos_mask]
    oos_res = ols_iso_week_clustered(
        oos["ret_bp"].to_numpy(dtype=float),
        oos["dir"].to_numpy(dtype=float),
        list(oos["date"]),
    )
    oos_sig = int((oos["dir"] != 0).sum())
    print(
        f"\nDiagnostic (post-paper OOS >= 2018-06-01): "
        f"n={oos_res['n']}, sig={oos_sig}, b={oos_res['b']:.2f} bp, se={oos_res['se_b']:.2f} bp, t={oos_res['t_b']:.2f}"
    )


if __name__ == "__main__":
    main()
