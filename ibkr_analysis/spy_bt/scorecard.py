"""Plain scorecard of the SPY model trades (out of sample) + exit comparison on the same entries. Descriptive only.
python -I scorecard.py <spy 1m parquet>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
A = pd.read_parquet(sys.argv[1], columns=["d", "m", "close", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m",
                                          "a4_0d_call_60m", "a5_0d_put_60m"])
A["d"] = A["d"].astype(str); A = A.set_index(["d", "m"]).sort_index()
close = A["close"]


def stats(p):
    p = np.asarray(p, float); w, l = p[p > 0], p[p <= 0]
    eq = np.cumsum(p); dd = (eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min() if len(p) else 0
    streak = mx = 0
    for v in p:
        streak = streak + 1 if v <= 0 else 0; mx = max(mx, streak)
    rng = np.random.default_rng(1)
    boot = np.array([p[rng.integers(0, len(p), len(p))].mean() for _ in range(5000)]) if len(p) > 1 else np.array([p.mean()])
    return dict(trades=len(p), win_rate=100 * len(w) / max(1, len(p)), avg_win=w.mean() if len(w) else 0, avg_loss=l.mean() if len(l) else 0,
                payoff=(w.mean() / -l.mean()) if len(w) and len(l) and l.mean() < 0 else np.nan,
                profit_factor=(w.sum() / -l.sum()) if l.sum() < 0 else np.inf, expectancy=p.mean(), total=p.sum(),
                worst_drawdown=dd, longest_losing_run=mx, prob_edge_positive=100 * (boot > 0).mean())


def show(title, s):
    print(f"\n{title}")
    print(f"  trades {s['trades']} | win rate {s['win_rate']:.0f}% | avg win ${s['avg_win']:.2f} | avg loss ${s['avg_loss']:.2f} | "
          f"payoff {s['payoff']:.2f} | profit factor {s['profit_factor']:.2f}")
    print(f"  expectancy ${s['expectancy']:.2f} per trade per contract | total ${s['total']:,.0f} | worst drawdown ${s['worst_drawdown']:,.0f} | "
          f"longest losing run {s['longest_losing_run']} | probability the true edge is > 0: {s['prob_edge_positive']:.0f}%")


for v, f in ((1, "meta_model_trades.csv"), (2, "meta_model_v2_trades.csv")):
    T = pd.read_csv(os.path.join(HERE, f)); T["day"] = T["day"].astype(str)
    show(f"=== VERSION {v} - walk-forward out of sample 2023-01 .. 2025-10 (option P&L after a $2 spread charge) ===", stats(T.pnl))
    mv = []
    for _, r in T.iterrows():
        try:
            a, b = close.loc[(r.day, 570 + r.m + 1)], close.loc[(r.day, min(570 + r.m + 1 + r.hold, 959))]
            mv.append((b / a - 1) * 1e4 * (1 if r.right == "C" else -1))
        except KeyError:
            mv.append(np.nan)
    T["move_bp"] = mv
    print(f"  direction: SPY moved the model's way {100 * (T.move_bp > 0).mean():.0f}% of trades (mean {T.move_bp.mean():+.1f} bp)")
    T["year"] = T.day.str[:4]; T["month"] = T.day.str[:7]
    print("  by year: " + " | ".join(f"{y}: {len(g)} trades, win {100 * (g.pnl > 0).mean():.0f}%, ${g.pnl.sum():+,.0f}" for y, g in T.groupby("year")))
    mon = T.groupby("month").pnl.sum()
    print(f"  months with trades: {len(mon)}, profitable {int((mon > 0).sum())} ({100 * (mon > 0).mean():.0f}%)")
    T["tod"] = np.where(T.m < 120, "10-12", np.where(T.m < 240, "12-14", "14-15"))
    print("  by time of day: " + " | ".join(f"{k}: {len(g)} tr, win {100 * (g.pnl > 0).mean():.0f}%, ${g.pnl.mean():+.2f}/tr" for k, g in T.groupby("tod")))
    print("  by action: " + " | ".join(f"{r}{h}m: {len(g)} tr, win {100 * (g.pnl > 0).mean():.0f}%, ${g.pnl.mean():+.2f}/tr" for (r, h), g in T.groupby(["right", "hold"])))
    # exit comparison on the SAME entries (descriptive; picking the best here would be in-sample)
    ex = {"5 min, no stop": ("a0_0d_call_5m", "a1_0d_put_5m"), "20 min, +25% / -20%": ("a2_0d_call_20m", "a3_0d_put_20m"),
          "60 min, +50% / -25%": ("a4_0d_call_60m", "a5_0d_put_60m")}
    print("  SAME entries, different exits:")
    for name, (cc, pc) in ex.items():
        vals = []
        for _, r in T.iterrows():
            try:
                vals.append(A.loc[(r.day, 570 + r.m), cc if r.right == "C" else pc] / 10 - 2.0)
            except KeyError:
                pass
        s = stats([x for x in vals if np.isfinite(x)])
        print(f"    {name:22s} win {s['win_rate']:.0f}% | expectancy ${s['expectancy']:+.2f} | total ${s['total']:+,.0f} | prob edge > 0 {s['prob_edge_positive']:.0f}%")

for v in (1, 2):
    T = pd.read_csv(os.path.join(HERE, f"meta_model_v{v}_bidask_trades.csv"))
    show(f"=== VERSION {v} - REAL bid / ask, Nov 2025 - Jul 2026 (never seen by the model) ===", stats(T.pnl))
