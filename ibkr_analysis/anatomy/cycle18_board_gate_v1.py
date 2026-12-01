"""Cycle 18 fast gate: the order-flow board's five-check reading rebuilt on 1-minute history. Rules fixed in CYCLE_LOG_0dte_v1.md before this ran.
Usage: py -3.14 -X utf8 cycle18_board_gate_v1.py"""
import glob, numpy as np, pandas as pd
MOO = __import__("os").environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m"); BIG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; SEC = ["XLK", "XLF", "XLE"]; MIN = np.arange(570, 961)


def load(tk, vol=False):
    x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close", "volume"]) for f in sorted(glob.glob(__import__("os").path.join(MOO, tk, "*.parquet")))]); t = pd.to_datetime(x.time_key); x[["open", "close", "volume"]] = x[["open", "close", "volume"]].apply(pd.to_numeric, errors="coerce")
    x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute; x = x[(x.m >= 571) & (x.m <= 960)]
    c = x.pivot_table(index="date", columns="m", values="close", aggfunc="last").reindex(columns=MIN); c[570] = x[x.m == 571].set_index("date").open.reindex(c.index)   # 570 = the 09:30 open
    c = c.ffill(axis=1)
    return (c, x.pivot_table(index="date", columns="m", values="volume", aggfunc="sum").reindex(columns=MIN).fillna(0).cumsum(axis=1)) if vol else c


S, V = load("SPY", True); days = S.index[S[960].notna() & S[570].notna()]; S, V = S.loc[days], V.loc[days]
O = {tk: load(tk).reindex(days) for tk in ["QQQ"] + BIG + SEC}; Vmed = V.rolling(20).median().shift(1)                # usual volume by this minute: prior 20 sessions only
rows = []
for m in range(600, 931, 5):
    fwd = (S[m + 15] / S[m] - 1) * 100; cl = (S[955] / S[m] - 1) * 100; c1 = (V[m] > Vmed[m])
    for W, wn, sh in ((15, "15m", 5), (60, "60m", 15), (m - 570, "open", 60)):
        if m - W < 570 or m - sh < 570: continue
        r = S[m] / S[m - W] - 1; sd = np.sign(r); c2 = np.sign(S[m] / S[m - sh] - 1) == sd
        c3 = sum((np.sign(O[t][m] / O[t][m - W] - 1) == sd).astype(int) for t in BIG) >= 5; c4 = np.sign(O["QQQ"][m] / O["QQQ"][m - W] - 1) == sd
        c5 = sum((np.sign(O[t][m] / O[t][m - W] - 1) == sd).astype(int) for t in SEC) >= 2
        rows.append(pd.DataFrame(dict(date=days, m=m, W=wn, side=sd.values, score=(c1.astype(int) + c2.astype(int) + c3.astype(int) + c4.astype(int) + c5.astype(int)).values, f15=(sd * fwd).values, fcl=(sd * cl).values, vok=Vmed[m].notna().values)))
T = pd.concat(rows); T = T[(T.side != 0) & T.vok & T.f15.notna()]


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


for lab, t0, t1 in (("DISCOVERY 2019-2023", "2019-01-01", "2023-12-31"), ("CONFIRM Jan 2024 - Oct 2026", "2024-01-01", "2026-10-31")):
    X = T[(T.date >= t0) & (T.date <= t1)]; print(f"\n{lab}: {X.date.nunique()} days. Signed SPY move in the direction of the window move, % of the index (day-clustered t).")
    for wn in ("60m", "15m", "open"):
        Y = X[X.W == wn]; out = []
        for nm, sel in [("score>=4" + (" (RULE)" if wn == "60m" else ""), Y.score >= 4), ("score 5", Y.score == 5), ("score 3", Y.score == 3), ("score<=2", Y.score <= 2), ("all", Y.score >= 0)]:
            Z = Y[sel]
            if len(Z) < 200: out.append(f"{nm}: n {len(Z)}"); continue
            a, ta = clt(Z.f15, Z.date); b, tb = clt(Z.fcl, Z.date); out.append(f"{nm}: next 15 min {a:+.4f}% (t {ta:+.1f}), to 15:55 {b:+.4f}% (t {tb:+.1f}), n {len(Z)}")
        print(f"  window {wn:4s} | " + " | ".join(out))
