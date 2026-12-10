"""Cycle 15: fade the day in the last half-hour with a same-day option. Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 13:10 AEST) before this ran.
  py -3.14 -X utf8 cycle15_lasthalf_v1.py index            step 1, SPY 1-minute history, writes cycle15_days.csv
  py -3.14 -X utf8 cycle15_lasthalf_v1.py quotes spx|spy   step 2, real quotes (SPX 2024-25 discovery | SPY Nov 2025 - Oct 2026 second sample)"""
import sys, glob, numpy as np, pandas as pd
MOO = __import__("os").environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m") + __import__("os").sep + "SPY"


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** 0.5), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


def build_days():
    rows = []
    for f in sorted(glob.glob(__import__("os").path.join(MOO, "*.parquet"))):
        x = pd.read_parquet(f, columns=["time_key", "open", "close"]); t = pd.to_datetime(x.time_key); x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute
        for d, g in x[(x.m >= 571) & (x.m <= 960)].groupby("date"):                          # bars are stamped at their END: m = 930 is the price at 15:30:00
            s = g.set_index("m"); c = s.close
            if 571 in s.index and all(k in c.index for k in (900, 930, 945, 955, 960)):
                rows.append((d, s.open.at[571], c.at[900], c.at[930], c.at[945], c.at[955], c.at[960]))
    Dd = pd.DataFrame(rows, columns=["date", "o", "c1500", "c1530", "c1545", "c1555", "c1600"]).sort_values("date").reset_index(drop=True)
    Dd["pc"] = Dd.c1600.shift(1); return Dd.dropna()


if sys.argv[1] == "index":
    Dd = build_days(); Dd["mv_pc"] = (Dd.c1530 / Dd.pc - 1) * 100; Dd["mv_o"] = (Dd.c1530 / Dd.o - 1) * 100; Dd["last"] = (Dd.c1555 / Dd.c1530 - 1) * 100; Dd["yr"] = Dd.date.str[:4]
    Dd.to_csv("cycle15_days.csv", index=False)
    print(f"{len(Dd)} days {Dd.date.min()}..{Dd.date.max()}. Fade return = -sign(day move at 15:30) x SPY move 15:30 -> 15:55, % of the index.")
    for lab, col in (("RULE: day move against the prior close", "mv_pc"), ("second definition: against today's open", "mv_o")):
        fd = -np.sign(Dd[col]) * Dd["last"]; print(lab)
        print("   by year: " + " | ".join(f"{y} {m:+.4f}% (t {t:+.1f}, n {n})" for y, (m, t, n) in ((y, tstat(fd[Dd.yr == y])) for y in sorted(Dd.yr.unique()))))
        for nm, sel in (("2019-2023", (Dd.yr >= "2019") & (Dd.yr <= "2023")), ("2024-01..2026-10 (gate period)", (Dd.date >= "2024-01-01") & (Dd.date <= "2026-10-31"))):
            m, t, n = tstat(fd[sel]); a = np.abs(Dd[col])
            bs = " | ".join(f"{bn}: {tstat(fd[sel & s])[0]:+.4f}% (t {tstat(fd[sel & s])[1]:+.1f}, n {tstat(fd[sel & s])[2]})" for bn, s in (("move under 0.3%", a < 0.3), ("0.3-0.7%", (a >= 0.3) & (a < 0.7)), ("over 0.7%", a >= 0.7)))
            print(f"   {nm}: {m:+.4f}% (t {t:+.2f}, n {n}), right way {(fd[sel] > 0).mean() * 100:.0f}% || {bs}")
else:
    import confluence_bench_v1 as B
    src = sys.argv[2]; t0, t1 = ("2024-01-02", "2025-10-31") if src == "spx" else ("2025-11-03", "2026-10-30"); mult = 1 if src == "spx" else 10
    Dd = pd.read_csv("cycle15_days.csv"); Dd = Dd[(Dd.date >= t0) & (Dd.date <= t1)]; rows = []
    for r in Dd.itertuples():
        QQ = B.day_quotes(r.date, src)
        if QQ is None: continue
        for e, c0 in ((930, r.c1530), (900, r.c1500), (945, r.c1545)):
            mv = (c0 / r.pc - 1) * 100
            if mv == 0: continue
            sd = -int(np.sign(mv)); f, w = B.price(QQ, e, sd, (None, -9.0, 955 - e), mult), B.price(QQ, e, -sd, (None, -9.0, 955 - e), mult)
            if f is None or w is None: continue
            rows.append(dict(date=r.date, e=e, side=sd, mv=mv, fade=f["ret"], fade_mid=f["ret_mid"], follow=w["ret"], prem=f["prem"], pnl=f["pnl"], exit_m=f["exit_m"]))
        print(r.date, flush=True) if r.date[-2:] in ("01", "02", "03") else None
    T = pd.DataFrame(rows); T.to_csv(f"cycle15_trades_{src}.csv", index=False)
    print(f"\n{src.upper()} quotes {t0}..{t1}: buy the at-the-money option against the day at the ask, sell at the 15:55 bid. % of premium per trade.")
    for e, nm in ((930, "RULE 15:30"), (900, "sens. 15:00"), (945, "sens. 15:45")):
        for filt, X in (("all days", T[T.e == e]), ("move >= 0.3%", T[(T.e == e) & (T.mv.abs() >= 0.3)])):
            if len(X) < 10: continue
            m, t, n = tstat(X.fade); g, gt, _ = tstat(X.fade - X.follow); r = np.sort(X.fade.values); yrs = " ".join(f"{y} {v:+.1f}%" for y, v in X.groupby(X.date.str[:4]).fade.mean().items())
            hv = X.date < ("2025-01-01" if src == "spx" else "2026-05-01")
            print(f"  {nm:12s} {filt:13s} n {n:3d} | fade {m:+6.2f}% (mid {X.fade_mid.mean():+6.2f}%) t {t:+.2f} | w/o best 3 {r[:-3].mean():+6.2f}% | win {(X.fade > 0).mean() * 100:.0f}% | follow {X.follow.mean():+6.2f}% | "
                  f"gap {g:+6.2f} (t {gt:+.2f}) | halves {X[hv].fade.mean():+.1f}% / {X[~hv].fade.mean():+.1f}% | by year {yrs} | mean premium ${X.prem.mean():.2f} | calls {X[X.side > 0].fade.mean():+.1f}% puts {X[X.side < 0].fade.mean():+.1f}%")
