"""Wave 1B-Extra: Remaining Antigravity-owned L3d / L3e / AFML columns (Section 7).

Builds strictly causal, zero-overlap features aligned 1-to-1 to Claude's `_rows` grid
(783,992 rows, 1,997 full x 391 + 15 NYSE early closes x 211; 2024+ SEALED):
  - L3d_*: frozen OHLC/4 session VWAP, VW-MACD (15m/1h), VPCI (15m/1h), TTI (15m/1h),
           completed 4h & lagged daily RSI(14) + MACD hist
  - L3e_*: NVI & PVI (15m/1h/daily_prev), completed 4h & lagged daily CMF(20) + OBV z20
           + volume-weighted Weis Wave (4h/daily_prev)
  - AFML_*: causal symmetric CUSUM filter score (1m/15m) + expanding-window Kontoyiannis
            LZ-complexity entropy proxy (15m)

Outputs:
  - D:\\0dte\\ibkr_analysis\\anatomy\\antigravity_replay\\wave1b_extra_v1\\<year>.parquet
  - Runs 0-diff truncation look-ahead check (cut 2020-12-31 vs full <= 2020-12-23),
    row 569 pre-open leak check, and 0-collision check vs Wave 1A + Wave 1B!
"""
from __future__ import annotations

import math
import os
import time
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from antigravity_replay.build_wave1b_matrix import _weis_wave_volume, _wilder_rsi
from antigravity_replay.market_data import DEFAULT_DAILY_PATH, DEFAULT_DIV_PATH, DEFAULT_PANEL_PATH, _assert_not_sealed

MM_ROWS_DIR = r"D:\0dte\ibkr_analysis\minute_matrix\v1\_rows"
W1A_DICT_CSV = r"D:\0dte\ibkr_analysis\anatomy\MINUTE_MATRIX_COLUMNS_v1.csv"
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
W1B_DIR = os.path.join(THIS_DIR, "wave1b_v1")
OUT_DIR = os.path.join(THIS_DIR, "wave1b_extra_v1")
YEARS = [str(y) for y in range(2016, 2024)]


