"""
Shared data loading, dividend-adjusted SPY return computation, and
ISO-week clustered regression evaluation for SPY Layer-1 direction tests.

HARD RULES ENFORCED:
- Every dataset is filtered strictly to date < 2024-01-01 immediately upon load.
- Bar-start timestamps converted to America/New_York.
- "Price at HH:MM" = close of the bar starting at HH:MM minus 1 minute.
- SPY dividends added back for 2018-2023 (from spy_dividends.csv);
  for 2016-2017, return windows spanning an ex-dividend date are dropped.
"""

from __future__ import annotations

import datetime as dt
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

CUTOFF_DATE = pd.Timestamp("2024-01-01")
CUTOFF_DATE_PY = dt.date(2024, 1, 1)

SPY_1M_PATH = Path(r"D:\0dte\two_tier\ml\spy_stock_to2023.parquet")
SPY_DIV_PATH = Path(r"D:\0dte\market_data\hf_gemini\batch3\spy_dividends.csv")
HF_GEMINI_DIR = Path(r"D:\0dte\market_data\hf_gemini")
TWO_TIER_DIR = Path(r"D:\0dte\two_tier")

# Verified SPY ex-dividend dates in 2016-2017 (3rd Friday of Mar/Jun/Sep/Dec).
# Return windows in 2016-2017 spanning any of these dates are dropped.
EX_DATES_2016_2017 = {
    dt.date(2016, 3, 18),
    dt.date(2016, 6, 17),
    dt.date(2016, 9, 16),
    dt.date(2016, 12, 16),
    dt.date(2017, 3, 17),
    dt.date(2017, 6, 16),
    dt.date(2017, 9, 15),
    dt.date(2017, 12, 15),
}


def load_spy_dividends() -> Dict[dt.date, float]:
    """Load 2018-2023 SPY dividends, strictly filtered to < 2024-01-01."""
    df = pd.read_csv(SPY_DIV_PATH)
    df["ex_date"] = pd.to_datetime(df["ex_date"]).dt.date
    df = df[df["ex_date"] < CUTOFF_DATE_PY].copy()
    assert len(df) > 0 and max(df["ex_date"]) < CUTOFF_DATE_PY
    return dict(zip(df["ex_date"], df["amount"].astype(float)))


def load_spy_1m() -> pd.DataFrame:
    """
    Load SPY 1-minute OHLCV bars (2016-2023), convert ts to America/New_York,
    and enforce strict < 2024-01-01 filter immediately upon load.
    """
    df = pd.read_parquet(SPY_1M_PATH)
    ts_et = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York")
    df = df.assign(ts_et=ts_et)
    df = df[df["ts_et"].dt.tz_localize(None) < CUTOFF_DATE].copy()
    df["date"] = df["ts_et"].dt.date
    df["minute_et"] = df["ts_et"].dt.hour * 60 + df["ts_et"].dt.minute
    assert max(df["date"]) < CUTOFF_DATE_PY
    return df


def extract_spy_daily_prices(spy_1m: pd.DataFrame) -> pd.DataFrame:
    """
    Build a daily table indexed by trading date with:
      - n_bars: number of 1-min bars in the session
      - is_full_session: n_bars >= 380
      - p_close: close of the last bar of the session (16:00 close on full days)
      - p_1555: "Price at 15:55" = close of the 15:54 bar (minute_et == 954)
      - p_0935: "Price at 09:35" = close of the 09:34 bar (minute_et == 574)
      - p_1000: "Price at 10:00" = close of the 09:59 bar (minute_et == 599)
    """
    spy_sorted = spy_1m.sort_values(["date", "minute_et"])
    grp = spy_sorted.groupby("date", sort=True)
    daily = pd.DataFrame({
        "n_bars": grp["close"].size(),
        "p_close": grp["close"].last(),
        "last_minute": grp["minute_et"].last(),
    })
    daily["is_full_session"] = daily["n_bars"] >= 380

    # "Price at HH:MM" = close of bar starting at HH:MM minus 1 minute
    for label, start_min in [
        ("p_0935", 9 * 60 + 34),
        ("p_1000", 9 * 60 + 59),
        ("p_1555", 15 * 60 + 54),
    ]:
        sub = spy_sorted[spy_sorted["minute_et"] == start_min].set_index("date")["close"]
        daily[label] = sub

    daily.index.name = "date"
    return daily


