"""Cycle 21: the lean map. 14 plain signals x 6 periods x 3 holds; found on 2019-23, confirmed on 2024 - Oct 2026. Rules fixed in CYCLE_LOG_0dte_v1.md before this ran.
Usage: py -3.14 -X utf8 cycle21_lean_map_v1.py"""
import glob, numpy as np, pandas as pd
MOO = __import__("os").environ.get("MOO_1M", r"D:\0dte\market_data\moomoo\1m"); BIG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; MIN = np.arange(570, 961); C680 = 680.0
PER = [("09:35-09:44", 575, 584), ("09:45-10:30", 585, 630), ("10:35-12:00", 631, 720), ("12:05-14:00", 721, 840), ("14:05-15:30", 841, 930), ("15:35-15:40", 931, 940)]


def cost(m, h):
    return 10.0 if m < 585 else 10.6 if m > 930 else {15: 5.7, 30: 6.3, 60: 7.2}[h]


def load(tk, vol=False):
    x = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close", "volume"]) for f in sorted(glob.glob(__import__("os").path.join(MOO, tk, "*.parquet")))]); t = pd.to_datetime(x.time_key); x[["open", "close", "volume"]] = x[["open", "close", "volume"]].apply(pd.to_numeric, errors="coerce")
    x["date"] = t.dt.strftime("%Y-%m-%d"); x["m"] = t.dt.hour * 60 + t.dt.minute; x = x[(x.m >= 571) & (x.m <= 960)]
    c = x.pivot_table(index="date", columns="m", values="close", aggfunc="last").reindex(columns=MIN); c[570] = x[x.m == 571].set_index("date").open.reindex(c.index); c = c.ffill(axis=1)
    if not vol: return c
    v = x.pivot_table(index="date", columns="m", values="volume", aggfunc="sum").reindex(columns=MIN).fillna(0); return c, v


S, Vb = load("SPY", True); days = S.index[S[960].notna() & S[570].notna()]; S, Vb = S.loc[days], Vb.loc[days]
O = {tk: load(tk).reindex(days) for tk in ["QQQ", "VXX", "HYG", "TLT"] + BIG}
Vc = Vb.cumsum(axis=1); PV = (S * Vb).cumsum(axis=1); VWAP = PV / Vc.replace(0, np.nan); pc = S[960].shift(1); pdir = np.sign(S[960] / S[570] - 1).shift(1)
HI = S.cummax(axis=1); LO = S.cummin(axis=1); rows = []
for m in range(575, 941, 5):
    sg = {}
    r15 = S[m] / S[m - 15] - 1 if m - 15 >= 570 else S[m] / S[570] - 1; w15 = min(15, m - 570)
    sg["01 last 15 min"] = np.sign(r15)
    sg["02 last 60 min"] = np.sign(S[m] / S[m - 60] - 1) if m - 60 >= 570 else pd.Series(0.0, index=days)
    ro = S[m] / S[570] - 1; sg["03 since the open"] = np.sign(ro); sg["04 overnight gap"] = np.sign(S[570] / pc - 1)
    sg["05 above/below VWAP"] = np.sign(S[m] - VWAP[m]); sg["06 VXX 15 min, inverted"] = -np.sign(O["VXX"][m] / O["VXX"][m - w15] - 1)
    sg["07 QQQ minus SPY, 15 min"] = np.sign((O["QQQ"][m] / O["QQQ"][m - w15] - 1) - r15)
    br = np.sign(sum((O[t][m] / O[t][m - w15] - 1 > 0).astype(int) for t in BIG) - 3.5); sg["08 big-stock breadth against SPY"] = br.where(br != np.sign(r15), 0.0)
    w30 = min(30, m - 570); sg["09 HYG 30 min"] = np.sign(O["HYG"][m] / O["HYG"][m - w30] - 1); sg["10 TLT 30 min"] = np.sign(O["TLT"][m] / O["TLT"][m - w30] - 1)
    v15 = Vc[m] - Vc[m - w15]; sg["11 last 15 min on double volume"] = np.sign(r15).where(v15 > 2 * v15.rolling(20).median().shift(1), 0.0)
    sg["12 prior day's direction"] = pdir; sg["13 since the open, 0.5%+"] = np.sign(ro).where(ro.abs() >= 0.005, 0.0)
    pos = (S[m] - LO[m]) / (HI[m] - LO[m]).replace(0, np.nan); sg["14 at the day's extreme"] = pd.Series(np.where(pos >= 0.9, 1.0, np.where(pos <= 0.1, -1.0, 0.0)), index=days)
    for h in (15, 30, 60):
        if m + h > 955: continue
        fw = (S[m + h] / S[m] - 1) * 100
        for k, s in sg.items():
            s = s.reindex(days).fillna(0.0); ok = (s != 0) & fw.notna()
            rows.append(pd.DataFrame(dict(date=days[ok.values], m=m, h=h, sig=k, f=(s * fw)[ok].values)))
