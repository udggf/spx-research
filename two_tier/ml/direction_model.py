"""PREREG_2026-11-19_direction-model.md: SPY direction model (XGBoost + ridge) at 15m, 60m, D1, D5. 2018-2023 only."""
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

HERE = Path(__file__).parent; MD = Path(r"D:\0dte\market_data\hf_gemini")
M0, NM = 570, 390; cols = np.arange(M0, M0 + NM)


def load_1m(path):
    df = pd.read_parquet(path, columns=["ts", "open", "high", "low", "close", "volume"])
    et = df.ts.dt.tz_convert("America/New_York"); df["d"] = et.dt.strftime("%Y-%m-%d"); df["m"] = et.dt.hour * 60 + et.dt.minute
    return df[(df.m >= M0) & (df.m < M0 + NM) & (df.d >= "2017-10-01") & (df.d <= "2023-12-31")]


s = load_1m(HERE / "spy_stock_to2023.parquet")
cnt = s.groupby("d").size(); full = sorted(cnt[cnt >= 380].index); idx = pd.Index(full); ND = len(full)
s = s[s.d.isin(full)]
piv = lambda df, v: df.pivot_table(index="d", columns="m", values=v, aggfunc="last").reindex(index=idx, columns=cols)
C = piv(s, "close").ffill(axis=1).to_numpy(); V = piv(s, "volume").fillna(0).to_numpy()
H = piv(s, "high").ffill(axis=1).to_numpy(); L = piv(s, "low").ffill(axis=1).to_numpy(); OPEN = piv(s, "open")[M0].to_numpy()
CLOSE = C[:, -1]; HI, LO = np.nanmax(H, 1), np.nanmin(L, 1)
cumV = np.cumsum(V, 1); VW = np.cumsum((H + L + C) / 3 * V, 1) / np.where(cumV > 0, cumV, np.nan)
runH = np.fmax.accumulate(H, 1); runL = np.fmin.accumulate(L, 1)
dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv"); DIV = dict(zip(dv.ex_date, dv.amount)); div = np.array([DIV.get(d, 0.0) for d in full])
prevC = np.r_[np.nan, CLOSE[:-1]]; GAP = (OPEN + div) / prevC - 1; RD = (CLOSE + div) / prevC - 1
lrd = pd.Series(np.log1p(RD))
R5, R20 = lrd.rolling(5).sum().to_numpy(), lrd.rolling(20).sum().to_numpy()
RV5, RV22 = lrd.rolling(5).std().to_numpy(), lrd.rolling(22).std().to_numpy()
X_ = {}
for t_ in ["qqq", "iwm", "tlt", "hyg", "gld", "vixy"]:
    a = load_1m(MD / f"{t_}_stock_1m_pre20251103.parquet"); X_[t_] = (piv(a, "close").ffill(axis=1).to_numpy(), piv(a, "open")[M0].to_numpy())


def dcsv(n):
    v = pd.read_csv(MD / n); v["d"] = pd.to_datetime(v.DATE).dt.strftime("%Y-%m-%d"); return v.set_index("d")[("CLOSE" if "CLOSE" in v else v.columns[1])].astype(float)


def prev(sr):   # value dated strictly before each session
    sr = sr.sort_index(); j = sr.index.searchsorted(full) - 1
    return np.where(j >= 0, sr.to_numpy()[np.clip(j, 0, None)], np.nan)


def same(sr):   # value of the session itself (published by the close)
    return sr.reindex(full).to_numpy()


vix, v9, v3, vv, sk = (dcsv(f"cboe_{n}_daily_pre20251103.csv") for n in ("vix", "vix9d", "vix3m", "vvix", "skew"))
sq = pd.read_csv(MD / "batch4" / "squeezemetrics_dix_gex.csv").set_index("date")
pcr = pd.read_csv(MD / "batch3" / "cboe_putcall_daily.csv").set_index("date").total_pc_ratio


def rates(n):
    r = pd.read_parquet(MD / f"{n}_daily_pre20251103.parquet"); r["d"] = pd.to_datetime(r.ts).dt.strftime("%Y-%m-%d")
    return r.groupby("d").close.last()


