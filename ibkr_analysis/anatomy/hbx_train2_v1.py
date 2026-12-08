#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-exit-rules_v1.md: four exit rules against holding 60 minutes, the 200 filed same-day calls. ONE run."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "hbx_result_v1.json"); COMM = 0.013; PER = ("early", "check", "build"); RULES = ("X1", "X2", "X3", "X4")


def sell(gg, m):
    x = gg[(gg.qm >= m) & (gg.qm <= m + 3)].sort_values("qm", kind="stable")
    return None if not len(x) else max(float(x.bid.iloc[0]), 0.0)


def trade(r, Q, px):
    t0 = int(r.t); o = dict(d=int(r.d), t=t0); lv = O.level(Q, t0); g = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
    if lv is None or not len(g): return o
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0: return o
    gg = Q[(Q.cp == "C") & (Q.K == K - 2.0)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
    if not len(e): return o
    a = float(e.ask.iloc[0]); hb = sell(gg, t0 + 61)
    if hb is None: return o
    ret = lambda b: (b - a - COMM) / a * 100
    o["HOLD"] = ret(hb); p0 = px.get(t0); bid = gg.drop_duplicates("qm").set_index("qm").bid
    if p0 is None: return o
    trig = dict(X1=None, X2=None, X3=None, X4=None)
    for m in range(t0 + 4, t0 + 57):
        c = px.get(m)
        if c is not None:
            if trig["X1"] is None and c <= p0 * (1 - 0.5 * r.rv60): trig["X1"] = m
            if trig["X2"] is None and c <= p0 * (1 - 1.0 * r.rv60): trig["X2"] = m
        if trig["X4"] is None and m in bid.index and max(float(bid[m]), 0.0) <= 0.70 * a: trig["X4"] = m
    c20 = px.get(t0 + 20)
    if c20 is not None and c20 < p0: trig["X3"] = t0 + 20
    o["below20"] = None if c20 is None else bool(c20 < p0)
    for k in RULES:
        m = trig[k]; b = None if m is None else sell(gg, m + 1)
        o[k + "_m"] = None if m is None else m - t0; o[k + "_nobid"] = bool(m is not None and b is None); o[k] = o["HOLD"] if b is None else ret(b)
    return o


def cell(X, k):
    x = X[np.isfinite(X.HOLD) & np.isfinite(X[k])]
    if not len(x): return dict(n=0)
    df = (x[k] - x.HOLD).to_numpy(); st = x[x[k + "_m"].notna() & ~x[k + "_nobid"].astype(bool)]
    o = dict(n=int(len(x)), rule=round(float(x[k].mean()), 2), hold=round(float(x.HOLD.mean()), 2), diff=round(float(df.mean()), 2), rule_win=round(float((x[k] > 0).mean() * 100)), hold_win=round(float((x.HOLD > 0).mean() * 100)),
             rule_score=round(H.score(x[k].to_numpy(), x.d.to_numpy()), 2), hold_score=round(H.score(x.HOLD.to_numpy(), x.d.to_numpy()), 2), diff_score=round(H.score(df, x.d.to_numpy()), 2), stopped=int(len(st)), nobid=int(x[k + "_nobid"].astype(bool).sum()))
    if len(st): o.update(stopped_hold=round(float(st.HOLD.mean()), 1), stopped_rule=round(float(st[k].mean()), 1), stopped_would_finish_up=int((st.HOLD > 0).sum()), stop_minute_median=float(st[k + "_m"].median()))
    return o


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv")); assert len(T) == 200
    C.FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if not os.path.basename(f).startswith("2021") and os.path.basename(f)[:10] <= "2023-12-29"}
    bars = {}
    for p in PER:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di.isin(set(T.d[T.p == p]))]
        for a, m, c in zip(b.di, b.m, b.close): bars.setdefault(int(a), {})[int(m)] = float(c)
    res = []
    for ds, g in T.groupby("ds"):
        Q = I.load("SPY", ds, sorted({m for t0 in g.t.astype(int) for m in range(t0, t0 + 65)}))
        for r in g.itertuples(): res.append(trade(r, Q, bars.get(int(r.d), {})))
    R = pd.DataFrame(res); A = T.merge(R, on=["d", "t"], how="left", validate="1:1")
    for c in ("HOLD",) + RULES: A[c] = A[c].astype(float)
    ok = np.isfinite(A.ITM) & np.isfinite(A.HOLD); assert ok.sum() == np.isfinite(A.ITM).sum() and np.allclose(A.ITM[ok], A.HOLD[ok], atol=1e-9), "HOLD does not reproduce the filed result"
    A.to_csv(os.path.join(HERE, "hbx_trades_v1.csv"), index=False); out = dict(forms={})
    for nm, bar in (("2 points", 2.0), ("1 point", 1.0)):
        X = A[A.net >= bar - 1e-9]; x = X[np.isfinite(X.HOLD)]; f = dict(priced=int(len(x)), rules={})
        lo, wi = x[x.HOLD <= 0], x[x.HOLD > 0]; b = lambda z: None if not z.below20.notna().any() else round(float(z.below20.dropna().astype(bool).mean() * 100))
        f["below_entry_at_20"] = dict(final_losers=b(lo), final_winners=b(wi), n_losers=int(len(lo)), n_winners=int(len(wi)))
        for k in RULES:
            c = cell(X, k); per = {p: cell(X[X.p == p], k) for p in PER}; c["period"] = per
            c["slot"] = dict(s635=cell(X[X.t == 635], k), mid=cell(X[X.t.isin([695, 755, 815])], k), s875=cell(X[X.t == 875], k))
            pos = all(per[p].get("n", 0) > 0 and per[p]["rule"] > 0 for p in PER); npos = sum(per[p].get("diff", -1) > 0 for p in PER)
            c["WORD"] = ("TOO FEW" if (bar == 2.0 and len(x) < 60) else "HELPS" if (pos and c["diff"] > 0 and c["diff_score"] >= 1.5 and npos >= 2) else "LEANS" if (pos and c["diff"] > 0 and c["diff_score"] >= 1.0) else "NO HELP")
            f["rules"][k] = c; print(nm, k, c["WORD"], json.dumps(c))
        out["forms"][nm] = f; print(nm, "below entry at +20:", f["below_entry_at_20"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
