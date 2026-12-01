"""Cycle 24: stress, then bounce, on eight years of minutes. Rules fixed in CYCLE_LOG_0dte_v1.md before this ran.
Usage (train2): MOO_1M=~/mm/in/moomoo/1m python cycle24_stress_bounce_v1.py"""
import glob, os, numpy as np, pandas as pd
MOO = os.environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m"); MIN = np.arange(570, 961); C680 = 680.0; COST = {15: 5.7, 30: 6.3, 60: 7.2}


def load(tk):
    x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in sorted(glob.glob(os.path.join(MOO, tk, "*.parquet")))]); t = pd.to_datetime(x.time_key)
    x[["open", "close"]] = x[["open", "close"]].apply(pd.to_numeric, errors="coerce"); x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute; x = x[(x.m >= 571) & (x.m <= 960)]
    c = x.pivot_table(index="date", columns="m", values="close", aggfunc="last").reindex(columns=MIN); c[570] = x[x.m == 571].set_index("date").open.reindex(c.index)
    return c.ffill(axis=1)


S = load("SPY"); days = S.index[S[960].notna() & S[570].notna() & (S.index >= "2018-11-21") & (S.index <= "2026-10-31")]; S = S.loc[days]; V = load("VXX").reindex(days)
A1 = S.pct_change(axis=1).abs() * 100                                                          # absolute 1-minute move, % (column m = the bar ending at m)
MARKS = list(range(585, 931, 5)); act = pd.DataFrame({m: A1[[m - k for k in range(10)]].mean(axis=1) for m in MARKS})          # last 10 minutes
STR = act / act.rolling(20).median().shift(1)                                                  # against the same clock minute, previous 20 sessions
flat = STR.values; cut95 = np.full(len(days), np.nan); cut80 = np.full(len(days), np.nan)
for i in range(len(days)):
    if i >= 80:
        w = flat[i - 60:i].ravel(); w = w[np.isfinite(w)]
        if len(w) > 500: cut95[i], cut80[i] = np.quantile(w, 0.95), np.quantile(w, 0.80)
r5 = pd.DataFrame({m: (S[m] / S[m - 5] - 1) * 100 for m in MARKS}); v10 = pd.DataFrame({m: (V[m] / V[m - 10] - 1) * 100 for m in MARKS})
COND = {"A stressed": STR.values >= cut95[:, None], "B stress 80%+ and a 5-min drop": (STR.values >= cut80[:, None]) & (r5.values <= -0.045), "C VXX +1% and a 5-min drop": (v10.values >= 1.0) & (r5.values <= -0.045),
        "control: calm (S under its median cut)": STR.values < np.nanmedian(flat), "control: 5-min drop without stress": (STR.values < cut80[:, None]) & (r5.values <= -0.045)}
Sv = S.values; col = {m: j for j, m in enumerate(MIN)}; rows = []
for name, C in COND.items():
    for H in (15, 30, 60):
        for i, d in enumerate(days):
            if not np.isfinite(cut95[i]): continue
            busy = -1
            for j, m in enumerate(MARKS):
                if not C[i, j] or m <= busy or m + 1 + H > 955: continue
                a, b = Sv[i, col[m + 1]], Sv[i, col[m + 1 + H]]
                if np.isfinite(a) and np.isfinite(b): rows.append((name, H, d, m, (b / a - 1) * 100)); busy = m + 1 + H
T = pd.DataFrame(rows, columns=["rule", "h", "date", "m", "mv"]); T.to_csv("cycle24_trades.csv", index=False)


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu * C680, (mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2) if G > 2 else np.nan)


print(f"{len(days)} sessions {days[0]} .. {days[-1]}. Long only; one position at a time; entry 1 minute after the mark. Cents on SPY at $680 (day-clustered t).")
for name in COND:
    for H in (15, 30, 60):
        X = T[(T.rule == name) & (T.h == H)]; Dc, Cf = X[X.date <= "2023-12-31"], X[X.date >= "2024-01-01"]
        if len(Dc) < 50: print(f"  {name:38s} hold {H}: n {len(Dc)}"); continue
        a, ta = clt(Dc.mv, Dc.date); b, tb = clt(Cf.mv, Cf.date) if len(Cf) > 30 else (np.nan, np.nan)
        dd = Dc.groupby("date").mv.sum().sort_values(); wo = Dc[~Dc.date.isin(dd.index[-5:])].mv.mean() * C680
        yr = " ".join(f"{y[2:]} {v * C680:+.0f}" for y, v in X.groupby(X.date.str[:4]).mv.mean().items())
        tag = ""
        if not name.startswith("control"):
            found = a >= COST[H] and ta >= 3.0; tag = "FOUND+CONFIRMED" if found and b >= COST[H] and tb >= 2.0 else "FOUND" if found else ""
        print(f"  {tag:15s} {name:38s} hold {H:2d} | cost {COST[H]}c | 2019-23 {a:+6.1f}c (t {ta:+.2f}, n {len(Dc)}, {Dc.date.nunique()} days; w/o best 5 days {wo:+.1f}c; swing {Dc.mv.std() * C680:.0f}c) | 2024-26 {b:+6.1f}c (t {tb:+.2f}, n {len(Cf)}) | by year {yr}")
