"""Step 1 (design years 2022-23 only): regime persistence; setups and momentum per regime. Descriptive.
python -I analyse_layers_step1.py <anatomy_v1.parquet>"""
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
df = pd.read_parquet(sys.argv[1])
df = df[df.day <= "2023-12-29"].copy()                     # DESIGN YEARS ONLY
REG = {1.0: "UP", 0.0: "RANGE", -1.0: "DOWN"}
print(f"DESIGN YEARS 2022-23: {len(df):,} moments, {df.day.nunique()} days\n")

# A) regime persistence
k = df.set_index(["day", "m"]).reg_1h
later = k.groupby(level=0).shift(-12)                       # 12 x 5 min = 1 hour later, same day
both = pd.DataFrame({"now": k, "later": later}).dropna()
print("A) 1-hour regime: chance it is the same one hour later:",
      {REG[r]: f"{100 * (g.later == r).mean():.0f}%" for r, g in both.groupby("now")})
dreg = df.groupby("day").reg_d.first()
runs = (dreg != dreg.shift()).cumsum()
print("   daily regime: average run length (days):", {REG[r]: round(g.groupby(runs[g.index]).size().mean(), 1) for r, g in dreg.groupby(dreg)})


def row(g, direction, label):
    sgn = np.where(direction > 0, 1, -1)
    mv60 = g.fwd_60.values * sgn; mv30 = g.fwd_30.values * sgn
    o60 = np.where(sgn > 0, g.opt_c60, g.opt_p60); o20 = np.where(sgn > 0, g.opt_c20, g.opt_p20)
    o60 = o60[np.isfinite(o60)]; o20 = o20[np.isfinite(o20)]
    t = mv60.mean() / (mv60.std() + 1e-12) * np.sqrt(len(mv60)) if len(mv60) > 1 else np.nan
    print(f"  {label:34s} n {len(g):4d} | right way @60m {100 * (mv60 > 0).mean():3.0f}% | mean {mv60.mean():+6.1f} bp (t {t:+.1f}) | "
          f"@30m {100 * (mv30 > 0).mean():3.0f}% | option 20m ${o20.mean() if len(o20) else np.nan:+6.2f} | option 60m ${o60.mean() if len(o60) else np.nan:+6.2f}")


print("\nB) SETUPS by 1-hour regime (direction = the setup's call; option = 0 DTE ATM per contract after $2 spread)")
for s in ("set_rev_bb", "set_double", "set_div", "set_pullback", "set_breakout"):
    print(f" {s}")
    sig = df[df[s] != 0]
    row(sig, sig[s].values, "ALL regimes")
    for r in (1.0, 0.0, -1.0):
        g = sig[sig.reg_1h == r]
        if len(g) >= 15:
            for d_, lab in ((1, "long"), (-1, "short")):
                gg = g[g[s] == d_]
                if len(gg) >= 15:
                    row(gg, gg[s].values, f"{REG[r]:5s} regime, {lab}")

print("\nC) FOLLOWING 15-min MOMENTUM (strong states only) by 1-hour regime")
for r in (1.0, 0.0, -1.0):
    for st, lab in ((2, "strong up -> long"), (-2, "strong down -> short")):
        g = df[(df.reg_1h == r) & (df.mom_15 == st)]
        if len(g) >= 30:
            row(g, np.full(len(g), np.sign(st)), f"{REG[r]:5s} regime, {lab}")

print("\nD) BASELINE: every moment, long vs short, by 1-hour regime")
for r in (1.0, 0.0, -1.0):
    g = df[df.reg_1h == r]
    row(g, np.ones(len(g)), f"{REG[r]:5s} regime, always long")
