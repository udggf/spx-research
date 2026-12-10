"""Day plan table: lean per period of the day against the cost of a trade there. Design in CYCLE_LOG_0dte_v1.md (1 Dec) before this ran. A description, not a pass test.
Usage: py -3.14 -X utf8 dayplan_table_v1.py [of]     ('of' adds the order-flow rows; only after cycle 19 is scored)"""
import sys, glob, os, numpy as np, pandas as pd
PER = [("09:45-10:30", 585, 630), ("10:45-12:00", 631, 720), ("12:15-14:00", 721, 840), ("14:15-15:30", 841, 930)]; C680 = 680.0
MOO = __import__("os").environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m"); BIG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; SEC = ["XLK", "XLF", "XLE"]; MIN = np.arange(570, 961)


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


def row(name, sample, X, col="f", ecol="e"):
    out = []
    for _, lo, hi in PER:
        Z = X[(X[ecol] >= lo) & (X[ecol] <= hi)]
        if len(Z) < 100: out.append("n/a"); continue
        m, t = clt(Z[col], Z.date); out.append(f"{m * C680:+.1f}c (t {t:+.1f}, n {len(Z)})")
    print(f"| {name} | {sample} | " + " | ".join(out) + " |")


print("| Lean (signed SPY move, next 15 min, cents at $680) | Sample | " + " | ".join(p[0] for p in PER) + " |"); print("|---|---|" + "---|" * len(PER))
K = pd.read_csv("cycle13_gate_picks.csv"); K = K[(K.date >= "2024-01-02") & (K.date <= "2026-10-30")]; row("Chart model v1, top 5% picks", "2024 - Oct 2026", K)


def load(tk, vol=False):
    x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close", "volume"]) for f in sorted(glob.glob(__import__("os").path.join(MOO, tk, "*.parquet")))]); t = pd.to_datetime(x.time_key); x[["open", "close", "volume"]] = x[["open", "close", "volume"]].apply(pd.to_numeric, errors="coerce")
    x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute; x = x[(x.m >= 571) & (x.m <= 960)]
    c = x.pivot_table(index="date", columns="m", values="close", aggfunc="last").reindex(columns=MIN); c[570] = x[x.m == 571].set_index("date").open.reindex(c.index); c = c.ffill(axis=1)
    return (c, x.pivot_table(index="date", columns="m", values="volume", aggfunc="sum").reindex(columns=MIN).fillna(0).cumsum(axis=1)) if vol else c


S, V = load("SPY", True); days = S.index[S[960].notna() & S[570].notna()]; S, V = S.loc[days], V.loc[days]; O = {tk: load(tk).reindex(days) for tk in ["QQQ"] + BIG + SEC}; Vmed = V.rolling(20).median().shift(1); rows = []
for m in range(600, 931, 5):                                                                   # cycle 18's reading, 60-minute window
    W, sh = 60, 15
    if m - W < 570: continue
    fwd = (S[m + 15] / S[m] - 1) * 100; sd = np.sign(S[m] / S[m - W] - 1)
    sc = ((V[m] > Vmed[m]).astype(int) + (np.sign(S[m] / S[m - sh] - 1) == sd).astype(int) + (sum((np.sign(O[t][m] / O[t][m - W] - 1) == sd).astype(int) for t in BIG) >= 5).astype(int)
          + (np.sign(O["QQQ"][m] / O["QQQ"][m - W] - 1) == sd).astype(int) + (sum((np.sign(O[t][m] / O[t][m - W] - 1) == sd).astype(int) for t in SEC) >= 2).astype(int))
    rows.append(pd.DataFrame(dict(date=days, e=m, side=sd.values, score=sc.values, f=(sd * fwd).values, vok=Vmed[m].notna().values)))
T = pd.concat(rows); T = T[(T.side != 0) & T.vok & T.f.notna() & (T.date >= "2019-01-01") & (T.date <= "2026-10-31")]
row("Last 60 minutes continue (plain)", "2019 - Oct 2026", T); row("... with 4 or 5 board checks", "2019 - Oct 2026", T[T.score >= 4])
row("Last 60 minutes continue (plain)", "2024 - Oct 2026", T[T.date >= "2024-01-01"]); row("... with 4 or 5 board checks", "2024 - Oct 2026", T[(T.score >= 4) & (T.date >= "2024-01-01")])
if len(sys.argv) > 1 and sys.argv[1] == "of":
    P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); Cc = P.set_index(["date", "e"]).c; Z = pd.read_csv("colab_cycle8/cycle17_seeds/cycle19_ens16_preds.csv")
    cut = Z[Z.date <= "2026-02-28"].ens.abs().quantile(0.9); X = Z[(Z.date >= "2026-03-01") & (Z.date <= "2026-04-30")].copy()                      # Mar - Apr only
    for H in (15, 30, 60):
        Y = X.copy(); Y["f"] = np.sign(Y.ens) * (Cc.reindex(pd.MultiIndex.from_arrays([Y.date, Y.e + H])).values / Cc.reindex(pd.MultiIndex.from_arrays([Y.date, Y.e])).values - 1) * 100; Y = Y[Y.f.notna()]
        row(f"Order flow, 16-seed mean, all minutes, {H}-min hold", "Mar - Apr 2026", Y); row(f"Order flow, 16-seed mean, strongest tenth, {H}-min hold", "Mar - Apr 2026", Y[Y.ens.abs() >= cut])
        m, t = clt(Y.f, Y.date); m2, t2 = clt(Y[Y.ens.abs() >= cut].f, Y[Y.ens.abs() >= cut].date); print(f"    whole day, {H}-min hold: all minutes {m * C680:+.1f}c (t {t:+.2f}), strongest tenth {m2 * C680:+.1f}c (t {t2:+.2f})")
Dd = pd.read_csv("cycle15_days.csv"); Dd = Dd[(Dd.date >= "2024-01-01") & (Dd.date <= "2026-10-31")]; fd = -np.sign(Dd.c1530 / Dd.pc - 1) * (Dd.c1555 / Dd.c1530 - 1) * 100
print(f"\n15:30-15:55 slot, fade the day: {fd.mean() * C680:+.1f}c (t {fd.mean() / (fd.std(ddof=1) / len(fd) ** 0.5):+.1f}, n {len(fd)} days), 2024 - Oct 2026")
