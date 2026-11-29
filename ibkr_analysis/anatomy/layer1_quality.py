"""Layer 1 measurement quality - PREREG_2026-11-21_layer1-measurement-quality.md.
Part A: how well each up / down / sideways measure matches what the market actually did (hindsight right answer).
Part B: how well each volatility measure predicts the size of the next hour's move.
python -I layer1_quality.py <spy 1m parquet>"""
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NM = 390
A = pd.read_parquet(sys.argv[1], columns=["d", "m", "open", "high", "low", "close", "vix_prev", "v1d_v_prev"])
A["d"] = A["d"].astype(str)
A = A[(A.d >= "2022-01-01") & (A.d <= "2023-12-31")]
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T
O, H, L, C = G["open"], G["high"], G["low"], G["close"]
VIX = A.groupby("d").vix_prev.first().loc[DAYS].values
V1D = (A.groupby("d").v1d_v_prev.first().loc[DAYS] * A.groupby("d").vix_prev.first().loc[DAYS]).values
YEAR = np.array([d[:4] for d in DAYS])
print(f"days {D} ({DAYS[0]} .. {DAYS[-1]})")

# ---------------- bars (continuous across days) ----------------
def bars(ends):
    starts = [0] + [e + 1 for e in ends[:-1]]
    h = np.stack([H[:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([L[:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    c = C[:, ends].ravel()
    return h, l, c, np.array(ends)


BARS = {"5m": bars(list(range(4, NM, 5))), "15m": bars(list(range(14, NM, 15))), "1h": bars(list(range(59, 360, 60)) + [389])}


def atr(h, l, c, n=14):
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().values


# moments: closes of 5-minute bars 10:35 .. 15:00 (j = 5k+4, k = 12..65) so the +-60 min window fits inside the day
KS = np.arange(12, 66); MJ = 5 * KS + 4; NMOM = len(MJ)


def at_moments(label_bars, tf):
    """map a per-bar label array (continuous) to (D, NMOM) using the last bar completed at or before each moment."""
    ends = BARS[tf][3]; nb = len(ends)
    k = np.searchsorted(ends, MJ, side="right") - 1
    idx = np.arange(D)[:, None] * nb + k[None, :]
    return label_bars[idx]


# ---------------- right answer (hindsight, for grading only) ----------------
P5 = C[:, 4::5]                                                     # 5-min closes, (D, 78)
N = np.stack([P5[:, k + 12] - P5[:, k - 12] for k in KS], 1)
S = np.stack([np.abs(np.diff(P5[:, k - 12:k + 13], axis=1)).sum(1) for k in KS], 1)
E = np.abs(N) / np.maximum(S, 1e-9)
typ = np.full(D, np.nan)
for i in range(20, D):
    typ[i] = np.median(np.abs(N[i - 20:i]))
big = np.abs(N) >= typ[:, None]
TRUTH = np.where((N > 0) & (E >= 0.30) & big, 1, np.where((N < 0) & (E >= 0.30) & big, -1, 0))
VALID = np.isfinite(typ)
print(f"right answer shares (valid days {VALID.sum()}): up {100 * (TRUTH[VALID] == 1).mean():.0f}% | "
      f"sideways {100 * (TRUTH[VALID] == 0).mean():.0f}% | down {100 * (TRUTH[VALID] == -1).mean():.0f}%")


# ---------------- measures (past data only) ----------------
def swing_label(h, l, c, k):
    a = atr(h, l, c); n = len(c); lab = np.zeros(n)
    d, hx, lx = 1, h[0], l[0]; SH, SL = [], []
    for b in range(n):
        if d == 1:
            hx = max(hx, h[b])
            if l[b] <= hx - k * a[b]:
                SH.append(hx); d, lx = -1, l[b]
        else:
            lx = min(lx, l[b])
            if h[b] >= lx + k * a[b]:
                SL.append(lx); d, hx = 1, h[b]
        if len(SH) >= 2 and len(SL) >= 2:
            lab[b] = 1 if (SH[-1] > SH[-2] and SL[-1] > SL[-2]) else -1 if (SH[-1] < SH[-2] and SL[-1] < SL[-2]) else 0
    return lab


def ma_label(c, f, s):
    mf, ms = pd.Series(c).rolling(f).mean().values, pd.Series(c).rolling(s).mean().values
    rise = mf > np.r_[np.nan, mf[:-1]]; fall = mf < np.r_[np.nan, mf[:-1]]
    return np.where((c > mf) & (mf > ms) & rise, 1, np.where((c < mf) & (mf < ms) & fall, -1, 0))


def adx_label(h, l, c, a_thr, n=14):
    up, dn = h - np.r_[h[0], h[:-1]], np.r_[l[0], l[:-1]] - l
    pdm, ndm = np.where((up > dn) & (up > 0), up, 0.0), np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = atr(h, l, c, n)
    pdi = 100 * pd.Series(pdm).ewm(alpha=1 / n, adjust=False).mean().values / tr
    ndi = 100 * pd.Series(ndm).ewm(alpha=1 / n, adjust=False).mean().values / tr
    dx = 100 * np.abs(pdi - ndi) / np.maximum(pdi + ndi, 1e-9)
    adx = pd.Series(dx).ewm(alpha=1 / n, adjust=False).mean().values
    return np.where((adx > a_thr) & (pdi > ndi), 1, np.where((adx > a_thr) & (ndi > pdi), -1, 0))


def er_label(c, n, e):
    net = c - np.r_[np.full(n, np.nan), c[:-n]]
    path = pd.Series(np.abs(np.diff(np.r_[c[0], c]))).rolling(n).sum().values
    er = np.abs(net) / np.maximum(path, 1e-9)
    return np.where((er >= e) & (net > 0), 1, np.where((er >= e) & (net < 0), -1, 0))


def ret_label(h, l, c, n, z):
    net = c - np.r_[np.full(n, np.nan), c[:-n]]; a = atr(h, l, c)
    return np.where(net >= z * a, 1, np.where(net <= -z * a, -1, 0))


VERS = []
for tf in ("15m", "1h"):
    h, l, c, _ = BARS[tf]
    for k in (0.5, 1.0, 1.5, 2.0):
        VERS.append(("M1 swing", f"{tf} k {k}", at_moments(swing_label(h, l, c, k), tf)))
    for f, s in ((10, 30), (20, 50)):
        VERS.append(("M2 moving avg", f"{tf} {f}/{s}", at_moments(ma_label(c, f, s), tf)))
    for a_ in (20, 25, 30):
        VERS.append(("M3 ADX", f"{tf} ADX>{a_}", at_moments(adx_label(h, l, c, a_), tf)))
h5, l5, c5, _ = BARS["5m"]
for n in (12, 24):
    for e in (0.2, 0.3, 0.4):
        VERS.append(("M4 efficiency", f"{n * 5} min ER>={e}", at_moments(er_label(c5, n, e), "5m")))
    for z in (1, 2, 3):
        VERS.append(("M5 return/ATR", f"{n * 5} min z {z}", at_moments(ret_label(h5, l5, c5, n, z), "5m")))
print(f"versions: {len(VERS)}")


def grade(lab, yr):
    rows = VALID & (YEAR == yr)
    T, Lb = TRUTH[rows], lab[rows]
    rec = {c: (Lb[T == c] == c).mean() for c in (1, 0, -1)}
    bal = np.mean(list(rec.values()))
    acc = (Lb == T).mean()
    cntc = {c: (T == c).sum() for c in (1, 0, -1)}
    w = np.vectorize(lambda c: 1 / (3 * cntc[c]))(T)
    share = {c: (Lb == c).mean() for c in (1, 0, -1)}
    base = np.vectorize(lambda c: share[c])(T)
    dday = ((w * ((Lb == T) - base)).sum(axis=1))
    z = dday.sum() / (dday.std(ddof=1) * np.sqrt(len(dday)))
    opp = 0.5 * ((Lb[T == 1] == -1).mean() + (Lb[T == -1] == 1).mean())
    delays = []
    for i in range(T.shape[0]):
        for j in range(1, NMOM):
            if T[i, j] != T[i, j - 1] and T[i, j] != 0:
                hit = np.where(Lb[i, j:] == T[i, j])[0]
                delays.append(5 * hit[0] if len(hit) and hit[0] <= 24 else 120)
    sw_l = (np.diff(Lb, axis=1) != 0).sum(1).mean(); sw_t = (np.diff(T, axis=1) != 0).sum(1).mean()
    return dict(bal=100 * bal, acc=100 * acc, up=100 * rec[1], side=100 * rec[0], dn=100 * rec[-1], z=z, opp=100 * opp,
                delay=np.median(delays), swl=sw_l, swt=sw_t, shares=share)


def fmt(g):
    return (f"balanced {g['bal']:5.1f}% (z vs 33% {g['z']:+5.1f}) | plain {g['acc']:5.1f}% | up {g['up']:4.1f}% side {g['side']:4.1f}% "
            f"down {g['dn']:4.1f}% | opposite errors {g['opp']:4.1f}% | delay {g['delay']:5.0f} min | switches/day {g['swl']:4.1f} "
            f"(right answer {g['swt']:4.1f}) | says up/side/down {100 * g['shares'][1]:.0f}/{100 * g['shares'][0]:.0f}/{100 * g['shares'][-1]:.0f}%")


print("\n================ PART A - up / down / sideways: graded against what actually happened ================")
print("(balanced = average of: % of real up moments called up, % real sideways called sideways, % real down called down;"
      " guessing scores 33%)")
res = []
for fam, name, lab in VERS:
    g22 = grade(lab, "2022"); res.append((fam, name, lab, g22))
for fam in sorted({r[0] for r in res}):
    print(f"\n{fam} - 2022 (choosing year):")
    for f_, name, _, g in sorted([r for r in res if r[0] == fam], key=lambda r: -r[3]["bal"]):
        print(f"  {name:22s} {fmt(g)}")
print("\nBEST VERSION OF EACH FAMILY: 2022 (chosen) -> 2023 (confirmation, looked at once)")
best_all = None
for fam in sorted({r[0] for r in res}):
    f_, name, lab, g22 = max([r for r in res if r[0] == fam], key=lambda r: r[3]["bal"])
    g23 = grade(lab, "2023")
    print(f"  {fam:14s} {name:20s}\n      2022: {fmt(g22)}\n      2023: {fmt(g23)}")
    if best_all is None or g22["bal"] > best_all[2]["bal"]:
        best_all = (fam, name, g22, g23)
fam, name, g22, g23 = best_all
ok = (g23["bal"] - 100 / 3 >= 5) and (g23["z"] >= 2)
print(f"\nOVERALL BEST on 2022: {fam} {name}. 2023: balanced {g23['bal']:.1f}% (+{g23['bal'] - 100 / 3:.1f} pts over guessing, z {g23['z']:+.1f})"
      f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'} (needs >= 5 pts and z >= 2)")

# ================= PART B - volatility =================
print("\n================ PART B - volatility: predicted vs actual size of the next 60-minute move ================")
KB = np.arange(5, 66); JB = 5 * KB + 4                               # 10:00 .. 15:00
ACT = np.stack([np.abs(C[:, j + 60] / C[:, j] - 1) * 1e4 for j in JB], 1)
f60 = np.sqrt(60 / 390) / np.sqrt(252) * 1e4
PRED = {}
PRED["V1 prior-day VIX"] = np.repeat((VIX / 100 * f60)[:, None], len(JB), 1)
PRED["V2 prior-day VIX1D (2023 only)"] = np.repeat((V1D / 100 * f60)[:, None], len(JB), 1)
h1, l1, c1, e1 = BARS["1h"]
atr1 = atr(h1, l1, c1) / c1 * 1e4
k1 = np.searchsorted(e1, JB, side="right") - 1
idx1 = np.arange(D)[:, None] * len(e1) + k1[None, :]
PRED["V3 ATR(14) 1-hour"] = atr1[idx1]
lr = np.diff(np.log(np.c_[O[:, :1], C]), axis=1)
rv60 = np.stack([np.sqrt((lr[:, max(0, j - 59):j + 1] ** 2).sum(1) * 60 / min(60, j + 1)) * 1e4 for j in JB], 1)
PRED["V4 last 60 min realized"] = rv60
r5 = np.diff(np.log(C[:, 4::5]), axis=1); rvd = (r5 ** 2).sum(1)
har = np.full(D, np.nan)
X = np.array([[1, rvd[t - 1], rvd[t - 5:t].mean(), rvd[t - 22:t].mean()] if t >= 22 else [np.nan] * 4 for t in range(D)])
fit = (YEAR == "2022") & np.isfinite(X).all(1)
beta = np.linalg.lstsq(X[fit], rvd[fit], rcond=None)[0]
har = np.where(np.isfinite(X).all(1), X @ beta, np.nan)
PRED["V5 HAR (fit on 2022)"] = np.repeat((np.sqrt(np.maximum(har, 1e-12) * 60 / 390) * 1e4)[:, None], len(JB), 1)
y22 = YEAR == "2022"
prof = np.nanmean(ACT[y22], axis=0) / np.nanmean(ACT[y22])
for k_ in ("V1 prior-day VIX", "V3 ATR(14) 1-hour", "V4 last 60 min realized", "V5 HAR (fit on 2022)"):
    PRED[k_ + " x time of day"] = PRED[k_] * prof[None, :]
print("  time-of-day profile (2022): " + " ".join(f"{9 + (j + 31) // 60}:{(j + 31) % 60:02d} {p:.2f}" for j, p in zip(JB[::6], prof[::6])))


def vgrade(p, yr, scale=None):
    rows = (YEAR == yr) & np.isfinite(p).all(1) & np.isfinite(ACT).all(1)
    if rows.sum() < 20:
        return None
    x, y = p[rows].ravel(), ACT[rows].ravel()
    r = np.corrcoef(x, y)[0, 1]; rs = pd.Series(x).rank().corr(pd.Series(y).rank())
    rd = np.corrcoef(p[rows].mean(1), ACT[rows].mean(1))[0, 1]
    s = scale if scale is not None else np.median(y) / np.median(x)
    return dict(r=r, rs=rs, rd=rd, mae=np.median(np.abs(y - s * x)), calib=y.mean() / (s * x).mean(), s=s, n=int(rows.sum()))


print("  grades: corr = moment-level correlation predicted vs actual (MAIN) | rank corr | day corr = daily averages |"
      " typical error bp (scale fitted on 2022) | actual / predicted (1.00 = right size)")
vres = []
for k_, p in PRED.items():
    g22 = vgrade(p, "2022"); g23 = vgrade(p, "2023", g22["s"] if g22 else None)
    vres.append((k_, g22, g23))
for k_, g22, g23 in sorted(vres, key=lambda r: -(r[1]["r"] if r[1] else -9)):
    a = (f"2022 corr {g22['r']:.3f} rank {g22['rs']:.3f} day {g22['rd']:.3f} err {g22['mae']:5.1f}" if g22 else "2022 n/a" + " " * 47)
    b = (f"2023 corr {g23['r']:.3f} rank {g23['rs']:.3f} day {g23['rd']:.3f} err {g23['mae']:5.1f} size {g23['calib']:.2f}" if g23 else "")
    print(f"  {k_:38s} | {a} || {b}")
best = max([r for r in vres if r[1]], key=lambda r: r[1]["r"])
print(f"\nCHOSEN on 2022: {best[0]} (corr {best[1]['r']:.3f}); 2023 corr {best[2]['r']:.3f}; rank among all on 2023: "
      f"{1 + sum(1 for r in vres if r[2] and r[2]['r'] > best[2]['r'])} of {sum(1 for r in vres if r[2])}")

# ================= EXTRA (added AFTER seeing the results above; not used to choose) =================
# The right answer spans t-60..t+60, so a measure that reads the past hour gets half of it for free.
# Split the right answer into the PAST hour (t-60..t, what the measure already saw) and the NEXT hour (t..t+60).
print("\n================ EXTRA (added after seeing results): past hour vs NEXT hour right answers ================")


def truth_window(a, b):
    Nw = np.stack([P5[:, k + b] - P5[:, k + a] for k in KS], 1)
    Sw = np.stack([np.abs(np.diff(P5[:, k + a:k + b + 1], axis=1)).sum(1) for k in KS], 1)
    Ew = np.abs(Nw) / np.maximum(Sw, 1e-9)
    tp = np.full(D, np.nan)
    for i in range(20, D):
        tp[i] = np.median(np.abs(Nw[i - 20:i]))
    bg = np.abs(Nw) >= tp[:, None]
    return np.where((Nw > 0) & (Ew >= 0.30) & bg, 1, np.where((Nw < 0) & (Ew >= 0.30) & bg, -1, 0))


T_PAST, T_NEXT = truth_window(-12, 0), truth_window(0, 12)


def bal_vs(lab, T, yr):
    rows = VALID & (YEAR == yr); t, l_ = T[rows], lab[rows]
    rec = [(l_[t == c] == c).mean() for c in (1, 0, -1)]
    opp = 0.5 * ((l_[t == 1] == -1).mean() + (l_[t == -1] == 1).mean())
    same = 0.5 * ((l_[t == 1] == 1).mean() + (l_[t == -1] == -1).mean())
    return 100 * np.mean(rec), 100 * same, 100 * opp


print("  balanced accuracy (guessing = 33%) | 'trend caught' = % of real up/down moments labelled the same way | opposite = labelled the wrong way")
for fam in sorted({r[0] for r in res}):
    f_, name, lab, _ = max([r for r in res if r[0] == fam], key=lambda r: r[3]["bal"])
    for yr in ("2022", "2023"):
        bp, sp, op = bal_vs(lab, T_PAST, yr); bn, sn, on = bal_vs(lab, T_NEXT, yr)
        print(f"  {fam:14s} {name:20s} {yr}: PAST hour balanced {bp:5.1f}% caught {sp:4.1f}% opposite {op:4.1f}% || "
              f"NEXT hour balanced {bn:5.1f}% caught {sn:4.1f}% opposite {on:4.1f}%")
rows = VALID
print(f"  right-answer shares NEXT hour: up {100 * (T_NEXT[rows] == 1).mean():.0f}% sideways {100 * (T_NEXT[rows] == 0).mean():.0f}% down {100 * (T_NEXT[rows] == -1).mean():.0f}%")
pers = T_PAST
for yr in ("2022", "2023"):
    bn, sn, on = bal_vs(pers, T_NEXT, yr)
    print(f"  REFERENCE: 'next hour = same as the past hour' (perfect knowledge of the past hour) {yr}: NEXT balanced {bn:5.1f}% caught {sn:4.1f}% opposite {on:4.1f}%")