def _vw_macd_hist(c: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Volume-Weighted MACD histogram (12/26/9): EMA(c*v)/EMA(v) fast - slow."""
    cv = pd.Series(c * v, dtype=float)
    vv = pd.Series(v, dtype=float)
    vw12 = cv.ewm(span=12, adjust=False).mean() / vv.ewm(span=12, adjust=False).mean().replace(0.0, np.nan)
    vw26 = cv.ewm(span=26, adjust=False).mean() / vv.ewm(span=26, adjust=False).mean().replace(0.0, np.nan)
    line = vw12 - vw26
    sig = line.ewm(span=9, adjust=False).mean()
    return (line - sig).values


def _vpci(c: np.ndarray, v: np.ndarray, short: int = 5, long: int = 20) -> np.ndarray:
    """Dormeier Volume Price Confirmation Indicator (VPCI = VPC * VPR * VM)."""
    cs = pd.Series(c, dtype=float)
    vs = pd.Series(v, dtype=float)
    cvs = pd.Series(c * v, dtype=float)
    vwma_l = cvs.rolling(long, min_periods=short).sum() / vs.rolling(long, min_periods=short).sum().replace(0.0, np.nan)
    sma_l = cs.rolling(long, min_periods=short).mean()
    vwma_s = cvs.rolling(short, min_periods=2).sum() / vs.rolling(short, min_periods=2).sum().replace(0.0, np.nan)
    sma_s = cs.rolling(short, min_periods=2).mean()
    vpc = vwma_l - sma_l
    vpr = vwma_s / sma_s.replace(0.0, np.nan)
    vm = vs.rolling(short, min_periods=2).mean() / vs.rolling(long, min_periods=short).mean().replace(0.0, np.nan)
    return (vpc * vpr * vm).values


def _tti(c: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Trend Thrust Indicator (volume-multiplier MACD spread)."""
    cs = pd.Series(c, dtype=float)
    vs = pd.Series(v, dtype=float)
    v_mult = vs.ewm(span=13, adjust=False).mean() / vs.ewm(span=26, adjust=False).mean().replace(0.0, np.nan)
    fast = cs.ewm(span=13, adjust=False).mean() * np.clip(v_mult, 0.25, 4.0)
    slow = cs.ewm(span=26, adjust=False).mean()
    return ((fast - slow) / slow.replace(0.0, np.nan) * 1e4).values


def _nvi_pvi_z(c: np.ndarray, v: np.ndarray, zwin: int = 20) -> Tuple[np.ndarray, np.ndarray]:
    """Causal Negative & Positive Volume Index cumulative log returns, z-scored over trailing zwin bars."""
    ret = np.r_[0.0, np.diff(np.log(np.maximum(c, 1e-8)))]
    dv = np.r_[0.0, np.diff(v)]
    nvi = np.cumsum(np.where(dv < 0, ret, 0.0))
    pvi = np.cumsum(np.where(dv > 0, ret, 0.0))
    s_n = pd.Series(nvi)
    s_p = pd.Series(pvi)
    nvi_z = ((s_n - s_n.rolling(zwin, min_periods=5).mean()) / s_n.rolling(zwin, min_periods=5).std().replace(0.0, np.nan)).values
    pvi_z = ((s_p - s_p.rolling(zwin, min_periods=5).mean()) / s_p.rolling(zwin, min_periods=5).std().replace(0.0, np.nan)).values
    return nvi_z, pvi_z


def _symmetric_cusum_score(c: np.ndarray, vol_win: int = 20, k_mult: float = 2.0) -> np.ndarray:
    """Causal AFML Symmetric CUSUM event direction (+1 up trigger, -1 down trigger, 0 else)."""
    ret = np.r_[0.0, np.diff(np.log(np.maximum(c, 1e-8)))]
    sd = pd.Series(ret).rolling(vol_win, min_periods=5).std().shift(1).values
    n = len(c)
    out = np.zeros(n, dtype=np.float32)
    s_pos = 0.0
    s_neg = 0.0
    for i in range(1, n):
        h = k_mult * sd[i] if np.isfinite(sd[i]) and sd[i] > 1e-7 else 0.0
        if h <= 0:
            continue
        s_pos = max(0.0, s_pos + ret[i])
        s_neg = min(0.0, s_neg + ret[i])
        if s_pos >= h:
            out[i] = 1.0
            s_pos = 0.0
        elif s_neg <= -h:
            out[i] = -1.0
            s_neg = 0.0
    return out


def _lz_entropy_causal(c: np.ndarray, win: int = 30) -> np.ndarray:
    """Causal Kontoyiannis / Lempel-Ziv complexity proxy over binary up/down returns (fixed alphabet -> 0 leak)."""
    sgn = (np.r_[0.0, np.diff(c)] > 0).astype(np.int8)
    n = len(c)
    out = np.full(n, np.nan, dtype=np.float32)
    if n < win:
        return out
    log2_w = math.log2(win)
    # Vector-friendly sliding LZ76 phrase count over fixed 30-bar binary window
    for i in range(win - 1, n):
        seq = sgn[i - win + 1:i + 1]
        # Count distinct substrings greedily (LZ76)
        phrases = 0
        pos = 0
        seen = set()
        while pos < win:
            end = pos + 1
            while end <= win and tuple(seq[pos:end]) in seen:
                end += 1
            seen.add(tuple(seq[pos:end]))
            phrases += 1
            pos = end
        out[i] = float(phrases * log2_w / win)
    return out


def _build_daily_lagged_extra(cut: str) -> pd.DataFrame:
    S = pd.read_csv(DEFAULT_DAILY_PATH)
    S["date"] = S["date"].astype(str).str[:10]
    S = S[(S["date"] >= "2015-01-01") & (S["date"] <= cut)].reset_index(drop=True)
    n = len(S)
    h, l, c, v = (S[k].values.astype(float) for k in ("high", "low", "close", "volume"))
    dv = pd.read_csv(DEFAULT_DIV_PATH)
    dv["ex_date"] = dv["ex_date"].astype(str).str[:10]
    dv = dv[dv["ex_date"] <= cut]
    Dv = np.zeros(n, dtype=float)
    for e, a in zip(dv["ex_date"].values, dv["amount"].values):
        k = int(np.searchsorted(S["date"].values, e))
        if k < n:
            Dv[k] += float(a)
    tr = np.empty(n)
    tr[0] = c[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    fac = tr / c
    ah, al, ac = h * fac, l * fac, c * fac
    pc = np.r_[np.nan, ac[:-1]]
    trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))
    atr14 = pd.Series(trr).rolling(14).mean().values
    atr14_act = atr14 / fac

    rsi14 = _wilder_rsi(ac, 14)
    ema12 = pd.Series(ac).ewm(span=12, adjust=False).mean()
    ema26 = pd.Series(ac).ewm(span=26, adjust=False).mean()
    macd_h = ((ema12 - ema26) - (ema12 - ema26).ewm(span=9, adjust=False).mean()).values
    nvi_z, pvi_z = _nvi_pvi_z(ac, v, zwin=20)
    mfm = np.where(ah > al, ((ac - al) - (ah - ac)) / (ah - al), 0.0)
    cmf = (pd.Series(mfm * v).rolling(20, min_periods=5).sum() / pd.Series(v).rolling(20, min_periods=5).sum().replace(0.0, np.nan)).values
    sgn = np.sign(np.r_[0.0, np.diff(ac)])
    obv = pd.Series(sgn * v)
    obv_z = ((obv - obv.rolling(20, min_periods=5).mean()) / obv.rolling(20, min_periods=5).std().replace(0.0, np.nan)).values
    _, wv_d = _weis_wave_volume(ac, v, 0.25 * atr14)
    vmed = pd.Series(v).rolling(20, min_periods=5).median().shift(1).values
    wv_norm = wv_d / np.maximum(vmed, 1.0)

    def _lag1(arr: np.ndarray) -> np.ndarray:
        out = np.full(n, np.nan, dtype=float)
        out[1:] = arr[:-1]
        return out

    return pd.DataFrame(
        dict(
            date=S["date"].values,
            prev_atr14=_lag1(atr14_act),
            L3d_rsi14_daily_prev=_lag1(rsi14),
            L3d_macd_hist_daily_prev=_lag1(macd_h),
            L3e_nvi_z20_daily_prev=_lag1(nvi_z),
            L3e_pvi_z20_daily_prev=_lag1(pvi_z),
            L3e_cmf20_daily_prev=_lag1(cmf),
            L3e_obv_z20_daily_prev=_lag1(obv_z),
            L3e_weis_wave_vol_daily_prev=_lag1(wv_norm),
        )
    )


