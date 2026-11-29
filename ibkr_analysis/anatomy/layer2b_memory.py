"""Layer 2b - level memory (Chung & Bellotti 2021 method) on SPY 1-minute closes, design years. See the spec section.
python -I layer2b_memory.py <spy 1m parquet>"""
import math
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
A = pd.read_parquet(sys.argv[1], columns=["d", "m", "close", "vix_prev"]); A["d"] = A["d"].astype(str)
A = A[A.d <= "2023-12-29"]
DAYS = np.array(sorted(A.d.unique())); D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
C = np.full((D, 390), np.nan); C[A.d.map(di).values, A.m.values - 570] = A.close.values
C = pd.DataFrame(C.T).ffill().bfill().values.T
VIX = A.groupby("d").vix_prev.first().loc[DAYS].values
absd = np.nanmean(np.abs(np.diff(C, axis=1)), axis=1)                    # per-day mean |1-min change| ($)
GAM = pd.Series(absd).rolling(20, min_periods=5).mean().shift(1).values    # trailing 20 days, no look-ahead
XBP = np.array([0.5 * (12 if v < 15 else 20 if v < 20 else 25 if v < 25 else 37) for v in VIX])
rng = np.random.default_rng(3)


def shuffled():
    S = np.empty_like(C)
    for i in range(D):
        r = np.diff(C[i]); rng.shuffle(r); S[i] = C[i, 0] + np.r_[0, np.cumsum(r)]
    return S


def events(P, W, k):
    """returns list of (day, year, side, b_prev, bounced, trade_ok) for every band entry; side +1 support, -1 resistance"""
    x = P.ravel(); day = np.repeat(np.arange(D), 390); minute = np.tile(np.arange(390), D)
    out = []
    for side in (1, -1):
        roll = pd.Series(x).rolling(W, min_periods=W).min().values if side == 1 else pd.Series(x).rolling(W, min_periods=W).max().values
        lvl, bprev, inside, entry_t = np.nan, 0, False, -1
        for t in range(W, len(x)):
            g = k * GAM[day[t]] if np.isfinite(GAM[day[t]]) else np.nan
            if not np.isfinite(g):
                continue
            if not inside:
                new = roll[t - 1]                                  # level from the window BEFORE this minute
                if not np.isfinite(lvl) or new != lvl:
                    lvl, bprev = new, 0                            # a new level (old one left the window)
                if side * (x[t] - lvl) <= g and side * (x[t - 1] - lvl) > g:      # entered the band from the outside
                    inside, entry_t = True, t
            else:
                d_ = side * (x[t] - lvl)
                if d_ > g or d_ < -g:
                    bounced = d_ > g
                    # trading measure from the entry: X bp away (approach side) before X bp through, within 60 min, same day
                    e = entry_t; seg = side * (x[e + 1:min(e + 61, (day[e] + 1) * 390)] / lvl - 1) * 1e4; X = XBP[day[e]]
                    a, b = np.where(seg >= X)[0], np.where(seg <= -X)[0]
                    ok = (a[0] if len(a) else 9999) < (b[0] if len(b) else 9999)
                    out.append((day[e], DAYS[day[e]][:4], side, bprev, float(bounced), float(ok)))
                    inside = False
                    if bounced:
                        bprev += 1
                    else:
                        lvl, bprev = np.nan, 0                     # broken
    return pd.DataFrame(out, columns=["day", "year", "side", "bprev", "bounce", "trade_ok"])


def table(ev, sh, year):
    rows = []
    for b in (0, 1, 2, 3, 4):
        f = (lambda e: e[(e.year == year) & ((e.bprev >= 4) if b == 4 else (e.bprev == b))])
        a, s = f(ev), f(sh)
        rows.append((b, len(a), a.bounce.mean(), s.bounce.mean(), a.trade_ok.mean(), s.trade_ok.mean()))
    return rows


def ztest(a, s):
    p1, n1, p2, n2 = a.mean(), len(a), s.mean(), len(s)
    p = (a.sum() + s.sum()) / (n1 + n2)
    return (p1 - p2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2) + 1e-12)


SH = shuffled()
res = {}
for W in (60, 120, 240):
    for k in (1, 2, 3):
        ev, sh = events(C, W, k), events(SH, W, k)
        res[(W, k)] = (ev, sh)
        a22, s22 = ev[(ev.year == "2022") & (ev.bprev >= 2)], sh[(sh.year == "2022") & (sh.bprev >= 2)]
        print(f"W {W:3d} min, band k {k}: events 2022 {int((ev.year == '2022').sum()):6d} | 2022 b_prev>=2: actual {a22.bounce.mean():.3f} vs shuffled "
              f"{s22.bounce.mean():.3f} (diff {a22.bounce.mean() - s22.bounce.mean():+.3f}, z {ztest(a22.bounce, s22.bounce):+.1f})", flush=True)
best = max(res, key=lambda key: (lambda ev, sh: ev[(ev.year == "2022") & (ev.bprev >= 2)].bounce.mean() - sh[(sh.year == "2022") & (sh.bprev >= 2)].bounce.mean())(*res[key]))
ev, sh = res[best]
print(f"\nCHOSEN on 2022: window {best[0]} min, band k {best[1]}")
for y in ("2022", "2023"):
    print(f"  {y}: b_prev | events | bounce actual | bounce shuffled | trade measure actual | trade measure shuffled")
    for b, n, pa, ps, ta, ts in table(ev, sh, y):
        print(f"      {('4+' if b == 4 else b):>4} | {n:6d} | {pa:.3f} | {ps:.3f} | {ta:.3f} | {ts:.3f}")
a23, s23 = ev[(ev.year == "2023") & (ev.bprev >= 2)], sh[(sh.year == "2023") & (sh.bprev >= 2)]
z = ztest(a23.bounce, s23.bounce); d = a23.bounce.mean() - s23.bounce.mean()
print(f"CONFIRMATION 2023 (b_prev >= 2): actual {a23.bounce.mean():.3f} vs shuffled {s23.bounce.mean():.3f}, diff {d:+.3f}, z {z:+.1f} -> "
      f"{'CONFIRMED' if (d > 0 and z >= 2) else 'NOT CONFIRMED'}")
zt = ztest(a23.trade_ok, s23.trade_ok)
print(f"  trade measure 2023 (b_prev >= 2): actual {a23.trade_ok.mean():.3f} vs shuffled {s23.trade_ok.mean():.3f} (z {zt:+.1f})")
