#!/usr/bin/env python3
"""PREREG_2026-12-03_wick-map-multitimeframe_v1.md, step 1: COUNT-ONLY dry run. No move from any moment's p0 is computed
anywhere in this file (no outcome, no u). Builds bars, push moments, classes, strata and flags, and reports counts.
wm_lib.py: the dry run functions, copied verbatim by wm_make_lib (no outcome code), plus a closes-only option in bars()."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
MM = os.path.expanduser("~/mm"); P = lambda *a: print(*a, flush=True)  # noqa: E731
SPY = "SPY"; R = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; SHOWN = ["GLD", "TLT", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK"]
Z = float(os.environ.get("WM_Z", "1.5")); RUN, WK, WSH, BODYA = 2.0, 0.4, 0.4, 0.6
WIN = {"1m": (590, 945), "5m": (590, 925), "15m": (630, 855), "1h": (630, 810)}     # signal-bar close windows (end minute)
OUT = {}


def load(sym):
    fs = sorted(f for f in glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11")
    r = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(r["time_key"]); r["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); r["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    r = r[(r["m"] >= 571) & (r["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"])
    r = r[H.keep(r["di"].to_numpy())]
    assert 20181101 <= r["di"].min() and r["di"].max() <= 20251119, sym
    assert not ((r["di"] > 20201222) & (r["di"] < 20220110)).any(), sym
    nb = r.groupby("di")["m"].size(); short = sorted(int(d) for d in nb.index[nb < 380]); r = r[r["di"].isin(nb.index[nb >= 380])].reset_index(drop=True)
    r["era"] = np.where(r["di"] <= 20201222, 1, 2)
    d = r.groupby("di").agg(o=("open", "first"), c=("close", "last")); ratio = (d["o"].shift(-1) / d["c"]).dropna()
    jumps = ratio[(ratio < 0.65) | (ratio > 1.5)]; fixed = []
    for day, q in jumps.items():                                        # unadjusted split: back-adjust every bar before the split session
        f = (1.0 / round(1.0 / q)) if q < 1 else float(round(q)); pre = r["di"] <= day
        r.loc[pre, ["open", "high", "low", "close"]] *= f; r.loc[pre, "volume"] /= f; fixed.append([int(day), round(float(q), 4), f])
    d = r.groupby("di").agg(o=("open", "first"), c=("close", "last")); ratio = (d["o"].shift(-1) / d["c"]).dropna()
    assert not ((ratio < 0.65) | (ratio > 1.5)).any(), sym + ": a split jump is left after adjustment"
    OUT.setdefault("split_fixes", {})[sym] = fixed
    return r, short, len(fixed)


def bars(r, k, off=0, closes_only=False):
    """k-minute bars on a grid anchored at 09:30 (+off minutes); 'daily' when k is None. Returns one row per bar with era / day / end minute."""
    g = r.copy()
    if closes_only: g["high"] = g[["open", "close"]].max(axis=1); g["low"] = g[["open", "close"]].min(axis=1)
    g["b"] = 0 if k is None else np.floor_divide(g["m"].to_numpy() - 571 - off, k)
    a = g.groupby(["di", "b"], sort=True).agg(era=("era", "first"), o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), n=("m", "size")).reset_index()
    return a


def features(a, same_session, floor=0.0, s_force=None):
    """per bar: ATR, z, push sign, run, wicks for both signs, class pieces (sizes vs the signal bar's ATR)."""
    gE = a.groupby("era", sort=False); rng = (a["h"] - a["l"]).to_numpy()
    a["atr"] = pd.Series(rng, index=a.index).groupby(a["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    mu = gE["c"].transform(lambda x: x.rolling(20, min_periods=20).mean()); sd = gE["c"].transform(lambda x: x.rolling(20, min_periods=20).std(ddof=0))
    a["z"] = np.where(sd > 0, (a["c"] - mu) / sd.replace(0, np.nan), np.nan); a["s"] = np.sign(a["z"]) if s_force is None else float(s_force)
    G = a.groupby(["era", "di"], sort=False) if same_session else gE
    sh = lambda col, k: G[col].shift(k).to_numpy()  # noqa: E731
    lowmin = np.nanmin(np.column_stack([sh("l", k) for k in range(1, 7)]), axis=1); highmax = np.nanmax(np.column_stack([sh("h", k) for k in range(1, 7)]), axis=1)
    run = np.where(a["s"] > 0, a["c"] - lowmin, highmax - a["c"]) / a["atr"]
    a["pos"] = G.cumcount().to_numpy() if same_session else 99
    a["push"] = (np.abs(a["z"]) >= Z) & (run >= RUN) & (a["pos"] >= 3)
    hmax6 = np.nanmax(np.column_stack([a["h"].to_numpy()] + [sh("h", k) for k in range(1, 6)]), axis=1); lmin6 = np.nanmin(np.column_stack([a["l"].to_numpy()] + [sh("l", k) for k in range(1, 6)]), axis=1)
    a["dist"] = np.where(a["s"] > 0, hmax6 - a["c"], a["c"] - lmin6) / a["atr"]
    s = a["s"].to_numpy(); atr = a["atr"].to_numpy(); K = np.zeros(len(a)); bodies = []
    for k in range(4):                                                                   # bars t-k, sized against the signal bar's ATR
        o, h, l, c = (sh(x, k) if k else a[x].to_numpy() for x in ("o", "h", "l", "c"))
        rg = h - l; aw = np.where(s > 0, h - np.maximum(o, c), np.minimum(o, c) - l)
        big = (rg > 0) & (aw >= WK * atr) & (aw >= WSH * rg) & (aw >= floor - 1e-9); K += np.nan_to_num(big.astype(float)); bodies.append(s * (c - o))
        if k == 0: big0, rg0 = big, rg; ww = np.where(s > 0, np.minimum(o, c) - l, h - np.maximum(o, c)); a["S5"] = (rg > 0) & (ww >= WK * atr) & (ww >= WSH * rg)
    a["K"] = K; b0 = bodies[0]; prior = np.column_stack(bodies[1:])
    shrink = np.abs(b0) < 0.5 * np.nanmean(np.abs(prior), axis=1)
    cls = np.full(len(a), "D", dtype=object)
    cls[(K == 0) & (rg0 > 0) & (b0 > 0) & (b0 >= BODYA * rg0)] = "A"
    cls[(K == 1) & big0 & shrink & np.all(prior > 0, axis=1)] = "B"; cls[K >= 2] = "C"
    if same_session: cls[G.cumcount().to_numpy() < 3] = "-"                               # t-3..t must lie in one session
    a["cls"] = cls; return a


def vol_regime(r):
    """v at each 5m close: session's mean 5m range so far / same-clock mean over the previous 20 kept sessions of the era."""
    b5 = bars(r, 5); b5["rg"] = b5["h"] - b5["l"]; b5["cm"] = b5.groupby("di")["rg"].transform(lambda x: x.expanding().mean())
    pv = b5.pivot_table(index="di", columns="m", values="cm"); era = b5.groupby("di")["era"].first().reindex(pv.index)
    base = pd.concat([g.rolling(20, min_periods=20).mean().shift(1) for _, g in pv.groupby(era)]).reindex(pv.index)
    v = (pv / base).stack().rename("v").reset_index(); return v                     # columns di, m, v


def regime_at(mom, v):
    """attach v from the last 5m close at or before the moment's minute"""
    mom = mom.copy(); mom["m5"] = 570 + 5 * ((mom["m"] - 570) // 5)
    return mom.merge(v.rename(columns={"m": "m5"}), on=["di", "m5"], how="left")


def strata_report(df, g1, strata):
    """counts for a test: group 1 vs group 2 per stratum, used strata (>= 20 each), share of group 1 in used strata, days"""
    t = df.groupby(strata + [g1]).size().unstack(fill_value=0)
    if True not in t.columns or False not in t.columns: return {"n_g1": int(df[g1].sum()), "used_share": 0.0}
    used = (t[True] >= 20) & (t[False] >= 20); n1 = int(t[True].sum())
    return {"n_g1": n1, "days_g1": int(df.loc[df[g1], "di"].nunique()), "n_g2": int(t[False].sum()), "strata_used": int(used.sum()), "strata_total": int(len(t)),
            "used_share": round(float(t.loc[used, True].sum() / max(n1, 1)), 3), "by_era_g1": {int(k): int(x) for k, x in df[df[g1]].groupby("era").size().items()}}