def compute_multiday_spy_return_bp(
    daily: pd.DataFrame,
    entry_col: str,
    exit_col: str,
    horizon_days: int,
    require_full_session: bool = False,
) -> pd.Series:
    """
    Compute dividend-adjusted SPY return in basis points from
    (day t, entry_col) to (day t + horizon_days, exit_col).

    - For 2018-2023: adds back any dividend with entry_date < ex_date <= exit_date.
    - For 2016-2017: drops (NaN) any window spanning an ex-date in EX_DATES_2016_2017.
    """
    divs_2018_2023 = load_spy_dividends()
    dates = list(daily.index)
    n = len(dates)
    p_entry = daily[entry_col].to_numpy(dtype=float)
    p_exit = daily[exit_col].to_numpy(dtype=float)
    is_full = daily["is_full_session"].to_numpy(dtype=bool)

    ret_bp = np.full(n, np.nan, dtype=float)
    for i in range(n - horizon_days):
        j = i + horizon_days
        if require_full_session and (not is_full[i] or not is_full[j]):
            continue
        pe = p_entry[i]
        px = p_exit[j]
        if not (np.isfinite(pe) and np.isfinite(px) and pe > 0):
            continue
        d_entry = dates[i]
        d_exit = dates[j]

        # Drop 2016-2017 windows spanning an ex-dividend date
        if any(d_entry < exd <= d_exit for exd in EX_DATES_2016_2017):
            continue

        # Add back 2018-2023 dividends for ex-dates in (d_entry, d_exit]
        div_sum = 0.0
        for exd, amt in divs_2018_2023.items():
            if d_entry < exd <= d_exit:
                div_sum += amt

        ret_bp[i] = 10000.0 * ((px + div_sum) / pe - 1.0)

    return pd.Series(ret_bp, index=daily.index, name="ret_bp")


def load_cboe_daily(name: str) -> pd.DataFrame:
    """
    Load a daily CBOE volatility CSV (e.g. 'cboe_vix') from hf_gemini,
    filtered strictly to date < 2024-01-01 immediately upon load.
    """
    path = HF_GEMINI_DIR / f"{name}_daily_pre20251103.csv"
    df = pd.read_csv(path)
    date_col = [c for c in df.columns if "date" in c.lower()][0]
    df["date"] = pd.to_datetime(df[date_col]).dt.date
    df = df[df["date"] < CUTOFF_DATE_PY].copy()
    df = df.sort_values("date").reset_index(drop=True)
    assert len(df) > 0 and max(df["date"]) < CUTOFF_DATE_PY
    return df


def batch_t_bar(n_tests_in_batch: int) -> float:
    if n_tests_in_batch <= 1:
        return 2.0
    if n_tests_in_batch <= 3:
        return 2.4
    if n_tests_in_batch <= 5:
        return 2.6
    return 2.8


def ols_iso_week_clustered(
    y: np.ndarray,
    x: np.ndarray,
    dates: List[dt.date],
) -> Dict[str, float]:
    """
    OLS y = a + b * x with Liang-Zeger standard errors clustered by ISO week
    and standard small-sample cluster DOF correction:
      (G / (G - 1)) * ((N - 1) / (N - k))
    """
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    n = len(y)
    if n < 5 or np.nanstd(x) == 0.0:
        return {"n": n, "a": np.nan, "b": np.nan, "se_b": np.nan, "t_b": np.nan, "n_clusters": 0}

    X = np.column_stack([np.ones(n), x])
    k = 2
    XtX = X.T @ X
    XtX_inv = np.linalg.inv(XtX)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta

    # Group by (iso_year, iso_week)
    clusters: Dict[Tuple[int, int], List[int]] = {}
    for idx, d in enumerate(dates):
        iso = d.isocalendar()
        key = (iso[0], iso[1])
        clusters.setdefault(key, []).append(idx)

    G = len(clusters)
    if G < 2:
        return {"n": n, "a": float(beta[0]), "b": float(beta[1]), "se_b": np.nan, "t_b": np.nan, "n_clusters": G}

    meat = np.zeros((k, k), dtype=float)
    for idxs in clusters.values():
        Xg = X[idxs]
        eg = resid[idxs]
        ug = Xg.T @ eg
        meat += np.outer(ug, ug)

    dof_scale = (G / (G - 1.0)) * ((n - 1.0) / (n - k))
    vcov = dof_scale * (XtX_inv @ meat @ XtX_inv)
    se_b = math.sqrt(max(float(vcov[1, 1]), 0.0))
    t_b = float(beta[1]) / se_b if se_b > 0 else np.nan
    return {
        "n": n,
        "a": float(beta[0]),
        "b": float(beta[1]),
        "se_b": se_b,
        "t_b": t_b,
        "n_clusters": G,
    }


