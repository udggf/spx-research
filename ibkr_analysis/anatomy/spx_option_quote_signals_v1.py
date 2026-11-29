"""PREREG_2026-11-27_spx-option-quote-signals_v1.md.  py -3.14 -I -X utf8 spx_option_quote_signals_v1.py"""
import os, glob
import numpy as np, pandas as pd

AN = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
MD = os.path.join(os.path.dirname(os.path.dirname(AN)), "market_data"); rng = np.random.default_rng(14)
h = pd.read_parquet(os.path.join(MD, "hf_spy_stock_1m.parquet")); ts = h.ts.dt.tz_convert("America/New_York")
S = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, close=h.close))
S = S[(S.date >= "2024-01-02") & (S.date <= "2025-10-31") & (S.m >= 570) & (S.m < 960)]
SPY = {d: pd.Series(g.close.values, index=g.m.values + 1) for d, g in S.groupby("date")}      # value at minute t = close of bar starting t-1
MIN = np.arange(570, 961)
rows = []
for f in sorted(glob.glob(os.path.join(QD, "*.parquet"))):
    d = os.path.basename(f)[:10]; q = pd.read_parquet(f)
    if not len(q) or d not in SPY:
        continue
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute)
    q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)].sort_values("ts_recv").groupby(["symbol", "m"]).tail(1)
    q["mid"] = (q.bid_px_00 + q.ask_px_00) / 2; q["rel"] = (q.ask_px_00 - q.bid_px_00) / q.mid
    q["cp"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:].astype(int) / 1000
    MID = q.pivot_table(index="m", columns=["cp", "K"], values="mid").reindex(MIN).ffill(limit=3)
    REL = q.pivot_table(index="m", columns=["cp", "K"], values="rel").reindex(MIN).ffill(limit=3)
    if "C" not in MID.columns.get_level_values(0) or "P" not in MID.columns.get_level_values(0):
        continue
    C, P = MID["C"], MID["P"]; Ks = sorted(set(C.columns) & set(P.columns)); C, P = C[Ks], P[Ks]
    diff = (C - P).abs(); kidx = diff.values.argmin(axis=1) if len(Ks) else None
    ok = np.isfinite(diff.values).any(axis=1)
    Kat = np.array(Ks)[np.where(ok, np.nan_to_num(diff.values, nan=1e9).argmin(axis=1), 0)]
    cm = np.array([C.iat[i, list(Ks).index(k)] for i, k in enumerate(Kat)]); pm = np.array([P.iat[i, list(Ks).index(k)] for i, k in enumerate(Kat)])
    Ssyn = np.where(ok, Kat + cm - pm, np.nan); left = np.maximum(960 - MIN, 1) / 390
    V = (cm + pm) / Ssyn / np.sqrt(left)

    def near(df, target):
        cols = np.array(df.columns, float); out = np.full(len(MIN), np.nan)
        for i, tg in enumerate(target):
            if np.isfinite(tg) and len(cols):
                out[i] = df.iat[i, int(np.argmin(np.abs(cols - tg)))]
        return out
    sk = np.log(near(P, 0.995 * Ssyn) / near(C, 1.005 * Ssyn))
    rc = np.array([REL["C"].iat[i, list(REL["C"].columns).index(k)] if k in REL["C"].columns else np.nan for i, k in enumerate(Kat)])
    rcd = rc - pd.Series(rc).expanding().median().values
    spy = SPY[d].reindex(MIN).values
    for t in range(585, 931, 5):
        i = t - 570
        if i < 15 or i + 30 >= len(MIN):
            continue
        rows.append(dict(date=d, t=t, F1=V[i] - V[i - 5], F2=V[i] - V[i - 15], F3=sk[i], F4=sk[i] - sk[i - 15],
                         F5=(Ssyn[i] / Ssyn[i - 5] - 1) * 100 - (spy[i] / spy[i - 5] - 1) * 100, F6=rcd[i],
                         y15=np.sign(spy[i + 15] - spy[i]), y30=np.sign(spy[i + 30] - spy[i])))
X = pd.DataFrame(rows).replace([np.inf, -np.inf], np.nan); X["month"] = X.date.str[:7]; X["build"] = X.date < "2025-01-01"
print(f"{len(X):,} decisions on {X.date.nunique()} days ({X[X.build].date.nunique()} build / {X[~X.build].date.nunique()} check)")


def auc(s, y):
    m = np.isfinite(s) & (y != 0); s, y = s[m], y[m] > 0
    if y.sum() == 0 or (~y).sum() == 0:
        return np.nan
    r = pd.Series(s).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def report(name, sc, hz, Xc):
    y = Xc[hz].values; a = auc(sc, y); days = Xc.date.values; ud = np.unique(days); idx = {d: np.where(days == d)[0] for d in ud}; bs = []
    for _ in range(1000):
        pick = np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]); bs.append(auc(sc[pick], y[pick]))
    mo = Xc.assign(s=sc).groupby("month").apply(lambda g: auc(g.s.values, g[hz].values)); lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    ok = a >= 0.60 and lo > 0.5 and (mo > 0.5).mean() >= 2 / 3
    print(f"  {name:28s} {hz}: check AUC {a:.3f} [{lo:.3f}, {hi:.3f}], months > 0.5: {int((mo > 0.5).sum())}/{len(mo)} -> {'PASS' if ok else 'no'}")
    return a


Bd, Ck = X[X.build], X[~X.build]
for hz in ("y15", "y30"):
    print(f"\nnext {hz[1:]} min")
    for f in ["F1", "F2", "F3", "F4", "F5", "F6"]:
        sg = 1 if auc(Bd[f].values, Bd[hz].values) >= 0.5 else -1
        report(f"{f} (sign {'+' if sg > 0 else '-'} from 2024, build AUC {max(auc(Bd[f].values, Bd[hz].values), 1 - auc(Bd[f].values, Bd[hz].values)):.3f})", sg * Ck[f].values, hz, Ck)
    from numpy.linalg import lstsq
    F = ["F1", "F2", "F3", "F4", "F5", "F6"]; b = Bd.dropna(subset=F + [hz]); b = b[b[hz] != 0]
    mu, sd = b[F].mean(), b[F].std()
    Z = ((b[F] - mu) / sd).values; Z = np.c_[np.ones(len(Z)), Z]; w = np.zeros(Z.shape[1]); yy = (b[hz] > 0).values.astype(float)
    for _ in range(300):                                                       # plain logistic regression by gradient steps
        p = 1 / (1 + np.exp(-Z @ w)); w -= 0.5 * Z.T @ (p - yy) / len(yy) + 1e-3 * np.r_[0, w[1:]]
    c = Ck.copy(); Zc = np.c_[np.ones(len(c)), ((c[F] - mu) / sd).fillna(0).values]
    report("6-input logistic (fit 2024)", Zc @ w, hz, c)
X.to_csv(os.path.join(AN, "optB_out_v1", "spx_option_quote_signals_v1_rows.csv"), index=False)
