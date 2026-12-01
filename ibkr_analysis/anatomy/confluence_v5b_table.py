"""Cycle 5b look: SPY iron butterflies on STRUCT-TUNE only (2025-11-03..2026-04-30). % of capital at risk; books hold one structure at a time."""
import numpy as np, pandas as pd
A = pd.read_parquet("confluence_v5b_ironfly_spy_TUNE.parquet"); P = pd.read_parquet("confluence_v3_preds.parquet"); F = pd.read_parquet("confluence_v1_feats.parquet", columns=["date", "e", "c", "P_est"])
A["e"] = A.e.astype("int16"); M = A.merge(P[["date", "e", "s_mv"]], on=["date", "e"]).merge(F, on=["date", "e"])
M["ratio"] = (M.s_mv * (M.P_est / 0.398942) / M.c) / (M.strad / M.K); M["hour"] = M.e // 60; M["half"] = np.where(M.date < "2026-02-01", "Nov-Jan", "Feb-Apr")
def book(D, col, xm):
    out = []
    for d, g in D.sort_values(["date", "e"]).groupby("date"):
        busy = -1
        for e, r, x, rk in zip(g.e.values, g[col].values, g[xm].values, g.risk.values):
            if e <= busy or not np.isfinite(r): continue
            busy = x; out.append((d, r, r / 100 * rk * 100))
    return pd.DataFrame(out, columns=["date", "ret", "usd"])
def show(nm, T):
    if len(T) < 5: print(f"{nm:46s} n {len(T)}"); return
    r = np.sort(T.ret.values); dd = T.groupby("date").usd.sum(); cum = dd.cumsum(); mdd = (cum - cum.cummax()).min()
    print(f"{nm:46s} n {len(T):4d} days {T.date.nunique():3d} win {(T.ret>0).mean()*100:3.0f}% mean {T.ret.mean():+6.2f}% of risk | Nov-Jan {T[T.date<'2026-02-01'].ret.mean():+6.2f}% Feb-Apr {T[T.date>='2026-02-01'].ret.mean():+6.2f}% | w/o best 3 {r[:-3].mean():+6.2f}% | worst {r[0]:+.0f}% | $ per structure: total {T.usd.sum():+,.0f} maxDD {mdd:+,.0f} green days {(dd>0).mean()*100:.0f}%")
for kind in ("wide", "narrow"):
    K = M[M.kind == kind]; print(f"\n===== {kind}: rows {len(K):,} days {K.date.nunique()} | wing {K.W.mean():.1f} credit {K.credit.mean():.2f} risk {K.risk.mean():.2f} | every grid point: 60m {K.ret_60.mean():+.2f}% close {K.ret_close.mean():+.2f}% managed {K.ret_mgd.mean():+.2f}% (min {K[['ret_60','ret_close','ret_mgd']].min().min():.0f}%)")
    print(K.groupby("hour").agg(n=("ret_60", "size"), credit=("credit", "mean"), risk=("risk", "mean"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), mgd=("ret_mgd", "mean"), win_close=("ret_close", lambda s: (s > 0).mean())).round(2).to_string())
    K = K.assign(dec=pd.qcut(K.ratio, 5, labels=False) + 1)
    print("by fifth of forecast move / straddle price:\n" + K.groupby("dec").agg(n=("ret_60", "size"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), mgd=("ret_mgd", "mean")).round(2).to_string())
    for col, xm in (("ret_close", "xm_close"), ("ret_mgd", "xm_mgd"), ("ret_60", "xm_60")):
        show(f"{kind} all day {col}", book(K, col, xm))
        for h0 in (11, 13, 14): show(f"{kind} from {h0}:00 {col}", book(K[K.hour >= h0], col, xm))
        show(f"{kind} ratio top 40% {col}", book(K[K.dec >= 4], col, xm))
