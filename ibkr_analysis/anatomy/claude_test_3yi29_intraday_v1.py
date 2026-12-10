"""Intraday (5m / 15m) version of 3YI29 star indicator. See PREREG_2026-11-30_3yi29-spy-buy-indicator_v1.md part 2."""
import numpy as np, pandas as pd, claude_spy0dte_quotes_v1 as Q
m = pd.read_parquet("ag_colab_chart_encoder_v1/upload_to_colab/spy_1m_clean_2016_2026.parquet")
m = m[(m.m >= 570) & (m.m < 960)]
CL = {(d, int(t)): float(c) for d, t, c in zip(m.date, m.m, m.c)}
def tstat(a, b): a, b = np.asarray(a, float), np.asarray(b, float); return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
rng = np.random.default_rng(3)
for w in (5, 15):
    B = m.assign(b=(m.m - 570) // w).groupby(["date", "b"]).agg(h=("h", "max"), l=("l", "min"), c=("c", "last"), mm=("m", "first")).reset_index()
    B["t"] = 570 + B.b * w + w          # bar close instant (minute index of the next bar start)
    c, h, l = B.c, B.h, B.l; dif = c.diff()
    ag = dif.clip(lower=0).ewm(alpha=1/14, adjust=False).mean(); al = (-dif).clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    rsi = 100 - 100 / (1 + ag / al); low_bb = c.rolling(20).mean() - 2 * c.rolling(20).std(ddof=0)
    hh, ll = h.rolling(9).max(), l.rolling(9).min(); k = d = 50.0; J = np.full(len(B), np.nan); cv, hv, lv = c.values, hh.values, ll.values
    for i in range(8, len(B)):
        rsv = 100 * (cv[i] - lv[i]) / (hv[i] - lv[i]) if hv[i] > lv[i] else 50.0
        k = (2 * k + rsv) / 3; d = (2 * d + k) / 3; J[i] = 3 * k - 2 * d
    B["stars"] = (rsi < 20).astype(int) + (J < 0).astype(int) + (l <= low_bb).astype(int)
    B["up"] = c.rolling(20).mean() > c.rolling(60).mean()
    B = B.iloc[300:].reset_index(drop=True); B = B[B.t <= 900].reset_index(drop=True)
    for H in (15, 30, 60):
        B[f"r{H}"] = [(CL.get((d_, min(t_ + H, 959) - 1), np.nan) / c_ - 1) * 100 for d_, t_, c_ in zip(B.date, B.t, B.c)]
    sig = ((B.stars >= 1) & B.up) | ((B.stars >= 2) & ~B.up); s3 = B.stars == 3
    def ep(mask):
        idx = np.where(mask)[0]; keep = []; last = -99
        for i in idx:
            if i - last > 6: keep.append(i)
            last = i
        return B.iloc[keep]
    print(f"\n===== {w}m bars: {len(B):,} bar closes, {B.date.nunique()} days")
    for nm, mask in [("BUY signal (their rule)", sig), ("3 stars", s3), ("1 star uptrend", (B.stars == 1) & B.up), (">=2 stars downtrend", (B.stars >= 2) & ~B.up)]:
        E = ep(mask.values); base = B[B.up] if nm == "1 star uptrend" else B[~B.up] if "downtrend" in nm else B
        line = f"  {nm:24s} bars {int(mask.sum()):5d} episodes {len(E):4d} |"
        for H in (15, 30, 60): line += f" +{H}m {E[f'r{H}'].mean():+.3f}% (base {base[f'r{H}'].mean():+.3f})"
        h1 = E[E.date < "2021-01-01"].r30.mean() - base[base.date < "2021-01-01"].r30.mean(); h2 = E[E.date >= "2021-01-01"].r30.mean() - base[base.date >= "2021-01-01"].r30.mean()
        print(line + f" | t30 {tstat(E.r30.dropna(), base.r30.dropna()):+.2f} | edge30 by half {h1:+.3f} / {h2:+.3f}")
    # options: their BUY-signal episodes vs a random sample of base bars, from 3 Nov 2025
    E = ep(sig.values); E = E[E.date >= "2025-11-03"]; Bs = B[B.date >= "2025-11-03"].sample(min(400, len(B[B.date >= "2025-11-03"])), random_state=1)
    def opt(F):
        out = []
        for r in F.itertuples():
            q = Q.load_day(r.date)
            if q is None: continue
            p = Q.price(q, int(r.t), min(int(r.t) + 30, 959), "C", r.c)
            if p: out.append(p["ret"])
        return np.sort(np.array(out))
    oe, ob = opt(E), opt(Bs)
    if len(oe) > 3:
        print(f"  OPTIONS (ATM 0DTE call, +30m, ask->bid): signal episodes n={len(oe)} mean {oe.mean():+.1f}% median {np.median(oe):+.1f}% win {(oe>0).mean():.0%} without best 3 {oe[:-3].mean():+.1f}%"
              f" | random base bars n={len(ob)} mean {ob.mean():+.1f}% median {np.median(ob):+.1f}% win {(ob>0).mean():.0%}")
