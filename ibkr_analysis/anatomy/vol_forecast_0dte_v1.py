"""Test 2 (PREREG_2026-11-26_vol-forecast-tests_v1.md): same-day options, forecast realised volatility against implied volatility.
Fit 2016-19, read 2020-23. Laptop:  py -3.14 -I -X utf8 vol_forecast_0dte_v1.py <rev0_mm dir> <greek_edge out dir>"""
import json, math, os, sys
import numpy as np, pandas as pd

MM, OUT = sys.argv[1:3]; sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

YR = 252 * 390; LOG = open(os.path.join(OUT, "vol_forecast_0dte.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


T = pd.read_csv(os.path.join(OUT, "greek_edge_0dte_rows.csv.gz"), dtype={"date": str, "year": str})
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DI = {str(x): i for i, x in enumerate(PAN.DAYS)}
st = lambda hm: int(hm[:2]) * 60 + int(hm[3:]) - 570
EXIT = st("15:55"); rv_fwd = []
for r in T.itertuples():
    i = DI[r.date]; t = st(r.stamp); px = GC[i, t - 1:EXIT]; lr = np.diff(np.log(px)); rv_fwd.append(math.sqrt(np.mean(lr ** 2) * YR) if len(lr) > 5 else np.nan)
T["rv_fwd"] = rv_fwd
iv = T.iv
X = pd.DataFrame(dict(l_rvprev=np.log(iv / T.f_iv_rvprev), l_rvday=np.log(iv / T.f_iv_rvday), l_rv30=np.log(iv / T.f_iv_rv30), l_vix=np.log(iv / T.f_iv_vix),
                      l_vix9=np.log(iv / T.f_iv_vix9), gexz=T.f_gexz, fomc=T.f_fomc, mon=T.f_mon, fri=T.f_fri, t12=T.f_t12, t14=T.f_t14, t15=T.f_t15))
y = np.log(T.rv_fwd)
ok = np.isfinite(y) & np.isfinite(np.log(iv))
tr = ok & (T.year <= "2019").values; te = ok & (T.year >= "2020").values
med = X[tr].median(); X = X.replace([np.inf, -np.inf], np.nan).fillna(med)
A_ = np.c_[np.ones(tr.sum()), X[tr].values]; w = np.linalg.lstsq(A_, y[tr].values, rcond=None)[0]
f = np.c_[np.ones(len(X)), X.values] @ w; T["l_fc"] = f; T["E"] = f - np.log(iv)
P(f"rows: fit 2016-19 {int(tr.sum())}, read 2020-23 {int(te.sum())}")
P("weights: " + ", ".join(f"{k} {v:+.3f}" for k, v in zip(["const"] + list(X.columns), w)))
Te = T[te].copy()
c_fc = np.corrcoef(Te.l_fc, np.log(Te.rv_fwd))[0, 1]; c_iv = np.corrcoef(np.log(Te.iv), np.log(Te.rv_fwd))[0, 1]
res_iv = np.log(Te.rv_fwd) - np.log(Te.iv); c_extra = np.corrcoef(Te.E, res_iv)[0, 1]
P(f"\nforecast quality 2020-23 (logs): forecast vs realised {c_fc:.3f}; implied volatility alone vs realised {c_iv:.3f}; "
  f"E (forecast minus implied) vs (realised minus implied) {c_extra:+.3f}")
P(f"realised / implied on average: {np.exp(res_iv.mean()):.3f} (below 1 = options priced above the movement that followed)")
Te["q"] = pd.qcut(Te.E.rank(method="first"), 5, labels=False)
for k, g in Te.groupby("q"):
    P(f"  E fifth {k + 1}: n {len(g):4d} realised/implied {np.exp((np.log(g.rv_fwd) - np.log(g.iv)).mean()):.3f} | Y1 hedged {100 * g.y1.mean():+6.1f}% | "
      f"Y2 long straddle crossed {100 * g.y2.mean():+6.1f}% | Y3 short fly crossed {100 * g.y3.mean():+6.1f}%")
rng = np.random.default_rng(26)


def lead(g, col):
    g = g.dropna(subset=[col]); x = g[col].values
    dd = g.groupby("date")[col].agg(["sum", "size"]); S_, N_ = dd["sum"].values, dd["size"].values; m = len(dd)
    idx = rng.integers(0, m, (20000, m)); lb = float(np.percentile(S_[idx].sum(1) / N_[idx].sum(1), 5))
    h1, h2 = g[g.year <= "2021"][col].values, g[g.year >= "2022"][col].values; wo2 = float(np.sort(x)[:-2].mean())
    ok_ = bool(x.mean() > 0 and lb > 0 and h1.mean() > 0 and h2.mean() > 0 and wo2 > 0)
    return dict(n=int(len(x)), mean=round(100 * float(x.mean()), 2), bound95=round(100 * lb, 2), h1=round(100 * float(h1.mean()), 2), h2=round(100 * float(h2.mean()), 2), wo2=round(100 * wo2, 2), lead=ok_)


RES = dict(corr_forecast=round(float(c_fc), 3), corr_implied=round(float(c_iv), 3), corr_extra=round(float(c_extra), 3), LONG=lead(Te[Te.q == 4], "y2"), SHORT=lead(Te[Te.q == 0], "y3"))
P(f"\nLONG LEAD (top fifth of E, long straddle crossed): {RES['LONG']}\nSHORT LEAD (bottom fifth of E, short $2 iron butterfly crossed): {RES['SHORT']}")
json.dump(RES, open(os.path.join(OUT, "vol_forecast_0dte_result.json"), "w"), indent=1); P("done")