def evaluate_signal(
    name: str,
    df: pd.DataFrame,
    signal_col: str,
    ret_col: str,
    is_continuous: bool,
    n_tests_in_batch: int,
    start_year: int = 2016,
) -> Dict[str, object]:
    """
    Evaluate a Layer-1 SPY directional signal according to all prompt rules.

    df must have a 'date' column (python datetime.date, all < 2024-01-01),
    signal_col, and ret_col (in basis points).
    """
    sub = df[["date", signal_col, ret_col]].dropna().copy()
    sub = sub.sort_values("date").reset_index(drop=True)
    assert max(sub["date"]) < CUTOFF_DATE_PY, "HARD RULE 1 VIOLATION: date >= 2024-01-01!"

    x_raw = sub[signal_col].to_numpy(dtype=float)
    if is_continuous:
        mu = float(np.mean(x_raw))
        sd = float(np.std(x_raw, ddof=1))
        x_used = (x_raw - mu) / sd
        sig_days = int(len(sub))
    else:
        x_used = x_raw.copy()
        sig_days = int(np.sum(x_used != 0))

    sub["x_used"] = x_used
    sub["year"] = [d.year for d in sub["date"]]

    # Full sample regression
    full = ols_iso_week_clustered(
        sub[ret_col].to_numpy(dtype=float),
        sub["x_used"].to_numpy(dtype=float),
        list(sub["date"]),
    )

    # Halves
    if start_year <= 2016:
        h1_years = (2016, 2019)
        h2_years = (2020, 2023)
        min_pos_years = 5
        total_years = 8
    else:
        h1_years = (2018, 2020)
        h2_years = (2021, 2023)
        min_pos_years = 4
        total_years = 6

    def _run_slice(mask: pd.Series) -> Dict[str, float]:
        s = sub[mask]
        res = ols_iso_week_clustered(
            s[ret_col].to_numpy(dtype=float),
            s["x_used"].to_numpy(dtype=float),
            list(s["date"]),
        )
        res["sig_days"] = int(len(s)) if is_continuous else int(np.sum(s["x_used"] != 0))
        return res

    half1 = _run_slice((sub["year"] >= h1_years[0]) & (sub["year"] <= h1_years[1]))
    half2 = _run_slice((sub["year"] >= h2_years[0]) & (sub["year"] <= h2_years[1]))
    y2223 = _run_slice((sub["year"] >= 2022) & (sub["year"] <= 2023))

    by_year: Dict[int, Dict[str, float]] = {}
    for yr in range(start_year, 2024):
        by_year[yr] = _run_slice(sub["year"] == yr)

    # Hit rate: share of signal days moving the signal's way
    if is_continuous:
        active = sub[sub["x_used"] != 0]
        hit_rate = float(np.mean(np.sign(active["x_used"]) * active[ret_col] > 0))
        extreme = sub[np.abs(sub["x_used"]) >= 1.0]
        hit_rate_1sd = float(np.mean(np.sign(extreme["x_used"]) * extreme[ret_col] > 0)) if len(extreme) else np.nan
    else:
        active = sub[sub["x_used"] != 0]
        hit_rate = float(np.mean(active["x_used"] * active[ret_col] > 0)) if len(active) else np.nan
        hit_rate_1sd = np.nan

    # Five PASS checks
    t_bar = batch_t_bar(n_tests_in_batch)
    pos_years = sum(1 for yr, r in by_year.items() if np.isfinite(r["b"]) and r["b"] > 0)

    c1 = bool(np.isfinite(full["b"]) and full["b"] > 0 and np.isfinite(full["t_b"]) and full["t_b"] >= t_bar)
    c2 = bool(np.isfinite(half1["b"]) and half1["b"] > 0 and np.isfinite(half2["b"]) and half2["b"] > 0)
    c3 = bool(pos_years >= min_pos_years)
    c4 = bool(np.isfinite(y2223["b"]) and y2223["b"] > 0)
    c5 = bool(np.isfinite(full["b"]) and full["b"] >= 4.0)
    passed = c1 and c2 and c3 and c4 and c5

    return {
        "name": name,
        "is_continuous": is_continuous,
        "n": full["n"],
        "sig_days": sig_days,
        "n_clusters": full["n_clusters"],
        "a": full["a"],
        "b": full["b"],
        "se_b": full["se_b"],
        "t_b": full["t_b"],
        "t_bar": t_bar,
        "h1_label": f"{h1_years[0]}-{h1_years[1]}",
        "h2_label": f"{h2_years[0]}-{h2_years[1]}",
        "half1": half1,
        "half2": half2,
        "y2223": y2223,
        "by_year": by_year,
        "pos_years": pos_years,
        "total_years": total_years,
        "min_pos_years": min_pos_years,
        "hit_rate": hit_rate,
        "hit_rate_1sd": hit_rate_1sd,
        "checks": {"c1_tbar": c1, "c2_halves": c2, "c3_years": c3, "c4_2223": c4, "c5_4bp": c5},
        "verdict": "PASS" if passed else "FAIL",
    }


