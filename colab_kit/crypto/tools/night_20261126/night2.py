"""N5 / N6 of PREREG_2026-11-26_perp-night_v1.md. Reuses night.py."""
import numpy as np, pandas as pd
import sys, os; sys.path.insert(0, os.path.expanduser("~/cdip")); import night as N
BD, FD = N.load_D(); BC, FC = N.load_C(0.0003)
CORE4 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]; CC = ["BTCUSDT", "ETHUSDT", "XRPUSDT"]
print("=== N6: 4H delay on C ===", flush=True)
N.bars, N.fund, N.GATE = BC, FC, 0.0
d0 = N.backtest(CC, fee_bps=10.0); d1 = N.backtest(CC, fee_bps=10.0, delay=1)
print("   C no delay:", N.fmt(N.st(N.daily(d0)))); print("   C +4H delay:", N.fmt(N.st(N.daily(d1))), flush=True)
print("\n=== N5: leverage k, block bootstrap of one-year paths ===", flush=True)
def boot(r, n=5000, L=365, blk=30, seed=11):
    v = r.values; rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        idx = []
        while len(idx) < L:
            s = rng.integers(0, len(v)); idx += [(s + i) % len(v) for i in range(blk)]
        p = np.cumprod(1 + v[idx[:L]]); dd = (p / np.maximum.accumulate(p) - 1).min(); out.append((p[-1], dd))
    a = np.array(out); return np.median(a[:, 0]), np.mean(a[:, 1] < -0.3), np.mean(a[:, 1] < -0.5), np.mean(a[:, 0] < 1)
rec = {}
for nm, B, F, syms, fee in (("D", BD, FD, CORE4, 5.0), ("C", BC, FC, CC, 10.0)):
    for k in (1.0, 1.5, 2.0, 2.5, 3.0):
        N.bars, N.fund, N.GATE = B, F, 0.0
        d = N.backtest(syms, fee_bps=fee, k=k); r = N.daily(d); r = r[r.index >= r.index[0] + pd.Timedelta(days=80)]
        s = N.st(r); med, p30, p50, pb = boot(r)
        if nm == "D":
            rec[k] = (med, p50, pb)
        print(f"   {nm} k={k}: hist CAGR {s['cagr']:+7.1%} maxDD {s['mdd']:+6.1%} | 1y paths: median x{med:.2f}, P(DD>30%) {p30:.0%}, P(DD>50%) {p50:.1%}, "
              f"P(below start) {pb:.0%} | worst 4H bar {d.worst.max():.0%} of equity", flush=True)
ok = [k for k, v in rec.items() if v[1] <= 0.05 and v[2] <= 0.20]
print(f"\nN5 recommended k (D: P(DD>50%) <= 5% and P(below) <= 20%, highest median): {max(ok, key=lambda k: rec[k][0]) if ok else 'none'}")
print("done")
