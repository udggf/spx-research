"""
Batch 2 (Test 2): Andersen, Fusari & Todorov (2017, JF, Table 2)
Weekly-Option Negative Tail Jump Variation (NTJV / LTV) -> 5-Day SPY Return.
Pre-registered in PREREG_batch2_aft_ntjv.md BEFORE execution.

Re-runnable with:
    python -I run_batch2_aft_ntjv.py
"""

from __future__ import annotations

import datetime as dt
import math
import sys
from pathlib import Path
from typing import List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import numpy as np
import pandas as pd

from common_eval import (
    CUTOFF_DATE_PY,
    TWO_TIER_DIR,
    compute_multiday_spy_return_bp,
    evaluate_signal,
    extract_spy_daily_prices,
    format_report,
    load_spy_1m,
)


def compute_weekly_ltv() -> pd.DataFrame:
    """
    Compute model-free weekly OTM put left-tail variance integral (LTV)
    from hf_dte15_2018..2023.parquet over 15:40-15:53 ET (940 <= m <= 953).
    """
    rows: List[Tuple[dt.date, int, int, float]] = []
    for yr in range(2018, 2024):
        path = TWO_TIER_DIR / f"hf_dte15_{yr}.parquet"
        df = pd.read_parquet(
            path,
            columns=["d", "m", "bdte", "strike", "right", "close", "spot"],
        )
        df["date"] = pd.to_datetime(df["d"]).dt.date
        df = df[df["date"] < CUTOFF_DATE_PY].copy()
        assert len(df) > 0 and max(df["date"]) < CUTOFF_DATE_PY

        # Strictly pre-entry window: 15:40-15:53 ET (all trades complete <= 15:53:59)
        win = df[(df["m"] >= 940) & (df["m"] <= 953)]
        day_spot = win.sort_values(["date", "m"]).groupby("date")["spot"].last()

        puts = win[
            (win["right"] == "P")
            & (win["bdte"].isin([3, 4, 5]))
            & (win["close"] >= 0.05)
        ].copy()
        puts = puts.sort_values(["date", "bdte", "strike", "m"])
        last_puts = puts.groupby(["date", "bdte", "strike"], as_index=False).last()
        last_puts["S"] = last_puts["date"].map(day_spot)
        last_puts["mny"] = last_puts["strike"] / last_puts["S"]

        otm = last_puts[(last_puts["mny"] >= 0.70) & (last_puts["mny"] <= 0.98)].copy()

        for d_val, g_day in otm.groupby("date"):
            chosen = None
            for b in (5, 4, 3):
                gb = g_day[g_day["bdte"] == b].sort_values("strike")
                if len(gb) >= 3:
                    chosen = (b, gb)
                    break
            if chosen is None:
                continue
            b, gb = chosen
            K = gb["strike"].to_numpy(dtype=float)
            P = gb["close"].to_numpy(dtype=float)
            dK = np.empty_like(K)
            dK[0] = K[1] - K[0]
            dK[-1] = K[-1] - K[-2]
            if len(K) > 2:
                dK[1:-1] = 0.5 * (K[2:] - K[:-2])
            tau = b / 252.0
            ltv = (2.0 / tau) * float(np.sum((dK / (K * K)) * P))
            rows.append((d_val, b, len(K), ltv))

    out = pd.DataFrame(rows, columns=["date", "bdte", "n_strikes", "ltv"])
    out = out.sort_values("date").reset_index(drop=True)
    assert len(out) > 0 and max(out["date"]) < CUTOFF_DATE_PY
    return out


def newey_west_t(y: np.ndarray, x: np.ndarray, max_lag: int = 5) -> Tuple[float, float]:
    """Secondary diagnostic: OLS slope b and Newey-West(max_lag) t-statistic."""
    n = len(y)
    X = np.column_stack([np.ones(n), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    e = y - X @ beta
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    for lag in range(1, max_lag + 1):
        w = 1.0 - lag / (max_lag + 1.0)
        gamma = Xe[lag:].T @ Xe[:-lag]
        S = S + w * (gamma + gamma.T)
    vcov = (n / (n - 2.0)) * (XtX_inv @ S @ XtX_inv)
    se_b = math.sqrt(max(float(vcov[1, 1]), 0.0))
    return float(beta[1]), float(beta[1]) / se_b if se_b > 0 else np.nan


def main() -> None:
    print("Batch 2: B2_AFT_NTJV_5D (Andersen, Fusari & Todorov 2017, JF Table 2)")
    print("Strict date filter: < 2024-01-01")

    ltv_df = compute_weekly_ltv()
    spy_1m = load_spy_1m()
    daily = extract_spy_daily_prices(spy_1m)

    # 5-trading-day ahead dividend-adjusted return: 15:55_d -> 15:55_{d+5} (full sessions only)
    ret_5d = compute_multiday_spy_return_bp(
        daily,
        entry_col="p_1555",
        exit_col="p_1555",
        horizon_days=5,
        require_full_session=True,
    )
    df = daily.reset_index()[["date"]].copy()
    df["ret_bp"] = ret_5d.to_numpy()
    df = df.merge(ltv_df, on="date", how="inner")

    df_valid = df.dropna(subset=["ret_bp", "ltv"]).copy()
    print(f"Date range in regression: {df_valid['date'].min()} to {df_valid['date'].max()}")
    print(
        f"LTV stats: mean={df_valid['ltv'].mean():.5f}, sd={df_valid['ltv'].std(ddof=1):.5f}, "
        f"median={df_valid['ltv'].median():.5f}, p99={df_valid['ltv'].quantile(0.99):.5f}"
    )
    assert df_valid["date"].max() < CUTOFF_DATE_PY

    res = evaluate_signal(
        name="B2_AFT_NTJV_5D",
        df=df_valid,
        signal_col="ltv",
        ret_col="ret_bp",
        is_continuous=True,
        n_tests_in_batch=1,
        start_year=2018,
    )
    print()
    print(format_report(res))

    # Secondary diagnostic: Newey-West(5) t-stat for overlapping 5-day horizon
    x_std = (df_valid["ltv"] - df_valid["ltv"].mean()) / df_valid["ltv"].std(ddof=1)
    b_nw, t_nw = newey_west_t(df_valid["ret_bp"].to_numpy(dtype=float), x_std.to_numpy(dtype=float), max_lag=5)
    print(f"\nSecondary diagnostic (Newey-West lag 5): b={b_nw:.2f} bp, t_NW5={t_nw:.2f}")


if __name__ == "__main__":
    main()
