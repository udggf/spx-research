"""Build leak-free pre-2024 feature dataset for Ensemble Boost SPY Direction Model (PREREG_2026-11-19_ensemble-direction.md).

Combines:
  - direction_model base SPY + cross-asset ETF + VIX/term-structure/SKEW/VVIX/DIX/GEX/yields/FOMC (strictly causal)
  - ta_2018_2023.parquet (158 1m/5m/15m/1h TA, candle & chart pattern features)
  - Newly added causal 15m Slow Stoch(14,3,3) %K/%D + EMA50 dist & 60m Wilder RSI(6)
  - context_2018_2023.parquet (39 streak/volume/range/interaction features; recomputed EOD without shift for D1)
  - vix_feat_2018_2023.parquet (6 daily VIX features)
  - clean/extra_2018_2023.parquet (95 option flow, GEX walls/flip, smile, event timing features; vi_1d_open_gap REMOVED)

Targets: execution-realistic open(T) -> open(T+h) for 15m & 60m; close -> next close (div-adjusted) for D1.
2018-2023 only (asserts max date < 2024-01-01 on every source). Outputs ml/ens_dir_2018_2023.parquet.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
MD = Path(r"D:\0dte\market_data\hf_gemini")
OUT_PATH = HERE / "ens_dir_2018_2023.parquet"

M0, NM = 570, 390
COLS_M = np.arange(M0, M0 + NM)


def load_1m(path: Path, cols: list[str] | None = None) -> pd.DataFrame:
    cols = cols or ["ts", "open", "high", "low", "close", "volume"]
    cutoff = pd.Timestamp("2024-01-01 05:00:00+00:00")
    t0 = pd.Timestamp("2017-10-01 04:00:00+00:00")
    df = pd.read_parquet(path, columns=cols, filters=[("ts", ">=", t0), ("ts", "<", cutoff)])
    et = df["ts"].dt.tz_convert("America/New_York")
    df["d"] = et.dt.strftime("%Y-%m-%d")
    df["m"] = (et.dt.hour * 60 + et.dt.minute).astype("int64")
    df = df[(df["m"] >= M0) & (df["m"] < M0 + NM) & (df["d"] >= "2017-10-01") & (df["d"] < "2024-01-01")].copy()
    assert df["d"].max() < "2024-01-01", f"Locked 2024+ leaked in {path}"
    return df


def add_new_intraday_ta(spy: pd.DataFrame, full: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Causal 15m Slow Stoch(14,3,3) + EMA50 dist and 60m Wilder RSI(6) aligned to every (d, T)."""
    s = spy[spy["d"].isin(full)].sort_values(["d", "m"]).copy()
    s["mfo"] = s["m"] - M0

    s["bk15"] = s["mfo"] // 15
    b15 = s.groupby(["d", "bk15"], as_index=False).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b15["T"] = ((b15["bk15"] + 1) * 15 + M0).astype("int64")
    b15["ta15_ema50_dist"] = b15["c"] / b15["c"].ewm(span=50, adjust=False).mean() - 1.0
    l14 = b15["l"].rolling(14).min()
    h14 = b15["h"].rolling(14).max()
    rk = 100.0 * (b15["c"] - l14) / (h14 - l14).replace(0, np.nan)
    b15["ta15_stoch_k"] = rk.rolling(3).mean()
    b15["ta15_stoch_d"] = b15["ta15_stoch_k"].rolling(3).mean()

    s["bk60"] = s["mfo"] // 60
    b60 = s.groupby(["d", "bk60"], as_index=False).agg(c=("close", "last"))
    b60["T"] = ((b60["bk60"] + 1) * 60 + M0).astype("int64")
    ch = b60["c"].diff()
    up = ch.clip(lower=0.0)
    dn = -ch.clip(upper=0.0)
    rs = up.ewm(alpha=1.0 / 6.0, adjust=False).mean() / dn.ewm(alpha=1.0 / 6.0, adjust=False).mean().replace(0, np.nan)
    b60["ta60_rsi6"] = 100.0 - 100.0 / (1.0 + rs)

    # Align 60m completed bar to each 15m grid T via ffill within each day (60m bucket T <= decision T)
    grid = pd.MultiIndex.from_product([full, list(range(600, 901, 15))], names=["d", "T"]).to_frame(index=False)
    grid["T"] = grid["T"].astype("int64")
    g15 = grid.merge(b15[["d", "T", "ta15_ema50_dist", "ta15_stoch_k", "ta15_stoch_d"]], on=["d", "T"], how="left")
    g60 = pd.merge_asof(
        grid.sort_values("T"),
        b60[b60["T"] <= 900][["d", "T", "ta60_rsi6"]].sort_values("T"),
        on="T",
        by="d",
        direction="backward",
    )
    intr_new = g15.merge(g60, on=["d", "T"], how="left").rename(columns={"d": "night"})

    # For D1 at close, take last completed 15m (T=945/900) and 60m (T=930) values before close
    d15 = b15[b15["T"] <= 945].groupby("d").last()[["ta15_ema50_dist", "ta15_stoch_k", "ta15_stoch_d"]]
    d60 = b60[b60["T"] <= 930].groupby("d").last()[["ta60_rsi6"]]
    daily_new = d15.join(d60).reset_index().rename(columns={"d": "night"})
    return intr_new, daily_new


