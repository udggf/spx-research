"""Owner 8 Dec 2026: "is hourly the reason or by chance" - permutation check on the 574 trades: do results differ by hour of day (AEST) or by
3-hour block more than chance would make them? Hour labels are shuffled between WINDOWS (coins in one window move together), 10,000 times."""
import numpy as np
import pandas as pd
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, HOLD

hour = ((T.t0.values + 10 * 3600) % 86400) // 3600  # noqa: F821  AEST
W = pd.DataFrame({"t0": T.t0.values, "ret": HOLD}).groupby("t0").ret.sum()  # noqa: F821  net result per window
wh = ((W.index.values + 10 * 3600) % 86400) // 3600; r = W.values


def spread(lab):   # how far the group totals sit from what an even spread would give (sum of squares of group totals minus expected)
    g = pd.Series(r).groupby(lab).sum(); n = pd.Series(r).groupby(lab).size()
    return float(((g - n * r.mean()) ** 2 / n).sum())


rng = np.random.default_rng(0)
for name, lab in (("24 hours", wh), ("8 three-hour blocks", wh // 3)):
    obs = spread(lab); null = np.array([spread(rng.permutation(lab)) for _ in range(10000)])
    print(f"{name}: differences between groups larger than chance in {np.mean(null >= obs):.0%} of shuffles "
          f"(p = {np.mean(null >= obs):.2f}; below 0.05 would point to a real time-of-day effect)")
# the worst hour on its own, allowing for having picked it out of 24
g = pd.Series(r).groupby(wh).sum(); worst = g.idxmin()
nullmin = np.array([pd.Series(r).groupby(rng.permutation(wh)).sum().min() for _ in range(10000)])
print(f"worst hour {int(worst):02d}:00 AEST, total {g.min():+.1f}: a worst hour this bad or worse appears by chance in {np.mean(nullmin <= g.min()):.0%} of shuffles")
