"""Cycle 5 look (TUNE only): real iron-butterfly results (% of capital at risk) by hour and by the move-forecast ratio; rule found on 2024, checked on 2025."""
import numpy as np, pandas as pd
S = pd.read_parquet("confluence_v5_ironfly_tune.parquet"); P = pd.read_parquet("confluence_v3_preds.parquet"); F = pd.read_parquet("confluence_v1_feats.parquet", columns=["date", "e", "c", "P_est"])
ST = pd.read_parquet("confluence_v4_straddle_tune.parquet")[["date", "e", "cost"]]
for X in (S, ST): X["e"] = X.e.astype("int16")
M = S.merge(P[["date", "e", "s_mv"]], on=["date", "e"]).merge(F, on=["date", "e"]).merge(ST, on=["date", "e"])
M["ratio"] = (M.s_mv * (M.P_est / 0.398942) / M.c) / (M.cost / M.K); M["hour"] = M.e // 60; M["yr"] = M.date.str[:4]; M["cr_pct"] = M.credit / 10 * 100
print(f"rows {len(M):,} days {M.date.nunique()} | credit avg {M.credit.mean():.2f} of 10 wide (risk {M.risk.mean():.2f}) | base on risk: 30m {M.ret_30.mean():+.2f}% 60m {M.ret_60.mean():+.2f}% close {M.ret_close.mean():+.2f}% managed {M.ret_mgd.mean():+.2f}% | mid: 60m {M.mid_60.mean():+.2f}% close {M.mid_close.mean():+.2f}%")
print("\nby hour:\n" + M.groupby("hour").agg(n=("ret_60", "size"), credit=("credit", "mean"), r30=("ret_30", "mean"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), mgd=("ret_mgd", "mean"), mid_close=("mid_close", "mean"),
      win_close=("ret_close", lambda s: (s > 0).mean()), worst_close=("ret_close", "min")).round(2).to_string())
print("\nby hour and year (to the close, % of risk):\n" + M.pivot_table(index="hour", columns="yr", values="ret_close", aggfunc="mean").round(2).to_string())
M["dec"] = pd.qcut(M.ratio, 10, labels=False) + 1
print("\nby decile of forecast move / straddle price:\n" + M.groupby("dec").agg(n=("ret_60", "size"), r60=("ret_60", "mean"), rclose=("ret_close", "mean"), mgd=("ret_mgd", "mean"), c24=("ret_close", lambda s: s[M.loc[s.index, "yr"] == "2024"].mean()), c25=("ret_close", lambda s: s[M.loc[s.index, "yr"] == "2025"].mean())).round(2).to_string())
def book(D, col, xm):
    out = []
    for d, g in D.sort_values(["date", "e"]).groupby("date"):
        busy = -1
        for e, r, x, rk in zip(g.e.values, g[col].values, g[xm].values, g.risk.values):
            if e <= busy or not np.isfinite(r): continue
            busy = x; out.append((d, r, r / 100 * rk * 100))
    return pd.DataFrame(out, columns=["date", "ret", "usd"])
def show(nm, T):
    if len(T) < 5: print(nm, "n", len(T)); return
    r = np.sort(T.ret.values); dd = T.groupby("date").usd.sum(); cum = dd.cumsum(); mdd = (cum - cum.cummax()).min()
    print(f"{nm:44s} n {len(T):4d} days {T.date.nunique():3d} win {(T.ret>0).mean()*100:3.0f}% mean {T.ret.mean():+5.2f}% of risk | 2024 {T[T.date<'2025'].ret.mean():+5.2f}% 2025 {T[T.date>='2025'].ret.mean():+5.2f}% | w/o best 3 {r[:-3].mean():+5.2f}% | worst {r[0]:+.0f}% | $/contract total {T.usd.sum():+,.0f} maxDD {mdd:+,.0f} | green days {(dd>0).mean()*100:.0f}%")
print("\nbooks, one structure at a time:")
for col, xm in (("ret_close", "xm_close"), ("ret_mgd", "xm_mgd"), ("ret_60", "xm_60")):
    show(f"all day, {col}", book(M, col, xm))
    for h0 in (10, 12, 13, 14):
        show(f"enter from {h0}:00, {col}", book(M[M.hour >= h0], col, xm))
    show(f"ratio top 30%, {col}", book(M[M.dec >= 8], col, xm)); show(f"ratio top 30% and from 13:00, {col}", book(M[(M.dec >= 8) & (M.hour >= 13)], col, xm))
