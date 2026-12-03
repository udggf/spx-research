#!/usr/bin/env python3
"""PREREG_2026-12-03_r3-vetoes-at-push-extremes_v1.md (`r3_vetoes_train2_v1.py`). No model fitted; no reserved period read."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "R3"); assert H.keep(dt).all()
X = Z["X1"].astype(np.float64); XM = Z["XM"].astype(np.float64); Y = D["Y_moves"].astype(np.float64)
N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}; b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5)
push = (sym == 0) & (np.abs(b5) >= 1.0) & (s * X[:, N["m_rsi6_5m"]] >= 0.8) & (s * X[:, N["c_body5m"]] > 0)
cont = np.where(s > 0, Y[:, 1], Y[:, 5])
fomc = {int(x.strip().replace("-", "")) for x in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if x.strip()}
v_fed = np.isin(dt, list(fomc)) & (tm >= 835) & (tm <= 920)
peers = ["QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]; pr5 = np.column_stack([XM[:, 3 * L.XS.index(p)] for p in peers])
same = (s[:, None] * pr5 >= 1.0).sum(axis=1); v_iso = same <= 3; v_co = same >= 6

rows = np.where(push)[0]; rth = L.load_rth("SPY"); key = L.date_int(rth["date"]) * 1000 + rth["m"].to_numpy(np.int64)
o, h, l, c = (rth[x].to_numpy(float) for x in ("open", "high", "low", "close")); dd = rth["date"].to_numpy()
fb = rth.assign(g=(rth["m"] - 571) // 5).groupby(["date", "g"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), n=("m", "size")).reset_index()
fb = fb[fb["n"] == 5].reset_index(drop=True); fkey = L.date_int(fb["date"]) * 1000 + fb["m"].to_numpy(np.int64); fd = fb["date"].to_numpy()
fo, fh, fl, fc = (fb[x].to_numpy(float) for x in ("o", "h", "l", "c"))


def ldc(O, Hh, Ll, C, Dd, k, lb, sg):
    if k - lb < 0 or Dd[k - lb] != Dd[k]: return False
    rg = max(Hh[k] - Ll[k], 1e-9); body = abs(C[k] - O[k]) / rg
    if sg > 0:
        ph = Hh[k - lb:k].max(); return Hh[k] > ph and C[k] <= ph and (Hh[k] - max(O[k], C[k])) / rg >= 0.5 and body <= 0.3
    pl = Ll[k - lb:k].min(); return Ll[k] < pl and C[k] >= pl and (min(O[k], C[k]) - Ll[k]) / rg >= 0.5 and body <= 0.3


v_ldc = np.zeros(len(dt), bool)
for r in rows:
    k = int(np.searchsorted(key, dt[r] * 1000 + tm[r])); assert key[k] == dt[r] * 1000 + tm[r]
    j = int(np.searchsorted(fkey, dt[r] * 1000 + tm[r], side="right")) - 1
    v_ldc[r] = ldc(o, h, l, c, dd, k, 15, s[r]) or (j >= 0 and fkey[j] // 1000 == dt[r] and ldc(fo, fh, fl, fc, fd, j, 3, s[r]))
wk = pd.to_datetime(pd.Series(dt).astype(str)).dt.strftime("%G%V").to_numpy()


def cr1(v, g):
    v = np.asarray(v, float)
    if len(v) < 2: return float("nan")
    q = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1)))


def test(base, v):
    a, b = base & v, base & ~v
    if a.sum() < 2 or b.sum() < 2: return {"n_veto": int(a.sum()), "n_rest": int(b.sum())}
    weeks = np.unique(wk[base]); wi = {w: i for i, w in enumerate(weeks)}
    def terms(m): x = cont[m]; return np.bincount([wi[w] for w in wk[m]], weights=(x - x.mean()) / m.sum(), minlength=len(weeks)), float(x.mean())
    ta, ma = terms(a); tb, mb = terms(b); d = ma - mb
    p = float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks))) @ (ta - tb)) <= d).mean())
    return {"n_veto": int(a.sum()), "n_rest": int(b.sum()), "veto_c": round(ma, 1), "veto_se": round(cr1(cont[a], dt[a]), 1), "rest_c": round(mb, 1), "D": round(d, 1), "p": p}


out = {}
for nm, lo, hi in (("look 2019-2020", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025 to 19 Nov", 20250101, 20251119)):
    base = push & (dt >= lo) & (dt <= hi); out[nm] = {}; P("\n== %s: %d push moments; push-direction trade %+.1f cents before cost" % (nm, base.sum(), cont[base].mean()))
    for vn, v in (("Fed window", v_fed), ("isolated push", v_iso), ("co-jump (reported)", v_co), ("failed breakout", v_ldc)):
        t = test(base, v); out[nm][vn] = t
        P("   %-20s %s" % (vn, "veto %d / rest %d (too few)" % (t["n_veto"], t["n_rest"]) if "D" not in t else "veto n %4d: %+7.1f +- %5.1f | rest n %4d: %+7.1f | D %+7.1f  p %.4f" % (t["n_veto"], t["veto_c"], t["veto_se"], t["n_rest"], t["rest_c"], t["D"], t["p"])))
rule = {}
for vn in ("Fed window", "isolated push", "failed breakout"):
    c = out["check 2022-2024"][vn]; l = out["look 2019-2020"][vn]
    rule[vn] = bool("D" in c and c["D"] < 0 and c["p"] <= 0.017 and "D" in l and l["D"] < 0)
out["rule"] = rule; P("\nRULE (each veto separately): %s" % rule)
json.dump(out, open(os.path.join(HERE, "n6_out", "r3_vetoes_v1.json"), "w"), indent=1); P("R3_END")
