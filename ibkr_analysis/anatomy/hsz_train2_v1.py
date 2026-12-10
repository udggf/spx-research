#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-size-vs-option-price_v1.md: pair of at-the-level SPY same-day options over the next hour, by thirds of the last hour's movement. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hsz_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hri_train2_v1 as R
RES = os.path.join(HERE, "hsz_result_v1.json"); COMM = C.COMM; PER = R.PER


def files():
    f = {os.path.basename(x)[:10]: x for x in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet"))}
    f = {k: v for k, v in f.items() if ("2019-01-02" <= k <= "2020-12-22") or ("2022-01-10" <= k <= "2023-12-29")}; assert f and not any(k[:4] in ("2017", "2018", "2021", "2024", "2025", "2026") for k in f); return f


def day(job):
    ds, ts = job; C.FILES = FILES; stamps = sorted({s for t in ts for s in [t, t + 1, t + 2, t + 3, t + 61, t + 62, t + 63, t + 64]}); Q = I.load("SPY", ds, stamps); out = []
    for t in ts:
        lv = O.level(Q, t)
        if lv is None: continue
        g = O.valid(Q[Q.qm == t]); ks = np.array(sorted(set(g[g.cp == "C"].K) & set(g[g.cp == "P"].K)))
        if not len(ks): continue
        K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if abs(K - lv) >= 1.0: continue
        r = dict(ds=ds, t=t, lv=lv)
        for cp in ("C", "P"):
            gg = Q[(Q.cp == cp) & (Q.K == K)]; e = O.valid(gg[gg.qm.isin([t + 1, t + 2, t + 3])]).sort_values("qm", kind="stable"); x = gg[(gg.qm >= t + 61) & (gg.qm <= t + 64)].sort_values("qm", kind="stable")
            if not len(e) or not len(x): break
            r[cp + "a"] = float(e.ask.iloc[0]); r[cp + "b"] = max(float(x.bid.iloc[0]), 0.0)
        else: out.append(r)
    return out


FILES = files()
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    VIX, V3 = R.daily("VIX"), R.daily("VIX3M"); D = pd.concat([R.period(p, VIX, V3) for p in PER], ignore_index=True); v = D.rv60.to_numpy(); D["third"] = "MID"
    for s in H.SLOTS:
        k = (D.t == s).to_numpy() & np.isfinite(v); q = np.quantile(v[k], [1 / 3, 2 / 3]); D.loc[k & (v < q[0]), "third"] = "QUIET"; D.loc[k & (v > q[1]), "third"] = "BUSY"
    D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]; T = D[D.ds.isin(set(FILES) - S5.HALF) & np.isfinite(D.rv60)]
    with Pool(4) as p: res = pd.DataFrame([r for rs in p.map(day, [(ds, sorted(int(x) for x in g.t)) for ds, g in T.groupby("ds")], chunksize=4) for r in rs])
    T = T.merge(res, on=["ds", "t"], how="inner"); T["pair"] = (T.Cb + T.Pb - T.Ca - T.Pa - 4 * COMM) / (T.Ca + T.Pa) * 100; T["call"] = (T.Cb - T.Ca - 2 * COMM) / T.Ca * 100; T["put"] = (T.Pb - T.Pa - 2 * COMM) / T.Pa * 100
    T["paid_pct"] = (T.Ca + T.Pa) / T.lv * 100; T["moved_pct"] = T.rem.abs() / 680.0; T.to_csv(os.path.join(HERE, "hsz_rows_v1.csv"), index=False)

    def cell(x): return dict(n=int(len(x)), pair=round(float(x.pair.mean()), 2), call=round(float(x.call.mean()), 2), put=round(float(x.put.mean()), 2), win_pct=round(float((x.pair > 0).mean() * 100)), paid_pct=round(float(x.paid_pct.mean()), 3), moved_pct=round(float(x.moved_pct.mean()), 3), moved_over_paid=round(float(x.moved_pct.mean() / x.paid_pct.mean()), 2)) if len(x) else None
    out = dict(option_days={p: int(T[T.p == p].ds.nunique()) for p in PER}, rows={p: int((T.p == p).sum()) for p in PER}, last_day=str(T.ds.max()), by_third={th: {p: cell(T[(T.third == th) & (T.p == p)]) for p in PER} for th in ("QUIET", "MID", "BUSY")},
               busy_by_slot={str(s): cell(T[(T.third == "BUSY") & (T.t == s)]) for s in H.SLOTS}, busy_by_year={str(y): cell(T[(T.third == "BUSY") & (T.d // 10000 == y)]) for y in sorted((T.d // 10000).unique())}, all={p: cell(T[T.p == p]) for p in PER})
    B = T[T.third == "BUSY"]; sc = H.score(B.pair.to_numpy(), B.d.to_numpy()); means = [float(B[B.p == p].pair.mean()) for p in PER]; out["busy"] = dict(score=round(sc, 2), means=[round(x, 2) for x in means], n=[int((B.p == p).sum()) for p in PER])
    out["READING"] = ("OPTIONS CHEAP AFTER A BUSY HOUR" if sc >= 3.3 else "LEAN") if (min(means) > 0 and sc >= 2.5) else "OPTIONS PRICE IT"; json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in ("option_days", "rows", "last_day", "all", "busy"): print(k, json.dumps(out[k]))
    for th, o in out["by_third"].items(): print(" ", th, json.dumps(o))
    print(" busy by slot", json.dumps(out["busy_by_slot"])); print(" busy by year", json.dumps(out["busy_by_year"])); print("READING:", out["READING"])
