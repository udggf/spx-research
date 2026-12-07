"""Owner 8 Dec 2026: "Shd we have a lower bound" - DESCRIPTIVE look (not a prereg'd test; no rule changes from it) at the 574 either-model
trades by minimum edge (best model's side chance - ask - fee) and by price paid. Loading and helpers taken from crypto_side_phase_v1.py."""
import numpy as np
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  trades, c1 / c2, ask, HOLD, stats
edge = np.maximum(c1, c2) - ask - fee(ask)  # noqa: F821
print("---- by minimum edge (model chance - ask - fee) ----")
for m in (0.03, 0.04, 0.05, 0.06, 0.07):
    k = edge >= m - 1e-9; st = stats(np.where(k, HOLD, np.nan))  # noqa: F821
    print(f"edge >= {m:.2f}: trades {st['n']}, won {T.win[k].mean():.0%}, {np.nanmean(HOLD[k]):+.1%} a trade, total {st['total']:+.1f}, "  # noqa: F821
          f"Sharpe {st['sharpe']:.1f}, weeks {st['wk']}")
print("---- by price paid ----")
for lo, hi in ((0, .45), (.45, .50), (.50, .55), (.55, .61)):
    k = (ask >= lo) & (ask < hi)  # noqa: F821
    print(f"ask {lo:.2f}-{hi:.2f}: trades {k.sum()}, won {T.win[k].mean():.0%}, {HOLD[k].mean():+.1%} a trade, total {HOLD[k].sum():+.1f}")  # noqa: F821
