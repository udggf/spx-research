#!/usr/bin/env python3
"""PREREG_2026-12-09_put-in-hour-gates-open-years_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pig_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H8
import hen_train2_v1 as E
RES = os.path.join(HERE, "pig_result_v1.json"); PER = ("2017-18", "2019-20", "2022-23", "2024-25"); BARS = {"2017-18": "early", "2019-20": "check", "2022-23": "build", "2024-25": "build"}


def readings(T):
    out = []
    cache = {k: E.bars_of(V.PERIODS[k]).reset_index() for k in set(BARS.values())}
    for k, b in cache.items(): HO.refuse(b.di.to_numpy(), "pig bars")
    for _, r in T.iterrows():
        b = cache[BARS[r.per]]; g = b[(b.di == r.d) & (b.m >= 571) & (b.m <= r.t)].sort_values("m")          # bars known at the decision minute only
        if not len(g) or g.m.iloc[-1] != r.t or g.m.iloc[0] != 571: out.append(dict(ok=False)); continue
        c = g.close.to_numpy(float); ct = c[-1]; p60 = g[g.m == r.t - 60].close
        lo, hi = c.min(), c.max(); vol = g.volume.to_numpy(float)
        out.append(dict(ok=True, DAY=ct < float(g.open.iloc[0]), HOUR=(ct < float(p60.iloc[0])) if len(p60) else np.nan,
                        RANGE=(ct - lo) < 0.5 * (hi - lo) if hi > lo else np.nan, VWAP=ct < float((c * vol).sum() / vol.sum()) if vol.sum() > 0 else np.nan))
    return pd.DataFrame(out)


def cell(x):
    if len(x) < 20: return dict(n=int(len(x)), mean=round(float(x.ITM_at0.mean()), 2) if len(x) else None)
    v = x.ITM_at0.to_numpy(float); sc = H8.score(v, x.d.to_numpy())
    return dict(n=int(len(x)), days=int(x.d.nunique()), mean=round(float(v.mean()), 2), median=round(float(np.median(v)), 1), win=round(float((v > 0).mean() * 100)),
                score=round(sc, 2), se=float(abs(v.mean() / sc)) if sc else None, spy_down_pct=round(float((x.rem < 0).mean() * 100)),
                atm=round(float(x.ATM.mean()), 2) if x.ATM.notna().any() else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T0 = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T0.d.to_numpy(), "pig rows"); assert HO.keep(T0.d.to_numpy()).all()
    assert T0.d.max() <= 20251119 and set(T0.per) <= set(PER)
    T = T0[np.isfinite(T0.ITM_at0)].reset_index(drop=True); unpriced = int(len(T0) - len(T))
    R = readings(T); T = pd.concat([T, R], axis=1); nobars = int((~T.ok).sum()); T = T[T.ok].reset_index(drop=True)
    out = dict(rows=int(len(T0)), unpriced=unpriced, no_bars=nobars, used=int(len(T)), all=cell(T), readings={})
    for k in ("DAY", "HOUR", "RANGE", "VWAP"):
        X = T[T[k].notna()]; kp, dr = X[X[k].astype(bool)], X[~X[k].astype(bool)]; a, b = cell(kp), cell(dr)
        per = {p: dict(kept=cell(kp[kp.per == p]), dropped=cell(dr[dr.per == p])) for p in PER}
        if a["n"] < 40 or b["n"] < 40: out["readings"][k] = dict(WORD="TOO FEW", kept=a, dropped=b, periods=per); continue
        z = (a["mean"] - b["mean"]) / np.hypot(a["se"], b["se"])
        above = sum((v["kept"].get("mean") is not None and v["dropped"].get("mean") is not None and v["kept"]["mean"] > v["dropped"]["mean"]) for v in per.values())
        pos = all((v["kept"]["mean"] or 0) > 0 for v in per.values() if v["kept"]["n"] >= 10)
        word = ("IMPROVES" if z >= 2.5 and a["n"] >= 100 and pos and above >= 3 else "LEAN" if z >= 1.5 and above >= 3 else "WORSE" if z <= -1.5 else "SAME")
        out["readings"][k] = dict(WORD=word, z=round(float(z), 2), kept=a, dropped=b, periods_kept_above=int(above), kept_positive_every_period=bool(pos), periods=per,
                                  years={int(y): dict(kept=cell(g[g[k].astype(bool)]), dropped=cell(g[~g[k].astype(bool)])) for y, g in X.groupby(X.d // 10000)})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
