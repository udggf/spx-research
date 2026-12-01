"""Test of 3YI29 spy-buy-indicator + forward-5-period-ma on SPY RTH daily bars 2016-2026 (see PREREG_2026-11-30_3yi29-spy-buy-indicator_v1.md)."""
import numpy as np, pandas as pd
class stats:
    class _R:
        def __init__(s, v): s.statistic = v
    @staticmethod
    def ttest_ind(a, b, equal_var=False):
        a, b = np.asarray(a, float), np.asarray(b, float)
        return stats._R((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))
    @staticmethod
    def spearmanr(x, y):
        return stats._R(float(pd.Series(np.asarray(x)).rank().corr(pd.Series(np.asarray(y)).rank())))
m = pd.read_parquet("ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
D = m.groupby("date").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
c, h, l = D.c, D.h, D.l
dif = c.diff(); g = dif.clip(lower=0); ls_ = (-dif).clip(lower=0)
ag = g.ewm(alpha=1/14, adjust=False).mean(); al = ls_.ewm(alpha=1/14, adjust=False).mean()
ag.iloc[:14] = np.nan; D["rsi"] = 100 - 100 / (1 + ag / al)
bas = c.rolling(20).mean(); D["lower"] = bas - 2 * c.rolling(20).std(ddof=0)
hh, ll = h.rolling(9).max(), l.rolling(9).min(); k = d = 50.0; J = np.full(len(D), np.nan)
for i in range(8, len(D)):
    rsv = 100 * (c[i] - ll[i]) / (hh[i] - ll[i]) if hh[i] > ll[i] else 50.0
    k = (2 * k + rsv) / 3; d = (2 * d + k) / 3; J[i] = 3 * k - 2 * d
D["j"] = J
D["stars"] = (D.rsi < 20).astype(int) + (D.j < 0).astype(int) + (l <= D.lower).astype(int)
D["up"] = c.rolling(20).mean() > c.rolling(60).mean(); ma60 = c.rolling(60).mean()
for n in (1, 5, 10): D[f"r{n}"] = (c.shift(-n) / c - 1) * 100
D["bnc"] = (h.shift(-1) / c - 1) * 100
nt, nb, rt = ma60 * 1.004, ma60 * 0.996, ma60 * 1.03; armed = False; dia = np.zeros(len(D), bool)
for i in range(1, len(D)):
    if np.isnan(ma60[i]) or np.isnan(nt[i - 1]): continue
    if armed and l[i] <= nt[i]: dia[i] = c[i - 1] > nt[i - 1] and l[i] < c[i - 1] and h[i] >= nb[i]; armed = False
    elif not armed and l[i] > nt[i] and c[i] >= rt[i]: armed = True
D["dia"] = dia
D["fdev"] = (c - (2 * c + c.shift(1) + c.shift(2) + c.shift(3)) / 5) / c * 100
D = D[D.date >= "2016-04-01"].dropna(subset=["rsi", "lower", "j"]).reset_index(drop=True)
print(f"SPY RTH days {len(D)} ({D.date.min()}..{D.date.max()}); unadjusted (dividends ignored)")
def episodes(mask):
    idx = np.where(mask)[0]; keep = []; last = -99
    for i in idx:
        if i - last > 5: keep.append(i)
        last = i
    return np.array(keep, int)
def row(name, mask, base):
    S = D[mask]; E = D.iloc[episodes(mask.values)]; B = D[base]
    out = {"signal": name, "days": len(S), "episodes": len(E)}
    for n in (1, 5):
        out[f"win{n}"] = f"{(S[f'r{n}']>0).mean():.0%}"; out[f"avg{n}"] = round(S[f"r{n}"].mean(), 2)
    out["base avg5"] = round(B.r5.mean(), 2); out["ep avg5"] = round(E.r5.mean(), 2)
    t = stats.ttest_ind(E.r5.dropna(), B.r5.dropna(), equal_var=False).statistic if len(E) > 2 else np.nan
    out["ep-base t"] = round(t, 2)
    h1 = E[E.date < "2021-01-01"].r5.mean() - B[B.date < "2021-01-01"].r5.mean(); h2 = E[E.date >= "2021-01-01"].r5.mean() - B[B.date >= "2021-01-01"].r5.mean()
    out["edge 16-20 / 21-26"] = f"{h1:+.2f} / {h2:+.2f}"
    return out
U, Dn, A = D.up, ~D.up, D.up | ~D.up
R = [row("ALL DAYS (base)", A, A), row("1 star, uptrend", (D.stars == 1) & U, U), row(">=1 star, uptrend", (D.stars >= 1) & U, U),
     row("1 star, downtrend", (D.stars == 1) & Dn, Dn), row(">=2 stars, downtrend", (D.stars >= 2) & Dn, Dn), row(">=2 stars, any", D.stars >= 2, A),
     row("3 stars", D.stars == 3, A), row("3 stars with RSI<25", ((D.rsi < 25) & (D.j < 0) & (l.loc[D.index] <= D.lower)) if False else ((D.rsi < 25) & (D.j < 0) & (D.l <= D.lower)), A),
     row("diamond", D.dia, A)]
print(pd.DataFrame(R).to_string(index=False))
print("\n3-star days:", D[D.stars == 3][["date", "rsi", "j", "r1", "r5"]].round(2).to_string(index=False))
dd = D[D.dia]; print(f"\nDiamond: n={len(dd)} | next-day high > close {(dd.bnc>0).mean():.1%} vs ALL days {(D.bnc>0).mean():.1%} | next close up {(dd.r1>0).mean():.1%} vs all {(D.r1>0).mean():.1%} | avg1 {dd.r1.mean():+.2f}% vs {D.r1.mean():+.2f}%")
F = D.dropna(subset=["fdev", "r5"]).copy(); F["dec"] = pd.qcut(F.fdev, 10, labels=False) + 1
print("\nForward-MA5 deviation deciles (1 = most below):\n", F.groupby("dec").agg(dev=("fdev", "mean"), n=("r1", "size"), avg1=("r1", "mean"), win1=("r1", lambda s: (s > 0).mean()), avg5=("r5", "mean")).round(3).to_string())
for nm, G in [("all", F), ("2016-20", F[F.date < "2021-01-01"]), ("2021-26", F[F.date >= "2021-01-01"])]:
    s1 = stats.spearmanr(G.fdev, G.r1).statistic; s5 = stats.spearmanr(G.fdev, G.r5).statistic
    q = G.groupby(pd.qcut(G.fdev, 10, labels=False)).r5.mean(); print(f"  {nm}: Spearman vs next-day {s1:+.3f}, vs 5-day {s5:+.3f} | bottom-minus-top decile 5-day {q.iloc[0]-q.iloc[-1]:+.2f} pts")
