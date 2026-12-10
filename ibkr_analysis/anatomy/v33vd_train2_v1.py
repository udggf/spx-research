#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-volatile-days-2019-2020_v1.md (+ Amendment 1): the plain push's 2019-2020 trades (step 2) split by
u = SPY's dec_vol / median dec_vol of all rows of the four symbols (SPY, QQQ, IWM, DIA) from earlier sessions (causal; v2's u used the same pooled
median over its training rows), at the 2022-2025 thresholds 0.8 / 1.3, in SPY cents and at real same-day bid / ask. Writes v33_out/v33vd_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
OUT = os.path.join(HERE, "v33_out"); LAST = 20201222
T = pd.read_csv(os.path.join(OUT, "v33p2_trades.csv")); assert len(T) == 525 and int(T["priced"].sum()) == 288; HO.refuse(T["date"].to_numpy(), "v33vd trades")
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); sym = D["dec_sym"].astype(int); dvol = D["dec_vol"].astype(np.float64)
m = (dt <= LAST) & HO.keep(dt); dt, sym, dvol = dt[m], sym[m], dvol[m]; HO.refuse(dt, "v33vd dec_vol")                  # audit 2: cut before any use
s = sym == 0; day_vol = pd.Series(dvol[s]).groupby(dt[s]).agg(["min", "max"]); assert np.allclose(day_vol["min"], day_vol["max"]), "dec_vol not constant within a day"
dv = day_vol["min"]; sess = np.unique(dt)
pos = {int(d): i for i, d in enumerate(sess)}; o = np.argsort(dt, kind="stable"); dts, vols = dt[o], dvol[o]
ref_pool = pd.Series([np.median(vols[:np.searchsorted(dts, d)]) if pos[int(d)] >= 60 else np.nan for d in dv.index], index=dv.index)   # audit 1: four symbols, rows of earlier sessions
ref_spy = pd.Series([np.median(dv.to_numpy()[:i]) if i >= 60 else np.nan for i in range(len(dv))], index=dv.index)                    # SPY only, for comparison
T["u"] = (dv / ref_pool).reindex(T["date"]).to_numpy(); T["u_spy"] = (dv / ref_spy).reindex(T["date"]).to_numpy()


def band(u):
    return np.where(~np.isfinite(u), "none", np.where(u >= 1.3, "volatile", np.where(u < 0.8, "calm", "normal")))


T["band"] = band(T["u"]); T["band_spy"] = band(T["u_spy"])


def cr1(v, g):
    v = np.asarray(v, float); s_ = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s_)
    return float(np.sqrt((s_ ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def summ(x, n=4000, seed=31):
    o = {"trades": int(len(x)), "spy_c": round(float(x["result_c"].mean()), 2) if len(x) else None, "spy_se": round(cr1(x["result_c"], x["date"]), 2) if len(x) > 1 else None}
    p = x[x["priced"] == True]  # noqa: E712
    o["priced"] = int(len(p))
    if len(p) >= 10:
        days = np.unique(p["date"]); g = p.groupby("date"); u = g["usd"].sum().reindex(days).to_numpy(); pr = g["prem"].sum().reindex(days).to_numpy()
        i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); b = 100.0 * u[i].sum(1) / pr[i].sum(1)
        o.update(rop_pct=round(100.0 * float(p["usd"].sum() / p["prem"].sum()), 2), lo95=round(float(np.percentile(b, 2.5)), 2), hi95=round(float(np.percentile(b, 97.5)), 2),
                 usd_mean=round(float(p["usd"].mean()), 2), days=int(len(days)))
    return o


out = {"band_counts_pooled": T["band"].value_counts().to_dict(), "band_counts_spy_only": T["band_spy"].value_counts().to_dict(),
       "crosstab": pd.crosstab(T["band"], T["band_spy"]).to_dict()}
for b in ("volatile", "normal", "calm", "none"):
    x = T[T["band"] == b]; out[b] = {"all": summ(x), "without_covid": summ(x[~x["covid"]]), "by_year_trades": x["date"].floordiv(10000).value_counts().sort_index().to_dict()}
v = out["volatile"]
out["PASS"] = bool(v["all"].get("lo95", -1) > 0 and v["all"].get("rop_pct", -1) > 0 and v["without_covid"].get("rop_pct", -1) > 0 and v["without_covid"]["priced"] >= 30)
json.dump(out, open(os.path.join(OUT, "v33vd_result.json"), "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str)); print("V33VD_END")
