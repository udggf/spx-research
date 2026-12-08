#!/usr/bin/env python3
"""PREREG_2026-12-09_dark-pool-index-step2_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dix2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import holdout_2021 as HO
RES = os.path.join(HERE, "dix2_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; IN = os.path.expanduser("~/mm/in")


def ranks(win):
    D = pd.read_csv(os.path.join(IN, "squeezemetrics_dix_gex.csv"), usecols=["date", "dix"]); D["d"] = D.date.str.replace("-", "").astype(np.int64)
    D = D[HO.keep(D.d.to_numpy())].sort_values("d").reset_index(drop=True); x = D.dix.to_numpy(float)
    return pd.Series([np.nan if i < win else float((x[i - win:i] < x[i]).mean()) for i in range(len(x))], index=D.d.to_numpy())


def cell(y, d):
    if len(y) < 20: return dict(n=int(len(y)))
    sc = float(H.score(y, d)); return dict(n=int(len(y)), mean=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((y > -COST).mean() * 100)), score=round(sc, 2), se=round(abs(float(y.mean()) / sc), 2) if sc else None)


def versus(T, col, sig):
    S, O = T[sig], T[~sig]; r, o = cell(S[col].to_numpy() - COST, S.d.to_numpy()), cell(O[col].to_numpy() - COST, O.d.to_numpy())
    z = (r["mean"] - o["mean"]) / np.hypot(r["se"], o["se"]) if r.get("se") and o.get("se") else None
    return dict(signal=r, other=o, z=None if z is None else round(float(z), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    rows = []
    for p in PER:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]); g = b.groupby("di"); o, c = g.open.first(), g.close.last(); mid = b[b.m <= 750].groupby("di").close.last().reindex(o.index); days = o.index.to_numpy()
        for i in range(2, len(days) - 1):
            rows.append((p, int(days[i]), int(days[i - 1]), (c.iloc[i] / o.iloc[i] - 1) * 68000.0, (mid.iloc[i] / o.iloc[i] - 1) * 68000.0, (c.iloc[i] / mid.iloc[i] - 1) * 68000.0, c.iloc[i - 1] / c.iloc[i - 2] - 1))
    T = pd.DataFrame(rows, columns=["p", "d", "pd", "a", "am", "pm", "prev"]); R = {(w): ranks(w) for w in (125, 250, 500)}
    for w in R: T[f"r{w}"] = R[w].reindex(T.pd.to_numpy()).to_numpy()
    T = T[np.isfinite(T.r250)].reset_index(drop=True); hi = (T.r250 >= 2 / 3).to_numpy(); first = int(T.d.min())
    # 1 earlier years
    Y = pd.concat([pd.read_csv(os.path.join(IN, "long_hist", "spy_daily_1993_2014_yahoo.csv")), pd.read_csv(os.path.join(IN, "spy_daily_to2023.csv"))], ignore_index=True); Y.columns = [x.lower() for x in Y.columns]
    Y["d"] = Y.date.astype(str).str[:10].str.replace("-", "").astype(np.int64); Y = Y.drop_duplicates("d").sort_values("d"); Y = Y[(Y.d >= 20110501) & (Y.d < first)].reset_index(drop=True)
    Y["a"] = (Y.close / Y.open - 1) * 68000.0; Y["r"] = R[250].reindex(Y.d.shift(1).fillna(0).astype(np.int64).to_numpy()).to_numpy(); Y = Y[np.isfinite(Y.r)].reset_index(drop=True)
    c1v = versus(Y, "a", (Y.r >= 2 / 3).to_numpy()); c1 = c1v["signal"].get("mean", -1) > 0 and (c1v["z"] or -1) > 0
    yrs1 = {int(y): round(float(g.a[g.r >= 2 / 3].mean() - COST), 1) for y, g in Y.groupby(Y.d // 10000)}
    # 2 dip-buy split
    dn = (T.prev < 0).to_numpy(); vd, vu = versus(T[dn], "a", hi[dn]), versus(T[~dn], "a", hi[~dn]); c2 = (vd["z"] or -1) > 0 and (vu["z"] or -1) > 0; dip = versus(T, "a", dn)
    # 3 neighbours
    nb = {}
    for w in (125, 250, 500):
        for cut, cn in ((2 / 3, "third"), (0.75, "quarter")):
            ok = np.isfinite(T[f"r{w}"]).to_numpy(); nb[f"{w}|top {cn}"] = versus(T[ok], "a", (T[f"r{w}"] >= cut).to_numpy()[ok])
    c3 = sum(v["signal"]["mean"] > 0 and (v["z"] or -1) > 0 for v in nb.values()) >= 5
    # 4 halves (before cost)
    am, pm = float(T.am[hi].mean()), float(T.pm[hi].mean()); c4 = am > 0 and pm > 0
    k = sum([c1, c2, c3, c4]); word = "HOLDS" if k == 4 else "PARTLY" if k == 3 else "NO"
    out = dict(WORD=word, checks=dict(earlier_years=bool(c1), not_dip_buy=bool(c2), neighbours=bool(c3), both_halves=bool(c4)), earlier=dict(first=int(Y.d.min()), last=int(Y.d.max()), **c1v, years_high_after_cost=yrs1),
               prev_down=vd, prev_up=vu, prev_down_as_signal=dip, share_high_after_down=round(float(dn[hi].mean()), 2), share_down_all=round(float(dn.mean()), 2), neighbours=nb,
               halves_before_cost=dict(am_high=round(am, 1), pm_high=round(pm, 1), am_other=round(float(T.am[~hi].mean()), 1), pm_other=round(float(T.pm[~hi].mean()), 1)))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for kk, v in out.items(): print(kk, v)
