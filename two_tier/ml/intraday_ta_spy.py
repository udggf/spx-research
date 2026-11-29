"""Pre-registered Intraday Technical Indicator Audit directly on SPY (PREREG_2026-11-19_intraday-ta-spy.md).

Tests T1..T8 on 15m and 1h regular-session SPY bars (2018-2021 discovery, 2022-2023 validation; 2016-2017 warm-up).
2024+ stays locked. Pure SPY price (no options), zero same-bar lookahead, day-clustered SEs.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT_LOG = HERE / "intraday_ta_spy.log"
SPY_PATH = HERE / "spy_stock_to2023.parquet"
VIX_PATH = HERE.parent.parent / "market_data" / "hf_gemini" / "cboe_vix_daily_pre20251103.csv"

COST_MES_BP = 2.0   # 0.25 pt/side + $1.24 RT at ES ~4,000-5,000
COST_SPY_BP = 0.5   # ~1c in/out on SPY ~$400 ETF shares


def cluster_mean_t(df: pd.DataFrame, col: str = "gross_bp") -> tuple[float, float]:
    """Mean and Liang-Zeger day-clustered t-stat."""
    y = df[col].to_numpy(float)
    n = len(y)
    if n < 3:
        return (float(np.mean(y)) if n else np.nan), np.nan
    mu = float(np.mean(y))
    e = y - mu
    days = df["d"].to_numpy()
    _, inv = np.unique(days, return_inverse=True)
    G = int(inv.max()) + 1
    if G < 2:
        sd = float(np.std(y, ddof=1))
        return mu, (mu / (sd / math.sqrt(n)) if sd > 0 else np.nan)
    sums = np.bincount(inv, weights=e, minlength=G)
    var_mu = float(np.sum(sums ** 2)) * (G / (G - 1.0)) * ((n - 1.0) / max(n - 1.0, 1.0)) / (n ** 2)
    # exact HC-cluster finite-sample factor: (G/(G-1)) * ((n-1)/(n-1)) = G/(G-1) for intercept-only
    se = math.sqrt(var_mu)
    return mu, (mu / se if se > 0 else np.nan)


def prepare_data() -> tuple[dict[str, dict[int, tuple[float, float, float, float]]], pd.DataFrame, pd.DataFrame, dict[str, float]]:
    s = pd.read_parquet(SPY_PATH, columns=["ts", "open", "high", "low", "close", "volume"])
    s["et"] = s["ts"].dt.tz_convert("America/New_York")
    s = s[s["et"] < "2024-01-01"].copy()
    s["d"] = s["et"].dt.strftime("%Y-%m-%d")
    s["m"] = s["et"].dt.hour * 60 + s["et"].dt.minute
    s = s[(s["m"] >= 570) & (s["m"] < 960)].sort_values(["d", "m"]).reset_index(drop=True)
    assert s["d"].max() < "2024-01-01"

    full = set(s.groupby("d").size()[lambda x: x >= 380].index)
    s = s[s["d"].isin(full)].copy()
    s["mfo"] = s["m"] - 570
    s["tp"] = (s["high"] + s["low"] + s["close"]) / 3.0
    s["tpv"] = s["tp"] * s["volume"]
    s["vwap"] = s.groupby("d")["tpv"].cumsum() / s.groupby("d")["volume"].cumsum().replace(0, np.nan)

    min_ohlc: dict[str, dict[int, tuple[float, float, float, float]]] = {}
    for d, g in s.groupby("d", sort=False):
        min_ohlc[d] = dict(zip(g["m"].to_numpy(int), zip(g["open"].to_numpy(float), g["high"].to_numpy(float), g["low"].to_numpy(float), g["close"].to_numpy(float))))

    bars = {}
    for tf in (15, 60):
        s["bk"] = s["mfo"] // tf
        b = s.groupby(["d", "bk"], as_index=False).agg(
            start_m=("m", "first"), o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), vw=("vwap", "last")
        )
        b["end_m"] = (b["bk"] + 1) * tf + 570
        b["yr"] = b["d"].str[:4].astype(int)
        ch = b["c"].diff()
        up = ch.clip(lower=0.0)
        dn = -ch.clip(upper=0.0)
        rs = up.ewm(alpha=1.0 / 14.0, adjust=False).mean() / dn.ewm(alpha=1.0 / 14.0, adjust=False).mean().replace(0, np.nan)
        b["rsi14"] = 100.0 - 100.0 / (1.0 + rs)
        l14 = b["l"].rolling(14).min()
        h14 = b["h"].rolling(14).max()
        rk = 100.0 * (b["c"] - l14) / (h14 - l14).replace(0, np.nan)
        b["k"] = rk.rolling(3).mean()
        b["d_st"] = b["k"].rolling(3).mean()
        b["ema50"] = b["c"].ewm(span=50, adjust=False).mean()
        b["k_prev"] = b["k"].shift(1)
        b["d_prev"] = b["d_st"].shift(1)
        bars[tf] = b[b["yr"] >= 2018].reset_index(drop=True)

    v = pd.read_csv(VIX_PATH)
    v["d"] = pd.to_datetime(v["DATE"]).dt.strftime("%Y-%m-%d")
    v = v[v["d"] < "2024-01-01"].sort_values("d").reset_index(drop=True)
    v["vix_prev"] = v["CLOSE"].astype(float).shift(1)
    vix_prev_map = v.set_index("d")["vix_prev"].to_dict()
    return min_ohlc, bars[15], bars[60], vix_prev_map


def check_stop_1m(m_dict: dict[int, tuple[float, float, float, float]], m_lo: int, m_hi_excl: int, side: int, entry_px: float, stop_pct: float = 0.005) -> tuple[int, float] | None:
    stop_px = entry_px * (1.0 - stop_pct) if side == 1 else entry_px * (1.0 + stop_pct)
    for m in range(m_lo, m_hi_excl):
        bar = m_dict.get(m)
        if bar is None:
            continue
        op, hi, lo, _ = bar
        if side == 1 and lo <= stop_px:
            return m, min(op, stop_px)
        if side == -1 and hi >= stop_px:
            return m, max(op, stop_px)
    return None


def open_px_at(m_dict: dict[int, tuple[float, float, float, float]], m: int) -> float | None:
    if m in m_dict:
        return m_dict[m][0]
    for off in (1, 2, -1):
        if (m + off) in m_dict:
            return m_dict[m + off][0]
    return None


def run_rule(
    b: pd.DataFrame,
    min_ohlc: dict[str, dict[int, tuple[float, float, float, float]]],
    vix_prev_map: dict[str, float],
    sig_fn,
    dynamic_exit_fn=None,
    fixed_min: int = 60,
    use_stop: bool = False,
) -> pd.DataFrame:
    trades = []
    for d, g in b.groupby("d", sort=False):
        m_dict = min_ohlc[d]
        vprev = vix_prev_map.get(d, np.nan)
        yr = int(d[:4])
        rows = g.to_dict("records")
        pos = 0
        entry_m = -1
        entry_px = np.nan
        last_m_checked = -1

        for r in rows:
            end_m = int(r["end_m"])
            if pos != 0:
                # 1) check 1-min bracket stop across [max(entry_m, last_m_checked) .. min(end_m, 955))
                if use_stop:
                    hi_stop = min(end_m, 955)
                    st = check_stop_1m(m_dict, max(entry_m, last_m_checked), hi_stop, pos, entry_px)
                    if st is not None:
                        _, ex_px = st
                        trades.append(dict(d=d, yr=yr, side=pos, entry_m=entry_m, exit_m=st[0], exit_why="STOP",
                                           gross_bp=pos * (ex_px / entry_px - 1.0) * 1e4, vix_prev=vprev))
                        pos = 0
                last_m_checked = min(end_m, 955)

                # 2) flatten at 15:55 ET if reached or exceeded
                if pos != 0 and end_m >= 955:
                    ex_px = open_px_at(m_dict, 955)
                    if ex_px is not None:
                        trades.append(dict(d=d, yr=yr, side=pos, entry_m=entry_m, exit_m=955, exit_why="EOD",
                                           gross_bp=pos * (ex_px / entry_px - 1.0) * 1e4, vix_prev=vprev))
                    pos = 0

                # 3) fixed time exit or dynamic indicator exit on completed bar ending end_m
                if pos != 0:
                    do_exit = False
                    why = ""
                    if dynamic_exit_fn is None:
                        if end_m - entry_m >= fixed_min:
                            do_exit, why = True, "TIME"
                    else:
                        if dynamic_exit_fn(pos, r):
                            do_exit, why = True, "DYN"
                    if do_exit:
                        ex_px = open_px_at(m_dict, end_m)
                        if ex_px is not None:
                            trades.append(dict(d=d, yr=yr, side=pos, entry_m=entry_m, exit_m=end_m, exit_why=why,
                                               gross_bp=pos * (ex_px / entry_px - 1.0) * 1e4, vix_prev=vprev))
                        pos = 0

            if end_m >= 955:
                break

            if pos == 0 and 600 <= end_m <= 900:
                sd = sig_fn(r)
                if sd != 0:
                    ep = open_px_at(m_dict, end_m)
                    if ep is not None:
                        pos = sd
                        entry_m = end_m
                        entry_px = ep
                        last_m_checked = end_m

        if pos != 0:
            ex_px = open_px_at(m_dict, 955)
            if ex_px is not None:
                trades.append(dict(d=d, yr=yr, side=pos, entry_m=entry_m, exit_m=955, exit_why="EOD",
                                   gross_bp=pos * (ex_px / entry_px - 1.0) * 1e4, vix_prev=vprev))
    return pd.DataFrame(trades)


def summarize(tid: str, label: str, tr: pd.DataFrame) -> tuple[bool, list[str]]:
    disc = tr[tr["yr"] <= 2021]
    val = tr[tr["yr"] >= 2022]
    h1 = tr[tr["yr"] <= 2020]
    h2 = tr[tr["yr"] >= 2021]

    md, td = cluster_mean_t(disc)
    mv, tv = cluster_mean_t(val)
    mh1, _ = cluster_mean_t(h1)
    mh2, _ = cluster_mean_t(h2)
    yrs = {y: cluster_mean_t(tr[tr["yr"] == y])[0] for y in range(2018, 2024)}
    npos = sum(1 for v in yrs.values() if v == v and v > 0)

    c1 = md > 0 and td >= 2.75
    c2 = mv > 0 and tv >= 1.50
    c3 = mh1 > 0 and mh2 > 0 and npos >= 4
    c4 = (mv - COST_MES_BP) > 0.0
    ok = bool(c1 and c2 and c3 and c4)

    # Diagnostic breakdowns (reported beside, never second pass/fail)
    vhi = val[val["vix_prev"] >= 14.0]
    vlo = val[val["vix_prev"] < 14.0]
    lg = tr[tr["side"] == 1]
    sh = tr[tr["side"] == -1]
    ex_str = tr["exit_why"].value_counts().to_dict()

    lines = [
        f"=== {tid}: {label} ===",
        f"  DISC (2018-21): n={len(disc):4d} ({disc['d'].nunique():4d}d) | gross={md:+5.2f}bp (t={td:+5.2f}) | win={(disc['gross_bp']>0).mean()*100:4.1f}% | net_MES={md-COST_MES_BP:+5.2f}bp",
        f"  VAL  (2022-23): n={len(val):4d} ({val['d'].nunique():4d}d) | gross={mv:+5.2f}bp (t={tv:+5.2f}) | win={(val['gross_bp']>0).mean()*100:4.1f}% | net_MES={mv-COST_MES_BP:+5.2f}bp | net_SPY={mv-COST_SPY_BP:+5.2f}bp",
        f"  HALVES 18-20 / 21-23: {mh1:+5.2f}bp / {mh2:+5.2f}bp | YEARS +: {npos}/6 -> " + "; ".join(f"{y} {v:+.1f}" for y, v in yrs.items()),
        f"  BESIDE: long n={len(lg)} {lg['gross_bp'].mean():+.2f}bp | short n={len(sh)} {sh['gross_bp'].mean():+.2f}bp | val VIX>=14 n={len(vhi)} {vhi['gross_bp'].mean():+.2f}bp, VIX<14 n={len(vlo)} {vlo['gross_bp'].mean() if len(vlo) else np.nan:+.2f}bp | exits={ex_str}",
        f"  CHECKS [disc t>=2.75: {c1}, val t>=1.5: {c2}, halves&4/6yr: {c3}, val_net>0: {c4}] -> {'PASS' if ok else 'FAIL'}",
    ]
    return ok, lines


def main() -> None:
    min_ohlc, b15, b60, vix_prev_map = prepare_data()

    def sig_rsi(r):
        return 1 if r["rsi14"] < 30.0 else (-1 if r["rsi14"] > 70.0 else 0)

    def sig_stoch_cross(r):
        if np.isnan(r["k_prev"]) or np.isnan(r["d_prev"]):
            return 0
        if r["k"] > r["d_st"] and r["k_prev"] <= r["d_prev"] and r["k"] < 20.0:
            return 1
        if r["k"] < r["d_st"] and r["k_prev"] >= r["d_prev"] and r["k"] > 80.0:
            return -1
        return 0

    def sig_ema_stoch(r):
        if np.isnan(r["k"]) or np.isnan(r["ema50"]):
            return 0
        if r["c"] > r["ema50"] and r["k"] < 30.0:
            return 1
        if r["c"] < r["ema50"] and r["k"] > 70.0:
            return -1
        return 0

    def sig_vwap_mom(r):
        if np.isnan(r["rsi14"]) or np.isnan(r["vw"]):
            return 0
        if r["c"] > r["vw"] and r["rsi14"] > 60.0:
            return 1
        if r["c"] < r["vw"] and r["rsi14"] < 40.0:
            return -1
        return 0

    ex_vwap_rev = lambda pos, r: (pos == 1 and r["c"] >= r["vw"]) or (pos == -1 and r["c"] <= r["vw"])
    ex_k50 = lambda pos, r: (pos == 1 and r["k"] >= 50.0) or (pos == -1 and r["k"] <= 50.0)
    ex_vwap_mom = lambda pos, r: (pos == 1 and r["c"] < r["vw"]) or (pos == -1 and r["c"] > r["vw"])

    tests = [
        ("T1", "15m RSI(14) <30/>70 -> Fixed 60m hold", b15, sig_rsi, None, 60, False),
        ("T2", "15m RSI(14) <30/>70 -> Dynamic VWAP cross / 0.5% stop", b15, sig_rsi, ex_vwap_rev, 60, True),
        ("T3", "15m Slow Stoch(14,3,3) Cross <20/>80 -> Fixed 60m hold", b15, sig_stoch_cross, None, 60, False),
        ("T4", "15m Slow Stoch(14,3,3) Cross <20/>80 -> Dynamic K=50 / 0.5% stop", b15, sig_stoch_cross, ex_k50, 60, True),
        ("T5", "15m EMA(50) Trend + Stoch <30/>70 -> Fixed 60m hold", b15, sig_ema_stoch, None, 60, False),
        ("T6", "15m VWAP + RSI(>60/<40) Mom -> Dynamic VWAP stop / 0.5% stop", b15, sig_vwap_mom, ex_vwap_mom, 60, True),
        ("T7", "60m RSI(14) <30/>70 -> Fixed 60m hold", b60, sig_rsi, None, 60, False),
        ("T8", "60m VWAP + RSI(>60/<40) Mom -> Dynamic VWAP stop / 0.5% stop", b60, sig_vwap_mom, ex_vwap_mom, 60, True),
    ]

    passed = []
    out = ["Intraday TA Directly on SPY (2018-2021 Discovery, 2022-2023 Validation; 2024+ locked). Day-clustered t."]
    for tid, label, df_b, sfn, efn, fm, us in tests:
        tr = run_rule(df_b, min_ohlc, vix_prev_map, sfn, efn, fm, us)
        ok, lines = summarize(tid, label, tr)
        if ok:
            passed.append(tid)
        out += lines
    out.append(f"\nOVERALL PASSED: {passed if passed else 'none (0 of 8)'}")
    txt = "\n".join(out)
    print(txt)
    OUT_LOG.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
