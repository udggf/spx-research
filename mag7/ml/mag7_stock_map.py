"""Pre-registered Mag 7 Pure-Stock Predictability Map (PREREG_2026-11-19_mag7-stock-map.md).

Tests 7 native indicators across 15m, 30m, 60m, and D1 (next open -> next close) on all 7 Mag 7 stocks
(AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA), 2018-2021 Discovery -> 2022-2023 Validation (2024+ LOCKED).
Evaluates both Pooled Directional IC/Edge and Cross-Sectional Top-2 minus Bottom-2 Market-Neutral L-S.
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

MD = Path(r"D:\0dte\market_data\hf_gemini")
OUT_LOG = Path(r"D:\0dte\mag7\ml\mag7_stock_map.log")
SYMS = ("aapl", "amzn", "googl", "meta", "msft", "nvda", "tsla")
M0, NM = 570, 390
FEATS = ("ret_same_h", "since_open", "vwap_dist", "rsi6", "rsi14", "stoch_k", "ema50_dist")


def clustered_ic_t(x: np.ndarray, y: np.ndarray, clusters: np.ndarray) -> tuple[float, float]:
    m = np.isfinite(x) & np.isfinite(y)
    n = int(m.sum())
    if n < 30:
        return np.nan, np.nan
    rx = pd.Series(x[m]).rank().to_numpy(dtype=float, copy=True)
    ry = pd.Series(y[m]).rank().to_numpy(dtype=float, copy=True)
    sx, sy = rx.std(ddof=0), ry.std(ddof=0)
    if sx == 0 or sy == 0:
        return np.nan, np.nan
    prod = ((rx - rx.mean()) / sx) * ((ry - ry.mean()) / sy)
    ic = float(prod.mean())
    e = prod - ic
    _, inv = np.unique(clusters[m], return_inverse=True)
    G = int(inv.max()) + 1
    if G < 2:
        return ic, np.nan
    sums = np.bincount(inv, weights=e, minlength=G)
    se = math.sqrt(float(np.sum(sums ** 2)) * (G / (G - 1.0)) / (n ** 2))
    return ic, (ic / se if se > 0 else np.nan)


def clustered_mean_t(vals: np.ndarray, clusters: np.ndarray) -> tuple[float, float]:
    m = np.isfinite(vals)
    v = vals[m]
    c = clusters[m]
    n = len(v)
    if n < 5:
        return (float(v.mean()) if n else np.nan), np.nan
    mu = float(v.mean())
    e = v - mu
    _, inv = np.unique(c, return_inverse=True)
    G = int(inv.max()) + 1
    if G < 2:
        sd = float(v.std(ddof=1))
        return mu, (mu / (sd / math.sqrt(n)) if sd > 0 else np.nan)
    sums = np.bincount(inv, weights=e, minlength=G)
    se = math.sqrt(float(np.sum(sums ** 2)) * (G / (G - 1.0)) / (n ** 2))
    return mu, (mu / se if se > 0 else np.nan)


def wilder_rsi(close: pd.Series, period: int) -> pd.Series:
    ch = close.diff()
    up = ch.clip(lower=0.0)
    dn = -ch.clip(upper=0.0)
    rs = up.ewm(alpha=1.0 / period, adjust=False).mean() / dn.ewm(alpha=1.0 / period, adjust=False).mean().replace(0, np.nan)
    return 100.0 - 100.0 / (1.0 + rs)


def slow_stoch_k(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    l14 = low.rolling(14).min()
    h14 = high.rolling(14).max()
    rk = 100.0 * (close - l14) / (h14 - l14).replace(0, np.nan)
    return rk.rolling(3).mean()


def load_stock_panel(sym: str) -> dict[str, pd.DataFrame]:
    cutoff = pd.Timestamp("2024-01-01 05:00:00+00:00")
    t0 = pd.Timestamp("2017-10-01 04:00:00+00:00")
    p = MD / f"{sym}_stock_1m_pre20251103.parquet"
    s = pd.read_parquet(p, columns=["ts", "open", "high", "low", "close", "volume"], filters=[("ts", ">=", t0), ("ts", "<", cutoff)])
    et = s["ts"].dt.tz_convert("America/New_York")
    s["d"] = et.dt.strftime("%Y-%m-%d")
    s["m"] = (et.dt.hour * 60 + et.dt.minute).astype("int64")
    s = s[(s["m"] >= M0) & (s["m"] < M0 + NM) & (s["d"] >= "2017-10-01") & (s["d"] < "2024-01-01")].sort_values(["d", "m"]).reset_index(drop=True)
    assert s["d"].max() < "2024-01-01", f"Locked 2024+ leaked in {sym}"

    cnt = s.groupby("d").size()
    full = set(cnt[cnt >= 380].index)
    s = s[s["d"].isin(full)].copy()
    s["mfo"] = s["m"] - M0
    tp = (s["high"] + s["low"] + s["close"]) / 3.0
    s["vwap"] = (tp * s["volume"]).groupby(s["d"]).cumsum() / s["volume"].groupby(s["d"]).cumsum().replace(0, np.nan)

    # Minute open/close lookup per day for exact execution open(T) -> open(T+h)
    idx_d = sorted(full)
    cols_m = np.arange(M0, M0 + NM)
    O = s.drop_duplicates(["d", "m"], keep="last").pivot(index="d", columns="m", values="open").reindex(index=idx_d, columns=cols_m).ffill(axis=1)
    C = s.drop_duplicates(["d", "m"], keep="last").pivot(index="d", columns="m", values="close").reindex(index=idx_d, columns=cols_m).ffill(axis=1)
    day_open = O[M0]
    day_close = C[M0 + NM - 1]
    O_np = O.to_numpy(float)
    C_np = C.to_numpy(float)
    d_pos = {d: i for i, d in enumerate(idx_d)}

    out: dict[str, pd.DataFrame] = {}
    for tf in (15, 30, 60):
        s["bk"] = s["mfo"] // tf
        b = s.groupby(["d", "bk"], as_index=False).agg(
            o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), vw=("vwap", "last")
        )
        b["T"] = ((b["bk"] + 1) * tf + M0).astype("int64")
        b["ret_same_h"] = b["c"] / b["o"] - 1.0
        b["since_open"] = b["c"] / b["d"].map(day_open) - 1.0
        b["vwap_dist"] = b["c"] / b["vw"] - 1.0
        b["rsi6"] = wilder_rsi(b["c"], 6)
        b["rsi14"] = wilder_rsi(b["c"], 14)
        b["stoch_k"] = slow_stoch_k(b["h"], b["l"], b["c"])
        b["ema50_dist"] = b["c"] / b["c"].ewm(span=50, adjust=False).mean() - 1.0
        b["rv_prev"] = b["ret_same_h"].abs().rolling(10).mean()

        # Entry window: 10:00..15:00 ET (15m/30m), 10:30..14:30 ET (60m)
        t_lo = 630 if tf == 60 else 600
        t_hi = 870 if tf == 60 else 900
        sub = b[(b["T"] >= t_lo) & (b["T"] <= t_hi) & (b["d"] >= "2018-01-01")].copy()
        di = sub["d"].map(d_pos).to_numpy(int)
        ti = (sub["T"] - M0).to_numpy(int)
        ex_i = ti + tf
        p_ent = O_np[di, ti]
        p_ex = np.where(ex_i >= NM, C_np[di, NM - 1], O_np[di, np.minimum(ex_i, NM - 1)])
        sub["y"] = (p_ex / p_ent - 1.0) * 1e4
        sub["sym"] = sym.upper()
        out[f"{tf}m"] = sub[["d", "T", "sym", "y", "rv_prev"] + list(FEATS)].reset_index(drop=True)

    # D1: completed session features -> next session open(09:30) -> close(16:00)
    dly = s.groupby("d", as_index=False).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    dly = dly.sort_values("d").reset_index(drop=True)
    dly["ret_same_h"] = dly["c"] / dly["o"] - 1.0
    dly["since_open"] = dly["ret_same_h"]
    dly["vwap_dist"] = (dly["c"] - dly["l"]) / (dly["h"] - dly["l"]).replace(0, np.nan)  # IBS
    dly["rsi6"] = wilder_rsi(dly["c"], 6)
    dly["rsi14"] = wilder_rsi(dly["c"], 14)
    dly["stoch_k"] = slow_stoch_k(dly["h"], dly["l"], dly["c"])
    dly["ema50_dist"] = dly["c"] / dly["c"].ewm(span=50, adjust=False).mean() - 1.0
    dly["rv_prev"] = dly["ret_same_h"].abs().rolling(10).mean()
    dly["y"] = (dly["c"].shift(-1) / dly["o"].shift(-1) - 1.0) * 1e4
    dly["T"] = 960
    dly["sym"] = sym.upper()
    out["D1"] = dly[(dly["d"] >= "2018-01-01") & dly["y"].notna()][["d", "T", "sym", "y", "rv_prev"] + list(FEATS)].reset_index(drop=True)
    return out


def eval_cross_section(df: pd.DataFrame, feat: str, sgn: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Top-2 minus Bottom-2 equal-weight market-neutral L-S return (bp per leg average) at each (d, T)."""
    sub = df[["d", "T", "yr", "y", feat]].dropna()
    # Keep timestamps with all 7 (or >= 6) Mag 7 stocks present
    sub["rk"] = sub.groupby(["d", "T"])[feat].rank(method="first")
    sub["cnt"] = sub.groupby(["d", "T"])["rk"].transform("max")
    sub = sub[sub["cnt"] >= 6]
    top = sub[sub["rk"] >= sub["cnt"] - 1].groupby(["d", "T"])["y"].mean()
    bot = sub[sub["rk"] <= 2].groupby(["d", "T"])["y"].mean()
    ls = (sgn * 0.5 * (top - bot)).dropna().reset_index()
    return ls["y"].to_numpy(float), ls["d"].to_numpy(), ls["d"].str[:4].astype(int).to_numpy()


