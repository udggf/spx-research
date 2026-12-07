#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 8: the hourly card (addition 7) as single SPY same-day calls held 60 minutes, three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs9_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C                                                       # COMM (SPY); FILES swapped per period before the workers fork
import sfo_train2_v1 as O                                                       # reviewed: valid(), level(), st()
import sfi_train2_v1 as I                                                       # reviewed: load()
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5                                                     # SPAN, HALF
import svs8_train2_v1 as H                                                      # the hourly rows and votes of addition 7
RES = os.path.join(HERE, "svs9_result_v1.json"); COMM = C.COMM; BARS = (2.5, 3, 4); CLOSE_CALL = dict(build=(21, 19.5), check=(24, 12.5), early=(7, 8.2))


def day(job):
    d, t0s = job; Q = I.load("SPY", d, sorted({s for t0 in t0s for s in (t0, t0 + 1, t0 + 2, t0 + 3, t0 + 61, t0 + 62, t0 + 63, t0 + 64)})); out = []
    for t0 in t0s:
        r = dict(ds=d, t=t0, why=None); out.append(r); lv = O.level(Q, t0)
        if lv is None: r["why"] = "no_level"; continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
        if not len(g): r["why"] = "no_atm_quote"; continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if abs(K - lv) >= 1.0: r["why"] = "atm_strike_not_next_to_level"; continue
        for nm, k in (("ATM", K), ("ITM", K - 2.0)):
            gg = Q[(Q.cp == "C") & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable"); x = gg[(gg.qm >= t0 + 61) & (gg.qm <= t0 + 64)].sort_values("qm", kind="stable")
            if not len(e): r[nm + "_miss"] = "entry"; continue
            a = float(e.ask.iloc[0]); r[nm + "_ask"] = a; r[nm + "_spread"] = float((a - e.bid.iloc[0]) / a * 100)
            if not len(x): r[nm + "_miss"] = "exit"; r[nm + "_at0"] = (0.0 - a - COMM) / a * 100; continue
            b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0
            r[nm] = (b - a - COMM) / a * 100; r[nm + "_at0"] = r[nm]; r[nm + "_usd"] = (b - a - COMM) * 100
    return out


def stats(X, years):
    r = X.ITM.to_numpy(float); ok = np.isfinite(r); x = X[ok]; a0 = X.ITM_at0.to_numpy(float); a0 = a0[np.isfinite(a0)]
    if not len(x): return dict(trades=int(len(X)), priced=0)
    return dict(trades=int(len(X)), priced=int(len(x)), miss_entry=int((X.ITM_miss == "entry").sum()), miss_exit=int((X.ITM_miss == "exit").sum()), no_strike=int(X.why.notna().sum()),
                ITM=round(float(x.ITM.mean()), 2), score=round(H.score(x.ITM.to_numpy(), x.ds.to_numpy()), 2), win=round(float((x.ITM > 0).mean() * 100)), median=round(float(x.ITM.median()), 1),
                ITM_exit_missing_at_zero=round(float(a0.mean()), 2), usd=round(float(x.ITM_usd.mean()), 1), usd_a_year=round(float(x.ITM_usd.sum() / years)), pct_sum_a_year=round(float(x.ITM.sum() / years)),
                priced_a_year=round(len(x) / years, 1), ATM=round(float(X.ATM.mean()), 2), ATM_n=int(X.ATM.notna().sum()), price_usd=round(float(x.ITM_ask.median() * 100)), spread_pct=round(float(x.ITM_spread.median()), 2),
                shares_after_cost=round(float(x.rem.mean() - H.COST), 1), best=round(float(x.ITM.max())), worst=round(float(x.ITM.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "the hourly call has been priced"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = dict(weights_up=WU, weights_down=WD, periods={})
    cols = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_spread", "ITM_miss", "ATM", "ATM_at0", "ATM_usd", "ATM_ask", "ATM_spread", "ATM_miss", "why"]
    for k, args in V.PERIODS.items():
        D, F, Vd = H.load(*args); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL)
        D["filt"] = (F[:, H.NM.index("day push from the open")] > 0) & (F[:, H.NM.index("price against VWAP")] > 0); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files
        qdays = sorted(set(D.ds) & set(files) - S5.HALF); years = len(qdays) / 252.0; cand = D[(D.net >= min(BARS) - 1e-9) & D.ds.isin(qdays)]
        with Pool(4) as p: res = [r for rs in p.map(day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
        P = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + cols), on=["ds", "t"], how="left", validate="1:1")
        for c in cols:
            if c not in ("ITM_miss", "ATM_miss", "why"): P[c] = P[c].astype(float)
        o = dict(quote_days=len(qdays), years=round(years, 2), ladder={}); n0, m0 = CLOSE_CALL[k]; o["hold_to_close_call_2.5"] = dict(n=n0, mean=m0, pct_sum_a_year=round(n0 * m0 / years))
        for bar in BARS:
            for lab, m in (("all", P.net >= bar - 1e-9), ("day filter", (P.net >= bar - 1e-9) & P.filt)): o["ladder"]["%s | %s" % (bar, lab)] = stats(P[m], years)
        X = P[P.net >= 3 - 1e-9]; o["by_hour_3"] = {"%02d:%02d" % (t // 60, t % 60): stats(g, years) for t, g in X.groupby("t")}; o["by_year_3"] = {y: stats(g, years) for y, g in X.groupby(X.ds.str[:4])}
        up = X[np.isfinite(X.ITM)]; o["by_move_3"] = dict(spy_up=dict(n=int((up.rem > 0).sum()), ITM=round(float(up.ITM[up.rem > 0].mean()), 1)), spy_down=dict(n=int((up.rem <= 0).sum()), ITM=round(float(up.ITM[up.rem <= 0].mean()), 1)))
        out["periods"][k] = o; P.to_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k), index=False)
    j = [out["periods"][k]["ladder"]["3 | all"] for k in V.PERIODS]; out["READING"] = "HOURLY CALL PAYS" if all(x.get("priced", 0) >= 20 and x["ITM"] > 0 for x in j) else "DOES NOT PAY"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in V.PERIODS:
        o = out["periods"][k]; print("==", k, "quote days", o["quote_days"], "| hold-to-close call 2.5:", o["hold_to_close_call_2.5"])
        for kk, v in o["ladder"].items(): print("   bar %-17s" % kk, json.dumps(v))
        print("   by hour (3):", {h: (v.get("priced"), v.get("ITM")) for h, v in o["by_hour_3"].items()}); print("   by year (3):", {h: (v.get("priced"), v.get("ITM")) for h, v in o["by_year_3"].items()}); print("   by move (3):", o["by_move_3"])
    print("READING:", out["READING"])
