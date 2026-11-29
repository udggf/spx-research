"""PREREG_2026-11-26_gex-0dte-straddle_v1.md. train2: cd ~/mm/gex && nice -n 10 ~/venv/bin/python -I -W ignore gex_0dte_straddle_v1.py"""
import glob
import json
import os

import numpy as np
import pandas as pd

H = os.path.expanduser("~/mm/in")
COMM = 0.0065
ENTRIES = {"10:00": 600, "12:00": 720, "14:00": 840}     # minute of day (end of bar m-1)
EXIT_M = 955                                              # 15:55 ET

# --- inputs known before the open -------------------------------------------------------------------------------
G = pd.read_csv(f"{H}/squeezemetrics_dix_gex.csv", parse_dates=["date"]).sort_values("date")
V = pd.read_csv(f"{H}/VIX_History_to2023.csv")
V.columns = [c.strip().lower() for c in V.columns]
V["date"] = pd.to_datetime(V["date"]); V = V.sort_values("date")
gd, gv = G.date.values, G.gex.values
vd, vv = V.date.values, V["close"].values


def prev(dates, vals, d):
    k = np.searchsorted(dates, np.datetime64(d)) - 1
    return vals[k] if k >= 0 else np.nan


P = pd.read_parquet(f"{H}/spy_1m_2016_2023_panel.parquet")
P["d"] = pd.to_datetime(P.d)
full = P.groupby("d").m.max()
early = set(full[full < 959].index)
px = {d: g.set_index("m").close for d, g in P.groupby("d")}

rows = []
for f in sorted(glob.glob(f"{H}/opra_0dte/*.parquet")):
    d = pd.Timestamp(os.path.basename(f)[:10])
    if d in early or d not in px:
        continue
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index()
    q["et"] = q.ts_recv.dt.tz_convert("America/New_York"); q["m"] = q.et.dt.hour * 60 + q.et.dt.minute
    s = q.symbol.str.strip(); q["cp"] = s.str[-9]; q["K"] = s.str[-8:].astype(int) / 1000
    S = px[d]
    if EXIT_M - 1 not in S.index or 959 not in S.index:
        continue
    s_exit, s_close = S[EXIT_M - 1], S[959]
    g_prev, v_prev = prev(gd, gv, d), prev(vd, vv, d)
    ex = q[q.m == EXIT_M].set_index(["cp", "K"])
    for nm, em in ENTRIES.items():
        if em - 1 not in S.index:
            continue
        s0 = S[em - 1]; en = q[q.m == em]
        ks = np.sort(en.K.unique())
        if not len(ks):
            continue
        K = ks[np.argmin(np.abs(ks - s0) + 1e-9 * ks)]        # nearest, tie -> lower
        e = en[en.K == K].set_index("cp")
        if not {"C", "P"} <= set(e.index) or (e.ask_px_00 <= 0).any():
            continue
        if ("C", K) not in ex.index or ("P", K) not in ex.index:
            continue
        cost = float(e.loc["C", "ask_px_00"] + e.loc["P", "ask_px_00"])
        bid_exit = float(max(ex.loc[("C", K), "bid_px_00"], 0) + max(ex.loc[("P", K), "bid_px_00"], 0))
        r = (bid_exit - cost - 4 * COMM) / cost
        r_int = (abs(s_close - K) - cost - 2 * COMM) / cost
        rows.append(dict(d=d, entry=nm, K=K, s0=s0, cost=cost, R=r, R_int=r_int, mv=abs(s_exit - s0) / cost,
                         gex=g_prev, vix=v_prev))

R = pd.DataFrame(rows).dropna(subset=["gex", "vix"])
R["neg"] = R.gex < 0
R["per"] = np.where(R.d.dt.year <= 2019, "2016-19", "2020-23")
R.to_csv("gex_0dte_straddle_v1_rows.csv", index=False)
OUT = {}


def terc(df):
    df = df.copy(); df["t"] = pd.qcut(df.vix, 3, labels=False, duplicates="drop"); return df


def Dstat(df, col="R"):
    num = w = 0.0; parts = []
    for t, g in df.groupby("t"):
        n, p = g[g.neg][col], g[~g.neg][col]
        if len(n) >= 10 and len(p) >= 10:
            num += len(n) * (n.mean() - p.mean()); w += len(n); parts.append((int(t), len(n), len(p), round(n.mean() - p.mean(), 4)))
    return (num / w if w else np.nan), parts


def boot(df, col="R", B=4000, seed=11):
    rng = np.random.default_rng(seed); out = []
    groups = [(g[g.neg][col].values, g[~g.neg][col].values) for _, g in df.groupby("t")]
    groups = [(n, p) for n, p in groups if len(n) >= 10 and len(p) >= 10]
    if not groups:
        return np.nan
    for _ in range(B):
        num = w = 0.0
        for n, p in groups:
            num += len(n) * (rng.choice(n, len(n)).mean() - rng.choice(p, len(p)).mean()); w += len(n)
        out.append(num / w)
    return float(np.mean(np.array(out) <= 0))


for nm in ENTRIES:
    E = R[R.entry == nm]
    # terciles cut per period, pooled = union of the per-period labelled rows
    parts = {p: terc(E[E.per == p]) for p in ("2016-19", "2020-23")}
    pooled = pd.concat([parts[p].assign(t=parts[p].t + (0 if p == "2016-19" else 10)) for p in parts])
    res = {}
    for lab, df in (("2016-19", parts["2016-19"]), ("2020-23", parts["2020-23"]), ("pooled", pooled)):
        D, tp = Dstat(df); Di, _ = Dstat(df, "R_int")
        res[lab] = dict(days=int(len(df)), neg_days=int(df.neg.sum()), D=None if np.isnan(D) else round(D, 4), terciles=tp,
                        D_hold_to_close=None if np.isnan(Di) else round(Di, 4),
                        neg_R=round(df[df.neg].R.mean(), 4) if df.neg.any() else None, pos_R=round(df[~df.neg].R.mean(), 4),
                        neg_win=round((df[df.neg].R > 0).mean(), 3) if df.neg.any() else None, pos_win=round((df[~df.neg].R > 0).mean(), 3),
                        neg_move_over_price=round(df[df.neg].mv.mean(), 3) if df.neg.any() else None,
                        pos_move_over_price=round(df[~df.neg].mv.mean(), 3))
    D, _ = Dstat(pooled); pb = boot(pooled)
    negs = pooled[pooled.neg].sort_values("R")
    wo2 = pooled.drop(negs.index[-2:]); trim = pooled.drop(list(negs.index[:3]) + list(negs.index[-3:]))
    res["pooled"].update(P_boot=round(pb, 4), D_without_2_best=round(Dstat(wo2)[0], 4), D_trim3=round(Dstat(trim)[0], 4))
    if nm == "10:00":
        ok = (D > 0 and pb < 0.05 and all(res[p]["D"] is not None and res[p]["D"] > 0 for p in ("2016-19", "2020-23"))
              and res["pooled"]["D_without_2_best"] > 0 and res["pooled"]["D_trim3"] > 0)
        res["VERDICT"] = "PASS" if ok else "FAIL"
    OUT[nm] = res
    print(nm, json.dumps(res, default=str), flush=True)

json.dump(OUT, open("gex_0dte_straddle_v1.json", "w"), indent=1, default=str)
