#!/usr/bin/env python3
"""PREREG_2026-12-03_r4-option-flow-at-push-extremes_v1.md (`r4_option_flow_train2_v1.py`). No model fitted; no reserved period read."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "R4"); assert H.keep(dt).all()
X = Z["X1"].astype(np.float64); Y = D["Y_moves"].astype(np.float64); N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}
b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5)
push = (sym == 0) & (np.abs(b5) >= 1.0) & (s * X[:, N["m_rsi6_5m"]] >= 0.8) & (s * X[:, N["c_body5m"]] > 0) & (dt <= 20231229)
cont = np.where(s > 0, Y[:, 1], Y[:, 5]); OD = os.path.join(L.MM, "in", "opra_0dte")
rows = np.where(push)[0]; flow = np.full(len(dt), np.nan); ntr = np.zeros(len(dt), int); cache = {}
for r in rows:
    d = pd.to_datetime(str(dt[r])).date(); f = os.path.join(OD, "%s.parquet" % d.isoformat())
    if not os.path.exists(f): continue
    if d not in cache:
        cache.clear(); q = pd.read_parquet(f, columns=["ts_event", "price", "size", "bid_px_00", "ask_px_00", "symbol"])
        ny = pd.to_datetime(q["ts_event"]).dt.tz_convert("America/New_York"); q["mm"] = (ny.dt.hour * 60 + ny.dt.minute + ny.dt.second / 60.0).to_numpy()
        body = q["symbol"].str.strip().str[-15:]; q["dir"] = np.where(body.str[6] == "C", 1.0, -1.0); mid = (q["bid_px_00"] + q["ask_px_00"]) / 2.0
        q["sg"] = np.where(q["price"] >= q["ask_px_00"], 1.0, np.where(q["price"] <= q["bid_px_00"], -1.0, np.sign(q["price"] - mid)))
        q = q[np.isfinite(q["sg"]) & (q["size"] > 0)]; cache[d] = q
    q = cache[d]; w = q[(q["mm"] >= tm[r] - 15) & (q["mm"] < tm[r])]
    if len(w): flow[r] = float((w["sg"] * w["dir"] * w["size"]).sum() / w["size"].sum()); ntr[r] = len(w)
have = push & np.isfinite(flow); conf = have & (s * flow > 0)
P("push moments to 2023: %d; with option trades in the 15 minutes before: %d (median %d trades)" % (push.sum(), have.sum(), int(np.median(ntr[have])) if have.any() else 0))
wk = pd.to_datetime(pd.Series(dt).astype(str)).dt.strftime("%G%V").to_numpy()


def cr1(v, g):
    v = np.asarray(v, float); q = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


out = {}
for nm, lo, hi in (("look Dec 2018 - 2020", 0, 20201231), ("check 2022-2023", 20220110, 20231229)):
    base = have & (dt >= lo) & (dt <= hi); a = base & conf; b = base & ~conf
    weeks = np.unique(wk[base]); wi = {x: i for i, x in enumerate(weeks)}
    def terms(m): v = cont[m]; return np.bincount([wi[x] for x in wk[m]], weights=(v - v.mean()) / m.sum(), minlength=len(weeks)), float(v.mean())
    ta, ma = terms(a); tb, mb = terms(b); d = ma - mb; p = float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks))) @ (ta - tb)) >= d).mean())
    out[nm] = {"moments": int(base.sum()), "confirmed": {"n": int(a.sum()), "c": round(ma, 1), "se": round(cr1(cont[a], dt[a]), 1)}, "unconfirmed": {"n": int(b.sum()), "c": round(mb, 1), "se": round(cr1(cont[b], dt[b]), 1)}, "D": round(d, 1), "p": p}
    P("\n== %s: %d moments | confirmed n %d: %+.1f +- %.1f cents | unconfirmed n %d: %+.1f +- %.1f | D %+.1f, one-sided p %.4f" % (nm, base.sum(), a.sum(), ma, out[nm]["confirmed"]["se"], b.sum(), mb, out[nm]["unconfirmed"]["se"], d, p))
c = out["check 2022-2023"]; l = out["look Dec 2018 - 2020"]; out["pass"] = bool(c["D"] > 0 and c["p"] <= 0.05 and l["D"] > 0)
P("\nRULE: %s" % ("PASS" if out["pass"] else "NO PASS")); json.dump(out, open(os.path.join(HERE, "n6_out", "r4_option_flow_v1.json"), "w"), indent=1); P("R4_END")
