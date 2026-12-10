"""Cycle 20: the 10:30 slot. First hour continues when 4-5 board checks agree. Rules fixed in CYCLE_LOG_0dte_v1.md before this ran.
  py -3.14 -X utf8 cycle20_1030_v1.py index            step 1 (writes cycle20_days.csv)
  py -3.14 -X utf8 cycle20_1030_v1.py quotes spx|spy   step 2"""
import sys, glob, numpy as np, pandas as pd
MOO = __import__("os").environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m"); BIG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; SEC = ["XLK", "XLF", "XLE"]; MIN = np.arange(570, 961); C680 = 680.0


def ts(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** 0.5), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


if sys.argv[1] == "index":
    def load(tk, vol=False):
        x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close", "volume"]) for f in sorted(glob.glob(__import__("os").path.join(MOO, tk, "*.parquet")))]); t = pd.to_datetime(x.time_key); x[["open", "close", "volume"]] = x[["open", "close", "volume"]].apply(pd.to_numeric, errors="coerce")
        x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute; x = x[(x.m >= 571) & (x.m <= 960)]
        c = x.pivot_table(index="date", columns="m", values="close", aggfunc="last").reindex(columns=MIN); c[570] = x[x.m == 571].set_index("date").open.reindex(c.index); c = c.ffill(axis=1)
        return (c, x.pivot_table(index="date", columns="m", values="volume", aggfunc="sum").reindex(columns=MIN).fillna(0).cumsum(axis=1)) if vol else c
    S, V = load("SPY", True); days = S.index[S[960].notna() & S[570].notna()]; S, V = S.loc[days], V.loc[days]; O = {tk: load(tk).reindex(days) for tk in ["QQQ"] + BIG + SEC}; Vmed = V.rolling(20).median().shift(1); out = {}
    for m in (620, 625, 630, 635, 640):
        sd = np.sign(S[m] / S[570] - 1)
        sc = ((V[m] > Vmed[m]).astype(int) + (np.sign(S[m] / S[m - 15] - 1) == sd).astype(int) + (sum((np.sign(O[t][m] / O[t][570] - 1) == sd).astype(int) for t in BIG) >= 5).astype(int)
              + (np.sign(O["QQQ"][m] / O["QQQ"][570] - 1) == sd).astype(int) + (sum((np.sign(O[t][m] / O[t][570] - 1) == sd).astype(int) for t in SEC) >= 2).astype(int))
        D = pd.DataFrame(dict(date=days, m=m, side=sd.values, score=sc.values, vok=Vmed[m].notna().values, **{f"f{h}": (sd * (S[m + h] / S[m] - 1) * 100).values for h in (15, 30, 60)}))
        out[m] = D[(D.side != 0) & D.vok & (D.date >= "2019-01-01") & (D.date <= "2026-10-31")]
    A = out[630]; A.to_csv("cycle20_days.csv", index=False); R = A[A.score >= 4]; L = A[A.score <= 3]
    print("10:30 rule, 2019 - Oct 2026, cents on SPY at $680 (t, days). Break-even about 5.5c for 15 min, 6.3c for 30, 7.2c for 60.")
    for h in (15, 30, 60):
        a, b, c = ts(R[f"f{h}"]), ts(L[f"f{h}"]), ts(A[f"f{h}"]); print(f"  hold {h:2d} min: 4-5 checks {a[0] * C680:+5.1f}c (t {a[1]:+.2f}, n {a[2]}) | 3 or fewer {b[0] * C680:+5.1f}c (t {b[1]:+.2f}, n {b[2]}) | every day {c[0] * C680:+5.1f}c (t {c[1]:+.2f}, n {c[2]})")
    yr = R.groupby(R.date.str[:4]).f15.agg(["mean", "count"]); print("  by year, 4-5 checks, 15 min: " + " | ".join(f"{y} {r['mean'] * C680:+.1f}c (n {int(r['count'])})" for y, r in yr.iterrows()) + f" || years positive {(yr['mean'] > 0).sum()} of {len(yr)}")
    nb = {m: ts(out[m][out[m].score >= 4].f15) for m in (620, 625, 635, 640)}; print("  neighbours, 4-5 checks, 15 min: " + " | ".join(f"{m // 60}:{m % 60:02d} {v[0] * C680:+.1f}c (t {v[1]:+.2f}, n {v[2]})" for m, v in nb.items()) + f" || above 5.5c: {sum(v[0] * C680 > 5.5 for v in nb.values())} of 4")
    print(f"  share of days long {(R.side > 0).mean() * 100:.0f}% | long days {ts(R[R.side > 0].f15)[0] * C680:+.1f}c, short days {ts(R[R.side < 0].f15)[0] * C680:+.1f}c")
else:
    import confluence_bench_v1 as B
    src = sys.argv[2]; t0, t1 = ("2024-01-02", "2025-10-31") if src == "spx" else ("2025-11-03", "2026-10-30"); mult, comm = (1, 2.60) if src == "spx" else (10, 1.40)
    A = pd.read_csv("cycle20_days.csv"); A = A[(A.date >= t0) & (A.date <= t1)]; rows = []
    for r in A.itertuples():
        QQ = B.day_quotes(r.date, src)
        if QQ is None: continue
        for h in (15, 30, 60):
            w, a = B.price(QQ, 631, int(r.side), (None, -9.0, h), mult), B.price(QQ, 631, -int(r.side), (None, -9.0, h), mult)
            if w is None or a is None: continue
            rows.append(dict(date=r.date, score=r.score, side=int(r.side), h=h, ret=w["ret"], mid=w["ret_mid"], against=a["ret"], prem=w["prem"], net=w["ret"] - comm / (w["prem"] * 100) * 100))
    T = pd.DataFrame(rows); T.to_csv(f"cycle20_trades_{src}.csv", index=False)
    print(f"{src.upper()} {t0}..{t1}: {A.date.nunique()} days with a reading; entry 10:31, ask in, bid out. % of premium; 'net' also takes ${comm:.2f} commission.")
    for h in (15, 30, 60):
        for nm, X in (("4-5 checks" + (" (RULE)" if h == 15 else ""), T[(T.h == h) & (T.score >= 4)]), ("3 or fewer", T[(T.h == h) & (T.score <= 3)])):
            if len(X) < 10: continue
            m, t, n = ts(X.net); g, gt, _ = ts(X.ret - X.against); r = np.sort(X.net.values); half = X.date < ("2025-01-01" if src == "spx" else "2026-05-01")
            print(f"  hold {h:2d} {nm:17s} n {n:3d} | net {m:+6.2f}% (before commission {X.ret.mean():+6.2f}%, mid {X.mid.mean():+6.2f}%) t {t:+.2f} | w/o best 3 {r[:-3].mean():+6.2f}% | win {(X.net > 0).mean() * 100:.0f}% | "
                  f"against {X.against.mean():+6.2f}% | gap {g:+6.2f} (t {gt:+.2f}) | halves {X[half].net.mean():+.1f}% / {X[~half].net.mean():+.1f}% | calls {X[X.side > 0].net.mean():+.1f}% puts {X[X.side < 0].net.mean():+.1f}% | premium ${X.prem.mean():.2f}")