y10, y2 = rates("us10y"), rates("us2y")
ev = pd.read_csv(MD / "us_events_2018_2024.csv")
fpos = sorted(full.index(f) for f in ev[(ev.event == "FOMC_RATE") & (ev.unscheduled == 0) & (ev.time_et == "14:00")].date if f in full)
since = np.array([i - max([p for p in fpos if p <= i], default=-999) for i in range(ND)], float)
to = np.array([min([p for p in fpos if p >= i], default=10 ** 6) - i for i in range(ND)], float)
even = np.array([np.nan if not [p for p in fpos if p - 1 <= i] else (1.0 if ((i - max(p - 1 for p in fpos if p - 1 <= i)) // 5) % 2 == 0 else -1.0) for i in range(ND)])
RV20 = lrd.rolling(20).std().to_numpy() * np.sqrt(252) * 100


def daily_block(at_close):
    g = (lambda sr: same(sr)) if at_close else (lambda sr: prev(sr))
    vx = g(vix)
    out = {"vix": vx, "ts9": np.log(g(v9) / vx), "ts3": np.log(vx / g(v3)), "vvix": g(vv), "skew": g(sk),
           "gex": prev(sq.gex), "dix": prev(sq.dix), "pc": prev(pcr), "vrp": vx ** 2 - (RV20 if at_close else np.r_[np.nan, RV20[:-1]]) ** 2,
           "y10chg": g(y10.diff()), "curve": g(y10) - g(y2), "fomc_since": since, "fomc_to": to,
           "fomc_even": np.r_[even[1:], np.nan] if at_close else even, "wday": pd.to_datetime(pd.Series(full)).dt.dayofweek.to_numpy()}
    sh = (lambda a: a) if at_close else (lambda a: np.r_[np.nan, a[:-1]])
    out.update({"r1d": sh(RD), "r5d": sh(R5), "r20d": sh(R20), "rv5": sh(RV5), "rv22": sh(RV22)})
    return out


rows = []
DB = daily_block(False)
fwd = {}
for h in (15, 60):
    for t in range(600, 901, 15):
        i0 = t - 1 - M0; P = C[:, i0]; r = (C[:, t + h - 1 - M0] / P - 1) * 1e4
        f = {"h": np.full(ND, h), "tod": np.full(ND, t), "since_open": P / OPEN - 1, "gap": GAP, "vwap": P / VW[:, i0] - 1,
             "range_pos": (P - runL[:, i0]) / (runH[:, i0] - runL[:, i0]),
             "rv30": np.nanstd(np.diff(np.log(C[:, max(0, i0 - 30):i0 + 1]), axis=1), axis=1),
             "rvday": np.nanstd(np.diff(np.log(C[:, :i0 + 1]), axis=1), axis=1)}
        for k in (1, 5, 15, 30, 60):
            f[f"r{k}m"] = P / C[:, i0 - k] - 1 if i0 - k >= 0 else np.full(ND, np.nan)
        v15 = V[:, max(0, i0 - 14):i0 + 1].sum(1); f["vol15"] = np.log(v15 / pd.Series(v15).shift(1).rolling(20).mean().to_numpy())
        for t_, (XC, XO) in X_.items():
            xp = XC[:, i0]; f[f"{t_}_open"] = xp / XO - 1
            f[f"{t_}_15"] = xp / XC[:, i0 - 15] - 1 if i0 >= 15 else np.nan
            f[f"{t_}_60"] = xp / XC[:, i0 - 60] - 1 if i0 >= 60 else np.nan
        f["qqq_rel"] = f["qqq_open"] - f["since_open"]; f["iwm_rel"] = f["iwm_open"] - f["since_open"]
        f.update(DB)
        df = pd.DataFrame(f); df["d"] = full; df["y"] = r; df["target"] = f"{h}m"; rows.append(df)
DBc = daily_block(True)
ibs = (CLOSE - LO) / (HI - LO)
fwd1 = np.r_[RD[1:], np.nan] * 1e4; fwd5 = np.expm1(lrd.rolling(5).sum().shift(-5).to_numpy()) * 1e4
for name, y in (("D1", fwd1), ("D5", fwd5)):
    f = dict(DBc); f.update({"ibs": ibs, "gap": GAP, "day_ret": CLOSE / OPEN - 1})
    for t_, (XC, XO) in X_.items():
        f[f"{t_}_day"] = XC[:, -1] / XO - 1
    df = pd.DataFrame(f); df["d"] = full; df["y"] = y; df["target"] = name; rows.append(df)
A = pd.concat(rows, ignore_index=True).replace([np.inf, -np.inf], np.nan)
A = A[(A.d >= "2018-01-01") & A.y.notna()].reset_index(drop=True); A["yr"] = A.d.str[:4].astype(int)
assert A.d.max() <= "2023-12-31"


def fit_predict(tr, te, feats, kind):
    lo, hi = tr.y.quantile([0.01, 0.99]); y = tr.y.clip(lo, hi)
    if kind == "xgb":
        m = xgb.XGBRegressor(max_depth=3, n_estimators=300, learning_rate=0.03, subsample=0.7, colsample_bytree=0.7,
                             objective="reg:pseudohubererror", random_state=0, n_jobs=8)
        m.fit(tr[feats], y); return m.predict(te[feats])
    med = tr[feats].median().fillna(0.0); mu = tr[feats].fillna(med).mean(); sd = tr[feats].fillna(med).std().replace(0, 1)
    m = Ridge(alpha=10.0).fit(((tr[feats].fillna(med) - mu) / sd).to_numpy(), y.to_numpy())
    return m.predict(((te[feats].fillna(med) - mu) / sd).to_numpy())


def ic_t(g, daily):
    cl = g.d.str[:7] if daily else g.d
    ics = g.groupby(cl).apply(lambda z: spearmanr(z.p, z.y)[0] if len(z) >= 5 and z.p.nunique() > 1 else np.nan, include_groups=False).dropna()
    if daily:   # one pooled IC; t from monthly-cluster ICs
        return spearmanr(g.p, g.y)[0], ics.mean() / (ics.std() / np.sqrt(len(ics)))
    return ics.mean(), ics.mean() / (ics.std() / np.sqrt(len(ics)))


def edges(g):
    e_all = float(np.mean(np.sign(g.p) * g.y)); q = g.p.abs() >= g.p.abs().quantile(0.8)
    return e_all, float(np.mean(np.sign(g.p[q]) * g.y[q]))


out = []
for target, G in A.groupby("target", sort=False):
    daily = target.startswith("D")
    feats = [c for c in G.columns if c not in ("d", "y", "target", "yr", "h")]
    for kind in ("xgb", "ridge"):
        oof = []
        for ty in (2019, 2020, 2021):
            tr, te = G[G.yr < ty], G[G.yr == ty]
            oof.append(te.assign(p=fit_predict(tr, te, feats, kind)))
        O = pd.concat(oof); ic_d, t_d = ic_t(O, daily); e_d = edges(O)
        tr, te = G[G.yr <= 2021], G[G.yr >= 2022]
        Vv = te.assign(p=fit_predict(tr, te, feats, kind)); ic_v, t_v = ic_t(Vv, daily); e_v = edges(Vv)
        ok = ic_d > 0 and ic_v > 0 and t_v >= 2.5 and e_v[1] >= 2.0
        out.append(f"{target:4s} {kind:5s} | discovery OOF 2019-21: IC {ic_d:+.4f} (t {t_d:+.2f}), edge all {e_d[0]:+.2f} bp, confident {e_d[1]:+.2f} bp "
                   f"| validation 2022-23: IC {ic_v:+.4f} (t {t_v:+.2f}), edge all {e_v[0]:+.2f} bp, confident {e_v[1]:+.2f} bp, n {len(Vv)} -> {'PASS' if ok else 'FAIL'}")
        if kind == "xgb":
            m = xgb.XGBRegressor(max_depth=3, n_estimators=300, learning_rate=0.03, subsample=0.7, colsample_bytree=0.7,
                                 objective="reg:pseudohubererror", random_state=0, n_jobs=8).fit(tr[feats], tr.y.clip(*tr.y.quantile([0.01, 0.99])))
            imp = pd.Series(m.feature_importances_, feats).sort_values(ascending=False).head(6)
            out.append("      top inputs: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.items()))
print("\n".join(out)); (HERE / "direction_model.log").write_text("\n".join(out) + "\n")
