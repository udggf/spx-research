"""PREREG_2026-11-27_copy-bot-optimise_v1.md, stage 1: run the copy model on every 10-minute mark 10:00-15:00 of 2016-2025 (desk dates out),
then the fixed 12-setting grid on SPY moves (build 2016-19, confirm 2020-23). Laptop only. Output copy_bot_scale_v1_marks.parquet + printout."""
import json, math
import numpy as np, pandas as pd

F120 = pd.read_csv("owner_copy_model_v1_features.csv"); names = [c for c in F120.columns if c not in ("y", "id")]


def fit_logit(X, y, lam, it=600, lr=0.1):
    mu, sdv = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sdv; W = np.zeros((Z.shape[1], 3)); b = np.zeros(3); Y = np.eye(3)[y]
    for _ in range(it):
        P = np.exp(Z @ W + b); P /= P.sum(1, keepdims=True); G = Z.T @ (P - Y) / len(y) + lam * W
        W -= lr * G; b -= lr * (P - Y).mean(0)
    return mu, sdv, W, b


CORE = fit_logit(F120[names].values, F120.y.values, 0.2)
EXCL = set(json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\excluded_desk_dates.json")))
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"); ny = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))
X = X[(X.m >= 570) & (X.m < 960)]
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].sort_values(["date", "m"]).reset_index(drop=True); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
X["di"] = X.date.map(di)


def sma_cn(x, n):
    y = np.empty(len(x)); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


def bars(w):
    if w == 1: B = X[["di", "m", "o", "h", "l", "c"]].copy()
    else:
        g = X.assign(b=(X.m - 570) // w).groupby(["di", "b"])
        B = pd.DataFrame(dict(m=570 + w * g.b.first(), o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last())).reset_index().drop(columns="b")
    B["end"] = np.minimum(B.m + w, 960); return B.reset_index(drop=True)


def ind(B):
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values; w2 = np.maximum(2 * sd, 1e-9)
    d_ = np.r_[np.nan, np.diff(c)]; up = sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6); ab = sma_cn(np.abs(d_), 6)
    def rsv(n):
        L, H = pd.Series(lo).rolling(n).min().values, pd.Series(hi).rolling(n).max().values; return (c - L) / np.where(H > L, H - L, np.nan) * 100
    s1 = sma_cn(rsv(8), 3); s2 = sma_cn(s1, 3); n0m = sma_cn(rsv(21), 5); n0l = sma_cn(rsv(55), 5); rng = np.maximum(hi - lo, 1e-9)
    out = dict(band=(c - mid) / w2, slope=(mid - np.r_[np.full(5, np.nan), mid[:-5]]) / w2, rsi=100 * up / ab, n0s=s2, n0m=n0m, n0l=n0l,
               body=(c - o) / rng, uwick=(hi - np.maximum(o, c)) / rng, lwick=(np.minimum(o, c) - lo) / rng,
               mom3=(c - np.r_[np.full(3, np.nan), c[:-3]]) / w2)
    return out, dict(up=up, ab=ab, s1=s1, s2=s2, n0m=n0m, n0l=n0l)


TAGS = {1: "1m", 5: "5m", 15: "15m", 60: "1h", 240: "4h", 390: "D"}
marks = [(d, t) for d in days[220:] if d not in EXCL and "2016-01-01" <= d <= "2025-12-31" for t in range(600, 901, 10)]
M = pd.DataFrame(marks, columns=["date", "t"]); M["di"] = M.date.map(di)
feat = {}
for w in (1, 5, 15, 60):          # finished candles: the last bar with end <= t
    B = bars(w); I, _ = ind(B)
    key = B.di.values * 1000 + B.end.values; order = np.argsort(key); ks = key[order]
    q = M.di.values * 1000 + M.t.values; pos = order[np.searchsorted(ks, q, side="right") - 1]
    for k, v in I.items(): feat[f"{TAGS[w]}_{k}"] = v[pos]
    print("done", w, flush=True)
for w in (240, 390):              # closed candles of earlier buckets + today's candle so far
    B = bars(w); I, S = ind(B); c = B.c.values; hi = B.h.values; lo = B.l.values
    first = {}
    for i, (dd, mm) in enumerate(zip(B.di.values, B.m.values)): first.setdefault(dd, {})[mm] = i
    cols = {k: np.full(len(M), np.nan) for k in ("band", "slope", "rsi", "n0s", "n0m", "n0l", "body", "uwick", "lwick", "mom3")}
    Xd = {dd: g for dd, g in X.groupby("di")}
    for r, (dd, t) in enumerate(zip(M.di.values, M.t.values)):
        bstart = 570 + w * ((t - 1 - 570) // w); j = first[dd][bstart]        # index of the bucket now forming; j-1 = last closed
        part = Xd[dd]; part = part[(part.m >= bstart) & (part.m < t)]
        fo, fh, fl, fc = part.o.iloc[0], part.h.max(), part.l.min(), part.c.iloc[-1]
        cc = np.r_[c[j - 19:j], fc]; mid = cc.mean(); sd = cc.std(); w2 = max(2 * sd, 1e-9)
        cc5 = c[j - 24:j - 4]; mid5 = cc5.mean()
        dlt = fc - c[j - 1]; upv = (max(dlt, 0) + 5 * S["up"][j - 1]) / 6; abv = (abs(dlt) + 5 * S["ab"][j - 1]) / 6
        def rsvf(n):
            Hh = max(hi[j - n + 1:j].max(), fh); Ll = min(lo[j - n + 1:j].min(), fl); return (fc - Ll) / (Hh - Ll) * 100 if Hh > Ll else np.nan
        s1 = (rsvf(8) + 2 * S["s1"][j - 1]) / 3; s2 = (s1 + 2 * S["s2"][j - 1]) / 3
        rg = max(fh - fl, 1e-9)
        vals = dict(band=(fc - mid) / w2, slope=(mid - mid5) / w2, rsi=100 * upv / abv, n0s=s2, n0m=(rsvf(21) + 4 * S["n0m"][j - 1]) / 5,
                    n0l=(rsvf(55) + 4 * S["n0l"][j - 1]) / 5, body=(fc - fo) / rg, uwick=(fh - max(fo, fc)) / rg, lwick=(min(fo, fc) - fl) / rg,
                    mom3=(fc - c[j - 3]) / w2)
        for k, v in vals.items(): cols[k][r] = v
    for k, v in cols.items(): feat[f"{TAGS[w]}_{k}"] = v
    print("done", w, flush=True)
FD = pd.DataFrame(feat)
op = X.groupby("di").o.first(); lc = X.groupby("di").c.last()
FD["gap"] = (op.reindex(M.di).values / lc.reindex(M.di - 1).values - 1) * 100; FD["tod"] = M.t.values - 570
Xv = FD[names].fillna(0.0).values; mu, sdv, W, b = CORE; Z = (Xv - mu) / sdv; P = np.exp(Z @ W + b); P /= P.sum(1, keepdims=True)
M["pbuy"], M["phold"], M["psell"] = P[:, 0], P[:, 1], P[:, 2]; M["lean"] = M.pbuy - M.psell; M["dslope"] = FD["D_slope"].values
cl = X.set_index(["di", "m"]).c
p0 = cl.reindex(pd.MultiIndex.from_arrays([M.di, M.t - 1])).values
for hz in (30, 60): M[f"mv{hz}"] = (cl.reindex(pd.MultiIndex.from_arrays([M.di, M.t + hz - 1])).values / p0 - 1) * 100
M.to_parquet("copy_bot_scale_v1_marks.parquet", index=False)
print("marks", len(M), "days", M.date.nunique())
