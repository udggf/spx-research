#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 5: score-weighted card, up trades at a ladder of bars (1..5 points), three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs6_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfy_train2_v1 as Y
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as X5
G = S.G; RES = os.path.join(HERE, "svs6_result_v1.json"); OLD = W.OLD_VOTES; ALL = OLD + list(W.NEW); LADDER = (1, 2, 3, 4, 5)
WU = dict(zip(ALL, [0.3, 0.0, 1.4, 1.1, 0.4, 2.4, 0.0, 0.0, 0.0])); WD = dict(zip(ALL, [0.2, 0.1, 0.4, 1.3, 0.4, 0.0, 2.0, 2.0, 2.0]))


def weighted(Vv): return {k: np.where(np.asarray(Vv[k]) > 0, WU[k], np.where(np.asarray(Vv[k]) < 0, -WD[k], 0.0)) for k in ALL}


def comp_w(T):
    def f(dt, tm, X, X1, rth):
        Vv, F = W.comp2(dt, tm, X, X1, rth); w = weighted(Vv); return {k: w[k] * (2.0 / T) * (1 + 1e-9) for k in ALL}, F
    return f


def period(k, kind, lo, hi, m0, m1, blo):
    old = (G["OLD"], G["MM"], S.MM); out = {}
    if kind: G["OLD"], G["MM"], S.MM = Z.NPZ[kind], Z.ROOT[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); Vv, _ = W.comp2(dt, tm, X, X1, bars); w = weighted(Vv)
        px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, np.full(len(dt), 955)])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1.0) * 68000.0
        ok = np.isfinite(rem) & (tm + 1 < 955) & (tm >= 585) & (tm <= 940); D = pd.DataFrame(dict(d=dt, t=tm, rem=rem, net=sum(w[q] for q in ALL))); base = D[ok].groupby("t").rem.mean(); D["exc"] = D.rem - D.t.map(base); D = D[ok].reset_index(drop=True)
        out["max_net"] = round(float(D.net.max()), 1); out["days"] = int(D.d.nunique()); l0, h0 = X5.SPAN[k]
        files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if l0 <= os.path.basename(f)[:10] <= h0}; C.FILES = files
        for T in LADDER:
            f1 = V.first(D, D.net >= T - 1e-9); G["compute"] = comp_w(T); S.kept_votes = ALL
            try: Tr, _ = S.trades(lo, hi, m0, m1, blo)
            finally: G["compute"] = W.ORIG; S.kept_votes = OLD
            Tr = Tr[Z.f3(Tr) & (Tr.s > 0)].copy(); Tr["exc"] = Tr.rc - Tr.t0.map(base); Tr["ds"] = Tr.d.astype(str).str[:4] + "-" + Tr.d.astype(str).str[4:6] + "-" + Tr.d.astype(str).str[6:8]; J = Tr[Tr.ds.isin(files) & ~Tr.ds.isin(X5.HALF)]
            call = dict(n=0)
            if len(J):
                with Pool(4) as p: res = p.map(Y.one, list(zip(J.ds, J.t0.astype(int), J.s.astype(int))), chunksize=8)
                itm = np.array([r["ITM"].get("ret") for r in res if not r["why"] and r["ITM"].get("ret") is not None], float); call = dict(n=int(len(itm)), mean=round(float(itm.mean()), 1) if len(itm) else None, win=round(float((itm > 0).mean() * 100)) if len(itm) else None)
            out[T] = dict(m1=dict(n=int(len(f1)), exc=round(float(f1.exc.mean()), 1) if len(f1) else None, right=round(float((f1.rem > 0).mean() * 100)) if len(f1) else None),
                          m2=dict(n=int(len(Tr)), exc=round(float(Tr.exc.mean()), 1) if len(Tr) else None, after_cost=round(float(Tr.rc.mean() - S.COST), 1) if len(Tr) else None, right=round(float((Tr.rc > 0).mean() * 100)) if len(Tr) else None), call=call,
                          _exc=Tr.exc.to_numpy(float).tolist())
    finally: G["OLD"], G["MM"], S.MM = old
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "the ladder has been run"
    Fb = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb[:, j][np.isfinite(Fb[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = {k: period(k, *v) for k, v in V.PERIODS.items()}; pooled = {}
    for T in LADDER:
        al = np.concatenate([np.asarray(R[k][T].pop("_exc"), float) for k in R]); pooled[T] = dict(n=int(len(al)), exc=round(float(al.mean()), 1) if len(al) else None, score=round(float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))), 2) if len(al) > 5 else None)
    e = lambda T, k: R[k][T]["m2"]["exc"] if R[k][T]["m2"]["n"] >= 15 else None   # noqa: E731
    up23 = all(e(2, k) is not None and e(3, k) is not None and e(3, k) > e(2, k) for k in R); up34 = all(e(3, k) is not None and e(4, k) is not None and e(4, k) > e(3, k) for k in R)
    out = dict(weights_up=WU, weights_down=WD, periods={k: {str(a): b for a, b in v.items()} for k, v in R.items()}, pooled_measure2=pooled, READING="A HIGHER BAR HELPS" if (up23 and up34) else ("HELPS IN PART" if up23 else "NO STEADY GAIN"))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in R: print("==", k, "days", R[k]["days"], "| most points ever reached", R[k]["max_net"]); [print("  bar %d | no gates: n %s exc %s right %s%% | gated: n %s exc %s after cost %s right %s%% | call: n %s mean %s%% win %s%%" % (T, R[k][T]["m1"]["n"], R[k][T]["m1"]["exc"], R[k][T]["m1"]["right"], R[k][T]["m2"]["n"], R[k][T]["m2"]["exc"], R[k][T]["m2"]["after_cost"], R[k][T]["m2"]["right"], R[k][T]["call"].get("n"), R[k][T]["call"].get("mean"), R[k][T]["call"].get("win"))) for T in LADDER]
    print("pooled gated:", pooled); print("READING:", out["READING"])
