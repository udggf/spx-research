"""Step 3d automatic validity check (owner 22 Nov: "do they measure what they are intended to measure? if yes auto freeze").
For each reading, the yardstick is what the reading CLAIMS to describe, over its own window, using only data up to that candle:
  price-momentum readings -> did price actually rise (fall) over the reading's own lookback when it says up (down)?
  volume readings         -> did volume actually favour up-candles (down-candles) over the window when it says so?
Grades per year 2016-2023: balanced accuracy = average of (% of 'up' calls where the yardstick was up) and (% of 'down' calls where it
was down); balance gap = |share of 'up' calls - share of windows that actually went up|.
PASS = balanced accuracy >= 65% in EVERY year AND balance gap <= 15 points in every year. Otherwise -> manual review.
python -I momentum_validity.py <spy_1m_2016_2023.parquet> <dir with momentum_states_*.csv.gz>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, DIR = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}
BARS_PER_DAY = {"15m": 26, "1h": 7, "4h": 2, "daily": 1}
out = ["STEP 3d VALIDITY CHECK - does each reading measure what it claims? (PASS = balanced accuracy >= 65% AND balance gap <= 15 pts, every year 2016-2023)", ""]
verdict = {}
for tf, ends in TF_ENDS.items():
    starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1).ravel()
    S = pd.read_csv(os.path.join(DIR, f"momentum_states_{tf}.csv.gz")); yr = YEAR[np.repeat(np.arange(D), len(ends))]
    ret = lambda n: c / np.r_[np.full(n, np.nan), c[:-n]] - 1
    upv = np.where(c > o, v, 0.0); dnv = np.where(c < o, v, 0.0)
    flow = lambda n: pd.Series(upv - dnv).rolling(n).sum().values
    day = np.repeat(np.arange(D), len(ends))
    sess = c / G["open"][:, 0][day] - 1
    n5d = 5 * BARS_PER_DAY[tf]; n50d = 50 * BARS_PER_DAY[tf]
    YARD = {"1 MA 3/10/21 aligned": ret(21), "2 MA 10 vs 30": ret(30), "3 close vs VWMA 20": ret(20), "4 VWMA 5 vs 20": ret(20),
            "5 MACD histogram": ret(9), "6 VW-MACD histogram": ret(9), "7 TTI spread": flow(26), "8 VPCI sign": flow(20),
            "9 VPCI vs signal": flow(5), "10 MFI-14 >80 / <20": ret(14), "11 session VWAP control": sess if tf != "daily" else None,
            "12 swing AVWAP control": ret(20), "13 Shannon daily stage": ret(n50d), "14 1,950-min SMA direction": ret(n5d)}
    out.append(f"==== {tf} ====")
    for name, y in YARD.items():
        if y is None:
            continue
        x = S[name].values; res = []
        for Y in sorted(set(yr)):
            m = (yr == Y) & np.isfinite(y)
            up, dn = m & (x > 0), m & (x < 0)
            if up.sum() < 20 or dn.sum() < 20:
                res.append((Y, np.nan, np.nan)); continue
            bal = 50 * ((y[up] > 0).mean() + (y[dn] < 0).mean())
            gap = abs(100 * (x[m] > 0).mean() / max((x[m] != 0).mean(), 1e-9) - 100 * (y[m] > 0).mean())
            res.append((Y, bal, gap))
        bals = [b for _, b, _ in res if np.isfinite(b)]; gaps = [g for _, _, g in res if np.isfinite(g)]
        ok = len(bals) == len(res) and min(bals) >= 65 and max(gaps) <= 15
        verdict.setdefault(name, []).append((tf, ok))
        out.append(f"  {name:28s} balanced accuracy worst year {min(bals) if bals else float('nan'):5.1f}% (avg {np.mean(bals) if bals else float('nan'):5.1f}) | "
                   f"balance gap worst {max(gaps) if gaps else float('nan'):5.1f} pts -> {'PASS' if ok else 'REVIEW'}")
out.append("\n==== SUMMARY (a reading is frozen on the timeframes where it passed) ====")
for name, lst in verdict.items():
    out.append(f"  {name:28s} " + " | ".join(f"{tf} {'PASS' if ok else 'review'}" for tf, ok in lst))
txt = "\n".join(out); print(txt)
open(os.path.join(DIR, "momentum_validity_report.txt"), "w", encoding="utf-8").write(txt)
