#!/usr/bin/env python3
"""PREREG_2026-12-03_volume-burst-jump-reversals_v1.md (`volume_burst_jump_train2_v1.py`). Signs only; allowed dates only."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L
P = lambda *a: print(*a, flush=True)  # noqa: E731
HM = os.path.expanduser("~"); rng0 = 20261203
okd = lambda d: bool(H.keep(np.array([d]))[0] and d <= 20251119)  # noqa: E731
wk = lambda d: pd.to_datetime(pd.Series(np.asarray(d).astype(str)), format="%Y%m%d").dt.strftime("%G%V").to_numpy()  # noqa: E731
BLOCKS = (("look", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025", 20250101, 20251119))


def flip_p(dates, x, two=None):
    """one-sided p for mean(x) > 0 (two=None) or mean(x[two]) - mean(x[~two]) > 0: weekly sign flips of centred per-week terms"""
    w = wk(dates); weeks, idx = np.unique(w, return_inverse=True); nw = len(weeks)
    if two is None:
        d = x.mean(); t = np.bincount(idx, weights=(x - d) / len(x), minlength=nw)
    else:
        a, b = two, ~two; d = x[a].mean() - x[b].mean()
        t = np.bincount(idx[a], weights=(x[a] - x[a].mean()) / a.sum(), minlength=nw) - np.bincount(idx[b], weights=(x[b] - x[b].mean()) / b.sum(), minlength=nw)
    fl = np.random.default_rng(rng0).choice([-1.0, 1.0], size=(10000, nw)) @ t
    return float(d), float((fl >= d).mean())


def blocks(lab, dates, x, two=None):
    out = {}
    for per, lo, hi in BLOCKS:
        m = (dates >= lo) & (dates <= hi)
        if (two is None and m.sum() < 5) or (two is not None and min((m & two).sum(), (m & ~two).sum()) < 5): out[per] = {"n": int(m.sum())}; continue
        d, p = flip_p(dates[m], x[m], None if two is None else two[m])
        o = {"n": int(m.sum()), "D_pct": round(100 * d, 4), "p": p}
        if two is not None: o.update(n_in=int((m & two).sum()), in_pct=round(100 * x[m & two].mean(), 4), out_pct=round(100 * x[m & ~two].mean(), 4))
        out[per] = o; P("   %-6s %-16s %s" % (lab, per, o))
    c, l = out.get("check 2022-2024", {}), out.get("look", {})
    out["pass"] = bool("D_pct" in c and "D_pct" in l and c["D_pct"] > 0 and c["p"] <= 0.0167 and l["D_pct"] > 0); P("   %s RULE: %s" % (lab, "PASS" if out["pass"] else "NO PASS")); return out


res = {}
# ---- V: daily volume x down day
a = pd.read_csv(HM + "/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(HM + "/fwdD/data/SPY_daily_current.csv")
for x in (a, b): x.columns = [c.lower() for c in x.columns]; x["date"] = x["date"].astype(str).str[:10]
dd = pd.concat([a[a["date"] < b["date"].min()], b])[["date", "close", "volume"]].drop_duplicates("date").sort_values("date")
dd = dd[(dd["date"] <= "2025-11-19") & (dd["volume"] > 0)].reset_index(drop=True)
Dd = L.date_int(dd["date"]); C = dd["close"].to_numpy(float); lv = np.log(dd["volume"].to_numpy(float))
V = lv - pd.Series(lv).rolling(252).mean().shift(1).to_numpy(); r = np.r_[np.nan, C[1:] / C[:-1] - 1]
rows = []
for i in range(510, len(C) - 1):
    if not (okd(Dd[i]) and okd(Dd[i + 1])) or not r[i] < 0: continue
    hist = V[i - 250:i]; rows.append((Dd[i], C[i + 1] / C[i] - 1, V[i] >= np.nanquantile(hist, 0.8)))
X = np.array(rows); dV = X[:, 0].astype(np.int64); xV = X[:, 1]; hV = X[:, 2].astype(bool)
P("\n== V high-volume down day -> next day (down days %d, high-volume %d)" % (len(xV), hV.sum())); res["V"] = blocks("V", dV, xV, hV)
hv_days = set(dV[hV].tolist())
# step 2: dip-call F1 trades
CV = HM + "/mm/conf_v1"
t1 = pd.read_csv(CV + "/c30/cycle30_sessions_v1.csv"); t1 = t1[t1["tg"].notna() & (t1["date"] < "2022-05-01")][["date", "x", "r1555"]].rename(columns={"r1555": "ret"})
t2 = pd.read_csv(CV + "/cycle29_sessions_v1.csv"); t2 = t2[t2["tg"].notna() & (t2["date"] >= "2022-05-01")][["date", "f1"]].rename(columns={"f1": "ret"})
nx = {Dd[i]: Dd[i + 1] for i in range(len(Dd) - 1)}
t2["x"] = [str(nx.get(int(d.replace("-", "")), 0)) for d in t2["date"]]
t1["x"] = t1["x"].astype(str).str.replace("-", "")
T = pd.concat([t1, t2]).dropna(subset=["ret"]); T["D"] = T["date"].str.replace("-", "").astype(int); T["X"] = T["x"].astype(int)
T = T[[x > 0 and okd(d) and okd(x) for d, x in zip(T.D, T.X)]].reset_index(drop=True); T["hv"] = T.D.isin(hv_days)
s = T.hv.to_numpy(); xr = T.ret.to_numpy(float); d0 = xr[s].mean() - xr[~s].mean(); g = np.random.default_rng(rng0)
pp = float((np.array([xr[q].mean() - xr[~q].mean() for q in (g.permutation(s) for _ in range(10000))]) >= d0).mean())
res["V_step2_F1"] = {"n": len(T), "n_hv": int(s.sum()), "hv_mean_pct": round(float(xr[s].mean()), 1), "hv_median_pct": round(float(np.median(xr[s])), 1) if s.any() else None,
                     "other_mean_pct": round(float(xr[~s].mean()), 1), "D_points": round(float(d0), 1), "p": pp, "counts": bool(res["V"]["pass"] and d0 > 0 and pp <= 0.05)}
P("== V step 2 (F1 trades):", res["V_step2_F1"])
# ---- minute data
m1 = L.load_rth("SPY", cols=("open", "close")); m1["di"] = L.date_int(m1["date"])
nb = m1.groupby("di")["m"].size(); m1 = m1[m1["di"].isin(nb.index[nb >= 380])].reset_index(drop=True)
piv = m1.pivot_table(index="di", columns="m", values="close").sort_index(); op = m1[m1.m == 571].set_index("di")["open"].reindex(piv.index)
days = piv.index.to_numpy(); M = piv.columns.to_numpy(); Cm = piv.to_numpy(float)
lr = np.diff(np.log(np.c_[op.to_numpy(float), Cm]), axis=1)                    # 1-minute returns, first from the open
sc = pd.DataFrame(np.abs(lr)).rolling(20, min_periods=20).median().shift(1).to_numpy()
U = lr / sc
# ---- B: drift burst
a1 = 0.5 ** (1 / 5); a2 = 0.5 ** (1 / 25); k = np.sqrt((1 - a1) / (1 + a1))
ev = []
uflat = U.reshape(-1); mflat = np.tile(M, len(days)); dflat = np.repeat(days, len(M)); cflat = Cm.reshape(-1)
mu = 0.0; v = 1.0; prev = 0.0; Tst = np.full(len(uflat), np.nan)
for j, u in enumerate(uflat):
    if not np.isfinite(u): prev = 0.0; continue
    mu = a1 * mu + (1 - a1) * u; v = a2 * v + (1 - a2) * (np.pi / 2) * abs(u) * abs(prev); prev = u
    if mflat[j] == 571: mu = (1 - a1) * u                                       # drift restarts each session
    Tst[j] = mu / np.sqrt(max(v, 1e-6)) / k
last = {}
for j in np.where(np.abs(Tst) >= 4.5)[0]:
    if j == 0 or abs(Tst[j - 1]) >= 4.5 or not np.isfinite(Tst[j - 1]): continue    # crossing only
    D = int(dflat[j]); sg = np.sign(Tst[j])
    if not okd(D) or j - last.get((D, sg), -10 ** 9) < 30: continue
    for e in range(j + 1, j + 11):
        if dflat[e] != D or mflat[e] > 945: break
        if np.sign(uflat[e]) == -sg:
            if dflat[e + 15] != D: break
            ev.append((D, sg, int(mflat[e]), -sg * (cflat[e + 5] / cflat[e] - 1), -sg * (cflat[e + 15] / cflat[e] - 1))); last[(D, sg)] = j; break
E = pd.DataFrame(ev, columns=["D", "sg", "m", "r5", "r15"]).dropna().reset_index(drop=True); P("\n== B drift bursts: down %d, up %d" % ((E.sg < 0).sum(), (E.sg > 0).sum()))
dn = E[E.sg < 0]; up = E[E.sg > 0]
res["B"] = blocks("B5dn", dn.D.to_numpy(), dn.r5.to_numpy()); res["B_info"] = {"down_15m": blocks("B15dn", dn.D.to_numpy(), dn.r15.to_numpy()), "up_5m": blocks("B5up", up.D.to_numpy(), up.r5.to_numpy())}
# ---- J: 15-minute jumps
fomc = {int(x.strip().replace("-", "")) for x in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if x.strip()}
ends = [m for m in M if (m - 570) % 15 == 0]; ci = [int(np.where(M == m)[0][0]) for m in ends]
C15 = np.c_[op.to_numpy(float), Cm[:, ci]]; r15 = np.diff(np.log(C15), axis=1)
s15 = pd.DataFrame(np.abs(r15)).rolling(20, min_periods=20).median().shift(1).to_numpy() / 0.6745; Z = r15 / s15
jv = []
for di_, D in enumerate(days):
    if not okd(int(D)): continue
    for q, m in enumerate(ends):
        if m > 900 or not np.isfinite(Z[di_, q]) or abs(Z[di_, q]) < 4: continue
        sg = np.sign(Z[di_, q]); out = -sg * (C15[di_, q + 5] / C15[di_, q + 1] - 1)
        sched = (m == 615) or (int(D) in fomc and m in (855, 870)); jv.append((int(D), sg, m, sched, out))
J = pd.DataFrame(jv, columns=["D", "sg", "m", "sched", "r60"]).dropna().reset_index(drop=True); P("\n== J jumps: no scheduled event %d, scheduled %d" % ((~J.sched).sum(), J.sched.sum()))
ns = J[~J.sched]; sc_ = J[J.sched]
res["J"] = blocks("Jnone", ns.D.to_numpy(), ns.r60.to_numpy())
res["J_info"] = {"scheduled": blocks("Jsched", sc_.D.to_numpy(), sc_.r60.to_numpy()) if len(sc_) >= 5 else {"n": len(sc_)},
                 "none_down": blocks("Jndn", ns[ns.sg < 0].D.to_numpy(), ns[ns.sg < 0].r60.to_numpy()), "none_up": blocks("Jnup", ns[ns.sg > 0].D.to_numpy(), ns[ns.sg > 0].r60.to_numpy())}
E.to_csv(os.path.join(HERE, "n6_out", "vbj_bursts_v1.csv"), index=False); J.to_csv(os.path.join(HERE, "n6_out", "vbj_jumps_v1.csv"), index=False)
json.dump(res, open(os.path.join(HERE, "n6_out", "volume_burst_jump_v1.json"), "w"), indent=1); P("\nVBJ_END")
