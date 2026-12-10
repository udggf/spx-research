"""Cycle 13 fast gate (underlying only): does a regime switch tell beforehand whether the v1 model's side should be followed or faded?
Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 12:45 AEST) before this ran. Usage: py -3.14 -X utf8 cycle13_regime_gate_v1.py"""
import numpy as np, pandas as pd, confluence_bench_v1 as B
HOLD = 15
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c", "p_call_full", "p_put_full"])
C = P.set_index(["date", "e"]).c
K = B.picks(P, "full", 0.05, "2023-06-01", "2026-10-30"); K = K[(K.e >= 585) & (K.e <= 915)]
G = pd.read_parquet("ag_rows_spy_gex.parquet", columns=["date", "minute", "GEX"]); GX = {d: g.set_index("minute").GEX for d, g in G.groupby("date")}

rows = []
for d, g in K.groupby("date", sort=True):
    busy = -1; gx = GX.get(d)
    for e, s in zip(g.e.values, g.side.values):
        if e <= busy or (d, e + HOLD) not in C.index: continue
        busy = e + HOLD; f = s * (C[(d, e + HOLD)] / C[(d, e)] - 1) * 100
        gv = np.nan
        if gx is not None:
            m = gx.index[gx.index <= e - 5]
            if len(m): gv = gx[m.max()]
        rows.append((d, int(e), int(s), f, gv))
T = pd.DataFrame(rows, columns=["date", "e", "side", "f", "gex"])
dm = T.groupby("date").f.agg(["sum", "count"]); days = dm.index.tolist(); pos = {d: i for i, d in enumerate(days)}
cs, cc = np.r_[0, dm["sum"].cumsum().values], np.r_[0, dm["count"].cumsum().values]
for n in (10, 20, 40):
    T[f"tr{n}"] = [((cs[i] - cs[i - n]) / max(cc[i] - cc[i - n], 1)) if i >= n else np.nan for i in T.date.map(pos)]


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; Gn = len(r)
    return mu, (mu / np.sqrt(Gn / (Gn - 1) * (r ** 2).sum() / len(x) ** 2) if Gn > 2 else np.nan)


def line(name, X, sw):
    ok = sw.notna() & (sw != 0); X, sw = X[ok], np.sign(sw[ok])
    if len(X) < 30: return f"  {name:26s} n {len(X)}"
    mu, t = clt(X.f, X.date); ms, ts = clt(X.f * sw, X.date); md, td = clt(X.f * sw - X.f, X.date)
    yr = " ".join(f"{y} {((g.f * sw[g.index]) - g.f).mean():+.4f}" for y, g in X.groupby(X.date.str[:4]))
    return (f"  {name:26s} n {len(X):5d} days {X.date.nunique():3d} | follow share {(sw > 0).mean() * 100:3.0f}% | unswitched {mu:+.4f}% (t {t:+.2f}) | "
            f"switched {ms:+.4f}% (t {ts:+.2f}) | difference {md:+.4f}% (t {td:+.2f}) | difference by year: {yr}")


for lab, t0, t1 in (("DISCOVERY 2024-01-02..2025-10-31", "2024-01-02", "2025-10-31"), ("PARTLY SEEN 2025-11-03..2026-10-30", "2025-11-03", "2026-10-30")):
    X = T[(T.date >= t0) & (T.date <= t1)].reset_index(drop=True)
    print(f"{lab}: {len(X)} picks, {X.date.nunique()} days. f = side x 15-minute SPY move, % of the index. t = day-clustered.")
    print(line("all picks, no switch", X, pd.Series(1.0, index=X.index)))
    print(line("A  GEX<0 follow, >0 fade", X, -X.gex))
    A2 = X[X.gex < 0]; mu, t = clt(A2.f, A2.date) if len(A2) > 30 else (np.nan, np.nan); A3 = X[X.gex > 0]; mu3, t3 = clt(A3.f, A3.date) if len(A3) > 30 else (np.nan, np.nan)
    print(f"  A2 only GEX<0, follow      n {len(A2):5d} days {A2.date.nunique():3d} | mean {mu:+.4f}% (t {t:+.2f})   ||   only GEX>0, follow: n {len(A3)} mean {mu3:+.4f}% (t {t3:+.2f})")
    for n in (20, 10, 40): print(line(f"B  trailing {n} days" + (" (RULE)" if n == 20 else " (sens.)"), X, X[f"tr{n}"]))
    print("  by quarter, unswitched f: " + " ".join(f"{q} {v:+.3f}" for q, v in X.groupby(pd.PeriodIndex(X.date, freq="Q").astype(str)).f.mean().items()))
T.to_csv("cycle13_gate_picks.csv", index=False)
