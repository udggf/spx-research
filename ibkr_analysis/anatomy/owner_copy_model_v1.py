"""Copy model v1 (owner 27 Nov 2026: "copy my strategy then we improve on it"). Learns the owner's Buy / Hold / Sell from what was on his
screen at each of his 120 Replay Desk calls. Laptop only (his decisions never leave it); numpy / pandas only.
Inputs per timeframe (1m, 5m, 15m, 1h finished candles; 4h, D with today's candle so far, as the desk showed them), from the clean SPY file:
  band position (close - middle) / (2 sd), middle-line slope over 5 candles / (2 sd), RSI6, NEW0 短线 / 中线 / 长线, last candle body / range
  (signed), upper and lower wick / range, 3-candle move / (2 sd); plus gap %, minutes since 09:30.
Models: (a) L2-regularised multinomial logistic regression, judged by leave-one-out agreement with his calls; (b) a depth-3 decision tree on
the whole set, only to show in plain words what it learned. Baseline: always predicting his most common call."""
import glob, json, math
import numpy as np, pandas as pd

A = {}
for f in glob.glob(r"replay_desk_answers\data\users\me\m*.json"):
    d = json.load(open(f, encoding="utf8")); A[d["mid"]] = d
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json"))
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet"); ny = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, o=h.open, h=h.high, l=h.low, c=h.close))
X = X[(X.m >= 570) & (X.m < 960)]
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] >= 385)].index
X = X[X.date.isin(full)]; days = sorted(X.date.unique()); di = {d: i for i, d in enumerate(days)}; BY = {d: g for d, g in X.groupby("date")}


