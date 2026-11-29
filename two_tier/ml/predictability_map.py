"""PREREG_2026-11-19_predictability-map.md: SPY direction predictability at 1/15/60 min, 1 and 5 days (2018-2023 only)."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).parent; MD = Path(r"D:\0dte\market_data\hf_gemini")
DISC_END = "2021-12-31"
M0 = 570; NM = 390  # bars 09:30 .. 15:59 (bar start)


def pivot_1m(df):
    df = df.copy(); et = df.ts.dt.tz_convert("America/New_York")
    df["d"] = et.dt.strftime("%Y-%m-%d"); df["m"] = et.dt.hour * 60 + et.dt.minute
    df = df[(df.m >= M0) & (df.m < M0 + NM) & (df.d >= "2017-11-01") & (df.d <= "2023-12-31")]
    return df


s = pivot_1m(pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "high", "low", "close", "volume"]))
cnt = s.groupby("d").size(); full = sorted(cnt[cnt >= 380].index)
s = s[s.d.isin(full)]
idx = pd.Index(full); cols = np.arange(M0, M0 + NM)
C = s.pivot(index="d", columns="m", values="close").reindex(index=idx, columns=cols).ffill(axis=1)
Op = s.pivot(index="d", columns="m", values="open").reindex(index=idx, columns=cols)
V = s.pivot(index="d", columns="m", values="volume").reindex(index=idx, columns=cols).fillna(0.0)
H = s.pivot(index="d", columns="m", values="high").reindex(index=idx, columns=cols).ffill(axis=1)
L = s.pivot(index="d", columns="m", values="low").reindex(index=idx, columns=cols).ffill(axis=1)
Cn, Vn = C.to_numpy(), V.to_numpy()
TP = ((H + L + C) / 3).to_numpy()
VW = np.cumsum(TP * Vn, axis=1) / np.where(np.cumsum(Vn, axis=1) > 0, np.cumsum(Vn, axis=1), np.nan)
OPEN = Op[M0].to_numpy(); CLOSE = Cn[:, -1]; HI = H.max(axis=1).to_numpy(); LO = L.min(axis=1).to_numpy()
dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv"); DIV = dict(zip(dv.ex_date, dv.amount))
div = np.array([DIV.get(d, 0.0) for d in full])
prevC = np.r_[np.nan, CLOSE[:-1]]
GAP = (OPEN + div) / prevC - 1
RD = (CLOSE + div) / prevC - 1                        # daily close-to-close return, dividend added back

# VIX
vx = pivot_1m(pd.read_parquet(MD / "vix_1m_pre20251103.parquet", columns=["ts", "close"]))
VX = vx.pivot_table(index="d", columns="m", values="close", aggfunc="last").reindex(index=idx, columns=cols).ffill(axis=1).to_numpy()


def daily_csv(name):
    v = pd.read_csv(MD / name); v["d"] = pd.to_datetime(v.DATE).dt.strftime("%Y-%m-%d"); return v.set_index("d").CLOSE.astype(float)


VIXD, VIX9 = daily_csv("cboe_vix_daily_pre20251103.csv"), daily_csv("cboe_vix9d_daily_pre20251103.csv")
vixc = VIXD.reindex(full).to_numpy(); vix9c = VIX9.reindex(full).to_numpy(); vix_prev = np.r_[np.nan, vixc[:-1]]
sq = pd.read_csv(MD / "batch4" / "squeezemetrics_dix_gex.csv").set_index("date")
pc = pd.read_csv(MD / "batch3" / "cboe_putcall_daily.csv").set_index("date").total_pc_ratio


def prev_val(series, days):   # latest value dated strictly before each day
    sr = series.sort_index(); out = []
    for d in days:
        j = sr.index.searchsorted(d) - 1
        out.append(sr.iloc[j] if j >= 0 else np.nan)
    return np.array(out, float)


GEXp, DIXp, PCp = prev_val(sq.gex, full), prev_val(sq.dix, full), prev_val(pc, full)
TS = np.log(vix9c / vixc); TS_prev = np.r_[np.nan, TS[:-1]]
ev = pd.read_csv(MD / "us_events_2018_2024.csv")
fomc = sorted(ev[(ev.event == "FOMC_RATE") & (ev.unscheduled == 0) & (ev.time_et == "14:00")].date)
pos = {d: i for i, d in enumerate(full)}
fpos = sorted(pos[f] for f in fomc if f in pos)


def cycle_sign(i):   # +1 even FOMC-cycle week, -1 odd (week 0 = sessions -1..+3)
    st = [p - 1 for p in fpos if p - 1 <= i]
    if not st:
        return np.nan
    return 1.0 if ((i - st[-1]) // 5) % 2 == 0 else -1.0


ND = len(full); D_ = np.array(full)
lr = np.log1p(RD); RV20 = pd.Series(lr).rolling(20).std().to_numpy() * np.sqrt(252) * 100
VRP = vixc ** 2 - RV20 ** 2

rows = []   # cell rows: (cell, day, x, r)
times = list(range(600, 901, 15))
for h in (1, 15, 60):
    for t in times:
        if t + h > M0 + NM:
            continue
        P = Cn[:, t - 1 - M0]; Pf = Cn[:, t + h - 1 - M0]; r = (Pf / P - 1) * 1e4
        feats = {"I2 since open": P / OPEN - 1, "I3 overnight gap": GAP, "I4 VWAP distance": P / VW[:, t - 1 - M0] - 1,
                 "I5 VIX change": VX[:, t - 1 - M0] / vix_prev - 1, "I7 VIX9D/VIX": TS_prev, "I8 GEX": GEXp, "I9 DIX": DIXp}
        if t - h >= M0 + 1:
            past = P / Cn[:, t - h - 1 - M0] - 1; feats["I1 past same-h return"] = past
            vol_now = Vn[:, t - h - M0:t - M0].sum(1)
            base = pd.Series(vol_now).shift(1).rolling(20).mean().to_numpy()
            feats["I6 signed volume surge"] = np.sign(past) * np.log(vol_now / base)
        for k, x in feats.items():
            for i in range(ND):
                rows.append((f"{h}m {k}", D_[i], t, x[i], r[i]))
# daily
past5 = pd.Series(np.log1p(RD)).rolling(5).sum().pipe(np.expm1).to_numpy()
fwd1 = np.r_[RD[1:], np.nan] * 1e4
fwd5 = (pd.Series(np.log1p(RD)).rolling(5).sum().shift(-5).pipe(np.expm1).to_numpy()) * 1e4
IBS = (CLOSE - LO) / (HI - LO); VXCH = vixc / vix_prev - 1
cyc = np.array([cycle_sign(i + 1) if i + 1 < ND else np.nan for i in range(ND)])
for hname, fwd, past in (("D1", fwd1, RD), ("D5", fwd5, past5)):
    feats = {"J1 past same-h return": past, "J2 IBS": IBS, "J3 overnight gap": GAP, "J4 VIX change": VXCH,
             "J5 VIX9D/VIX": TS, "J6 GEX (prev day)": GEXp, "J7 DIX (prev day)": DIXp, "J8 put/call (prev day)": PCp,
             "J9 FOMC even week": cyc, "J10 VRP": VRP}
    for k, x in feats.items():
        for i in range(ND):
            rows.append((f"{hname} {k}", D_[i], 960, x[i], fwd[i]))
R = pd.DataFrame(rows, columns=["cell", "d", "t", "x", "r"]).replace([np.inf, -np.inf], np.nan).dropna()
R = R[R.d >= "2018-01-01"]
R["per"] = np.where(R.d <= DISC_END, "disc", "val")


def fit(g, daily):
    x, y = g.z.to_numpy(), g.r.to_numpy(); X = np.c_[np.ones_like(x), x]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ beta
    cl = (g.d.str[:7] if daily else g.d).to_numpy()
    S = np.zeros((2, 2))
    for c in np.unique(cl):
        m_ = cl == c; sc = X[m_].T @ e[m_]; S += np.outer(sc, sc)
    Bi = np.linalg.inv(X.T @ X); G = len(np.unique(cl)); V_ = Bi @ S @ Bi * G / (G - 1)
    return beta[1], beta[1] / np.sqrt(V_[1, 1]), float(np.mean(np.sign(x) * y))


out, works = [], []
for cell, g in R.groupby("cell", sort=False):
    daily = cell.startswith("D")
    dsc = g[g.per == "disc"]; mu, sd = dsc.x.mean(), dsc.x.std()
    if not sd > 0:
        continue
    g = g.assign(z=(g.x - mu) / sd)
    bd, td, ed = fit(g[g.per == "disc"], daily); bv, tv, ev_ = fit(g[g.per == "val"], daily)
    ok = abs(td) >= 3.2 and np.sign(bv) == np.sign(bd) and abs(tv) >= 1.5 and abs(ev_) >= 2.0
    if ok:
        works.append(cell)
    out.append(f"{cell:34s} disc n {int((g.per == 'disc').sum()):6d} b {bd:+6.2f} bp/SD t {td:+5.2f} edge {ed:+6.2f} | "
               f"val b {bv:+6.2f} t {tv:+5.2f} edge {ev_:+6.2f} {'WORKS' if ok else ''}")
out.append(f"\nWORKS: {works if works else 'none'} (of {len(out)} cells)")
# size block
out.append("\nSIZE (rank correlation with |forward return|, all 2018-2023):")
for h in ("1m", "15m", "60m"):
    g = R[R.cell == f"{h} I2 since open"].copy()
    vxl = {(d, t): VX[pos[d], t - 1 - M0] for d, t in zip(g.d, g.t)}
    gv = np.array([vxl[(d, t)] for d, t in zip(g.d, g.t)]); ab = g.r.abs().to_numpy()
    gp = g.merge(R[R.cell == f"{h} I1 past same-h return"][["d", "t", "x"]].rename(columns={"x": "past"}), on=["d", "t"], how="left")
    gx = np.array([GEXp[pos[d]] for d in g.d])
    tod = np.abs(g.t.to_numpy() - 750)   # distance from midday (U-shape)
    out.append(f"  {h}: time-of-day (distance from 12:30) {spearmanr(tod, ab)[0]:+.3f}; VIX level {spearmanr(gv, ab, nan_policy='omit')[0]:+.3f}; "
               f"|past return| {spearmanr(gp.past.abs(), gp.r.abs(), nan_policy='omit')[0]:+.3f}; GEX {spearmanr(gx, ab, nan_policy='omit')[0]:+.3f}")
rv1 = np.abs(RD); rv5 = pd.Series(RD).rolling(5).std().to_numpy(); rv22 = pd.Series(RD).rolling(22).std().to_numpy()
for hname, fwd in (("D1", fwd1), ("D5", fwd5)):
    m_ = (D_ >= "2018-01-01") & np.isfinite(fwd)
    a = np.abs(fwd[m_])
    out.append(f"  {hname}: |last day| {spearmanr(rv1[m_], a, nan_policy='omit')[0]:+.3f}; RV5 {spearmanr(rv5[m_], a, nan_policy='omit')[0]:+.3f}; "
               f"RV22 {spearmanr(rv22[m_], a, nan_policy='omit')[0]:+.3f}; VIX {spearmanr(vixc[m_], a, nan_policy='omit')[0]:+.3f}; GEX {spearmanr(GEXp[m_], a, nan_policy='omit')[0]:+.3f}")
print("\n".join(out)); (HERE / "predictability_map.log").write_text("\n".join(out) + "\n")
