"""Cycle 9: does 1DTE change the picture? Same picks, same minutes, priced on SPY NEXT-day options and on same-day options, first half of the SPY year
only (2025-11-03..2026-04-30; the May-Oct half stays unread). Time exits (15 min, 60 min, to 15:55), no stops, no trade cap, one position at a time.
Books: random; confluence v1 (full, forecast in its top 5% of 2023); transformer quick forecast >= +2."""
import os, numpy as np, pandas as pd, confluence_bench_v1 as B
AN = os.path.dirname(os.path.abspath(__file__)); _orig = B.day_quotes; _c1 = {}
def dq(d, src):
    if src != "spy1": return _orig(d, src)
    if d in _c1: return _c1[d]
    _c1.clear(); f = os.path.join(AN, "claude_cache_spy1dte", f"{d}.parquet")
    _c1[d] = None if not os.path.exists(f) else {k: g.set_index("minute")[["bid", "ask"]] for k, g in pd.read_parquet(f).groupby(["right", "K"])}
    return _c1[d]
B.day_quotes = dq
t0, t1 = "2025-11-03", "2026-04-30"; P1 = pd.read_parquet("confluence_v1_preds.parquet"); P3 = pd.read_parquet("confluence_v3_preds.parquet")
dates = sorted(P1[(P1.date >= t0) & (P1.date <= t1)].date.unique())
books = {"random": B.random_cands(dates), "confluence v1 top 5%": B.picks(P1, "full", 0.05, t0, t1)}
X = P3[(P3.date >= t0) & (P3.date <= t1)]; sel = np.maximum(X.s_cq, X.s_pq) >= 2
books["transformer quick >= +2"] = pd.DataFrame(dict(date=X.date.values[sel], e=X.e.values[sel].astype(int), side=np.where(X.s_cq.values[sel] >= X.s_pq.values[sel], 1, -1))).sort_values(["date", "e"])
EX = {"15 min": (None, -0.999, 15), "60 min": (None, -0.999, 60), "to 15:55": (None, -0.999, 400)}
for src, nm in (("spy", "0DTE"), ("spy1", "1DTE")):
    print(f"\n===== {nm} (SPY, {t0}..{t1}, {len(dates)} days)")
    for xn, ex in EX.items():
        for bn, cand in books.items():
            T = B.run_book(cand, src, ex, max_day=10**9, stop_after_loss=False)
            if len(T): print(f"  {xn:9s} {bn:26s} {B.summ(T, split='2026-02-01')} | premium ${T.prem.median():.2f}")
