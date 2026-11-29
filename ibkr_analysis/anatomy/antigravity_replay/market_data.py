"""Zero-lookahead market data loader for the minute-by-minute SPY replay engine.

Data rules (A2, verified on this project):
- Everything is cut at `cut` (default '2023-12-31') at load. Sealed 2024+ holdouts are never touched.
- MOC (16:00) fills = official close from ext/spy_daily.csv.
- MOO (09:30) fills = 1-minute panel's 09:30 open on full days; ext/spy_daily.csv open only on
  the 9 half-days / non-full days excluded from the 1-minute panel.
- Half-days (9 in 2016-23) are represented by a single synthetic session bar from ext/spy_daily.csv
  so positions held across them are marked, receive/pay dividends, and handle stops/exits cleanly.
- Forward dividend adjustment factor `fac[t] = tr[t] / c[t]` uses only dividends paid by day t
  (zero hindsight).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np
import pandas as pd


DEFAULT_PANEL_PATH = r"D:\0dte\market_data\spy_1m_2016_2023_panel.parquet"
DEFAULT_DAILY_PATH = r"D:\0dte\ibkr_analysis\anatomy\ext\spy_daily.csv"
DEFAULT_VIX_PATH = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"
DEFAULT_DIV_PATH = r"D:\0dte\market_data\hf_gemini\batch3\spy_dividends_2015_2023_v1.csv"

SEALED_TOKENS = ("2024", "2025", "2026", "lockbox", "holdout", "massive")
NM = 390  # 09:30 (m=570) through 15:59 (m=959)


def _assert_not_sealed(path: str, cut: str) -> None:
    if cut > "2023-12-31":
        raise ValueError(f"Refusing cut > 2023-12-31 (got {cut}); 2024+ holdouts are SEALED.")
    low = path.lower()
    for tok in ("lockbox", "holdout", "massive", "2024", "2025", "2026"):
        if tok in low:
            raise ValueError(f"Refusing to open potentially sealed path: {path}")


def minute_to_hhmm(m: int) -> str:
    """Convert minute-of-day (e.g. 570 -> '09:30', 959 -> '15:59', 960 -> '16:00')."""
    return f"{m // 60:02d}:{m % 60:02d}"


@dataclass
class MarketWorld:
    cut: str
    dates: np.ndarray              # shape (N,), YYYY-MM-DD from 2015-01-01..cut
    yr: np.ndarray                 # shape (N,), YYYY
    n: int
    start_idx: int                 # first index >= 2016-01-01
    # Daily actual prices from ext/spy_daily.csv (official close, etc.)
    o_file: np.ndarray
    h_file: np.ndarray
    l_file: np.ndarray
    c_official: np.ndarray
    v_file: np.ndarray
    # Effective open (1m 09:30 open on full days; daily file open on half-days)
    o_eff: np.ndarray
    open_source: np.ndarray        # '1m 09:30 open' or 'daily file (half-day)'
    # Dividends & forward-adjusted daily series (strictly causal)
    div: np.ndarray
    div_miss: List[str]
    fac: np.ndarray
    ao: np.ndarray
    ah: np.ndarray
    al: np.ndarray
    ac: np.ndarray
    # VIX (actual close, prior close, prior EWMA 0.95)
    vix: np.ndarray
    vix_prev: np.ndarray
    vix_ewma_prev: np.ndarray
    # Causal daily volatility & benchmarks
    rtr: np.ndarray                # daily total return
    vol_a: np.ndarray              # 36-day EWMA annualized volatility
    atr14_adj: np.ndarray          # 14-day SMA True Range on forward-adjusted bars
    atr14_frac: np.ndarray         # atr14_adj / ac
    mu252_daily: np.ndarray        # trailing 252d mean daily total return (causal)
    mu252_overnight: np.ndarray    # trailing 252-night mean overnight total return (causal)
    # 1-minute panel mapped onto daily indices
    is_full_day: np.ndarray        # bool (N,)
    panel_idx: np.ndarray          # int (N,), -1 if not a full 1m day
    m_open: np.ndarray             # (D_full, 390)
    m_high: np.ndarray             # (D_full, 390)
    m_low: np.ndarray              # (D_full, 390)
    m_close: np.ndarray            # (D_full, 390)
    m_vol: np.ndarray              # (D_full, 390)
    panel_days: np.ndarray         # (D_full,)
    date_to_idx: Dict[str, int]
    half_days_2016_cut: List[str]
    bad_open_days_2016_cut: List[str]


def _shift(x: np.ndarray, k: int) -> np.ndarray:
    y = np.full(len(x), np.nan, dtype=float)
    if k < len(x):
        y[k:] = x[:-k]
    return y


def load_market_world(
    cut: str = "2023-12-31",
    panel_path: str = DEFAULT_PANEL_PATH,
    daily_path: str = DEFAULT_DAILY_PATH,
    vix_path: str = DEFAULT_VIX_PATH,
    div_path: str = DEFAULT_DIV_PATH,
) -> MarketWorld:
    """Load daily, dividend, VIX, and 1-minute panel data strictly cut at `cut`."""
    for p in (panel_path, daily_path, vix_path, div_path):
        _assert_not_sealed(p, cut)

    # 1. Daily official prices (2015-01-01 .. cut for causal indicator warmup)
    S = pd.read_csv(daily_path)
    S["date"] = S["date"].astype(str).str[:10]
    S = S[(S["date"] >= "2015-01-01") & (S["date"] <= cut)].reset_index(drop=True)
    dates = S["date"].values
    yr = S["date"].str[:4].values
    n = len(S)
    o_file = S["open"].values.astype(float)
    h_file = S["high"].values.astype(float)
    l_file = S["low"].values.astype(float)
    c_official = S["close"].values.astype(float)
    v_file = S["volume"].values.astype(float)
    date_to_idx = {d: i for i, d in enumerate(dates)}

    # 2. Dividends (real SSGA amounts, strictly <= cut)
    dv = pd.read_csv(div_path)
    dv["ex_date"] = dv["ex_date"].astype(str).str[:10]
    dv = dv[dv["ex_date"] <= cut]
    div = np.zeros(n, dtype=float)
    div_miss: List[str] = []
    for e, a in zip(dv["ex_date"].values, dv["amount"].values):
        k = int(np.searchsorted(dates, e))
        if k < n and dates[k] == e:
            div[k] += float(a)
        elif k < n:
            div[k] += float(a)
            div_miss.append(str(e))

    # Forward total-return dividend adjustment (uses only dividends paid up to day k)
    tr = np.empty(n, dtype=float)
    tr[0] = c_official[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (c_official[k] + div[k]) / c_official[k - 1]
    fac = tr / c_official
    ao, ah, al, ac = o_file * fac, h_file * fac, l_file * fac, c_official * fac

    # 3. VIX (strictly aligned & forward-filled to trading calendar <= cut)
    V = pd.read_csv(vix_path)
    V["d"] = pd.to_datetime(V["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V = V[V["d"] <= cut]
    vix = V.set_index("d")["CLOSE"].reindex(dates).ffill().values.astype(float)
    vix_prev = _shift(vix, 1)
    vix_ewma_prev = _shift(pd.Series(vix).ewm(alpha=0.05, adjust=False).mean().values, 1)

    # 4. Causal daily volatility & ATR14 (matches Playbook B & E exactly)
    pc_adj = _shift(ac, 1)
    trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc_adj), np.abs(al - pc_adj)))
    atr14_adj = pd.Series(trr).rolling(14).mean().values
    atr14_frac = atr14_adj / ac
    rtr = ac / _shift(ac, 1) - 1.0
    mu252_daily = pd.Series(rtr).rolling(252).mean().values
    vol_a = pd.Series(rtr).ewm(span=36, adjust=False).std().values * math.sqrt(252.0)

    # 5. 1-minute panel (strictly cut at `cut` at load; same full-day filter as context_lib.Panel)
    P = pd.read_parquet(panel_path)
    P["d"] = P["d"].astype(str)
    P = P[P["d"] <= cut]
    cnt = P.groupby("d")["m"].agg(["max", "size"])
    panel_days = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index))
    d_full = len(panel_days)
    P = P[P["d"].isin(panel_days)]
    p_di = {d: i for i, d in enumerate(panel_days)}
    grids: Dict[str, np.ndarray] = {}
    d_idx_arr = P["d"].map(p_di).values
    m_idx_arr = P["m"].values - 570
    for col in ("open", "high", "low", "close", "volume"):
        g = np.full((d_full, NM), np.nan, dtype=float)
        g[d_idx_arr, m_idx_arr] = P[col].values
        if col != "volume":
            grids[col] = pd.DataFrame(g.T).ffill().bfill().values.T
        else:
            grids[col] = np.nan_to_num(g, nan=0.0)

    panel_idx = np.array([p_di.get(d, -1) for d in dates], dtype=int)
    is_full_day = panel_idx >= 0
    o_1m = np.where(is_full_day, grids["open"][np.clip(panel_idx, 0, max(0, d_full - 1)), 0], np.nan)
    open_source = np.where(np.isfinite(o_1m), "1m 09:30 open", "daily file (half-day)")
    o_eff = np.where(np.isfinite(o_1m), o_1m, o_file)

    # Overnight total return (close[k-1] -> o_eff[k] + div[k])
    on_ret = np.r_[np.nan, (o_eff[1:] + div[1:]) / c_official[:-1] - 1.0]
    mu252_overnight = pd.Series(on_ret).rolling(252).mean().values

    start_idx = int(np.argmax(dates >= "2016-01-01"))
    half_days = [str(dates[t]) for t in range(start_idx, n) if not is_full_day[t]]

    # Track days where ext/spy_daily.csv open equals prior close while real 1m open differs
    bad_opens: List[str] = []
    for t in range(start_idx, n):
        if is_full_day[t] and t > 0:
            if abs(o_file[t] - c_official[t - 1]) < 1e-4 and abs(o_eff[t] - o_file[t]) > 0.02:
                bad_opens.append(str(dates[t]))

    return MarketWorld(
        cut=cut,
        dates=dates,
        yr=yr,
        n=n,
        start_idx=start_idx,
        o_file=o_file,
        h_file=h_file,
        l_file=l_file,
        c_official=c_official,
        v_file=v_file,
        o_eff=o_eff,
        open_source=open_source,
        div=div,
        div_miss=div_miss,
        fac=fac,
        ao=ao,
        ah=ah,
        al=al,
        ac=ac,
        vix=vix,
        vix_prev=vix_prev,
        vix_ewma_prev=vix_ewma_prev,
        rtr=rtr,
        vol_a=vol_a,
        atr14_adj=atr14_adj,
        atr14_frac=atr14_frac,
        mu252_daily=mu252_daily,
        mu252_overnight=mu252_overnight,
        is_full_day=is_full_day,
        panel_idx=panel_idx,
        m_open=grids["open"],
        m_high=grids["high"],
        m_low=grids["low"],
        m_close=grids["close"],
        m_vol=grids["volume"],
        panel_days=panel_days,
        date_to_idx=date_to_idx,
        half_days_2016_cut=half_days,
        bad_open_days_2016_cut=bad_opens,
    )
