#!/usr/bin/env python3
"""PREREG_2026-12-09_put-trending-day-and-record_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ptr_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import pig_train2_v1 as P                                                  # PER, cell()
RES = os.path.join(HERE, "ptr_result_v1.json"); N2 = "N2 RSI 1-hour turns low"; SRC = {"2017-18": "early", "2019-20": "check", "2022-23": "build", "2024-25": "build"}; NREC, KREC = 20, 11


def eff_table(src):
    """efficiency and day direction at every bar m of every day: closes 571..m only."""
    b = E.bars_of(V.PERIODS[src]).reset_index(); HO.refuse(b.di.to_numpy(), "ptr bars"); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"])
    g = b.groupby("di").close; c0 = g.transform("first"); step = g.diff().abs().fillna(0.0); cum = step.groupby(b.di).cumsum()
    b["eff"] = np.where(cum > 0, (b.close - c0).abs() / cum, np.nan); b["down"] = b.close < c0
    return b.set_index(["di", "m"])[["eff", "down"]], int(b.groupby("di").m.first().ne(571).sum())


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]                                   # the vote cuts exactly as the filed rdp run set them
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    T = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); HO.refuse(T.d.to_numpy(), "ptr rows"); assert HO.keep(T.d.to_numpy()).all() and T.d.max() <= 20251119
    T = T[np.isfinite(T.ITM_at0)].reset_index(drop=True); T["eff"] = np.nan; T["down"] = np.nan; T["cut"] = np.nan; T["rec"] = np.nan; T["nrec"] = 0
    info = {}
    for src in sorted(set(SRC.values())):
        D, _, Vd = H.load(*V.PERIODS[src]); D = D.copy(); D["v2"] = np.asarray(Vd[N2]).astype(int); HO.refuse(D.d.to_numpy(), "ptr frame")
        ET, late_open = eff_table(src); key = pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()]); D["eff"] = ET.eff.reindex(key).to_numpy()
        cut = float(np.nanquantile(D.eff.to_numpy(), 2 / 3))
        S = D[D.v2 == -1].sort_values(["d", "t"]).reset_index(drop=True); S["right"] = (S.rem < 0).astype(float)
        info[src] = dict(frame_hours=int(len(D)), eff_cut_top_third=round(cut, 4), rsi_down_hours=int(len(S)), rsi_down_fell_pct=round(float(S.right.mean() * 100), 1), days_not_starting_at_571=late_open)
        idx = T.index[T.per.map(SRC) == src]
        for i in idx:
            d, t = int(T.at[i, "d"]), int(T.at[i, "t"])
            if (d, t) in ET.index: T.at[i, "eff"] = float(ET.at[(d, t), "eff"]); T.at[i, "down"] = float(bool(ET.at[(d, t), "down"]))
            T.at[i, "cut"] = cut
            done = S[(S.d < d) | ((S.d == d) & (S.t + 61 <= t))]                # outcomes settled by the decision minute only
            T.at[i, "nrec"] = int(len(done))
            if len(done) >= NREC: T.at[i, "rec"] = float(done.right.iloc[-NREC:].sum())
    T["TREND_DAY"] = np.where(T.eff.isna(), np.nan, ((T.down == 1) & (T.eff >= T.cut)).astype(float))
    T["RECORD"] = np.where(T.rec.isna(), np.nan, (T.rec >= KREC).astype(float))
    T["BOTH"] = np.where(T.TREND_DAY.isna() | T.RECORD.isna(), np.nan, ((T.TREND_DAY == 1) & (T.RECORD == 1)).astype(float))
    out = dict(rows=int(len(T)), frames=info, no_bar_at_t=int(T.eff.isna().sum()), record_short=int(T.rec.isna().sum()), all=P.cell(T), readings={})
    for k in ("TREND_DAY", "RECORD", "BOTH"):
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
