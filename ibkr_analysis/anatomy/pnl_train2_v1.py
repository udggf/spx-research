#!/usr/bin/env python3
"""PREREG_2026-12-09_put-new-leg-vs-spent-fall_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pnl_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hen_train2_v1 as E
import pig_train2_v1 as P                                                  # PER, BARS, cell()
RES = os.path.join(HERE, "pnl_result_v1.json"); NPREV = 20


def readings(T):
    cache = {}
    for k in set(P.BARS.values()):
        b = E.bars_of(V.PERIODS[k]).reset_index(); HO.refuse(b.di.to_numpy(), "pnl bars"); b = b[(b.m >= 571) & (b.m <= 960)]
        C = b.pivot_table(index="di", columns="m", values="close"); full = C.max(axis=1) - C.min(axis=1)     # full-day range: used only for EARLIER days
        cache[k] = (C, full)
    out = []
    for _, r in T.iterrows():
        C, full = cache[P.BARS[r.per]]; t = int(r.t)
        if r.d not in C.index or t not in C.columns: out.append(dict(ok=False)); continue
        row = C.loc[r.d, [m for m in C.columns if 571 <= m <= t]]                                          # bars known at the decision minute
        if row.isna().all() or not np.isfinite(row.get(t, np.nan)): out.append(dict(ok=False)); continue
        hi_m = int(row.idxmax()); hi = float(row.max()); ct = float(row[t])
        prev = full[full.index < r.d].dropna().iloc[-NPREV:]
        if len(prev) < NPREV: out.append(dict(ok=False)); continue
        usual = float(np.median(prev.to_numpy()))
        c60, c120 = row.get(t - 60, np.nan), row.get(t - 120, np.nan)
        out.append(dict(ok=True, fresh=float(t - hi_m), room=(hi - ct) / usual if usual > 0 else np.nan,
                        turn=float(c60 >= c120) if (t - 120 >= 571 and np.isfinite(c60) and np.isfinite(c120)) else np.nan))
    return pd.DataFrame(out)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T0 = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T0.d.to_numpy(), "pnl rows"); assert HO.keep(T0.d.to_numpy()).all()
    assert T0.d.max() <= 20251119 and set(T0.per) <= set(P.PER)
    T = T0[np.isfinite(T0.ITM_at0)].reset_index(drop=True); R = readings(T); T = pd.concat([T, R], axis=1); nob = int((~T.ok).sum()); T = T[T.ok].reset_index(drop=True)
    for col, k in (("fresh", "FRESH"), ("room", "ROOM")):
        med = T.groupby("per")[col].transform("median"); T[k] = np.where(T[col].isna(), np.nan, (T[col] < med).astype(float))
    T["TURN"] = T.turn
    out = dict(rows=int(len(T0)), no_bars_or_history=nob, used=int(len(T)), turn_missing=int(T.turn.isna().sum()), all=P.cell(T),
               medians={c: T.groupby("per")[c].median().round(3).to_dict() for c in ("fresh", "room")}, readings={})
    for k in ("FRESH", "ROOM", "TURN"):
        X = T[T[k].notna()]; kp, dr = X[X[k] == 1], X[X[k] == 0]; a, b = P.cell(kp), P.cell(dr)
        per = {p: dict(kept=P.cell(kp[kp.per == p]), dropped=P.cell(dr[dr.per == p])) for p in P.PER}
        base = dict(kept=a, dropped=b, share_on_pct=round(float(len(kp) / max(len(X), 1) * 100)), periods=per)
        if a["n"] < 40 or b["n"] < 40: out["readings"][k] = dict(WORD="TOO FEW", **base); continue
        z = (a["mean"] - b["mean"]) / np.hypot(a["se"], b["se"])
        above = sum((v["kept"].get("mean") is not None and v["dropped"].get("mean") is not None and v["kept"]["mean"] > v["dropped"]["mean"]) for v in per.values())
        pos = all((v["kept"]["mean"] or 0) > 0 for v in per.values() if v["kept"]["n"] >= 10)
        word = ("IMPROVES" if z >= 2.4 and a["n"] >= 60 and pos and above >= 3 else "LEAN" if z >= 1.5 and above >= 3 else "WORSE" if z <= -1.5 else "SAME")
        out["readings"][k] = dict(WORD=word, z=round(float(z), 2), periods_kept_above=int(above), kept_positive_every_period=bool(pos),
                                  years={int(y): dict(kept=P.cell(g[g[k] == 1]), dropped=P.cell(g[g[k] == 0])) for y, g in X.groupby(X.d // 10000)}, **base)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