def main() -> None:
    t0 = time.time()
    panels: dict[str, list[pd.DataFrame]] = {h: [] for h in ("15m", "30m", "60m", "D1")}
    for sym in SYMS:
        p = load_stock_panel(sym)
        for h in panels:
            panels[h].append(p[h])

    lines = [
        "Mag 7 Pure-Stock Predictability Map (AAPL, AMZN, GOOGL, META, MSFT, NVDA, TSLA) | 2018-2021 Disc -> 2022-2023 Val (2024+ LOCKED).",
        "No options. All holds intra-session (15m/30m/60m open->open; D1 next_open->next_close): zero dividend/split distortion.",
        "Pass bar: Disc |t| >= 3.12, Val same-sign |t| >= 2.00, Val aligned edge >= +2.0 bp (t >= 2.00), both 2022 & 2023 > 0.",
        "",
    ]
    passed = []

    for h in ("15m", "30m", "60m", "D1"):
        G = pd.concat(panels[h], ignore_index=True)
        G["yr"] = G["d"].str[:4].astype(int)
        daily = (h == "D1")
        D = G[G["yr"] <= 2021]
        V = G[G["yr"] >= 2022]
        cl_d = D["d"].str[:7].to_numpy() if daily else D["d"].to_numpy()
        cl_v = V["d"].str[:7].to_numpy() if daily else V["d"].to_numpy()

        # Move size baseline check
        sz_ic, sz_t = clustered_ic_t(V["rv_prev"].to_numpy(float), np.abs(V["y"].to_numpy(float)), cl_v)
        lines.append(f"================ HORIZON: {h} (disc={len(D):,}, val={len(V):,} stock-slots | val move-size IC={sz_ic:+.3f}, t={sz_t:+.1f}) ================")
        lines.append(f"  {'indicator':<12s} | {'Dir IC_d (t)':>15s} | {'Dir IC_v (t)':>15s} | {'Dir Val edge (t)':>18s} | {'L-S Disc (t)':>15s} | {'L-S Val (t)':>15s} | {'L-S 22/23':>12s} | verdict")

        for feat in FEATS:
            xd, yd = D[feat].to_numpy(float), D["y"].to_numpy(float)
            xv, yv = V[feat].to_numpy(float), V["y"].to_numpy(float)
            ic_d, t_ic_d = clustered_ic_t(xd, yd, cl_d)
            ic_v, t_ic_v = clustered_ic_t(xv, yv, cl_v)
            sgn_d = 1.0 if ic_d >= 0 else -1.0

            # Directional traded edge on Validation aligned with Discovery sign (using Discovery median center)
            med_d = float(np.nanmedian(xd))
            trd_v = sgn_d * np.sign(xv - med_d) * yv
            e_dir_v, t_dir_v = clustered_mean_t(trd_v, cl_v)
            d22 = float(np.nanmean(trd_v[V["yr"].to_numpy() == 2022]))
            d23 = float(np.nanmean(trd_v[V["yr"].to_numpy() == 2023]))

            # Cross-sectional Top 2 - Bottom 2 L-S (direction aligned to Discovery L-S sign)
            ls_d_raw, ls_d_days, _ = eval_cross_section(D, feat, 1.0)
            cl_ls_d = np.array([x[:7] for x in ls_d_days]) if daily else ls_d_days
            m_ls_d_raw, t_ls_d_raw = clustered_mean_t(ls_d_raw, cl_ls_d)
            sgn_ls = 1.0 if m_ls_d_raw >= 0 else -1.0
            m_ls_d, t_ls_d = sgn_ls * m_ls_d_raw, sgn_ls * t_ls_d_raw

            ls_v, ls_v_days, ls_v_yrs = eval_cross_section(V, feat, sgn_ls)
            cl_ls_v = np.array([x[:7] for x in ls_v_days]) if daily else ls_v_days
            m_ls_v, t_ls_v = clustered_mean_t(ls_v, cl_ls_v)
            ls22 = float(np.nanmean(ls_v[ls_v_yrs == 2022]))
            ls23 = float(np.nanmean(ls_v[ls_v_yrs == 2023]))

            dir_pass = (abs(t_ic_d) >= 3.12) and (ic_d * ic_v > 0) and (abs(t_ic_v) >= 2.00) and (e_dir_v >= 2.0) and (t_dir_v >= 2.00) and (d22 > 0) and (d23 > 0)
            ls_pass = (t_ls_d >= 3.12) and (m_ls_v >= 2.0) and (t_ls_v >= 2.00) and (ls22 > 0) and (ls23 > 0)
            verdict = "PASS(DIR)" if dir_pass else ("PASS(L-S)" if ls_pass else "FAIL")
            if dir_pass and ls_pass:
                verdict = "PASS(BOTH)"
            if dir_pass or ls_pass:
                passed.append(f"{h}_{feat}_{verdict}")

            lines.append(
                f"  {feat:<12s} | {ic_d:+.4f} ({t_ic_d:+5.1f}) | {ic_v:+.4f} ({t_ic_v:+5.1f}) | "
                f"{e_dir_v:+6.2f}bp ({t_dir_v:+5.1f}) | {m_ls_d:+6.2f}bp ({t_ls_d:+4.1f}) | {m_ls_v:+6.2f}bp ({t_ls_v:+4.1f}) | "
                f"{ls22:+5.1f}/{ls23:+5.1f} | {verdict}"
            )
        lines.append("")

    lines += [f"OVERALL PASSED: {passed if passed else 'none (0 of 28)'}", f"Total runtime: {time.time()-t0:.1f}s"]
    txt = "\n".join(lines)
    print(txt)
    OUT_LOG.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