T = pd.concat(rows); T = T[(T.date >= "2019-01-01") & (T.date <= "2026-10-31")]; T["per"] = pd.cut(T.m, [574] + [p[2] for p in PER], labels=[p[0] for p in PER]).astype(str)
T["cost"] = [cost(m, h) for m, h in zip(T.m.values, T.h.values)]


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu * C680, (mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2) if G > 2 else np.nan), G


DISC, CONF = T[T.date <= "2023-12-31"], T[T.date >= "2024-01-01"]; res = []
for (sig, per, h), g in DISC.groupby(["sig", "per", "h"]):
    c, t, G = clt(g.f, g.date); gc = CONF[(CONF.sig == sig) & (CONF.per == per) & (CONF.h == h)]; cc, tc, Gc = clt(gc.f, gc.date) if len(gc) > 50 else (np.nan, np.nan, 0)
    res.append(dict(sig=sig, per=per, h=h, cost=g.cost.iloc[0], disc_c=c, disc_t=t, disc_days=G, conf_c=cc, conf_t=tc, conf_days=Gc))
R = pd.DataFrame(res); R.to_csv("cycle21_lean_map.csv", index=False)
R["found"] = (R.disc_c.abs() >= R.cost) & (R.disc_t.abs() >= 3.0) & (R.disc_days >= 150); sgn = np.sign(R.disc_c); R["confirmed"] = R.found & (sgn * R.conf_c >= R.cost) & (sgn * R.conf_t >= 2.0)
print(f"cells {len(R)} | found on 2019-23: {int(R.found.sum())} | confirmed on 2024 - Oct 2026: {int(R.confirmed.sum())}. Cents on SPY at $680; + = follow the signal, - = fade it.")
show = R[R.disc_t.abs() >= 2.0].sort_values("disc_t", key=np.abs, ascending=False)
print("\nEvery cell with |t| >= 2 on 2019-23 (near-misses included), and what it did on 2024-26:")
for r in show.itertuples():
    print(f"  {'FOUND+CONFIRMED' if r.confirmed else 'FOUND' if r.found else '':15s} {r.sig:34s} {r.per} hold {r.h:2d} | cost {r.cost:4.1f}c | 2019-23 {r.disc_c:+6.1f}c (t {r.disc_t:+.2f}, {r.disc_days} days) | 2024-26 {r.conf_c:+6.1f}c (t {r.conf_t:+.2f}, {r.conf_days} days)")
same = (np.sign(show.disc_c) == np.sign(show.conf_c)).mean() if len(show) else float("nan")
print(f"\nOf the {len(show)} cells with |t| >= 2 on 2019-23, the 2024-26 move has the same sign in {same * 100:.0f}%; their mean 2024-26 move in the discovery direction is {(np.sign(show.disc_c) * show.conf_c).mean():+.1f}c.")
print("\nBest 2024-26 cell per period (description only, not selectable): ")
for p in [x[0] for x in PER]:
    g = R[(R.per == p) & R.conf_t.notna()]
    if len(g): b = g.loc[g.conf_t.abs().idxmax()]; print(f"  {p}: {b.sig}, hold {b.h}: 2024-26 {b.conf_c:+.1f}c (t {b.conf_t:+.2f}) | 2019-23 {b.disc_c:+.1f}c (t {b.disc_t:+.2f}) | cost {b.cost}c")
