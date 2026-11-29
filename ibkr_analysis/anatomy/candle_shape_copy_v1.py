"""PREREG_2026-11-27_candle-shape-copy_v1.md: learn the owner's direction from the last 30 candles on every timeframe. Laptop only."""
import glob, json, math, os, sys
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402

# ---- unified clean 1m source: hf (clean) before 2018-11-20, moomoo (clamped) from then
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"); ny = h.ts.dt.tz_convert("America/New_York")
Hf = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, o=h.open.values, h=h.high.values, l=h.low.values, c=h.close.values))
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
Mo = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), m=tk.dt.hour * 60 + tk.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values)).drop_duplicates(["date", "m"])
Mo = Mo[(Mo.m >= 570) & (Mo.m < 960)]; Mo = clean(Mo[Mo.date >= "2018-11-20"])
X = pd.concat([Hf[(Hf.date < "2018-11-20") & (Hf.m >= 570) & (Hf.m < 960)], Mo], ignore_index=True)
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)].sort_values(["date", "m"]); days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}
BY = {d: g[["m", "o", "h", "l", "c"]].reset_index(drop=True) for d, g in X.groupby("date")}


def agg(g, w):
    gg = g.assign(b=(g.m - 570) // w).groupby("b")
    return pd.DataFrame(dict(m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()))


AGG = {}


def day(d, w):
    if (d, w) not in AGG: AGG[(d, w)] = BY[d] if w == 1 else agg(BY[d], w)
    return AGG[(d, w)]


def bars(d, t, w, nd, forming):
    i = di[d]; P = [day(x, w) for x in days[max(0, i - nd):i]]; T = BY[d][BY[d].m < t]
    T = T if w == 1 else agg(T, w)
    if w > 1 and not forming: T = T[T.m + w <= t]
    return pd.concat(P + [T], ignore_index=True)


SPEC = ((1, 1, False, "1m"), (5, 3, False, "5m"), (15, 8, False, "15m"), (60, 30, False, "1h"), (240, 60, True, "4h"), (390, 200, True, "D"))


def shape(B):
    b = B.iloc[-30:]; sc = max((b.h - b.l).mean(), 1e-9); last = b.c.iloc[-1]
    return ((b[["o", "h", "l", "c"]].values - last) / sc).ravel()


def sma_cn(x, n):
    y, p = [], math.nan
    for v in x:
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y.append(p)
    return np.array(y)


def feats64(B):   # the v1 copy-model inputs for one timeframe (10 numbers)
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values; w2 = max(2 * sd[-1], 1e-9)
    d_ = np.r_[np.nan, np.diff(c)]; rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
    def rsv(n): L, H = pd.Series(lo).rolling(n).min().values, pd.Series(hi).rolling(n).max().values; return (c - L) / np.where(H > L, H - L, np.nan) * 100
    rg = max(hi[-1] - lo[-1], 1e-9)
    return [(c[-1] - mid[-1]) / w2, (mid[-1] - mid[-6]) / w2, rsi[-1], sma_cn(sma_cn(rsv(8), 3), 3)[-1], sma_cn(rsv(21), 5)[-1], sma_cn(rsv(55), 5)[-1],
            (c[-1] - o[-1]) / rg, (hi[-1] - max(o[-1], c[-1])) / rg, (min(o[-1], c[-1]) - lo[-1]) / rg, (c[-1] - c[-4]) / w2]


# ---- examples
EX = []
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json"))
for f in glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json")):
    a = json.load(open(f, encoding="utf8"))
    if a["dir"] != "hold": EX.append(dict(src="desk", date=K[a["mid"]]["date"], t=K[a["mid"]]["t"], y=1 if a["dir"] == "buy" else 0))
T = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v1.csv")); T = T[T.zone == "US hours"]
for r in T.itertuples():
    if r.m > 570: EX.append(dict(src=r.src, date=r.date, t=int(r.m), y=1 if r.dr > 0 else 0))
E = pd.DataFrame(EX); E = E[E.date.isin(di) & E.date.map(lambda d: di.get(d, 0) >= 220)].reset_index(drop=True)
S, F = [], []
for r in E.itertuples():
    sv, fv = [], []
    for w, nd, fm, tag in SPEC:
        B = bars(r.date, r.t, w, nd, fm); sv.append(shape(B)); fv.extend(feats64(B))
    S.append(np.concatenate(sv)); F.append(fv)
S = np.nan_to_num(np.array(S)); F = np.nan_to_num(np.array(F, float)); y = E.y.values
print("examples", len(E), E.src.value_counts().to_dict(), "| buy share", round(y.mean(), 3), "| shape inputs", S.shape[1])


def fit(Xa, ya, lam, it=800, lr=0.05):
    mu, sd = Xa.mean(0), Xa.std(0) + 1e-9; Z = (Xa - mu) / sd; w = np.zeros(Z.shape[1]); b = math.log(ya.mean() / (1 - ya.mean()))
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b))); w -= lr * (Z.T @ (p - ya) / len(ya) + lam * w); b -= lr * (p - ya).mean()
    return lambda Xb: 1 / (1 + np.exp(-(((Xb - mu) / sd) @ w + b)))


ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values
pred = {k: np.zeros(len(y)) for k in ("shape", "shape_pca50", "v1_64", "majority")}
for k in range(10):
    tr, te = fold != k, fold == k
    pred["shape"][te] = fit(S[tr], y[tr], 1.0)(S[te])
    mu = S[tr].mean(0); U, s, Vt = np.linalg.svd(S[tr] - mu, full_matrices=False); V = Vt[:50].T
    pred["shape_pca50"][te] = fit((S[tr] - mu) @ V, y[tr], 1.0)((S[te] - mu) @ V)
    pred["v1_64"][te] = fit(F[tr], y[tr], 0.2)(F[te])
    pred["majority"][te] = float(y[tr].mean())
print("\nheld-out agreement with his direction (10 folds grouped by day):")
res = {}
for k, p in pred.items():
    acc = np.mean((p > 0.5) == (y == 1)); res[k] = acc
    by = {s: round(float(np.mean(((p > 0.5) == (y == 1))[E.src.values == s])), 3) for s in ("desk", "moomoo", "IBKR")}
    print(f"  {k:12s} {acc:.1%}   by source {by}")
print("\nPASS (prereg):", bool(res["shape"] > 0.78 and res["shape"] - res["v1_64"] >= 0.05))
E.assign(p_shape=pred["shape"], p_v1=pred["v1_64"]).to_csv(os.path.join(AN, "candle_shape_copy_v1_preds.csv"), index=False)