def agg(g, w):
    gg = g.assign(b=(g.m - 570) // w).groupby("b")
    return pd.DataFrame(dict(m=570 + w * gg.b.first(), o=gg.o.first(), h=gg.h.max(), l=gg.l.min(), c=gg.c.last()))


def bars(d, t, w, nd, forming):
    i = di[d]; P = [agg(BY[x], w) if w > 1 else BY[x][["m", "o", "h", "l", "c"]] for x in days[max(0, i - nd):i]]
    T = BY[d][BY[d].m < t]
    T = T[["m", "o", "h", "l", "c"]] if w == 1 else agg(T, w)
    if w > 1 and not forming: T = T[T.m + w <= t]
    return pd.concat(P + [T], ignore_index=True)


def sma_cn(x, n):
    y, p = [], math.nan
    for v in x:
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y.append(p)
    return np.array(y)


def feats(B, tag):
    c, hi, lo, o = B.c.values, B.h.values, B.l.values, B.o.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values; w2 = max(2 * sd[-1], 1e-9)
    d_ = np.r_[np.nan, np.diff(c)]; rsi = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
    def rsv(n): L, H = pd.Series(lo).rolling(n).min().values, pd.Series(hi).rolling(n).max().values; return (c - L) / np.where(H > L, H - L, np.nan) * 100
    rng = max(hi[-1] - lo[-1], 1e-9)
    return {f"{tag}_band": (c[-1] - mid[-1]) / w2, f"{tag}_slope": (mid[-1] - mid[-6]) / w2, f"{tag}_rsi": rsi[-1],
            f"{tag}_n0s": sma_cn(sma_cn(rsv(8), 3), 3)[-1], f"{tag}_n0m": sma_cn(rsv(21), 5)[-1], f"{tag}_n0l": sma_cn(rsv(55), 5)[-1],
            f"{tag}_body": (c[-1] - o[-1]) / rng, f"{tag}_uwick": (hi[-1] - max(o[-1], c[-1])) / rng, f"{tag}_lwick": (min(o[-1], c[-1]) - lo[-1]) / rng,
            f"{tag}_mom3": (c[-1] - c[-4]) / w2}


rows, ys, ids = [], [], []
for k, a in sorted(A.items()):
    d, t = K[k]["date"], K[k]["t"]
    F = {}
    for w, nd, fm, tag in ((1, 1, False, "1m"), (5, 3, False, "5m"), (15, 8, False, "15m"), (60, 30, False, "1h"), (240, 60, True, "4h"), (390, 200, True, "D")):
        F.update(feats(bars(d, t, w, nd, fm), tag))
    prevc = BY[days[di[d] - 1]].c.iloc[-1]; F["gap"] = (BY[d].o.iloc[0] / prevc - 1) * 100; F["tod"] = t - 570
    rows.append(F); ys.append({"buy": 0, "hold": 1, "sell": 2}[a["dir"]]); ids.append(k)
F = pd.DataFrame(rows).fillna(0.0); y = np.array(ys); names = list(F.columns)
F.assign(y=y, id=ids).to_csv("owner_copy_model_v1_features.csv", index=False)
Xm = F.values; LAB = ["Buy", "Hold", "Sell"]
print("examples", len(y), "| his calls: Buy", int((y == 0).sum()), "Hold", int((y == 1).sum()), "Sell", int((y == 2).sum()),
      "| baseline (always his most common call):", f"{np.bincount(y).max() / len(y):.0%}")


def fit_logit(X, y, lam, it=600, lr=0.1):
    mu, sdv = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sdv; W = np.zeros((Z.shape[1], 3)); b = np.zeros(3); Y = np.eye(3)[y]
    for _ in range(it):
        P = np.exp(Z @ W + b); P /= P.sum(1, keepdims=True); G = Z.T @ (P - Y) / len(y) + lam * W
        W -= lr * G; b -= lr * (P - Y).mean(0)
    return mu, sdv, W, b


def pred(model, X):
    mu, sdv, W, b = model; return np.argmax(((X - mu) / sdv) @ W + b, axis=1)


for lam in (0.05, 0.2, 1.0):
    hit = sum(pred(fit_logit(np.delete(Xm, i, 0), np.delete(y, i), lam), Xm[i:i + 1])[0] == y[i] for i in range(len(y)))
    print(f"logistic L2 {lam}: leave-one-out agreement with his call {hit}/{len(y)} = {hit / len(y):.0%}")
dir_idx = np.where(y != 1)[0]
for lam in (0.2, 1.0):
    hit = 0
    for j, i in enumerate(dir_idx):
        tr = np.delete(dir_idx, j); m = fit_logit(Xm[tr], y[tr], lam); s = ((Xm[i] - m[0]) / m[1]) @ m[2] + m[3]
        hit += (0 if s[0] > s[2] else 2) == y[i]
    print(f"Buy vs Sell only (his {len(dir_idx)} trades), L2 {lam}: leave-one-out agreement {hit}/{len(dir_idx)} = {hit / len(dir_idx):.0%} "
          f"(baseline {max((y[dir_idx] == 0).mean(), (y[dir_idx] == 2).mean()):.0%})")
m = fit_logit(Xm, y, 0.2); coef = pd.Series(m[2][:, 0] - m[2][:, 2], index=names)
print("\nstrongest pulls toward BUY (+) / SELL (-), standardised:")
print(coef.reindex(coef.abs().sort_values(ascending=False).index).head(12).round(2).to_string())


def gini(yy): p = np.bincount(yy, minlength=3) / max(len(yy), 1); return 1 - (p ** 2).sum()


def tree(idx, depth, pad=""):
    yy = y[idx]; best = None
    if depth > 0 and len(idx) >= 10:
        for j in range(Xm.shape[1]):
            v = Xm[idx, j]
            for q in np.unique(np.quantile(v, np.linspace(0.15, 0.85, 8))):
                L, R = idx[v <= q], idx[v > q]
                if min(len(L), len(R)) < 5: continue
                g = (len(L) * gini(y[L]) + len(R) * gini(y[R])) / len(idx)
                if best is None or g < best[0]: best = (g, j, q, L, R)
    cnt = np.bincount(yy, minlength=3)
    if best is None or best[0] >= gini(yy) - 0.01:
        print(f"{pad}-> {LAB[cnt.argmax()]} ({cnt[0]} buy / {cnt[1]} hold / {cnt[2]} sell)"); return
    g, j, q, L, R = best
    print(f"{pad}if {names[j]} <= {q:.2f}:"); tree(L, depth - 1, pad + "    ")
    print(f"{pad}else ({names[j]} > {q:.2f}):"); tree(R, depth - 1, pad + "    ")


print("\ndepth-3 tree on all 120 (to read, not to trust):"); tree(np.arange(len(y)), 3)
