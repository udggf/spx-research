"""Cycle 9b: the one positive cell of cycle 9 (confluence v1, top 5%, plain 15-minute exit, no cap) - robustness BEFORE the unread half is spent.
(1) same rule on SPX 2024-01..2025-10; (2) SPY 0DTE Nov 2025 - Apr 2026: day-clustered t and a day-block time-shift null (same sides, same count).
  py -3.14 -X utf8 confluence_v9b_check.py [confirm]"""
import sys, numpy as np, pandas as pd, confluence_bench_v1 as B
P1 = pd.read_parquet("confluence_v1_preds.parquet"); EX = (None, -0.999, 15); GRID = np.arange(585, 931)
def tcl(T):
    g = T.groupby("date").ret; mu = T.ret.mean(); rs = g.apply(lambda s: (s - mu).sum()).values; G = len(rs)
    return mu / np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(T) ** 2)
def study(t0, t1, src, split, label, nulls=200):
    cand = B.picks(P1, "full", 0.05, t0, t1); T = B.run_book(cand, src, EX, max_day=10**9, stop_after_loss=False)
    print(f"\n{label}: {B.summ(T, split=split)}\n   day-clustered t {tcl(T):+.2f} | trades/day {len(T)/T.date.nunique():.1f} | by hour: " +
          ", ".join(f"{h}h {g.ret.mean():+.1f}% (n {len(g)})" for h, g in T.groupby(T.e // 60)))
    rg = np.random.default_rng(5); nm = []
    for _ in range(nulls):
        sh = {d: int(rg.integers(15, 330)) for d in cand.date.unique()}
        c2 = cand.assign(e=[585 + (e - 585 + sh[d]) % 346 for d, e in zip(cand.date, cand.e)]).sort_values(["date", "e"])
        Z = B.run_book(c2, src, EX, max_day=10**9, stop_after_loss=False); nm.append(Z.ret.mean())
    nm = np.array(nm); print(f"   time-shift null (same days, sides and bunching): mean {nm.mean():+.2f}% sd {nm.std():.2f} -> p = {(nm >= T.ret.mean()).mean():.3f} | edge over null {T.ret.mean() - nm.mean():+.2f} points")
    return T
if len(sys.argv) > 1 and sys.argv[1] == "confirm":
    T = study("2026-05-01", "2026-10-30", "spy", "2026-08-01", "CONFIRM SPY 0DTE May-Oct 2026")
    T.to_csv("confluence_v9b_confirm_trades.csv", index=False)
else:
    study("2024-01-02", "2025-10-31", "spx", "2025-01-01", "SPX 0DTE 2024-01..2025-10 (seen period)", nulls=60)
    study("2025-11-03", "2026-04-30", "spy", "2026-02-01", "SPY 0DTE Nov 2025 - Apr 2026 (cycle 9 cell)")
