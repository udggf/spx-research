#!/usr/bin/env python3
"""PREREG_2026-12-07_hourly-call-2024-25-and-dearer-rule_v1.md: the hourly card's call on SPX same-day quotes of 2 Jan 2024 - 19 Nov 2025 (never priced
before) and ONE rule (buy only when options got dearer over the last hour; cuts fixed on 2 May 2022 - 29 Dec 2023). ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hox_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O                                                       # reviewed: FILES (SPX), HALF, one(), valid(), level(), COMM
import sfi_train2_v1 as I                                                       # reviewed: load(), atm_pair()
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hoo_train2_v1 as HOO                                                     # day(): the SPY-chain measures of step 4b (bridge only)
RES = os.path.join(HERE, "hox_result_v1.json"); STAMPS = HOO.STAMPS; BRIDGE_END, NEW_START = "2023-12-29", "2024-01-02"


def dayx(ds):
    """as hoo_train2_v1.day on the SPX chain (strikes 5 apart: the strike must be within 5 of the level)"""
    Q = I.load("SPX", ds, STAMPS); out = {}
    for m in STAMPS:
        lv = O.level(Q, m)
        if lv is None: continue
        g0 = O.valid(Q[Q.qm == m]); g = g0[g0.bid > 0]; c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = np.array(sorted(c.index.intersection(p.index)))
        if not len(ks): continue
        K = float(ks[int(np.argmin(np.abs(ks - lv)))]); pair = float((c.bid[K] + c.ask[K]) / 2 + (p.bid[K] + p.ask[K]) / 2)
        if abs(K - lv) >= 5.0 or pair <= abs(lv - K): continue
        pl = I.atm_pair(pair, abs(lv - K)); r = dict(iv=pl / lv / np.sqrt(960 - m)); out[m] = r
        pp = g0[g0.cp == "P"].sort_values("K"); cc = g0[g0.cp == "C"].sort_values("K")
        if len(pp) >= 2 and len(cc) >= 2 and pp.K.min() <= lv - pl <= pp.K.max() and cc.K.min() <= lv + pl <= cc.K.max():
            a = float(np.interp(lv - pl, pp.K.to_numpy(), ((pp.bid + pp.ask) / 2).to_numpy())); b = float(np.interp(lv + pl, cc.K.to_numpy(), ((cc.bid + cc.ask) / 2).to_numpy()))
            if a > 0 and b > 0: r["skew"] = float(np.log(a / b))
    return ds, out


def price(job):
    o = O.one(job); r = dict(ds=job[0], t=job[1])
    for arm in ("ITM", "ATM"):
        L = o["legs"].get(arm + "_C")
        if L is None: r[arm + "_miss"] = "entry"; continue
        a = L["ask"]; r[arm + "_ask"] = a
        if L["X60"] is None: r[arm + "_miss"] = "exit"; r[arm + "_at0"] = (0.0 - a - O.COMM) / a * 100; continue
        r[arm] = (L["X60"] - a - O.COMM) / a * 100; r[arm + "_at0"] = r[arm]; r[arm + "_usd"] = (L["X60"] - a - O.COMM) * 100
    return r


def stats(X, years=None):
    x = X[np.isfinite(X.ITM)]; o = dict(trades=int(len(X)), priced=int(len(x)))
    if not len(x): return o
    o.update(miss_entry=int((X.ITM_miss == "entry").sum()), miss_exit=int((X.ITM_miss == "exit").sum()), ITM=round(float(x.ITM.mean()), 2), score=round(H.score(x.ITM.to_numpy(), x.d.to_numpy()), 2), win=round(float((x.ITM > 0).mean() * 100)), median=round(float(x.ITM.median()), 1),
             ITM_exit_missing_at_zero=round(float(X.ITM_at0.dropna().mean()), 2), usd_spx=round(float(x.ITM_usd.mean())), usd_tenth=round(float(x.ITM_usd.mean() / 10), 1), price_usd_spx=round(float(x.ITM_ask.median() * 100)), ATM=round(float(X.ATM.dropna().mean()), 2) if X.ATM.notna().any() else None,
             shares_after_cost=round(float(x.rem.mean() - H.COST), 1), right=round(float((x.rem > 0).mean() * 100)), best=round(float(x.ITM.max())), worst=round(float(x.ITM.min())))
    if years: o.update(priced_a_year=round(len(x) / years, 1), pct_sum_a_year=round(float(x.ITM.sum() / years)), usd_tenth_a_year=round(float(x.ITM_usd.sum() / 10 / years)))
    return o


def third(a, t, cut):
    lo = np.array([cut[str(s)][0] for s in t]); hi = np.array([cut[str(s)][1] for s in t]); return np.where(~np.isfinite(a), "NA", np.where(a > hi, "HIGH", np.where(a < lo, "LOW", "MID")))


if __name__ == "__main__":
    assert not os.path.exists(RES), "the 2024-25 hourly call has been read"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]
    D, F, Vd = H.load(*V.PERIODS["build"]); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
    assert int((D.net >= 3 - 1e-9).sum()) == R8["card"]["build"]["3 | all"]["n"] == 301, "parity with the filed card failed"
    HO.refuse(D.d.to_numpy(), "hox rows"); assert HO.keep(D.d.to_numpy()).all() and max(O.FILES) <= "2025-11-19"
    D = D[D.ds.isin(set(O.FILES) - O.HALF)].reset_index(drop=True); B = D[D.ds <= BRIDGE_END].reset_index(drop=True); N = D[D.ds >= NEW_START].reset_index(drop=True); assert len(B) + len(N) == len(D)
    out = dict(days=dict(bridge=int(B.ds.nunique()), new=int(N.ds.nunique())), rows=dict(bridge=int(len(B)), new=int(len(N))))

    def meas(X, fn):
        with Pool(4) as p: q = dict(p.map(fn, sorted(X.ds.unique()), chunksize=4))
        t = X.t.to_numpy(int); get = lambda key, mm: np.array([q[ds].get(int(m), {}).get(key, np.nan) for ds, m in zip(X.ds, mm)], float)   # noqa: E731
        iv, iv0, sk, sk0 = get("iv", t), get("iv", t - 60), get("skew", t), get("skew", t - 60); return iv / iv0 - 1.0, sk - sk0
    # the bridge first: cuts fixed on 2 May 2022 - 29 Dec 2023 before any 2024-25 row is read
    bd, bs = meas(B, dayx); tb = B.t.to_numpy(int); CUT = {nm: {str(s): [float(x) for x in np.quantile(a[(tb == s) & np.isfinite(a)], [1 / 3, 2 / 3])] for s in H.SLOTS} for nm, a in (("dearer", bd), ("skew_change", bs))}; out["cuts_spx_bridge"] = CUT
    lo, hi = S5.SPAN["build"]; C.FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
    Bq = B[B.ds.isin(C.FILES)].reset_index(drop=True); keep = B.ds.isin(C.FILES).to_numpy(); sd, _ = meas(Bq, HOO.day); cut_spy = json.load(open(os.path.join(HERE, "hoo_result_v1.json")))["cuts_build_per_slot"]["options dearer over the last hour"]
    both = np.isfinite(sd) & np.isfinite(bd[keep]); t3x = third(bd[keep], Bq.t.to_numpy(int), CUT["dearer"]); t3y = third(sd, Bq.t.to_numpy(int), cut_spy); trm = (Bq.net.to_numpy() >= 3 - 1e-9) & both
    out["bridge_measure"] = dict(rows_both=int(both.sum()), corr=round(float(np.corrcoef(sd[both], bd[keep][both])[0, 1]), 3), same_third_all_rows_pct=round(float((t3x[both] == t3y[both]).mean() * 100), 1), same_third_card_trades_pct=round(float((t3x[trm] == t3y[trm]).mean() * 100), 1), card_trades=int(trm.sum()))
    # pricing: bridge trades (seen) and new trades (unseen)
    def priced(X, a_d, a_s):
        X = X.copy(); X["dearer"] = third(a_d, X.t.to_numpy(int), CUT["dearer"]); X["skew_change"] = third(a_s, X.t.to_numpy(int), CUT["skew_change"]); T = X[X.net >= 3 - 1e-9].reset_index(drop=True)
        with Pool(4) as p: res = p.map(price, [(ds, int(t)) for ds, t in zip(T.ds, T.t)], chunksize=4)
        T = T.merge(pd.DataFrame(res).reindex(columns=["ds", "t", "ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_miss", "ATM", "ATM_at0", "ATM_usd", "ATM_ask", "ATM_miss"]), on=["ds", "t"], how="left", validate="1:1")
        for c in ("ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ATM", "ATM_at0", "ATM_usd", "ATM_ask"): T[c] = T[c].astype(float)
        return T
    TB = priced(B, bd, bs); S9 = pd.read_csv(os.path.join(HERE, "svs9_trades_build_v1.csv"), usecols=["d", "t", "net", "ITM", "ATM"]).rename(columns={"ITM": "ITM_spy", "ATM": "ATM_spy", "net": "net_spy"})
    J = TB.merge(S9, on=["d", "t"], how="left", validate="1:1"); inq = J.ds.isin(C.FILES).to_numpy(); assert J.net_spy[inq].notna().all() and np.allclose(J.net[inq], J.net_spy[inq]), "bridge trades on SPY quote days are not the filed trades"; jj = J[np.isfinite(J.ITM) & np.isfinite(J.ITM_spy)]
    out["bridge"] = dict(spx=stats(TB, TB.ds.nunique() and B.ds.nunique() / 252.0), same_trades=dict(n=int(len(jj)), ITM_spx=round(float(jj.ITM.mean()), 2), ITM_spy=round(float(jj.ITM_spy.mean()), 2), corr=round(float(np.corrcoef(jj.ITM, jj.ITM_spy)[0, 1]), 3)),
                         by_dearer={k: stats(g) for k, g in TB.groupby("dearer")}, by_skew_change={k: stats(g) for k, g in TB.groupby("skew_change")})
    json.dump(out, open(RES + ".bridge", "w"), indent=1, default=float)        # the cuts and the bridge are on disk before the unseen rows are read
    nd, ns = meas(N, dayx); TN = priced(N, nd, ns); yrs = N.ds.nunique() / 252.0; A = stats(TN, yrs); x = TN[np.isfinite(TN.ITM)]
    out["partA"] = dict(all=A, years=round(yrs, 2), by_year={y: stats(g) for y, g in TN.groupby(TN.ds.str[:4])}, by_hour={"%02d:%02d" % (t // 60, t % 60): stats(g) for t, g in TN.groupby("t")},
                        by_move=dict(spy_up=dict(n=int((x.rem > 0).sum()), ITM=round(float(x.ITM[x.rem > 0].mean()), 1)), spy_down=dict(n=int((x.rem <= 0).sum()), ITM=round(float(x.ITM[x.rem <= 0].mean()), 1))), bar4=stats(TN[TN.net >= 4 - 1e-9], yrs),
                        READING="HOLDS" if A.get("priced", 0) >= 20 and A["ITM"] > 0 else "DOES NOT HOLD")
    hi_, rest = TN[TN.dearer == "HIGH"], TN[TN.dearer != "HIGH"]; sh, sr = stats(hi_, yrs), stats(rest, yrs)
    out["partB"] = dict(dearer=sh, others=sr, by_dearer={k: stats(g) for k, g in TN.groupby("dearer")}, by_skew_change={k: stats(g) for k, g in TN.groupby("skew_change")}, dearer_and_skew_falling=stats(TN[(TN.dearer == "HIGH") & (TN.skew_change == "LOW")], yrs),
                        have_value_pct=round(float((TN.dearer != "NA").mean() * 100), 1), READING="RULE HOLDS" if sh.get("priced", 0) >= 20 and sh["ITM"] > 0 and sr.get("priced", 0) and sh["ITM"] >= sr["ITM"] + 2 else "RULE DOES NOT HOLD")
    TN.to_csv(os.path.join(HERE, "hox_trades_new_v1.csv"), index=False); TB.to_csv(os.path.join(HERE, "hox_trades_bridge_v1.csv"), index=False)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); os.remove(RES + ".bridge")
    print("days", out["days"], "rows", out["rows"]); print("bridge measure:", out["bridge_measure"]); print("bridge same trades:", out["bridge"]["same_trades"]); print("bridge SPX all:", json.dumps(out["bridge"]["spx"]))
    print("bridge by dearer:", {k: (v.get("priced"), v.get("ITM")) for k, v in out["bridge"]["by_dearer"].items()}, "| by skew change:", {k: (v.get("priced"), v.get("ITM")) for k, v in out["bridge"]["by_skew_change"].items()})
    print("== PART A, 2024 - 19 Nov 2025:", json.dumps(A)); print("   bar 4:", json.dumps(out["partA"]["bar4"]))
    print("   by year:", {k: (v.get("priced"), v.get("ITM"), v.get("shares_after_cost")) for k, v in out["partA"]["by_year"].items()}, "| by hour:", {k: (v.get("priced"), v.get("ITM")) for k, v in out["partA"]["by_hour"].items()}, "| by move:", out["partA"]["by_move"]); print("   READING A:", out["partA"]["READING"])
    print("== PART B: dearer", json.dumps(sh)); print("   others", json.dumps(sr))
    print("   by dearer:", {k: (v.get("priced"), v.get("ITM"), v.get("shares_after_cost")) for k, v in out["partB"]["by_dearer"].items()}, "| by skew change:", {k: (v.get("priced"), v.get("ITM"), v.get("shares_after_cost")) for k, v in out["partB"]["by_skew_change"].items()}, "| both:", (out["partB"]["dearer_and_skew_falling"].get("priced"), out["partB"]["dearer_and_skew_falling"].get("ITM"))); print("   READING B:", out["partB"]["READING"])
