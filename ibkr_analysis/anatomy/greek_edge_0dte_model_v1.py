"""Full Greek check, Part 1 reading: variance premium, quintile tables (2016-19), ridge model fitted on 2016-19 and read on 2020-23
(PREREG_2026-11-26_greek-edge-0dte_v1.md). Laptop:  py -3.14 -I -X utf8 greek_edge_0dte_model_v1.py <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

OUT = sys.argv[1]; LOG = open(os.path.join(OUT, "greek_edge_0dte_model.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


T = pd.read_csv(os.path.join(OUT, "greek_edge_0dte_rows.csv.gz"), dtype={"date": str, "year": str}).sort_values(["date", "stamp"]).reset_index(drop=True)
TR, TE = T[T.year <= "2019"].copy(), T[T.year >= "2020"].copy()
P(f"rows {len(T)} ({T.date.nunique()} days); fit 2016-19 {len(TR)}, read 2020-23 {len(TE)}")
P("\n=== Is there a Greek edge at all? Delta-hedged ATM straddle held to 15:55, at mid (Y1), % of the entry price ===")
for lab, g in (("2016-19", TR), ("2020-23", TE)):
    P(f"  {lab}: " + " | ".join(f"{s} {100 * x.y1.mean():+5.1f}% (median {100 * x.y1.median():+5.1f}%, win {100 * (x.y1 > 0).mean():.0f}%; movement earned {100 * x.gamma_gain_pct.mean():.0f}% vs decay paid {100 * x.decay_paid_pct.mean():.0f}%; IV {100 * x.iv.median():.0f}%)"
                            for s, x in g.groupby("stamp")))
P("  unhedged long straddle crossed (Y2): " + " | ".join(f"{lab} {100 * g.y2.mean():+.1f}%" for lab, g in (("2016-19", TR), ("2020-23", TE))) +
  "; short $2 iron butterfly crossed (Y3, on risk): " + " | ".join(f"{lab} {100 * g.y3.mean():+.1f}%" for lab, g in (("2016-19", TR), ("2020-23", TE))))
FEAT = ["f_iv", "f_iv_vix", "f_iv_vix9", "f_iv_rv30", "f_iv_rvday", "f_iv_rvprev", "f_skew", "f_move_ratio", "f_iv_chg", "f_gexz", "f_vix_chg", "f_fomc", "f_mon", "f_fri", "f_t12", "f_t14", "f_t15"]
LOGF = {"f_iv", "f_iv_vix", "f_iv_vix9", "f_iv_rv30", "f_iv_rvday", "f_iv_rvprev", "f_move_ratio"}


def prep(D, ref):
    X = pd.DataFrame(index=D.index)
    for f in FEAT:
        x = D[f].astype(float)
        if f in LOGF:
            x = np.log(x.where(x > 0))
        X[f] = x
    return X


XR, XE = prep(TR, TR), prep(TE, TR)
lo, hi = XR.quantile(0.01), XR.quantile(0.99); XR = XR.clip(lo, hi, axis=1); XE = XE.clip(lo, hi, axis=1)
med = XR.median(); XR = XR.fillna(med); XE = XE.fillna(med); mu, sd = XR.mean(), XR.std().replace(0, 1); ZR = ((XR - mu) / sd).values; ZE = ((XE - mu) / sd).values
P("\n=== 2016-19 quintile tables (descriptive): mean Y1 by quintile of the feature ===")
for f in ("f_iv_rv30", "f_iv_rvprev", "f_iv_vix", "f_skew", "f_move_ratio", "f_iv_chg", "f_gexz"):
    q = pd.qcut(XR[f].rank(method="first"), 5, labels=False); m = TR.y1.groupby(q.values).mean()
    P(f"  {f:14s} " + "  ".join(f"Q{k + 1} {100 * v:+5.1f}%" for k, v in m.items()))
yr = TR.y1.clip(TR.y1.quantile(0.01), TR.y1.quantile(0.99)).values; ym = yr.mean()
days = TR.date.values; ud = np.unique(days); folds = np.array_split(ud, 5); best = None
for lam in (0.1, 1, 10, 100, 1000, 10000):
    err = 0.0
    for k in range(1, 5):                                                     # time-ordered: fit on folds before k, score fold k
        trm = np.isin(days, np.concatenate(folds[:k])); tem = np.isin(days, folds[k]); A_ = ZR[trm]; y_ = yr[trm] - yr[trm].mean()
        w = np.linalg.solve(A_.T @ A_ + lam * np.eye(A_.shape[1]), A_.T @ y_); err += float(np.mean((yr[tem] - yr[trm].mean() - ZR[tem] @ w) ** 2))
    if best is None or err < best[1]:
        best = (lam, err)
lam = best[0]; w = np.linalg.solve(ZR.T @ ZR + lam * np.eye(ZR.shape[1]), ZR.T @ (yr - ym))
P(f"\nridge penalty chosen inside 2016-19: {lam}; weights: " + ", ".join(f"{f} {v:+.3f}" for f, v in sorted(zip(FEAT, w), key=lambda z: -abs(z[1]))))
TE["score"] = ZE @ w + ym


def auc(s, y):
    r = pd.Series(s).rank().values; pos = y > 0; n1, n0 = pos.sum(), (~pos).sum()
    return float((r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan


P(f"\n=== Read on 2020-23 ===\nAUC for the sign of Y1: {auc(TE.score.values, TE.y1.values):.3f}; correlation of score with Y1: {np.corrcoef(TE.score, TE.y1)[0, 1]:+.3f}")
TE["q"] = pd.qcut(TE.score.rank(method="first"), 5, labels=False)
for k, g in TE.groupby("q"):
    P(f"  score fifth {k + 1}: n {len(g):4d} Y1 hedged {100 * g.y1.mean():+6.1f}% | Y2 long straddle crossed {100 * g.y2.mean():+6.1f}% | Y3 short fly crossed {100 * g.y3.mean():+6.1f}%")
rng = np.random.default_rng(26); RES = dict(lam=lam, auc=auc(TE.score.values, TE.y1.values))


def lead(g, col):
    g = g.dropna(subset=[col]); x = g[col].values
    if len(x) < 20:
        return dict(n=int(len(x)), lead=False)
    dd = g.groupby("date")[col].agg(["sum", "size"]); S_, N_ = dd["sum"].values, dd["size"].values; m = len(dd)
    idx = rng.integers(0, m, (20000, m)); lb = float(np.percentile(S_[idx].sum(1) / N_[idx].sum(1), 5))
    h1, h2 = g[g.year <= "2021"][col].values, g[g.year >= "2022"][col].values; wo2 = float(np.sort(x)[:-2].mean())
    ok = bool(x.mean() > 0 and lb > 0 and len(h1) and len(h2) and h1.mean() > 0 and h2.mean() > 0 and wo2 > 0)
    return dict(n=int(len(x)), mean=round(100 * float(x.mean()), 2), bound95=round(100 * lb, 2), h1=round(100 * float(h1.mean()), 2) if len(h1) else None,
                h2=round(100 * float(h2.mean()), 2) if len(h2) else None, wo2=round(100 * wo2, 2), lead=ok)


RES["LONG"] = lead(TE[TE.q == 4], "y2"); RES["SHORT"] = lead(TE[TE.q == 0], "y3")
P(f"\nLONG LEAD (top fifth, unhedged straddle crossed): {RES['LONG']}\nSHORT LEAD (bottom fifth, $2 iron butterfly crossed): {RES['SHORT']}")
json.dump(RES, open(os.path.join(OUT, "greek_edge_0dte_result.json"), "w"), indent=1, default=str); P("done")
