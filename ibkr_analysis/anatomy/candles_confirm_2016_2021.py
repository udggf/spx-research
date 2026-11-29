"""Layer 3 step 3b - independent check of 'wide candle on HIGH volume continues more than on NORMAL volume', SPY 2016-2021.
PREREG_2026-11-21_layer3b-confirm-2016-2021.md. Same definitions as candles_measure.py (V@1.3 vs WN@1.3, K = 3).
python -I candles_confirm_2016_2021.py <spy_1m_2016_2021.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389]}
print(f"days {D}: {DAYS[0]} .. {DAYS[-1]}")


def slot_median(x):
    out = np.full(x.shape, np.nan)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def comp(a, b):
    ga, gb = a.groupby("day").hit.mean(), b.groupby("day").hit.mean()
    diff = 100 * (a.hit.mean() - b.hit.mean())
    se = np.sqrt(ga.var(ddof=1) / len(ga) + gb.var(ddof=1) / len(gb)) * 100
    return diff, diff / se, len(a), len(b)


lines = ["STEP 3b INDEPENDENT CHECK - SPY 2016-2021: wide candle (>= 1.3x typical body) continuation over the next 3 bars,",
         "HIGH volume (>= 1.5x) minus NORMAL volume (0.7x-1.5x). Pass: pooled >= +3 pts with t >= 2.4 AND positive in >= 4 of 6 years.", ""]
for tf, ends in TF_ENDS.items():
    starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts]; c = G["close"][:, ends]
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    rvol = v / slot_median(v); B = np.abs(c - o); bR = B / slot_median(B); cdir = np.sign(c - o)
    cf = c.ravel(); dayf = np.repeat(np.arange(D), nb)
    f = np.full(cf.shape, np.nan); f[:-3] = cf[3:] / cf[:-3] - 1
    if tf == "15m":
        f[:-3][dayf[3:] != dayf[:-3]] = np.nan
    f = f.reshape(c.shape)
    ok = np.isfinite(rvol) & np.isfinite(bR) & (cdir != 0) & np.isfinite(f) & (bR >= 1.3)
    V = ok & (rvol >= 1.5); WN = ok & (rvol > 0.7) & (rvol < 1.5)

    def frame(m, years):
        ii, kk = np.where(m & np.isin(YEAR, years)[:, None])
        x = f[ii, kk] * cdir[ii, kk]
        return pd.DataFrame({"day": ii, "hit": np.where(x > 0, 1.0, np.where(x == 0, 0.5, 0.0))})
    lines.append(f"==== {tf} ====")
    pos = 0
    for y in ("2016", "2017", "2018", "2019", "2020", "2021"):
        a, b = frame(V, [y]), frame(WN, [y]); d_, t_, na, nb_ = comp(a, b); pos += d_ > 0
        lines.append(f"  {y}: high vol {na:4d} cases {100 * a.hit.mean():5.1f}% | normal vol {nb_:5d} cases {100 * b.hit.mean():5.1f}% | diff {d_:+5.1f} pts (t {t_:+4.1f})")
    allY = [str(y) for y in range(2016, 2022)]
    a, b = frame(V, allY), frame(WN, allY); d_, t_, na, nb_ = comp(a, b)
    ok_ = d_ >= 3 and t_ >= 2.4 and pos >= 4
    lines.append(f"  POOLED 2016-2021: high vol {na} cases {100 * a.hit.mean():.1f}% | normal vol {nb_} cases {100 * b.hit.mean():.1f}% | "
                 f"diff {d_:+.1f} pts (t {t_:+.2f}) | positive in {pos} of 6 years -> {'PASS' if ok_ else 'FAIL'}")
    lines.append("")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer3b_confirm_2016_2021_report.txt"), "w", encoding="utf-8").write(txt)
