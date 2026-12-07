#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 9: the hourly card's first signal of the day, SPY call held to 15:55, three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs10_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import sfc_train2_v1 as C
import sfy_train2_v1 as Y                                                       # reviewed: one() = ATM / ITM call, entry t0+1..t0+3, exit 15:55-15:58
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
G = S.G; RES = os.path.join(HERE, "svs10_result_v1.json"); BARS = (2.5, 3, 4); HOURLY = dict(build=128, check=122, early=117); CLOSE = dict(build=250, check=247, early=58)


def load(kind, lo, hi, m0, m1, blo):
    """the hourly rows of addition 7 with the move to 15:55 beside the 60-minute move"""
    old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    px = bars.set_index(["di", "m"])["close"]; p1 = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy()
    rem = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 61])).to_numpy() / p1 - 1.0) * 68000.0; rc = (px.reindex(pd.MultiIndex.from_arrays([dt, np.full(len(dt), 955)])).to_numpy() / p1 - 1.0) * 68000.0
    sl = np.isin(tm, H.SLOTS) & np.isfinite(rem) & np.isfinite(rc); D = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl], rc=rc[sl])); D["exc"] = D.rc - D.groupby("t").rc.transform("mean")
    return D, {k: np.asarray(Vv[k], int)[sl] for k in H.ALL}


def stats(X, years):
    x = X[np.isfinite(X.ITM)]
    if not len(x): return dict(trades=int(len(X)), priced=0)
    return dict(trades=int(len(X)), priced=int(len(x)), ITM=round(float(x.ITM.mean()), 2), t=round(float(x.ITM.mean() / (x.ITM.std(ddof=1) / np.sqrt(len(x)))), 2) if len(x) > 4 else None, win=round(float((x.ITM > 0).mean() * 100)),
                median=round(float(x.ITM.median()), 1), usd=round(float(x.usd.mean()), 1), usd_a_year=round(float(x.usd.sum() / years)), pct_sum_a_year=round(float(x.ITM.sum() / years)), priced_a_year=round(len(x) / years, 1),
                ATM=round(float(x.ATM.mean()), 2), shares_after_cost=round(float(x.rc.mean() - H.COST), 1), shares_over_average=round(float(x.exc.mean()), 1), spy_up_pct=round(float((x.rc > 0).mean() * 100)), best=round(float(x.ITM.max())), worst=round(float(x.ITM.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "the first-signal-to-close call has been priced"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = dict(periods={})
    for k, args in V.PERIODS.items():
        D, Vd = load(*args); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(D.ds) & set(files) - S5.HALF); years = len(qdays) / 252.0
        o = dict(quote_days=len(qdays), years=round(years, 2), sixty_minute_form_pct_sum_a_year=HOURLY[k], hold_to_close_card_pct_sum_a_year=CLOSE[k], ladder={}); keep = {}
        for bar in BARS:
            F1 = D[(D.net >= bar - 1e-9) & D.ds.isin(qdays)].sort_values(["d", "t"], kind="stable").groupby("d", as_index=False).first()
            with Pool(4) as p: res = p.map(Y.one, list(zip(F1.ds, F1.t.astype(int), [1] * len(F1))), chunksize=8)
            Pm = pd.DataFrame([dict(ds=r["date"], ITM=r["ITM"].get("ret") if not r["why"] else None, ATM=r["ATM"].get("ret") if not r["why"] else None, usd=r["ITM"].get("usd") if not r["why"] else None) for r in res]).astype({"ITM": float, "ATM": float, "usd": float})
            X = F1.merge(Pm, on="ds", how="left", validate="1:1"); keep[bar] = X; o["ladder"][str(bar)] = stats(X, years)
        X = keep[3]; o["by_hour_3"] = {"%02d:%02d" % (t // 60, t % 60): stats(g, years) for t, g in X.groupby("t")}; o["by_year_3"] = {y: stats(g, years) for y, g in X.groupby(X.ds.str[:4])}
        up = X[np.isfinite(X.ITM)]; o["by_move_3"] = dict(spy_up=dict(n=int((up.rc > 0).sum()), ITM=round(float(up.ITM[up.rc > 0].mean()), 1)), spy_down=dict(n=int((up.rc <= 0).sum()), ITM=round(float(up.ITM[up.rc <= 0].mean()), 1)))
        out["periods"][k] = o; X.to_csv(os.path.join(HERE, "svs10_trades_%s_v1.csv" % k), index=False)
    j = {k: out["periods"][k]["ladder"]["3"] for k in V.PERIODS}
    out["READING"] = "FIRST-SIGNAL-TO-CLOSE IS BETTER" if all(j[k].get("priced", 0) >= 20 and j[k]["ITM"] > 0 and j[k]["pct_sum_a_year"] > HOURLY[k] for k in V.PERIODS) else "NOT BETTER"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in V.PERIODS:
        o = out["periods"][k]; print("==", k, "quote days", o["quote_days"], "| 60-minute form", HOURLY[k], "| hold-to-close card", CLOSE[k])
        for kk, v in o["ladder"].items(): print("   bar %-4s" % kk, json.dumps(v))
        print("   by hour (3):", {h: (v.get("priced"), v.get("ITM")) for h, v in o["by_hour_3"].items()}); print("   by year (3):", {h: (v.get("priced"), v.get("ITM")) for h, v in o["by_year_3"].items()}); print("   by move (3):", o["by_move_3"])
    print("READING:", out["READING"])
