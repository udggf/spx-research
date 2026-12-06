#!/usr/bin/env python3
"""PREREG_2026-12-07_1030-outlier-breakout_v1.md. Writes obr_result_v1.json."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
import css_train2_v1 as CS
import rdf_train2_v1 as D
H = os.path.expanduser("~")
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int); VIX = dict(zip(vx.d, vx.CLOSE))
I1030, I1031, I1558 = 630 - 571, 631 - 571, 958 - 571


def opt(arg):
    d, xm = arg                                                                    # xm = SPY exit minute (minute of day)
    Q = pd.read_parquet(D.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(D.NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = (s.str[:6].str.strip() == "SPXW") & (s.str[6:12] == D.osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    lv = D.level(Q, D.osi(d), 630)
    if lv is None: return dict(d=d)
    g = D.valid(Q[(Q.qm == 630) & (Q.cp == "C")])
    if not len(g): return dict(d=d)
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))]); c = Q[(Q.cp == "C") & (Q.K == K)].sort_values("qm")
    en = D.valid(c[c.qm.isin([631, 632, 633])])
    if not len(en): return dict(d=d)
    x = c[(c.qm >= max(xm, int(en.qm.iloc[0]) + 1)) & (c.qm <= xm + 3)]                            # review 5c: exit after entry
    x = x[np.isfinite(x.bid) & (x.bid > 0)]                                                          # review 5a: first valid bid
    ask = float(en.ask.iloc[0])
    if not len(x): return dict(d=d, ret=None, ret0=(0.0 - ask - D.COMM) / ask * 100, missing=True)  # review 5b: both ways
    bid = float(x.bid.iloc[0]); r = (bid - ask - D.COMM) / ask * 100; return dict(d=d, ret=r, ret0=r, missing=False)


if __name__ == "__main__":
    days, O, Hh, L, C = S.load_min("SPY"); d2, _, _, _, _, V = CS.load_min_v("SPY"); assert (d2 == days).all()
    tp = (Hh + L + C) / 3; vwap = np.cumsum(tp * V, 1) / np.maximum(np.cumsum(V, 1), 1); rows = []; novol = 0; elig = 0
    for d in range(1, len(days)):
        if S.NEXT_SES.get(int(days[d - 1])) != int(days[d]) or not (20160104 <= int(days[d]) <= 20251119): continue
        pv = VIX.get(int(days[d - 1]))
        if pv is None: continue
        if V[d, :I1031].sum() == 0: novol += 1; continue                                             # review 2: no volume -> no VWAP
        elig += 1
        anc = max(O[d, 0], C[d - 1, -1]); px = C[d, I1030]
        if not (px >= anc * (1 + pv / 3000) and px > Hh[d - 1].max() and px > vwap[d, I1030]): continue
        e = C[d, I1031]; xi = I1558
        for j in range(I1031 + 1, I1558 + 1):
            if C[d, j] < max(anc, vwap[d, j]): xi = j; break
        rows.append(dict(d=int(days[d]), ret=(C[d, xi] / e - 1) * 1e4, ret_next=(C[d, min(xi + 1, 389)] / e - 1) * 1e4, xm=571 + xi, stopped=xi < I1558))
    T = pd.DataFrame(rows); assert HO.keep(T.d.to_numpy()).all()
    out = dict(spy=D.st(T.ret), spy_exit_next_bar=D.st(T.ret_next), per_year=round(len(T) / (elig / 252), 1), eligible_sessions=elig, no_volume_days_skipped=novol, stopped_share=round(float(T.stopped.mean()), 2),
               by_year={str(y): [int(len(g)), round(float(g.ret.mean()), 1), round(float((g.ret > 0).mean()), 2)] for y, g in T.groupby(T.d // 10000)})
    json.dump(out, open(os.path.join(HERE, "obr_result_v1.json"), "w"), indent=1, default=float)
    jobs = [(f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}", int(m)) for x, m in zip(T.d, T.xm) if x >= 20220502]
    jobs = [j for j in jobs if j[0] in D.FILES]
    with Pool(4) as p: B = pd.DataFrame([r for r in p.map(opt, jobs) if "ret0" in r])
    out["spx_call"] = D.st(B.ret.dropna()) if len(B) else {}; out["spx_call_missing_as_zero"] = D.st(B.ret0) if len(B) else {}
    out["spx_missing_exit"] = int(B.missing.sum()) if len(B) else 0; out["spy_trades_from_2022_05_02"] = int((T.d >= 20220502).sum()); out["option_trades"] = int(len(B))
    out["note"] = "anchor uses O[d,0] = open of the first (09:30-09:31) bar; spx_call drops missing exits (PASS), the zero form is reported beside it"
    a = out["spy"]; yrs = [v for v in out["by_year"].values() if v[0] >= 5]; b = out["spx_call"]
    out["PASS"] = bool(a.get("mean", -1) >= 10 and a.get("t", 0) >= 2 and (sum(1 for v in yrs if v[1] > 0) >= 0.6 * len(yrs) if yrs else False) and b.get("mean", -1) > 0 and b.get("without_best_3", -1) > 0)
    json.dump(out, open(os.path.join(HERE, "obr_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
