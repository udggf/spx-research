"""Cycle 27 stage 1: signed SPY trade flow (Nasdaq trades with aggressor side) as a 15-minute lead. Rules in CYCLE_LOG_0dte_v1.md (1 Dec 21:15 AEST).
Leave-one-month-out over Nov 2025 - Apr 2026; ridge + small boosted model; benchmark = the same models on price-move inputs only.
Usage (train2, ~/mm/c27): python c27_signed_flow_v1.py"""
import glob, os, numpy as np, pandas as pd, databento as db, lightgbm as lgb
from sklearn.linear_model import Ridge
HERE = os.path.dirname(os.path.abspath(__file__)); C680 = 680.0; W = (1, 5, 15, 30)
P = pd.read_parquet(os.path.expanduser("~/mm/conf_v1/confluence_v1_preds.parquet"), columns=["date", "e", "c"]); P = P[(P.date >= "2025-11-03") & (P.date <= "2026-04-30")]
PX = {d: g.set_index("e").c for d, g in P.groupby("date")}


def bars(f):
    t = db.DBNStore.from_file(f).to_df().reset_index(); ts = pd.to_datetime(t.ts_event, utc=True).dt.tz_convert("America/New_York")
    t["m"] = ts.dt.hour * 60 + ts.dt.minute; t = t[(t.m >= 570) & (t.m < 960)]
    buy, big = (t.side == "B"), (t["size"] >= 5000); sell = (t.side == "A")
    g = pd.DataFrame(dict(m=t.m, bv=t["size"] * buy, sv=t["size"] * sell, bn=buy.astype(int), sn=sell.astype(int), bb=t["size"] * (buy & big), sb=t["size"] * (sell & big), v=t["size"], n=1)).groupby("m").sum()
    return g.reindex(range(570, 960), fill_value=0)


days = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(HERE, "trades", "*.dbn.zst")))
B = {d: bars(os.path.join(HERE, "trades", f"{d}.dbn.zst")) for d in days}; print(f"{len(days)} days of trades {days[0]} .. {days[-1]}", flush=True)
vol_hist = pd.DataFrame({d: B[d].v.values for d in days}, index=range(570, 960))
rows = []
for k, d in enumerate(days):
    if d not in PX: continue
    g, c = B[d], PX[d]; cs = g.cumsum(); r1 = c.pct_change()
    med = vol_hist[days[max(0, k - 10):k]].median(axis=1) if k >= 5 else None
    for e in range(585, 915):
        if (e + 16) not in c.index or e not in c.index: continue
        rv = r1.loc[e - 30:e].std(); rv = rv if rv and np.isfinite(rv) and rv > 0 else 1e-4
        f = dict(date=d, e=e, tod=e / 60.0, y=np.clip((c[e + 15] / c[e] - 1) / (rv * 15 ** 0.5), -6, 6), mv_trade=(c[e + 16] / c[e + 1] - 1) * 100)
        for w in W:
            a = cs.loc[e - 1] - (cs.loc[e - 1 - w] if e - 1 - w >= 570 else 0)
            f[f"imb{w}"] = (a.bv - a.sv) / max(a.bv + a.sv, 1); f[f"big{w}"] = (a.bb - a.sb) / (a.bb + a.sb + 1); f[f"cnt{w}"] = (a.bn - a.sn) / max(a.bn + a.sn, 1)
            f[f"vrel{w}"] = a.v / max(float(med.loc[e - w:e - 1].sum()), 1) if med is not None else np.nan; f[f"size{w}"] = a.v / max(a.n, 1)
            f[f"mv{w}"] = (c[e] / c[max(e - w, 570)] - 1) / (rv * w ** 0.5) if max(e - w, 570) in c.index else np.nan
        rows.append(f)
X = pd.DataFrame(rows).dropna(subset=["y"]); X["month"] = X.date.str[:7]
FLOW = ["tod"] + [f"{k}{w}" for w in W for k in ("imb", "big", "cnt", "vrel", "size", "mv")]; PRICE = ["tod"] + [f"mv{w}" for w in W]
print(f"{len(X)} decision minutes, {X.date.nunique()} days", flush=True)


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, (mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2) if G > 2 else np.nan)


def xfit(cols):
    out = []
    for M in sorted(X.month.unique()):
        tr, te = X[X.month != M], X[X.month == M]; mu, sd = tr[cols].mean(), tr[cols].std().replace(0, 1)
        ztr, zte = ((tr[cols] - mu) / sd).fillna(0).clip(-6, 6), ((te[cols] - mu) / sd).fillna(0).clip(-6, 6)
        rg = Ridge(alpha=10.0).fit(ztr, tr.y); gb = lgb.LGBMRegressor(n_estimators=200, learning_rate=0.03, max_depth=3, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=7, verbose=-1).fit(ztr, tr.y)
        a, b = rg.predict(ztr), gb.predict(ztr); ftr = (a / a.std() + b / b.std()) / 2; fte = (rg.predict(zte) / a.std() + gb.predict(zte) / b.std()) / 2
        o = te[["date", "e", "month", "mv_trade"]].copy(); o["f"] = fte; o["cut"] = np.quantile(np.abs(ftr), 0.95); out.append(o)
    return pd.concat(out)


def tradable(O):
    rows = []
    for d, g in O[O.f.abs() >= O.cut].sort_values(["date", "e"]).groupby("date"):
        busy = -1
        for e, f, mv in zip(g.e, g.f, g.mv_trade):
            if e <= busy: continue
            busy = e + 16; rows.append((d, e, int(np.sign(f)), np.sign(f) * mv))
    return pd.DataFrame(rows, columns=["date", "e", "side", "mv"])


res = {}
for nm, cols in (("TRADE FLOW (rule)", FLOW), ("price only (benchmark)", PRICE)):
    O = xfit(cols); T = tradable(O); T["month"] = T.date.str[:7]; m, t = clt(T.mv, T.date); res[nm] = m * C680
    L, S = T[T.side > 0], T[T.side < 0]; dd = T.groupby("date").mv.sum().sort_values(); wo = T[~T.date.isin(dd.index[-3:])].mv.mean() * C680
    O.to_csv(f"c27_forecasts_{'flow' if cols is FLOW else 'price'}.csv", index=False)
    print(f"{nm:24s} {m * C680:+6.1f}c (t {t:+.2f}) | n {len(T)} ({len(T) / T.date.nunique():.1f} a day) | by month " + " ".join(f"{k[2:]} {v * C680:+.1f}" for k, v in T.groupby("month").mv.mean().items())
          + f" | longs {L.mv.mean() * C680:+.1f}c (n {len(L)}) shorts {S.mv.mean() * C680:+.1f}c (n {len(S)}) | w/o best 3 days {wo:+.1f}c | corr(f, move) {np.corrcoef(O.f, O.mv_trade)[0, 1]:+.3f}", flush=True)
print(f"flow minus price-only: {res['TRADE FLOW (rule)'] - res['price only (benchmark)']:+.1f}c. Bars: >= 12c with t >= 2.5; 4 of 6 months positive; shorts >= 5.7c; flow >= 5c above price-only. Under 5.7c = closed.")
