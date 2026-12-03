#!/usr/bin/env python3
"""PREREG_2026-12-03_r5-quick-exits-at-push-extremes_v1.md (`r5_quick_exits_train2_v1.py`). No model fitted; no reserved period read."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "R5"); assert H.keep(dt).all()
X = Z["X1"].astype(np.float64); Y = D["Y_moves"].astype(np.float64); EX = D["Y_exm"].astype(np.int64); ENT = D["dec_entm"].astype(np.int64)
N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}; b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5)
push = (sym == 0) & (np.abs(b5) >= 1.0) & (s * X[:, N["m_rsi6_5m"]] >= 0.8) & (s * X[:, N["c_body5m"]] > 0)
rth = L.load_rth("SPY"); key = L.date_int(rth["date"]) * 1000 + rth["m"].to_numpy(np.int64)
o, h, l, c, v = (rth[x].to_numpy(float) for x in ("open", "high", "low", "close", "volume")); g = rth["date"].to_numpy()
ma20 = pd.Series(c).groupby(g).transform(lambda x: x.rolling(20, min_periods=10).mean()).to_numpy()
tp = (h + l + c) / 3.0; vw = (pd.Series(tp * v).groupby(g).cumsum() / pd.Series(v).groupby(g).cumsum().replace(0, np.nan)).to_numpy()


def failed(k, sg):
    if k < 15 or g[k - 15] != g[k]: return False
    rg = max(h[k] - l[k], 1e-9); body = abs(c[k] - o[k]) / rg
    if sg > 0: ph = h[k - 15:k].max(); return h[k] > ph and c[k] <= ph and (h[k] - max(o[k], c[k])) / rg >= 0.5 and body <= 0.3
    pl = l[k - 15:k].min(); return l[k] < pl and c[k] >= pl and (min(o[k], c[k]) - l[k]) / rg >= 0.5 and body <= 0.3


rows = []; bad = 0
for r in np.where(push)[0]:
    a = 1 if s[r] > 0 else 5; sg = s[r]; ke = int(np.searchsorted(key, dt[r] * 1000 + ENT[r])); kx = int(np.searchsorted(key, dt[r] * 1000 + EX[r, a]))
    assert key[ke] == dt[r] * 1000 + ENT[r] and key[kx] == dt[r] * 1000 + EX[r, a]
    base = sg * (c[kx] - c[ke]) / c[ke] * 68000.0
    if abs(base - Y[r, a]) > 0.5: bad += 1
    res = {"date": int(dt[r]), "base": float(Y[r, a])}
    for nm, trig in (("middle line", lambda k: sg * (c[k] - ma20[k]) < 0), ("VWAP", lambda k: np.isfinite(vw[k]) and sg * (c[k] - vw[k]) < 0), ("failed breakout", lambda k: failed(k, sg))):
        out = float(Y[r, a]); cut = False
        for k in range(ke + 1, kx):
            if trig(k):
                out = sg * (c[k + 1] - c[ke]) / c[ke] * 68000.0; cut = True; break
        res[nm] = out; res[nm + " cut"] = cut
    rows.append(res)
R = pd.DataFrame(rows); P("push trades %d; baseline rebuilt from bars differs from the dataset by more than 0.5 cents on %d" % (len(R), bad))
R["wk"] = pd.to_datetime(R["date"].astype(str)).dt.strftime("%G%V")


def cr1(x, gg):
    x = np.asarray(x, float); q = pd.Series(x - x.mean()).groupby(np.asarray(gg)).sum().to_numpy(); G = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(x) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


out = {}
for per, lo, hi in (("look 2019-2020", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025 to 19 Nov", 20250101, 20251119)):
    x = R[(R["date"] >= lo) & (R["date"] <= hi)]; o2 = {"trades": int(len(x)), "baseline_after_cost": round(float(x["base"].mean() - 9), 1), "baseline_se": round(cr1(x["base"], x["date"]), 1)}
    P("\n== %s: %d trades | baseline %+.1f +- %.1f cents after cost" % (per, len(x), o2["baseline_after_cost"], o2["baseline_se"]))
    for nm in ("middle line", "VWAP", "failed breakout"):
        dd = (x[nm] - x["base"]).to_numpy(); ws = pd.Series(dd - dd.mean()).groupby(x["wk"].to_numpy()).sum().to_numpy() / len(dd)
        p = float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(ws))) @ ws) >= dd.mean()).mean())
        cutm = x[nm + " cut"].to_numpy()
        o2[nm] = {"after_cost": round(float(x[nm].mean() - 9), 1), "se": round(cr1(x[nm], x["date"]), 1), "minus_baseline": round(float(dd.mean()), 1), "p": p, "cut_pct": round(100 * float(cutm.mean()), 1),
                  "cut_trades_baseline": round(float(x["base"][cutm].mean()), 1) if cutm.any() else None, "cut_trades_rule": round(float(x[nm][cutm].mean()), 1) if cutm.any() else None}
        q = o2[nm]; P("   %-16s %+7.1f +- %5.1f after cost | minus baseline %+6.1f (p %.4f) | cuts %4.1f%% of trades: those made %s under the baseline, %s under the rule" % (nm, q["after_cost"], q["se"], q["minus_baseline"], p, q["cut_pct"], q["cut_trades_baseline"], q["cut_trades_rule"]))
    out[per] = o2
c = out["check 2022-2024"]; l = out["look 2019-2020"]
out["rule"] = {nm: bool(c[nm]["minus_baseline"] > 0 and c[nm]["p"] <= 0.017 and l[nm]["minus_baseline"] > 0) for nm in ("middle line", "VWAP", "failed breakout")}
P("\nRULE (each separately): %s" % out["rule"]); json.dump(out, open(os.path.join(HERE, "n6_out", "r5_quick_exits_v1.json"), "w"), indent=1); P("R5_END")
