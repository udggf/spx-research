#!/usr/bin/env python3
"""PREREG_2026-12-09_put-speed-volume-bounce-open-years_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore psv_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hen_train2_v1 as E
import pig_train2_v1 as P                                                  # same rows, periods, bar files and cell() as the filed pig run
RES = os.path.join(HERE, "psv_result_v1.json"); NPREV = 20


def readings(T):
    cache = {}
    for k in set(P.BARS.values()):
        b = E.bars_of(V.PERIODS[k]).reset_index(); HO.refuse(b.di.to_numpy(), "psv bars")
        cache[k] = (b.pivot_table(index="di", columns="m", values="close"), b.pivot_table(index="di", columns="m", values="volume", aggfunc="sum"))
    out = []
    for _, r in T.iterrows():
        C, Vo = cache[P.BARS[r.per]]; t = int(r.t); w = list(range(t - 59, t + 1))
        if r.d not in C.index or any(m not in C.columns for m in w + [t - 60]): out.append(dict(ok=False)); continue
        days = C.index.to_numpy(); prev = days[days < r.d]
        c = C.loc[r.d, w].to_numpy(float); c60 = float(C.loc[r.d, t - 60]); v = Vo.loc[r.d, w].to_numpy(float)
        if not (np.isfinite(c).all() and np.isfinite(c60)): out.append(dict(ok=False)); continue
        P0 = C.loc[prev, [t - 60, t]].dropna(); P0 = P0.iloc[-NPREV:]
        PV = Vo.loc[prev, w].dropna(); PV = PV.iloc[-NPREV:]
        if len(P0) < NPREV or len(PV) < NPREV: out.append(dict(ok=False)); continue
        usual = float(np.median(np.abs(P0[t].to_numpy() / P0[t - 60].to_numpy() - 1))); vusual = float(np.median(PV.sum(axis=1).to_numpy()))
        lo15 = c[-15:].min(); rng = c.max() - c.min()
        out.append(dict(ok=True, speed=-(c[-1] / c60 - 1) / usual if usual > 0 else np.nan, vol=np.nansum(v) / vusual if vusual > 0 else np.nan,
                        bounce=(c[-1] - lo15) / rng if rng > 0 else np.nan))
    return pd.DataFrame(out)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T0 = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T0.d.to_numpy(), "psv rows"); assert HO.keep(T0.d.to_numpy()).all()
    assert T0.d.max() <= 20251119 and set(T0.per) <= set(P.PER)
    T = T0[np.isfinite(T0.ITM_at0)].reset_index(drop=True); R = readings(T); T = pd.concat([T, R], axis=1); nob = int((~T.ok).sum()); T = T[T.ok].reset_index(drop=True)
    for col, k, hi_kept in (("speed", "SPEED", True), ("vol", "VOLUME", True), ("bounce", "BOUNCE", False)):
        med = T.groupby("per")[col].transform("median"); T[k] = np.where(T[col].isna(), np.nan, (T[col] > med) if hi_kept else (T[col] < med))
    out = dict(rows=int(len(T0)), no_bars_or_history=nob, used=int(len(T)), all=P.cell(T), medians={c: T.groupby("per")[c].median().round(3).to_dict() for c in ("speed", "vol", "bounce")}, readings={})
    for k in ("SPEED", "VOLUME", "BOUNCE"):
        X = T[T[k].notna()]; kp, dr = X[X[k].astype(bool)], X[~X[k].astype(bool)]; a, b = P.cell(kp), P.cell(dr)
        per = {p: dict(kept=P.cell(kp[kp.per == p]), dropped=P.cell(dr[dr.per == p])) for p in P.PER}
        if a["n"] < 40 or b["n"] < 40: out["readings"][k] = dict(WORD="TOO FEW", kept=a, dropped=b, periods=per); continue
        z = (a["mean"] - b["mean"]) / np.hypot(a["se"], b["se"])
        above = sum((v["kept"].get("mean") is not None and v["dropped"].get("mean") is not None and v["kept"]["mean"] > v["dropped"]["mean"]) for v in per.values())
        pos = all((v["kept"]["mean"] or 0) > 0 for v in per.values() if v["kept"]["n"] >= 10)
        word = ("IMPROVES" if z >= 2.4 and a["n"] >= 100 and pos and above >= 3 else "LEAN" if z >= 1.5 and above >= 3 else "WORSE" if z <= -1.5 else "SAME")
        out["readings"][k] = dict(WORD=word, z=round(float(z), 2), kept=a, dropped=b, periods_kept_above=int(above), kept_positive_every_period=bool(pos), periods=per,
                                  years={int(y): dict(kept=P.cell(g[g[k].astype(bool)]), dropped=P.cell(g[~g[k].astype(bool)])) for y, g in X.groupby(X.d // 10000)})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
