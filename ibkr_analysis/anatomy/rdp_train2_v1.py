#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-rsi-down-puts_v1.md: busy hour + 'N2 RSI 1-hour turns low' vote down, as single same-day puts (SPY 2017-23, SPX 2024-25). ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hbr_train2_v1 as R
import hbp_train2_v1 as PP
RES = os.path.join(HERE, "rdp_result_v1.json"); SRC = ("early", "check", "build"); N2, N3, N4 = "N2 RSI 1-hour turns low", "N3 bigger chart turns stretched low", "N4 daily Bollinger turns low"; PERS = ("2017-18", "2019-20", "2022-23", "2024-25")
COLS = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_miss", "ATM"]


def spx(job):
    o = O.one(job); r = dict(ds=job[0], t=job[1])
    for arm in ("ITM", "ATM"):
        L = o["legs"].get(arm + "_P")
        if L is None: r[arm + "_miss"] = "entry"; continue
        a = L["ask"]; r[arm + "_ask"] = a
        if L["X60"] is None: r[arm + "_miss"] = "exit"; r[arm + "_at0"] = (0.0 - a - O.COMM) / a * 100; continue
        r[arm] = (L["X60"] - a - O.COMM) / a * 100; r[arm + "_at0"] = r[arm]; r[arm + "_usd"] = (L["X60"] - a - O.COMM) * 100
    return r


def cell(X):
    x = X[np.isfinite(X.ITM)]
    if not len(x): return dict(signals=int(len(X)), priced=0)
    dn = x[x.rem < 0]; up = x[x.rem >= 0]
    return dict(signals=int(len(X)), priced=int(len(x)), ITM=round(float(x.ITM.mean()), 2), win=round(float((x.ITM > 0).mean() * 100)), median=round(float(x.ITM.median()), 1), score=round(H.score(x.ITM.to_numpy(), x.d.to_numpy()), 2) if len(x) >= 20 else None,
                ATM=round(float(x.ATM.mean()), 2) if x.ATM.notna().any() else None, shares_sold_after_cost=round(float(-x.rem.mean() - 9.0), 1), down_hours_pct=round(float((x.rem < 0).mean() * 100)),
                put_when_down=round(float(dn.ITM.mean()), 1) if len(dn) else None, put_when_up=round(float(up.ITM.mean()), 1) if len(up) else None, miss_exit=int((X.ITM_miss == "exit").sum()), best=round(float(x.ITM.max())), worst=round(float(x.ITM.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    sp = pd.read_csv(os.path.join(R.IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(R.IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); parts = []
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        D["ups"] = sum((D["v_" + k] == 1).astype(int) for k in H.ALL); D = D[(D["v_" + N2] == -1) & np.isfinite(D.rem)].reset_index(drop=True); D["rv60"] = B.rv60_of(p, D); D = D[D.rv60 > D.t.map(lambda s: B.CUT[s][1])].reset_index(drop=True)
        D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]; D["rel"] = R.prior_flag(D.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()); D["vix"] = R.prior_flag(D.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); D.loc[D.d > int(vx.di.max()) + 5, "vix"] = np.nan
        HO.refuse(D.d.to_numpy(), "rsi down puts"); spyq = D[D.d <= 20231229]
        if len(spyq):
            lo, hi = S5.SPAN[p]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
            assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; cand = spyq[spyq.ds.isin(sorted(set(files) - S5.HALF))]
            with Pool(4) as pool: res = [r for rs in pool.map(PP.day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
            Xk = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1"); Xk["inst"] = "SPY"; parts.append(Xk); print(p, "SPY signals", len(spyq), "on quote days", len(cand))
        n = D[D.d >= 20240102]
        if len(n):
            assert max(O.FILES) <= "2025-11-19"; cand = n[n.ds.isin(set(O.FILES) - O.HALF)]
            with Pool(4) as pool: res = pool.map(spx, [(ds, int(t)) for ds, t in zip(cand.ds, cand.t)], chunksize=4)
            Xk = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1"); Xk["inst"] = "SPX"; parts.append(Xk); print(p, "SPX signals", len(n), "on quote days", len(cand))
    A = pd.concat(parts, ignore_index=True)
    for c in COLS:
        if not c.endswith("_miss"): A[c] = A[c].astype(float)
    A["per"] = np.where(A.d < 20190101, "2017-18", np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25"))); A["y"] = A.d // 10000
    hp = os.path.join(HERE, "hbp_trades_v1.csv"); old = set(zip(*[pd.read_csv(hp)[c] for c in ("d", "t")])) if os.path.exists(hp) else set(); A["priced_before"] = [(d, t) in old for d, t in zip(A.d, A.t)]
    A["REG"] = np.where(A.d > 20231229, "2024-25 (trend not labelled)", np.where(~np.isfinite(A.rel), "none", np.where(A.rel > 1, "above 200d", "below 200d"))) + np.where(~np.isfinite(A.vix), "", np.where(A.vix > 20, ", VIX > 20", ", VIX <= 20")); A.to_csv(os.path.join(HERE, "rdp_trades_v1.csv"), index=False)
    c = cell(A); per = {p: cell(A[A.per == p]) for p in PERS}; big = [p for p in PERS if per[p].get("priced", 0) >= 10]; npos = sum(per[p].get("priced", 0) > 0 and per[p]["ITM"] > 0 for p in PERS); sc = c.get("score") or 0.0
    word = "TOO FEW" if c.get("priced", 0) < 40 else "PASS" if (c["priced"] >= 60 and all(per[p]["ITM"] > 0 for p in big) and sc >= 2.0) else "LEAN" if (c["ITM"] > 0 and npos >= 3 and sc >= 1.0) else "FAIL"
    out = dict(WORD=word, pooled=c, period=per, a_year=round(c.get("priced", 0) / 6.8, 1), year={int(y): cell(g) for y, g in A.groupby("y")}, slot={int(s): cell(g) for s, g in A.groupby("t")}, regime={r: cell(g) for r, g in A.groupby("REG")},
               beside={"no up vote at all": cell(A[A.ups == 0]), "with an up vote": cell(A[A.ups > 0]), "RSI + bigger chart or daily Bollinger also down": cell(A[(A["v_" + N3] == -1) | (A["v_" + N4] == -1)]), "RSI down alone of the three": cell(A[(A["v_" + N3] != -1) & (A["v_" + N4] != -1)]),
                       "priced before (calm puts)": cell(A[A.priced_before]), "never priced": cell(A[~A.priced_before])})
    print("MAIN", word, json.dumps(c)); print("   period", {p: (v.get("priced"), v.get("ITM"), v.get("shares_sold_after_cost")) for p, v in per.items()}, "| a year", out["a_year"])
    print("   year", {y: (v.get("priced"), v.get("ITM")) for y, v in out["year"].items()}); print("   slot", {s: (v.get("priced"), v.get("ITM")) for s, v in out["slot"].items()}); print("   regime", {r: (v.get("priced"), v.get("ITM")) for r, v in out["regime"].items()})
    for k, v in out["beside"].items(): print("   beside |", k, json.dumps(v))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