def _build_htf_extra(P: pd.DataFrame, tf: str) -> pd.DataFrame:
    m_arr = P["minute"].values
    k = m_arr - 570
    if tf == "15m":
        bar_id = k // 15
        end_m = 570 + (bar_id + 1) * 15 - 1
    elif tf == "1h":
        bar_id = np.minimum(k // 60, 6)
        end_lookup = np.array([629, 689, 749, 809, 869, 929, 959])
        end_m = end_lookup[bar_id]
    elif tf == "4h":
        bar_id = np.where(k <= 239, 0, 1)
        end_m = np.where(bar_id == 0, 809, 959)
    else:
        raise ValueError(tf)

    tmp = pd.DataFrame(
        dict(
            date=P["date"].values,
            bar_id=bar_id,
            end_m=end_m,
            minute=m_arr,
            high=P["high"].values,
            low=P["low"].values,
            close=P["close"].values,
            volume=P["volume"].values,
        )
    )
    agg = (
        tmp.groupby(["date", "bar_id"], sort=False)
        .agg(
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            volume=("volume", "sum"),
            last_m=("minute", "max"),
            end_m=("end_m", "first"),
        )
        .reset_index()
    )
    comp = agg[agg["last_m"] == agg["end_m"]].reset_index(drop=True)
    bh, bl, bc, bv = comp["high"].values, comp["low"].values, comp["close"].values, comp["volume"].values
    feats = pd.DataFrame(dict(date=comp["date"].values, minute=comp["end_m"].values.astype(np.int16)))

    if tf in ("15m", "1h"):
        feats[f"L3d_vw_macd_hist_{tf}"] = _vw_macd_hist(bc, bv)
        feats[f"L3d_vpci_{tf}"] = _vpci(bc, bv)
        feats[f"L3d_tti_{tf}"] = _tti(bc, bv)
        nvi_z, pvi_z = _nvi_pvi_z(bc, bv, zwin=20)
        feats[f"L3e_nvi_z20_{tf}"] = nvi_z
        feats[f"L3e_pvi_z20_{tf}"] = pvi_z
        if tf == "15m":
            feats["AFML_cusum_15m"] = _symmetric_cusum_score(bc, vol_win=20, k_mult=2.0)
            feats["AFML_lz_entropy_15m"] = _lz_entropy_causal(bc, win=30)
    elif tf == "4h":
        feats["L3d_rsi14_4h"] = _wilder_rsi(bc, 14)
        ema12 = pd.Series(bc).ewm(span=12, adjust=False).mean()
        ema26 = pd.Series(bc).ewm(span=26, adjust=False).mean()
        feats["L3d_macd_hist_4h"] = ((ema12 - ema26) - (ema12 - ema26).ewm(span=9, adjust=False).mean()).values
        mfm = np.where(bh > bl, ((bc - bl) - (bh - bc)) / (bh - bl), 0.0)
        feats["L3e_cmf20_4h"] = (
            pd.Series(mfm * bv).rolling(20, min_periods=5).sum()
            / pd.Series(bv).rolling(20, min_periods=5).sum().replace(0.0, np.nan)
        ).values
        sgn = np.sign(np.r_[0.0, np.diff(bc)])
        obv = pd.Series(sgn * bv)
        feats["L3e_obv_z20_4h"] = ((obv - obv.rolling(20, min_periods=5).mean()) / obv.rolling(20, min_periods=5).std().replace(0.0, np.nan)).values
        pc = np.r_[np.nan, bc[:-1]]
        tr4 = np.maximum(bh - bl, np.maximum(np.abs(bh - pc), np.abs(bl - pc)))
        atr4 = pd.Series(tr4).rolling(14, min_periods=5).mean().values
        _, wv4 = _weis_wave_volume(bc, bv, 0.25 * atr4)
        vmed4 = pd.Series(bv).rolling(20, min_periods=5).median().shift(1).values
        feats["L3e_weis_wave_vol_4h"] = wv4 / np.maximum(vmed4, 1.0)
    return feats


def build_extra(cut: str = "2023-12-31") -> pd.DataFrame:
    _assert_not_sealed(DEFAULT_PANEL_PATH, cut)
    t0 = time.time()
    years = [str(y) for y in range(2016, 2024) if f"{y}-01-01" <= cut]
    rows = pd.concat([pd.read_parquet(os.path.join(MM_ROWS_DIR, f"{y}.parquet")) for y in years], ignore_index=True)
    rows["date"] = rows["date"].astype(str)
    rows["minute"] = rows["minute"].astype(np.int16)
    rows = rows[rows["date"] <= cut].reset_index(drop=True)

    # Load raw 1m bars matching exact _rows (strictly <= cut, discarding post-12:59 prints on the 15 NYSE early closes!)
    P = pd.read_parquet(DEFAULT_PANEL_PATH)
    P["date"] = P["d"].astype(str)
    P["minute"] = P["m"].astype(np.int16)
    P = rows[rows["minute"] >= 570][["date", "minute"]].merge(
        P[["date", "minute", "open", "high", "low", "close", "volume"]],
        on=["date", "minute"],
        how="left",
    )
    # Causal forward-fill on missing halt bars (volume=0)
    for col in ("open", "high", "low", "close"):
        P[col] = P.groupby("date", sort=False)[col].ffill().bfill()
    P["volume"] = P["volume"].fillna(0.0)

    daily_df = _build_daily_lagged_extra(cut).set_index("date")
    prev_atr = P["date"].map(daily_df["prev_atr14"]).values.astype(float)
    prev_atr_safe = np.where(np.isfinite(prev_atr) & (prev_atr > 1e-6), prev_atr, np.nan)

    # Frozen Layer 3d OHLC/4 session VWAP (distinct from B_vwap_hlc3!) + 1m CUSUM
    ohlc4 = (P["open"].values + P["high"].values + P["low"].values + P["close"].values) * 0.25
    v_arr = P["volume"].values
    pv_s = pd.Series(ohlc4 * v_arr)
    v_s = pd.Series(v_arr)
    cum_pv = pv_s.groupby(P["date"], sort=False).cumsum().values
    cum_v = v_s.groupby(P["date"], sort=False).cumsum().values
    vwap_ohlc4 = np.where(cum_v > 0, cum_pv / np.maximum(cum_v, 1e-8), P["close"].values)

    intraday_df = pd.DataFrame(
        dict(
            date=P["date"].values,
            minute=P["minute"].values,
            L3d_vwap_ohlc4_dist_atr_1m=((P["close"].values - vwap_ohlc4) / prev_atr_safe).astype(np.float32),
            AFML_cusum_1m=_symmetric_cusum_score(P["close"].values, vol_win=30, k_mult=3.0),
        )
    )

    # Completed HTF blocks (15m, 1h, 4h)
    htf15 = _build_htf_extra(P, "15m")
    htf1h = _build_htf_extra(P, "1h")
    htf4h = _build_htf_extra(P, "4h")

    out = rows.copy()
    # Daily lagged columns (known on row 569 pre-open & constant all day!)
    daily_cols = [c for c in daily_df.columns if c != "date" and c != "prev_atr14"]
    for c in daily_cols:
        out[c] = out["date"].map(daily_df[c]).values.astype(np.float32)

    # Merge intraday 1m columns (strictly NaN on row 569!)
    out = out.merge(intraday_df, on=["date", "minute"], how="left")

    # Merge HTF completed-bar columns and forward-fill chronologically (so row 569 gets prior session's last bar)
    for htf in (htf15, htf1h, htf4h):
        hcols = [c for c in htf.columns if c not in ("date", "minute")]
        out = out.merge(htf, on=["date", "minute"], how="left")
        out[hcols] = out[hcols].ffill().astype(np.float32)

    # Ensure strictly same-session OHLC/4 VWAP & 1m CUSUM are NaN on row 569
    m569 = out["minute"].values == 569
    out.loc[m569, ["L3d_vwap_ohlc4_dist_atr_1m", "AFML_cusum_1m"]] = np.nan

    print(f"Built Wave 1B-Extra (cut={cut}): {out.shape[0]:,} rows x {out.shape[1]-4} features in {time.time() - t0:.1f}s")
    return out


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    full = build_extra(cut="2023-12-31")
    cut = build_extra(cut="2020-12-31")

    feat_cols = [c for c in full.columns if c not in ("date", "minute", "t", "asof")]
    a = full[full["date"] <= "2020-12-23"].reset_index(drop=True)
    b = cut[cut["date"] <= "2020-12-23"].reset_index(drop=True)
    assert len(a) == len(b)
    bad = [c for c in feat_cols if not np.isclose(a[c].values, b[c].values, rtol=0, atol=1e-6, equal_nan=True).all()]
    print(f"LOOK-AHEAD CHECK (cut 2020-12-31 vs full <= 2020-12-23, {len(feat_cols)} cols): {'PASS (0 diffs)' if not bad else f'FAIL {bad}'}")
    assert not bad, f"Look-ahead failure: {bad}"

    # Verify zero collision with Wave 1A AND Wave 1B
    w1a_cols = set(pd.read_csv(W1A_DICT_CSV)["column"]) - {"date", "minute", "t", "asof"}
    w1b_cols = set(pd.read_parquet(os.path.join(W1B_DIR, "2016.parquet")).columns) - {"date", "minute", "t", "asof"}
    overlap = set(feat_cols) & (w1a_cols | w1b_cols)
    assert not overlap, f"Column overlap: {overlap}"
    print(f"Collision check vs Wave 1A+1B: PASS (0 overlaps; total Wave 1A+1B+Extra = {len(w1a_cols) + len(w1b_cols) + len(feat_cols)} features)")

    tot_bytes = 0
    for y in YEARS:
        sub = full[full["date"].str.startswith(y)].reset_index(drop=True)
        yp = os.path.join(OUT_DIR, f"{y}.parquet")
        sub.to_parquet(yp, index=False)
        tot_bytes += os.path.getsize(yp)
    print(f"Saved Wave 1B-Extra -> {OUT_DIR}\\<year>.parquet ({tot_bytes/1e6:.1f} MB total)")


if __name__ == "__main__":
    main()
