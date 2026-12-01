"""Score transformer (or any) forecasts on real quotes with the owner's 1 Dec rules: no trade cap, no stop after a loss, no forced trades
(a trade needs the forecast to clear an absolute bar), one position at a time.  py -3.14 -X utf8 confluence_v3_eval.py <preds.parquet> tune|confirm [cfg ...]
cfg = "<call col>|<put col>|<exit name>|<bar>"; default grid = quick and run forecasts at several bars."""
import sys, numpy as np, pandas as pd, confluence_bench_v1 as B
P = pd.read_parquet(sys.argv[1]); mode = sys.argv[2]; t0, t1, src = B.PERIOD[mode]; split = "2025-01-01" if mode == "tune" else "2026-05-01"
X = P[(P.date >= t0) & (P.date <= t1)]; dates = sorted(X.date.unique())
EX = {"his": (0.08, -0.11, 15), "mid": (0.15, -0.11, 30), "run": (None, -0.15, 60)}
cfgs = [c.split("|") for c in sys.argv[3:]] or [["s_cq", "s_pq", "his", b] for b in ("0", "1", "2", "3")] + [["s_cr", "s_pr", "run", b] for b in ("-2", "0", "2", "4")] + [["s_cq", "s_pq", "run", b] for b in ("1", "2")]
RB = {x: B.run_book(B.random_cands(dates), src, EX[x], max_day=10**9, stop_after_loss=False) for x in {c[2] for c in cfgs}}
print(f"{mode.upper()} {t0}..{t1} ({src} quotes, {len(dates)} days) | no trade cap, absolute forecast bar")
for x, T in RB.items(): print(f"  RANDOM exit {x:3s}                    {B.summ(T, split=split)}")
for cc, pc, x, bar in cfgs:
    c, p = X[cc].values, X[pc].values; sel = np.maximum(c, p) >= float(bar); side = np.where(c >= p, 1, -1)
    cand = pd.DataFrame(dict(date=X.date.values[sel], e=X.e.values[sel].astype(int), side=side[sel])).sort_values(["date", "e"])
    T = B.run_book(cand, src, EX[x], max_day=10**9, stop_after_loss=False)
    print(f"  {cc}/{pc} exit {x:3s} forecast>={float(bar):+.0f}  {B.summ(T, RB[x].ret.mean(), split)}")