def format_report(res: Dict[str, object]) -> str:
    lines: List[str] = []
    lines.append(f"=== {res['name']} ===")
    lines.append(
        f"Type: {'continuous (standardized, bp per 1 SD)' if res['is_continuous'] else 'discrete (+1/-1/0, bp)'}"
    )
    lines.append(
        f"Full sample: n={res['n']}, signal_days={res['sig_days']}, iso_weeks={res['n_clusters']}"
    )
    lines.append(
        f"OLS (ISO-week clustered): a={res['a']:.2f} bp, b={res['b']:.2f} bp, se={res['se_b']:.2f} bp, t={res['t_b']:.2f} (batch bar={res['t_bar']:.1f})"
    )
    h1 = res["half1"]
    h2 = res["half2"]
    y22 = res["y2223"]
    lines.append(
        f"Half 1 ({res['h1_label']}): n={h1['n']}, sig={h1['sig_days']}, b={h1['b']:.2f} bp, t={h1['t_b']:.2f}"
    )
    lines.append(
        f"Half 2 ({res['h2_label']}): n={h2['n']}, sig={h2['sig_days']}, b={h2['b']:.2f} bp, t={h2['t_b']:.2f}"
    )
    lines.append(
        f"2022-2023: n={y22['n']}, sig={y22['sig_days']}, b={y22['b']:.2f} bp, t={y22['t_b']:.2f}"
    )
    lines.append("By year:")
    for yr, r in res["by_year"].items():
        lines.append(
            f"  {yr}: n={r['n']}, sig={r['sig_days']}, b={r['b']:.2f} bp, t={r['t_b']:.2f}"
        )
    if res["is_continuous"]:
        lines.append(
            f"Share moving signal's way: all={res['hit_rate']*100:.1f}%, |x|>=1SD={res['hit_rate_1sd']*100:.1f}%"
        )
    else:
        lines.append(f"Share of signal days moving signal's way: {res['hit_rate']*100:.1f}%")
    chk = res["checks"]
    lines.append(
        f"PASS checks: "
        f"[1] t>={res['t_bar']:.1f} & b>0: {chk['c1_tbar']} | "
        f"[2] both halves>0: {chk['c2_halves']} | "
        f"[3] years>0 ({res['pos_years']}/{res['total_years']} >= {res['min_pos_years']}): {chk['c3_years']} | "
        f"[4] 2022-23>0: {chk['c4_2223']} | "
        f"[5] b>=4bp: {chk['c5_4bp']}"
    )
    lines.append(f"VERDICT: {res['verdict']}")
    return "\n".join(lines)
