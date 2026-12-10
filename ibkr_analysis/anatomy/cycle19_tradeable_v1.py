"""Cycle 19, description only: the index check redone on trades that could actually be taken (one position at a time, entry one minute after the signal).
Mar - Apr 2026 only. Not a pass test. Usage (train2): python cycle19_tradeable_v1.py"""
import numpy as np, pandas as pd
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); C = {d: g.set_index("e").c for d, g in P[(P.date >= "2026-03-01") & (P.date <= "2026-04-30")].groupby("date")}
E = pd.read_csv("cycle19_ens16_preds.csv"); TR = E[E.date <= "2026-02-28"]; X = E[(E.date >= "2026-03-01") & (E.date <= "2026-04-30")]
BE = {15: 5.7, 30: 6.3, 60: 7.2}


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, (mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2) if G > 2 else np.nan)


print("Mar - Apr 2026, 43 days. Trades that could be taken: one position at a time, entry 1 minute after the signal. Signed SPY move, cents at $680 (day-clustered t).")
for q, nm in ((0.10, "strongest 10%"), (0.05, "strongest 5%"), (0.02, "strongest 2%")):
    cut = TR.ens.abs().quantile(1 - q); K = X[X.ens.abs() >= cut].sort_values(["date", "e"])
    for H in (15, 30, 60):
        rows = []
        for d, g in K.groupby("date"):
            c = C.get(d); busy = -1
            if c is None: continue
            for e, f in zip(g.e.values, g.ens.values):
                if e <= busy or (e + 1) not in c.index or (e + 1 + H) not in c.index: continue
                busy = e + 1 + H; rows.append((d, e, np.sign(f) * (c[e + 1 + H] / c[e + 1] - 1) * 100))
        T = pd.DataFrame(rows, columns=["date", "e", "mv"])
        if len(T) < 30: print(f"  {nm}, hold {H}: n {len(T)}"); continue
        m, t = clt(T.mv, T.date); per = " ".join(f"{a}-{b}: {T[(T.e >= lo) & (T.e <= hi)].mv.mean() * 680:+.0f}c (n {int(((T.e >= lo) & (T.e <= hi)).sum())})" for a, b, lo, hi in (("09:45", "10:30", 585, 630), ("10:31", "12:00", 631, 720), ("12:01", "14:00", 721, 840), ("14:01", "15:15", 841, 915)))
        print(f"  {nm}, hold {H:2d} min: {m * 680:+5.1f}c (t {t:+.2f}) | break-even {BE[H]}c | n {len(T)} ({len(T) / T.date.nunique():.1f} a day) | Mar {T[T.date < '2026-04'].mv.mean() * 680:+.1f}c Apr {T[T.date >= '2026-04'].mv.mean() * 680:+.1f}c | {per}")
