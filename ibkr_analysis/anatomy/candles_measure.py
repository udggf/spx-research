"""Layer 3 step 3b - measure what happens after each candle + volume label. PREREG_2026-11-21_layer3b-candle-volume.md.
Thresholds from the owner's dashboard candlestick agent (analyze_ohlcv.py DEFAULT_CONFIG).
python -I candles_measure.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
A = A[A.d <= "2023-12-31"]
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}
TH = dict(long=1.30, small=0.60, shadow=2.0, tiny=0.10, doji=0.10, vhi=1.5, vlo=0.7)   # dashboard DEFAULT_CONFIG + step 3a


def slot_median(x):
    out = np.full(x.shape, np.nan)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def layer1_state(h, l, c, N):
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            (Hs if piv[j][1] == "H" else Ls).append(piv[j][2]); j += 1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return st


def run_tf(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts]; c = G["close"][:, ends]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    rvol = v / slot_median(v); B = np.abs(c - o); R = h - l; bR = B / slot_median(B)
    Rs = np.where(R > 0, R, np.nan)
    up_w, dn_w = h - np.maximum(o, c), np.minimum(o, c) - l
    st = layer1_state(h.ravel(), l.ravel(), c.ravel(), N_OF[tf]).reshape(c.shape); trend = np.sign(st)
    cdir = np.sign(c - o)
    ok = np.isfinite(rvol) & np.isfinite(bR) & (R > 0)
    hiv, lov = rvol >= TH["vhi"], rvol <= TH["vlo"]; nov = ~hiv & ~lov
    # forward moves on the flattened series, same day only for intraday
    cf = c.ravel(); dayf = np.repeat(np.arange(D), nb)
    FWD = {}
    for K in (1, 3, 6):
        f = np.full(cf.shape, np.nan); f[:-K] = cf[K:] / cf[:-K] - 1
        if tf in ("1m", "15m"):
            f[:-K][dayf[K:] != dayf[:-K]] = np.nan
        f[-K:] = np.nan
        FWD[K] = f.reshape(c.shape)
    doji = (B <= TH["doji"] * Rs)
    ham = (dn_w >= TH["shadow"] * B) & (up_w <= TH["tiny"] * Rs) & ~doji
    star = (up_w >= TH["shadow"] * B) & (dn_w <= TH["tiny"] * Rs) & ~doji
    crabel_doji = B <= 0.20 * Rs
    ll_doji = (B <= 0.12 * Rs) & (up_w >= 0.35 * Rs) & (dn_w >= 0.35 * Rs)
    clv = (c - l) / Rs
    mfi = (R / slot_median(R)) / rvol
    dm = np.r_[np.nan, np.diff(mfi.ravel())].reshape(c.shape); dv = np.r_[np.nan, np.diff(rvol.ravel())].reshape(c.shape)
    green, squat = (dv > 0) & (dm > 0), (dv > 0) & (dm < 0)
    # hanging man confirmed: next bar (same day for intraday) closes below the HM body; measure from that bar
    hm = ham & (trend > 0)
    nxt_c = np.r_[cf[1:], np.nan].reshape(c.shape)
    same_next = np.r_[dayf[1:] == dayf[:-1], False].reshape(c.shape) if tf in ("1m", "15m") else np.ones(c.shape, bool)
    hm_conf = hm & same_next & (nxt_c < np.minimum(o, c))
    L = {}   # name -> (mask, expected direction array, start offset)
    one = np.ones(c.shape)
    for cut in (1.0, 1.3, 1.6, 2.0):
        wide = bR >= cut
        L[f"V@{cut}"] = (ok & wide & hiv & (cdir != 0), cdir, 0)
        L[f"WN@{cut}"] = (ok & wide & nov & (cdir != 0), cdir, 0)
        L[f"F@{cut}"] = (ok & wide & lov & (cdir != 0), cdir, 0)      # measured as CONTINUATION, book expects LESS
    narrow = bR <= TH["small"]
    L["A (narrow+high vol)"] = (ok & narrow & hiv & (trend != 0), -trend, 0)
    L["QN (narrow+normal vol)"] = (ok & narrow & nov & (trend != 0), -trend, 0)
    for nm_, m_, d_ in (("hammer", ham & (trend < 0), one), ("shooting star", star & (trend > 0), -one),
                        ("hanging man (unconfirmed)", hm, -one), ("doji at top", doji & (trend > 0), -one),
                        ("doji at bottom", doji & (trend < 0), one), ("Crabel doji at top", crabel_doji & (trend > 0), -one),
                        ("Crabel doji at bottom", crabel_doji & (trend < 0), one), ("long-legged doji at top", ll_doji & (trend > 0), -one),
                        ("long-legged doji at bottom", ll_doji & (trend < 0), one)):
        L[nm_ + " | high vol"] = (ok & m_ & hiv, d_, 0)
        L[nm_ + " | normal/low vol"] = (ok & m_ & ~hiv, d_, 0)
    L["hanging man CONFIRMED | high vol"] = (ok & hm_conf & hiv, -one, 1)
    L["hanging man CONFIRMED | normal/low vol"] = (ok & hm_conf & ~hiv, -one, 1)
    L["strong close + high vol"] = (ok & (clv >= 0.8) & hiv, one, 0)
    L["strong close + normal vol"] = (ok & (clv >= 0.8) & nov, one, 0)
    L["weak close + high vol"] = (ok & (clv <= 0.2) & hiv, -one, 0)
    L["weak close + normal vol"] = (ok & (clv <= 0.2) & nov, -one, 0)
    L["Williams green"] = (ok & green & (cdir != 0), cdir, 0)
    L["Williams squat"] = (ok & squat & (cdir != 0), cdir, 0)
    rows = {}
    for name, (m_, d_, off) in L.items():
        for y in ("2022", "2023"):
            mm = m_ & (YEAR == y)[:, None]
            ii, kk = np.where(mm)
            if off:
                flat = ii * nb + kk + off; ii2, kk2 = flat // nb, flat % nb
            else:
                ii2, kk2 = ii, kk
            for K in (1, 3, 6):
                f = FWD[K][ii2, kk2]; dd = d_[ii, kk]; good = np.isfinite(f)
                hit = np.where(f[good] * dd[good] > 0, 1.0, np.where(f[good] == 0, 0.5, 0.0))
                mv = f[good] * dd[good] * 1e4
                rows[(name, y, K)] = pd.DataFrame({"day": ii[good], "hit": hit, "mv": mv})
    return rows


def summ(df):
    if len(df) == 0:
        return dict(n=0, pct=np.nan, mv=np.nan, t=np.nan, days=0)
    g = df.groupby("day").hit.mean() - 0.5
    t = g.mean() / (g.std(ddof=1) + 1e-12) * np.sqrt(len(g)) if len(g) > 2 else np.nan
    return dict(n=len(df), pct=100 * df.hit.mean(), mv=df.mv.mean(), t=t, days=len(g))


def comp(a, b):
    """day-level Welch t of % right, a minus b"""
    if len(a) < 30 or len(b) < 30:
        return np.nan, np.nan
    ga, gb = a.groupby("day").hit.mean(), b.groupby("day").hit.mean()
    diff = 100 * (a.hit.mean() - b.hit.mean())
    se = np.sqrt(ga.var(ddof=1) / len(ga) + gb.var(ddof=1) / len(gb)) * 100
    return diff, diff / se if se > 0 else np.nan


out = ["STEP 3b - WHAT HAPPENS AFTER EACH CANDLE + VOLUME LABEL (SPY 2022 / 2023)",
       "% right = price moved the way the book expects over the next K bars (same day intraday); 50% = coin flip;",
       "move = average move in the expected direction (bp); t = day-level t vs 50%. Verdict horizon K = 3.", ""]
VER = []
for tf in TF_ENDS:
    print(f"running {tf} ...", flush=True)
    R = run_tf(tf)
    out.append(f"\n==================== {tf} ====================")
    names = sorted({k[0] for k in R}, key=lambda s: list(dict.fromkeys(k[0] for k in R)).index(s))
    out.append(f"  {'label':42s} | {'2022: n   %right(K1/K3/K6)    move3  t3':45s} || 2023: n   %right(K1/K3/K6)    move3  t3")
    for name in names:
        if "@" in name and not name.endswith("@1.3"):
            continue
        cells = []
        for y in ("2022", "2023"):
            s = {K: summ(R[(name, y, K)]) for K in (1, 3, 6)}
            if s[3]["n"] < 30:
                cells.append(f"{s[3]['n']:6d}  too few" + " " * 30); continue
            cells.append(f"{s[3]['n']:6d}  {s[1]['pct']:4.1f}/{s[3]['pct']:4.1f}/{s[6]['pct']:4.1f}  {s[3]['mv']:+6.2f} {s[3]['t']:+5.1f}")
        out.append(f"  {name:42s} | {cells[0]:45s} || {cells[1]}")
    out.append("  -- the volume comparisons (K = 3; difference in % right, day-level t) --")
    pairs = [("V@1.3", "WN@1.3", "wide candle: HIGH vs NORMAL volume (book: high continues more)", +1),
             ("F@1.3", "WN@1.3", "wide candle: LOW vs NORMAL volume (book: low continues LESS)", -1),
             ("A (narrow+high vol)", "QN (narrow+normal vol)", "narrow candle in a trend: HIGH vs NORMAL volume (book: high turns more)", +1)]
    for base in ("hammer", "shooting star", "hanging man (unconfirmed)", "hanging man CONFIRMED", "doji at top", "doji at bottom",
                 "Crabel doji at top", "Crabel doji at bottom", "long-legged doji at top", "long-legged doji at bottom"):
        pairs.append((base + " | high vol", base + " | normal/low vol", f"{base}: HIGH vs normal/low volume (book: high = stronger)", +1))
    pairs += [("strong close + high vol", "strong close + normal vol", "close near high: HIGH vs NORMAL volume", +1),
              ("weak close + high vol", "weak close + normal vol", "close near low: HIGH vs NORMAL volume", +1)]
    for a, b, desc, sgn in pairs:
        res = [comp(R[(a, y, 3)], R[(b, y, 3)]) for y in ("2022", "2023")]
        ok = all(np.isfinite(d_) and sgn * d_ >= 3 and sgn * t_ >= 2 for d_, t_ in res)
        txt = " | ".join(f"{y}: {d_:+5.1f} pts (t {t_:+4.1f})" if np.isfinite(d_) else f"{y}: too few" for y, (d_, t_) in zip(("2022", "2023"), res))
        out.append(f"  {desc:88s} {txt}  -> {'MATCHES BOOK' if ok else 'no consistent effect'}")
        VER.append((tf, desc, ok))
    out.append("  -- how wide is wide: wide-candle continuation, HIGH minus NORMAL volume, by size cutoff (K = 3) --")
    best = None
    for cut in (1.0, 1.3, 1.6, 2.0):
        r22 = comp(R[(f"V@{cut}", "2022", 3)], R[(f"WN@{cut}", "2022", 3)]); r23 = comp(R[(f"V@{cut}", "2023", 3)], R[(f"WN@{cut}", "2023", 3)])
        n22 = len(R[(f"V@{cut}", "2022", 3)])
        out.append(f"     wide >= {cut:.1f}x typical: V cases 2022 {n22:6d} | 2022 {r22[0]:+5.1f} pts (t {r22[1]:+4.1f}) | 2023 {r23[0]:+5.1f} pts (t {r23[1]:+4.1f})")
        if np.isfinite(r22[0]) and (best is None or r22[0] > best[1]):
            best = (cut, r22[0], r23)
    if best:
        out.append(f"     chosen on 2022: {best[0]:.1f}x ({best[1]:+.1f} pts) -> 2023 {best[2][0]:+.1f} pts (t {best[2][1]:+.1f})")
out.append("\n==================== SUMMARY: which book claims about volume held in BOTH years (K = 3) ====================")
for tf, desc, ok in VER:
    if ok:
        out.append(f"  MATCHES BOOK  {tf:6s} {desc}")
if not any(ok for _, _, ok in VER):
    out.append("  none")
txt = "\n".join(out); print(txt)
open(os.path.join(OUT, "layer3b_candle_volume_report.txt"), "w", encoding="utf-8").write(txt)