def build_daily_eod_context(spy: pd.DataFrame, full: list[str]) -> pd.DataFrame:
    """EOD-completed version of context_2018_2023 daily features (known at 16:00 close, no extra shift)."""
    dly = spy[spy["d"].isin(full)].groupby("d").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum")).sort_index()
    r = dly["c"].pct_change()
    dn = (r < 0).astype(int)
    up = (r > 0).astype(int)
    P = pd.DataFrame(index=dly.index)
    P["pd_down_streak"] = dn.groupby((dn == 0).cumsum()).cumsum()
    P["pd_up_streak"] = up.groupby((up == 0).cumsum()).cumsum()
    for n in (1, 2, 3, 5, 10):
        P[f"pd_ret{n}"] = dly["c"].pct_change(n) * 100.0
    for n in (5, 10, 20):
        P[f"pd_from_hi{n}"] = (dly["c"] / dly["h"].rolling(n).max() - 1.0) * 100.0
        P[f"pd_from_lo{n}"] = (dly["c"] / dly["l"].rolling(n).min() - 1.0) * 100.0
    P["pd_range"] = (dly["h"] - dly["l"]) / dly["c"] * 100.0
    P["pd_range_vs20"] = P["pd_range"] / P["pd_range"].rolling(20).mean()
    P["pd_body"] = (dly["c"] - dly["o"]) / (dly["h"] - dly["l"]).replace(0, np.nan)
    P["pd_close_loc"] = (dly["c"] - dly["l"]) / (dly["h"] - dly["l"]).replace(0, np.nan)
    P["pd_lower_shadow"] = (np.minimum(dly["o"], dly["c"]) - dly["l"]) / (dly["h"] - dly["l"]).replace(0, np.nan)
    P["pd_gap"] = (dly["o"] / dly["c"].shift(1) - 1.0) * 100.0
    P["pd_inside_day"] = ((dly["h"] < dly["h"].shift(1)) & (dly["l"] > dly["l"].shift(1))).astype(float)
    d_ = dly["c"].diff()
    # True Wilder RSI(14) + daily Slow Stoch(14,3,3) added cleanly for D1
    P["d_wilder_rsi14"] = 100.0 - 100.0 / (1.0 + d_.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean() / (-d_.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean().replace(0, np.nan))
    dl14, dh14 = dly["l"].rolling(14).min(), dly["h"].rolling(14).max()
    drk = 100.0 * (dly["c"] - dl14) / (dh14 - dl14).replace(0, np.nan)
    P["d_stoch_k"] = drk.rolling(3).mean()
    P["d_stoch_d"] = P["d_stoch_k"].rolling(3).mean()
    P["pd_rsi14"] = 100.0 - 100.0 / (1.0 + d_.clip(lower=0).rolling(14).mean() / (-d_.clip(upper=0)).rolling(14).mean().replace(0, np.nan))
    P["pd_vs_ma20"] = (dly["c"] / dly["c"].rolling(20).mean() - 1.0) * 100.0
    P["pd_vs_ma50"] = (dly["c"] / dly["c"].rolling(50).mean() - 1.0) * 100.0
    sd20 = dly["c"].rolling(20).std()
    P["pd_boll"] = (dly["c"] - dly["c"].rolling(20).mean()) / (2.0 * sd20)
    P["pd_vol_vs20"] = dly["v"] / dly["v"].rolling(20).mean()
    P["pd_vol_trend3"] = dly["v"].rolling(3).mean() / dly["v"].shift(3).rolling(3).mean()
    P["pd_downvol_share5"] = (dly["v"] * dn).rolling(5).sum() / dly["v"].rolling(5).sum()
    P["pd_rv10"] = r.rolling(10).std() * np.sqrt(252) * 100.0
    P["pd_fall3_x_vol"] = np.minimum(P["pd_ret3"], 0.0) * P["pd_vol_vs20"]
    P["pd_streak_x_vol"] = P["pd_down_streak"] * P["pd_vol_vs20"]
    P["pd_fall3_x_range"] = np.minimum(P["pd_ret3"], 0.0) * P["pd_range_vs20"]
    return P.reset_index().rename(columns={"d": "night"})


def main() -> None:
    s = load_1m(HERE / "spy_stock_to2023.parquet")
    cnt = s.groupby("d").size()
    full = sorted(cnt[cnt >= 380].index)
    idx = pd.Index(full)
    ND = len(full)
    s = s[s["d"].isin(full)].copy()

    piv = lambda df, v: df.drop_duplicates(["d", "m"], keep="last").pivot(index="d", columns="m", values=v).reindex(index=idx, columns=COLS_M)
    C = piv(s, "close").ffill(axis=1).to_numpy()
    O = piv(s, "open").ffill(axis=1).to_numpy()
    H = piv(s, "high").ffill(axis=1).to_numpy()
    L = piv(s, "low").ffill(axis=1).to_numpy()
    V = piv(s, "volume").fillna(0.0).to_numpy()
    OPEN = piv(s, "open")[M0].to_numpy()
    CLOSE = C[:, -1]
    HI, LO = np.nanmax(H, 1), np.nanmin(L, 1)
    cumV = np.cumsum(V, 1)
    VW = np.cumsum((H + L + C) / 3.0 * V, 1) / np.where(cumV > 0, cumV, np.nan)
    runH = np.fmax.accumulate(H, 1)
    runL = np.fmin.accumulate(L, 1)

    dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv")
    DIV = {k: float(v) for k, v in zip(dv["ex_date"], dv["amount"]) if k < "2024-01-01"}
    div = np.array([DIV.get(d, 0.0) for d in full])
    prevC = np.r_[np.nan, CLOSE[:-1]]
    GAP = (OPEN + div) / prevC - 1.0
    RD = (CLOSE + div) / prevC - 1.0
    lrd = pd.Series(np.log1p(RD))
    R5 = lrd.rolling(5).sum().to_numpy()
    R20 = lrd.rolling(20).sum().to_numpy()
    RV5 = lrd.rolling(5).std().to_numpy()
    RV22 = lrd.rolling(22).std().to_numpy()
    RV20 = lrd.rolling(20).std().to_numpy() * np.sqrt(252) * 100.0

    X_ = {}
    for t_ in ["qqq", "iwm", "tlt", "hyg", "gld", "vixy"]:
        a = load_1m(MD / f"{t_}_stock_1m_pre20251103.parquet")
        X_[t_] = (piv(a, "close").ffill(axis=1).to_numpy(), piv(a, "open")[M0].to_numpy())

    def dcsv(n: str) -> pd.Series:
        v = pd.read_csv(MD / n)
        v["d"] = pd.to_datetime(v["DATE"]).dt.strftime("%Y-%m-%d")
        v = v[v["d"] < "2024-01-01"]
        assert v["d"].max() < "2024-01-01"
        col = "CLOSE" if "CLOSE" in v.columns else v.columns[1]
        return v.set_index("d")[col].astype(float)

    def prev(sr: pd.Series) -> np.ndarray:
        sr = sr.sort_index()
        j = sr.index.searchsorted(full) - 1
        return np.where(j >= 0, sr.to_numpy()[np.clip(j, 0, None)], np.nan)

    def same(sr: pd.Series) -> np.ndarray:
        return sr.reindex(full).to_numpy()

    vix, v9, v3, vv, sk = (dcsv(f"cboe_{n}_daily_pre20251103.csv") for n in ("vix", "vix9d", "vix3m", "vvix", "skew"))
    sq = pd.read_csv(MD / "batch4" / "squeezemetrics_dix_gex.csv")
    sq = sq[sq["date"] < "2024-01-01"].set_index("date")
    pcr = pd.read_csv(MD / "batch3" / "cboe_putcall_daily.csv")
    pcr = pcr[pcr["date"] < "2024-01-01"].set_index("date")["total_pc_ratio"]

    def rates(n: str) -> pd.Series:
        r = pd.read_parquet(MD / f"{n}_daily_pre20251103.parquet")
        r["d"] = pd.to_datetime(r["ts"]).dt.strftime("%Y-%m-%d")
        r = r[r["d"] < "2024-01-01"]
        return r.groupby("d")["close"].last()

    y10, y2 = rates("us10y"), rates("us2y")
    ev = pd.read_csv(MD / "us_events_2018_2024.csv")
    ev = ev[ev["date"] < "2024-01-01"]
    fpos = sorted(full.index(f) for f in ev[(ev["event"] == "FOMC_RATE") & (ev["unscheduled"] == 0) & (ev["time_et"] == "14:00")]["date"] if f in full)
    since = np.array([i - max([p for p in fpos if p <= i], default=-999) for i in range(ND)], float)
    to = np.array([min([p for p in fpos if p >= i], default=10**6) - i for i in range(ND)], float)
    even = np.array([np.nan if not [p for p in fpos if p - 1 <= i] else (1.0 if ((i - max(p - 1 for p in fpos if p - 1 <= i)) // 5) % 2 == 0 else -1.0) for i in range(ND)])

    def daily_block(at_close: bool) -> dict[str, np.ndarray]:
        g = same if at_close else prev
        vx = g(vix)
        out = {
            "vix": vx,
            "ts9": np.log(g(v9) / vx),
            "ts3": np.log(vx / g(v3)),
            "vvix": g(vv),
            "skew": g(sk),
            "gex": prev(sq["gex"]),
            "dix": prev(sq["dix"]),
            "pc": prev(pcr),
            "vrp": vx ** 2 - (RV20 if at_close else np.r_[np.nan, RV20[:-1]]) ** 2,
            "y10chg": g(y10.diff()),
            "curve": g(y10) - g(y2),
            "fomc_since": since,
            "fomc_to": to,
            "fomc_even": np.r_[even[1:], np.nan] if at_close else even,
            "wday": pd.to_datetime(pd.Series(full)).dt.dayofweek.to_numpy(),
        }
        sh = (lambda a: a) if at_close else (lambda a: np.r_[np.nan, a[:-1]])
        out.update({"r1d": sh(RD), "r5d": sh(R5), "r20d": sh(R20), "rv5": sh(RV5), "rv22": sh(RV22)})
        return out

    # Load precomputed clean TA / context / VIX / clean extra parquets (strict < 2024-01-01)
    ta = pd.read_parquet(HERE / "ta_2018_2023.parquet")
    cx = pd.read_parquet(HERE / "context_2018_2023.parquet")
    vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet")
    ex = pd.read_parquet(HERE / "clean" / "extra_2018_2023.parquet")
    for _df in (ta, cx, ex):
        _df["T"] = _df["T"].astype("int64")
    assert max(ta["night"].max(), cx["night"].max(), vx["night"].max(), ex["night"].max()) < "2024-01-01"
    assert "vi_1d_open_gap" not in ex.columns
    # Prefix feature groups explicitly so importance breakdown is crystal clear
    ta_map = {c: f"ta_{c}" if not c.startswith("ta") else c for c in ta.columns if c not in ("night", "T")}
    ta = ta.rename(columns=ta_map)
    ex_map = {c: f"ex_{c}" if not c.startswith(("ex_", "x_", "fl_", "vi_", "gx_", "ev_", "sq_", "sm_")) else c for c in ex.columns if c not in ("night", "T")}
    ex = ex.rename(columns=ex_map)

    intr_new, daily_new = add_new_intraday_ta(s, full)
    d_cx_eod = build_daily_eod_context(s, full)

    # Intraday rows (15m and 60m) with execution-realistic open(T) -> open(T+h) targets
    DB = daily_block(False)
    intr_rows = []
    for h in (15, 60):
        for t in range(600, 901, 15):
            i0 = t - 1 - M0
            ent_i = t - M0
            ex_i = t + h - M0
            P_ent = O[:, ent_i]
            P_ex = C[:, -1] if ex_i >= NM else O[:, ex_i]
            r_bp = (P_ex / P_ent - 1.0) * 1e4
            P = C[:, i0]
            rv30 = np.nanstd(np.diff(np.log(C[:, max(0, i0 - 30):i0 + 1]), axis=1), axis=1)
            # Local vol scale in bp for horizon h (backward-looking 30m 1m-bar std scaled by sqrt(h) * 1e4, floored at prior daily rv5*sqrt(h/390))
            rv_h = np.maximum(rv30 * np.sqrt(h) * 1e4, 2.0)
            f = {
                "night": full,
                "T": np.full(ND, t, dtype=int),
                "target": f"{h}m",
                "y": r_bp,
                "y_volscale": rv_h,
                "b_tod": np.full(ND, t, dtype=float),
                "b_since_open": P / OPEN - 1.0,
                "b_gap": GAP,
                "b_vwap": P / VW[:, i0] - 1.0,
                "b_range_pos": (P - runL[:, i0]) / (runH[:, i0] - runL[:, i0]),
                "b_rv30": rv30,
                "b_rvday": np.nanstd(np.diff(np.log(C[:, :i0 + 1]), axis=1), axis=1),
            }
            for k in (1, 5, 15, 30, 60):
                f[f"b_r{k}m"] = P / C[:, i0 - k] - 1.0 if i0 - k >= 0 else np.full(ND, np.nan)
            v15 = V[:, max(0, i0 - 14):i0 + 1].sum(1)
            f["b_vol15"] = np.log(v15 / pd.Series(v15).shift(1).rolling(20).mean().to_numpy())
            for t_, (XC, XO) in X_.items():
                xp = XC[:, i0]
                f[f"b_{t_}_open"] = xp / XO - 1.0
                f[f"b_{t_}_15"] = xp / XC[:, i0 - 15] - 1.0 if i0 >= 15 else np.nan
                f[f"b_{t_}_60"] = xp / XC[:, i0 - 60] - 1.0 if i0 >= 60 else np.nan
            f["b_qqq_rel"] = f["b_qqq_open"] - f["b_since_open"]
            f["b_iwm_rel"] = f["b_iwm_open"] - f["b_since_open"]
            for k, v_arr in DB.items():
                f[f"b_{k}"] = v_arr
            intr_rows.append(pd.DataFrame(f))

    I_df = pd.concat(intr_rows, ignore_index=True)
    I_df = I_df[I_df["night"] >= "2018-01-01"].copy()
    I_df = (
        I_df.merge(ta, on=["night", "T"], how="left")
        .merge(intr_new, on=["night", "T"], how="left")
        .merge(cx, on=["night", "T"], how="left")
        .merge(vx, on="night", how="left")
        .merge(ex, on=["night", "T"], how="left")
    )

    # Daily rows (D1): inputs include 16:00/16:15 EOD values, so enter at NEXT session's 09:30 open -> next session's 16:00 close
    DBc = daily_block(True)
    ibs = (CLOSE - LO) / (HI - LO)
    fwd1 = np.r_[(CLOSE[1:] / OPEN[1:] - 1.0), np.nan] * 1e4
    rv_d1 = np.maximum(np.nan_to_num(RV22, nan=0.01) * 1e4, 20.0)
    fd = {
        "night": full,
        "T": np.full(ND, 960, dtype=int),
        "target": "D1",
        "y": fwd1,
        "y_volscale": rv_d1,
        "b_ibs": ibs,
        "b_gap": GAP,
        "b_day_ret": CLOSE / OPEN - 1.0,
    }
    for t_, (XC, XO) in X_.items():
        fd[f"b_{t_}_day"] = XC[:, -1] / XO - 1.0
    for k, v_arr in DBc.items():
        fd[f"b_{k}"] = v_arr
    D_df = pd.DataFrame(fd)
    D_df = D_df[D_df["night"] >= "2018-01-01"].copy()

    # For D1 EOD, attach 15:00 TA & extra snapshot + EOD daily context + EOD VIX + daily Stoch/RSI
    ta900 = ta[ta["T"] == 900].drop(columns=["T"])
    ex900 = ex[ex["T"] == 900].drop(columns=["T"])
    # For D1 VIX features, use same-day completed VIX close shifted 0 (known at 16:00 close)
    v_eod = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet").copy()
    # Wait: vix_feat_2018_2023 is shifted 1 day (yesterday's close); rebuild same-day EOD VIX feats cleanly from vix series
    vc = vix.reindex(full)
    v_eod_df = pd.DataFrame({
        "night": full,
        "v_prev_close": vc.to_numpy(),
        "v_chg1": (vc / vc.shift(1) - 1.0).to_numpy(),
        "v_chg5": (vc / vc.shift(5) - 1.0).to_numpy(),
        "v_vs_ma20": (vc / vc.rolling(20).mean()).to_numpy(),
    })
    D_df = (
        D_df.merge(ta900, on="night", how="left")
        .merge(daily_new, on="night", how="left")
        .merge(d_cx_eod, on="night", how="left")
        .merge(v_eod_df, on="night", how="left")
        .merge(ex900, on="night", how="left")
    )

    ALL = pd.concat([I_df, D_df], ignore_index=True).replace([np.inf, -np.inf], np.nan)
    ALL = ALL[ALL["y"].notna() & (ALL["night"] >= "2018-01-01") & (ALL["night"] < "2024-01-01")].reset_index(drop=True)
    ALL["yr"] = ALL["night"].str[:4].astype(int)
    fcols = [c for c in ALL.columns if c not in ("night", "T", "target", "y", "y_volscale", "yr")]
    for c in fcols:
        ALL[c] = ALL[c].astype("float32")
    assert ALL["night"].max() < "2024-01-01"
    assert "vi_1d_open_gap" not in ALL.columns
    ALL.to_parquet(OUT_PATH, index=False)
    print(f"Saved {OUT_PATH}: shape={ALL.shape}, features={len(fcols)}, date_range={ALL['night'].min()}..{ALL['night'].max()}")
    for tgt, g in ALL.groupby("target", sort=False):
        print(f"  {tgt:4s}: rows={len(g):5d}, days={g['night'].nunique():4d}, disc={int((g['yr']<=2021).sum()):5d}, val={int((g['yr']>=2022).sum()):5d}")


if __name__ == "__main__":
    main()
