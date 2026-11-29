"""Layer 6 - 5-step lift protocol on the owner's real trades (local only; prints totals only).
PREREG_2026-11-22_layer6-lift-protocol.md.  python -I layer6_protocol.py [fills.jsonl]"""
import os
import runpy
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
real = sys.stdout
sys.stdout = open(os.devnull, "w", encoding="utf-8")
sys.argv = [os.path.join(HERE, "replay_rules.py")] + sys.argv[1:]
g = runpy.run_path(os.path.join(HERE, "replay_rules.py"), run_name="lib")
sys.stdout.close(); sys.stdout = real
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
replay, P = g["replay"], g["P"]
rng = np.random.default_rng(6)
SPLIT = pd.Timestamp("2026-04-01", tz="Australia/Brisbane")


def daily(s):
    d = s.groupby(s.t.dt.tz_convert("Australia/Brisbane").dt.date).pnl.sum()
    return d


base_n, base_tot, _, _, _, _, S0 = replay()
days = sorted(daily(S0).index)


def align(s):
    return daily(s).reindex(days, fill_value=0.0).values


def cdar(x, q=0.95):
    eq = np.cumsum(x); dd = eq - np.maximum.accumulate(eq); dd = -dd
    cut = np.quantile(dd, q); return dd[dd >= cut].mean() if (dd >= cut).any() else 0.0


def ulcer(x):
    eq = np.cumsum(x); dd = eq - np.maximum.accumulate(eq); return np.sqrt(np.mean(dd ** 2))


def worst_week(x):
    return pd.Series(x).rolling(5).sum().min()


def boot(xb, xg, B=1000, mean_block=10):
    n = len(xb); p = 1 / mean_block; dm, dc = [], []
    for _ in range(B):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < p else (i + 1) % n
        idx = np.array(idx); a, b = xb[idx], xg[idx]
        dm.append(b.mean() - a.mean()); dc.append(cdar(b) - cdar(a))
    return np.percentile(dm, [2.5, 97.5]), np.percentile(dc, [2.5, 97.5])


xb = align(S0); half = np.array([pd.Timestamp(d, tz="Australia/Brisbane") < SPLIT for d in days])
pos = S0.pnl.values; r1_pos = np.corrcoef(pos[:-1], pos[1:])[0, 1]; r1_day = np.corrcoef(xb[:-1], xb[1:])[0, 1]
out = ["LAYER 6 - 5-STEP LIFT PROTOCOL ON THE OWNER'S REAL TRADES (totals only)",
       f"actual: {base_n} positions, total {base_tot:,.0f} | trading days {len(days)}",
       f"STEP 1 streaks: lag-1 correlation of position P&L {r1_pos:+.3f}, of daily P&L {r1_day:+.3f} "
       f"({'results cluster -> halting rules can help' if r1_day > 0.05 else 'little clustering -> halting rules mostly cut trades at random'})", ""]
RULES = {"E no adding": dict(E=True), "D close by end of day": dict(D=True), "F size cap 2x": dict(F=True),
         "C no SPX outside US hours": dict(C=True), "A stop after a loss": dict(A=True), "B max 2 a day": dict(B=True),
         "ALL SIX": dict(E=True, D=True, F=True, C=True, A=True, B=True)}
base_keys = set(zip(S0.t, S0.pnl.round(6)))
out.append(f"{'governor':28s} {'total P&L':>11s} {'CDaR95 Sep-Mar':>15s} {'CDaR95 Apr-Nov':>15s} {'ulcer':>8s} {'worst wk':>9s} | "
           "blocked-trade mean (Asia / US) | bootstrap 95% CI: change in mean daily P&L | change in CDaR95 | VERDICT")
out.append(f"{'actual':28s} {base_tot:11,.0f} {cdar(xb[half]):15,.0f} {cdar(xb[~half]):15,.0f} {ulcer(xb):8,.0f} {worst_week(xb):9,.0f}")
for name, kw in RULES.items():
    n, tot, _, _, _, _, S = replay(**kw); xg = align(S)
    c1, c2 = cdar(xg[half]), cdar(xg[~half])
    blk = ""
    if name[0] in "CAB":
        kept = set(S.t); bl = S0[~S0.t.isin(kept)]
        hr = bl.t.dt.tz_convert("Australia/Brisbane").dt.hour
        asia, us = bl[(hr >= 8) & (hr < 18)], bl[(hr < 8) | (hr >= 18)]
        blk = f"{bl.pnl.mean():+8,.0f} ({asia.pnl.mean() if len(asia) else float('nan'):+,.0f} / {us.pnl.mean() if len(us) else float('nan'):+,.0f}), n {len(bl)}"
    ci_m, ci_c = boot(xb, xg)
    ok = c1 < cdar(xb[half]) and c2 < cdar(xb[~half]) and ci_m[1] > 0
    out.append(f"{name:28s} {tot:11,.0f} {c1:15,.0f} {c2:15,.0f} {ulcer(xg):8,.0f} {worst_week(xg):9,.0f} | {blk:30s} | "
               f"[{ci_m[0]:+,.0f}, {ci_m[1]:+,.0f}] | [{ci_c[0]:+,.0f}, {ci_c[1]:+,.0f}] | {'ACCEPT' if ok else 'REVIEW'}")
txt = "\n".join(out); print(txt)
open(os.path.join(HERE, "layer6_protocol_report.txt"), "w", encoding="utf-8").write(txt)
