#!/usr/bin/env python3
"""PREREG_2026-12-03_timeframe-momentum-divergence_v1.md (`tf_momentum_divergence_train2_v1.py`). No model fitted; allowed dates only."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); vol = D["dec_vol"].astype(np.float64)
H.refuse(dt, "TF divergence"); assert H.keep(dt).all()
spy = np.where(sym == 0)[0]; dt, tm, vol = dt[spy], tm[spy], vol[spy]
r = L.load_rth("SPY", cols=("close",)); r["di"] = L.date_int(r["date"]); px = r.set_index(["di", "m"])["close"]
dc = r.groupby("di")["close"].last(); dlist = dc.index.to_numpy(); dpos = {d: i for i, d in enumerate(dlist)}


def p_at(d, mm): return px.get((d, mm), np.nan)


rows = []
for i in range(len(dt)):
    d, t, u = int(dt[i]), int(tm[i]), vol[i]; c0 = p_at(d, t)
    if not (c0 == c0): continue
    rec = {"date": d}
    if t >= 690 and t + 60 <= 959:                                          # pair A
        h0 = p_at(d, t - 120); l0 = p_at(d, t - 5); f = p_at(d, t + 60)
        if h0 == h0 and l0 == l0 and f == f:
            zh = np.log(c0 / h0) / (u * np.sqrt(120 / 390)); zl = np.log(c0 / l0) / (u * np.sqrt(5 / 390))
            rec["A_zh"], rec["A_zl"], rec["A_out"] = zh, zl, np.sign(zh) * (f - c0) / c0 * 68000.0
    if 615 <= t <= 900:                                                      # pair B
        k = dpos.get(d)
        if k is not None and k >= 6:                                          # 2021 closes may serve as lookback only, as in earlier builds
            prev = dc.iloc[k - 1]; prev5 = dc.iloc[k - 6]; l0 = p_at(d, t - 45); f = dc.iloc[k]
            if l0 == l0:
                zh = np.log(prev / prev5) / (u * np.sqrt(5.0)); zl = np.log(c0 / l0) / (u * np.sqrt(45 / 390))
                rec["B_zh"], rec["B_zl"], rec["B_out"] = zh, zl, np.sign(zh) * (f - c0) / c0 * 68000.0
    if len(rec) > 1: rows.append(rec)
R = pd.DataFrame(rows); R["wk"] = pd.to_datetime(R["date"].astype(str)).dt.strftime("%G%V")


def cr1(v, g):
    v = np.asarray(v, float); q = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); n = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(v) * np.sqrt(n / max(n - 1, 1))) if n > 1 else float("nan")


out = {}
for pair, nm in (("A", "1 minute against the hour (next 60 min)"), ("B", "15 minutes against the day (to the close)")):
    x0 = R[R[pair + "_zh"].notna() & (R[pair + "_zh"].abs() >= 1.0)].copy(); x0["against"] = np.sign(x0[pair + "_zh"]) * x0[pair + "_zl"] <= -1.5; out[pair] = {}
    P("\n== Pair %s, %s" % (pair, nm))
    for per, lo, hi in (("2019-2020", 0, 20201231), ("2022-2024", 20220110, 20241231), ("2025", 20250101, 20251119)):
        x = x0[(x0["date"] >= lo) & (x0["date"] <= hi)]; a = x[x["against"]]; b = x[~x["against"]]
        if len(a) < 2 or len(b) < 2: continue
        weeks = np.unique(x["wk"]); wi = {w: j for j, w in enumerate(weeks)}
        def terms(y): v = y[pair + "_out"].to_numpy(); return np.bincount([wi[w] for w in y["wk"]], weights=(v - v.mean()) / len(v), minlength=len(weeks)), float(v.mean())
        ta, ma = terms(a); tb, mb = terms(b); dd = ma - mb; p = float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks))) @ (ta - tb)) <= dd).mean())
        out[pair][per] = {"against_n": int(len(a)), "against_c": round(ma, 1), "against_se": round(cr1(a[pair + "_out"], a["date"]), 1), "rest_n": int(len(b)), "rest_c": round(mb, 1), "D": round(dd, 1), "p": p,
                          "against_days": int(a["date"].nunique())}
        q = out[pair][per]; P("   %-10s against n %5d (%d days): %+7.1f +- %5.1f | rest n %6d: %+7.1f | D %+6.1f  p %.4f" % (per, q["against_n"], q["against_days"], ma, q["against_se"], q["rest_n"], mb, dd, p))
    c = out[pair].get("2022-2024", {}); l = out[pair].get("2019-2020", {})
    out[pair]["pass"] = bool(c.get("D", 1) < 0 and c.get("p", 1) <= 0.025 and l.get("D", 1) < 0); P("   RULE: %s" % ("PASS" if out[pair]["pass"] else "NO PASS"))
json.dump(out, open(os.path.join(HERE, "n6_out", "tf_momentum_divergence_v1.json"), "w"), indent=1); P("TFDIV_END")
