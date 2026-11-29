"""Layer 1 - Regime: compare candidate definitions on the DESIGN YEARS 2022-23 only. Descriptive.
A regime label is useful if it is (1) stable enough to act on, (2) says something about what price does next, and
(3) changes how signals behave (the reason the layer exists). Volatility is checked separately.
python -I layer1_regime.py <anatomy_v1.parquet>"""
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
df = pd.read_parquet(sys.argv[1])
df = df[df.day <= "2023-12-29"].copy()
DEF = {
    "R1 swing structure, 1-hour": df.reg_1h,
    "R2 moving averages, 1-hour": df.align_1h,
    "R3 ADX > 25 + slope, 1-hour": np.where(df.adx_1h > 25, np.sign(df.slope_1h), 0),
    "R4 swing structure, daily": df.reg_d,
    "R5 1-hour AND daily swings agree": np.where((df.reg_1h == df.reg_d) & (df.reg_1h != 0), df.reg_1h, 0),
}
NAMES = {1: "UP", 0: "RANGE", -1: "DOWN"}


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return x.mean() / (x.std() + 1e-12) * np.sqrt(len(x)) if len(x) > 1 else np.nan


rows = []
for name, lab in DEF.items():
    d = df.assign(R=np.asarray(lab, float))
    k = d.set_index(["day", "m"]).R
    later = k.groupby(level=0).shift(-12)
    pers = (k == later)[later.notna()].mean()
    flips = d.groupby("day").R.apply(lambda s: (s.diff().fillna(0) != 0).sum()).mean()
    share = d.R.value_counts(normalize=True)
    # (2) next move: mean return to the close in the regime's direction (UP -> long, DOWN -> short)
    tr = d[d.R != 0]; dir_close = tr.fwd_close * tr.R; dir_60 = tr.fwd_60 * tr.R
    # (3) does it change signals? spread between regimes of "follow strong 15-min momentum"
    mom = d[d.mom_15.abs() == 2].copy(); mom["sig"] = mom.fwd_60 * np.sign(mom.mom_15)
    by = mom.groupby("R").sig.agg(["mean", "size"])
    spread = by["mean"].max() - by["mean"].min() if len(by) > 1 else np.nan
    hi, lo = by["mean"].idxmax(), by["mean"].idxmin()
    t_sp = (mom[mom.R == hi].sig.mean() - mom[mom.R == lo].sig.mean()) / np.sqrt(mom[mom.R == hi].sig.var() / (mom.R == hi).sum() + mom[mom.R == lo].sig.var() / (mom.R == lo).sum())
    rows.append(dict(definition=name, up=f"{100 * share.get(1.0, 0):.0f}%", range=f"{100 * share.get(0.0, 0):.0f}%", down=f"{100 * share.get(-1.0, 0):.0f}%",
                     same_1h_later=f"{100 * pers:.0f}%", flips_per_day=round(flips, 1),
                     trend_to_close_bp=f"{dir_close.mean():+.1f} (t {tstat(dir_close):+.1f})", trend_60m_bp=f"{dir_60.mean():+.1f} (t {tstat(dir_60):+.1f})",
                     momentum_spread_bp=f"{spread:.1f} ({NAMES[int(hi)]} vs {NAMES[int(lo)]}, t {t_sp:.1f})"))
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
print("LAYER 1 - REGIME, design years 2022-23 (every 5-min moment 10:00-15:00)")
print(pd.DataFrame(rows).to_string(index=False))
print("\n  same_1h_later: chance the label is unchanged one hour later | flips_per_day: label changes per session")
print("  trend_*: average SPY move in the regime's direction (UP = long, DOWN = short), RANGE moments excluded")
print("  momentum_spread: how differently 'follow strong 15-min momentum' behaves between the best and worst regime (60 min)")

print("\nVOLATILITY sub-layer: 1-hour ATR percentile vs the size of the next hour's move")
v = df.dropna(subset=["volpct_1h"])
v["vb"] = pd.cut(v.volpct_1h, [0, 1 / 3, 2 / 3, 1.0], labels=["low", "normal", "high"])
print(v.groupby("vb", observed=True).agg(moments=("fwd_60", "size"), avg_abs_move_60m_bp=("fwd_60", lambda s: s.abs().mean()),
                                          avg_up_run_bp=("up_max_60", "mean"), avg_down_run_bp=("down_max_60", "mean")).round(1).to_string())
vx = pd.cut(df.vix, [0, 15, 20, 25, 100], labels=["<15", "15-20", "20-25", ">25"])
print(df.groupby(vx, observed=True).fwd_60.agg(moments="size", avg_abs_move_60m_bp=lambda s: s.abs().mean()).round(1).to_string())
