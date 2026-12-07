#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 3: card v2 = the five votes + four high-score turn events, beside card v1, three periods.
No reviewed file is changed: the vote function of the reviewed chain is extended in memory.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs4_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
G = S.G; RES = os.path.join(HERE, "svs4_result_v1.json"); OLD_VOTES = list(S.kept_votes); ORIG = G["compute"]
NEW = {"N1 NEW0 1-hour turns high": (38, "hi", 1), "N2 RSI 1-hour turns low": (12, "lo", -1), "N3 bigger chart turns stretched low": (5, "pos", -1), "N4 daily Bollinger turns low": (4, "lo", -1)}
CUT = {}


def newvotes(dt, tm, X):
    out = {}; prev_ok = np.r_[False, (dt[1:] == dt[:-1]) & (tm[1:] - tm[:-1] == 5)]
    for nm, (j, how, sg) in NEW.items():
        x = X[:, j].astype(np.float64); st = (x > CUT[nm]) if how == "hi" else ((x < CUT[nm]) if how == "lo" else (x > 0))
        cont = np.r_[False, st[:-1]] & prev_ok; start = st & ~cont; run = np.cumsum(start); turned = np.zeros(run.max() + 1, bool); turned[run[start & prev_ok]] = True
        out[nm] = np.where(st & turned[run], sg, 0).astype(int)
    return out


def comp2(dt, tm, X, X1, rth):
    Vv, F = ORIG(dt, tm, X, X1, rth); Vv = dict(Vv); Vv.update(newvotes(dt, tm, X)); return Vv, F


def period(kind, lo, hi, m0, m1, blo):
    old = (G["OLD"], G["MM"], S.MM)
    if kind: G["OLD"], G["MM"], S.MM = Z.NPZ[kind], Z.ROOT[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); Vv, _ = comp2(dt, tm, X, X1, bars)
        px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, np.full(len(dt), 955)])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1.0) * 68000.0
        ok = np.isfinite(rem) & (tm + 1 < 955) & (tm >= 585) & (tm <= 940); D = pd.DataFrame(dict(d=dt, t=tm, rem=rem)); base = D[ok].groupby("t").rem.mean(); D["exc"] = D.rem - D.t.map(base)
        net1 = sum(np.asarray(Vv[k], int) for k in OLD_VOTES); net2 = net1 + sum(Vv[k] for k in NEW); D["net1"], D["net2"] = net1, net2
        for k in NEW: D[k] = Vv[k]
        tr = {}
        for ver, votes in (("v1", OLD_VOTES), ("v2", OLD_VOTES + list(NEW))):
            G["compute"] = comp2; S.kept_votes = votes
            try: T, _ = S.trades(lo, hi, m0, m1, blo)
            finally: G["compute"] = ORIG; S.kept_votes = OLD_VOTES
            T = T[Z.f3(T)].copy(); T["net"] = T.rc - S.COST; T["exc"] = T.rc - T.t0.map(base); tr[ver] = T
    finally: G["OLD"], G["MM"], S.MM = old
    return D[ok].reset_index(drop=True), tr


def cell(x, col="exc", u=1):
    v = x[col].to_numpy(float) * u; r = x["rem"].to_numpy(float) * u if "rem" in x else x["rc"].to_numpy(float) * u
    return dict(n=int(len(x)), exc=round(float(v.mean()), 1) if len(v) else None, raw=round(float(r.mean()), 1) if len(v) else None, right_pct=round(float((r > 0).mean() * 100)) if len(v) else None)


def pooled(parts, u=1):
    al = np.concatenate([p.exc.to_numpy(float) for p in parts]) * u; return round(float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))), 2), round(float(al.mean()), 1)


if __name__ == "__main__":
    assert not os.path.exists(RES), "card v2 has been measured"
    Fb = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in NEW.items():
        if how != "pos": q = np.quantile(Fb[:, j][np.isfinite(Fb[:, j])], [1 / 3, 2 / 3]); CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {k: period(*v) for k, v in V.PERIODS.items()}; out = dict(cuts=CUT, measure1={}, measure2={}, votes_on_pct={k: {nm: round(float((P[k][0][nm] != 0).mean() * 100), 1) for nm in NEW} for k in P})
    for u, side in ((1, "up"), (-1, "down")):
        for ver in ("v1", "v2"):
            f = {k: V.first(P[k][0], (np.sign(P[k][0]["net" + ver[1]]) == u) & (P[k][0]["net" + ver[1]].abs() >= 2)) for k in P}; t, m = pooled(list(f.values()), u)
            out["measure1"]["%s %s" % (ver, side)] = dict(pooled_t=t, pooled_exc=m, **{k: cell(f[k], "exc", u) for k in P}); out.setdefault("_f", {})[(ver, side)] = f
            g = {k: P[k][1][ver][P[k][1][ver].s == u] for k in P}; al = np.concatenate([x.exc.to_numpy(float) for x in g.values()])     # exc is already signed in trades? no: rc is signed by s; base is the up move
            gg = {k: g[k].assign(exc=g[k].rc - u * (g[k].rc - g[k].exc)) for k in P}; t2, m2 = pooled(list(gg.values()))
            out["measure2"]["%s %s" % (ver, side)] = dict(pooled_t=t2, pooled_exc=m2, **{k: dict(n=int(len(gg[k])), exc=round(float(gg[k].exc.mean()), 1), after_cost=round(float(gg[k].net.mean()), 1), right_pct=round(float((gg[k].rc > 0).mean() * 100))) for k in P})
        a, b = out["_f"][("v1", side)], out["_f"][("v2", side)]
        out["measure1"]["same first signal %s" % side] = {k: dict(same=int(len(a[k].merge(b[k], on=["d", "t"]))), v1_only_days=int((~a[k].d.isin(b[k].d)).sum()), v2_only_days=int((~b[k].d.isin(a[k].d)).sum()), moved=int(len(a[k].merge(b[k], on="d").query("t_x != t_y")))) for k in P}
    del out["_f"]; u1, u2 = out["measure1"]["v1 up"], out["measure1"]["v2 up"]; w1, w2 = out["measure2"]["v1 up"], out["measure2"]["v2 up"]
    m1 = all(u2[k]["exc"] > u1[k]["exc"] for k in P); m2 = all(w2[k]["exc"] > w1[k]["exc"] for k in P)
    out["READING"] = "CLEARLY BETTER" if (m1 and m2 and u2["pooled_t"] >= 2.0) else ("BETTER IN PART" if (m1 or m2) else "NO CLEAR GAIN")
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("cuts", CUT); print("votes on, % of decisions", out["votes_on_pct"])
    for nm, blk in (("MEASURE 1 first signal, no gates", out["measure1"]), ("MEASURE 2 as traded (gates A, C, D), shares", out["measure2"])):
        print("==", nm)
        for k, v in blk.items(): print("  %-22s" % k, {a: b for a, b in v.items()})
    print("READING:", out["READING"])
