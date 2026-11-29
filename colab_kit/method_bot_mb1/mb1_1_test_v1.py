"""MB1.1 (PREREG_2026-11-29_method-bot-mb1-1-reversal_v1.md): the one fixed reversal rule on TEST 2025-26, laptop numpy (no torch).
Market candles only. Writes mb1_1_test_trades.csv for the option pricing on train2.  py -3.14 -X utf8 mb1_1_test_v1.py"""
import os, sys, types
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.modules["torch"] = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: False))   # cells 1-3 need no torch
src = open("mb1_core.py", encoding="utf8").read().split("# %% 4.")[0]
G_ = {"__name__": "mb1"}; exec(src, G_)
g = lambda k: G_[k]
N, NT, TT, DAYS, POS, J1 = g("N"), g("NT"), g("TT"), g("DAYS"), g("POS"), g("J1")
c1, mid1, cb, ca, body, ab, rg, med20, rmin, rmax, gap = (g(k) for k in ("c1", "mid1", "cb", "ca", "body", "ab", "rg", "med20", "rmin", "rmax", "gap"))
RET, EXM, TEST = g("RET"), g("EXM"), g("TEST")


def rule(sg):
    st = sum(((sg * POS[tf]) <= -1.0) for tf in ("15m", "1h", "4h", "D")) >= 3
    j = J1; cnt = (cb if sg > 0 else ca)[j] - (cb if sg > 0 else ca)[j - 3]; tu = ((c1[j] > mid1[j]) if sg > 0 else (c1[j] < mid1[j])) & (cnt > 0)
    so = (sg * body[j] > 0) & (ab[j] / rg[j] >= 0.5) & (ab[j] >= 1.0 * np.nan_to_num(med20[j], nan=1e9))
    ll = (rmin[5][j] > rmin[5][j - 5]) if sg > 0 else (rmax[5][j] < rmax[5][j - 5])
    allst = np.all(np.stack([(sg * POS[tf]) >= 0.8 for tf in ("15m", "1h", "4h", "D")]), 0)
    gp = ~((gap[:, None] > 1.0) & (TT[None, :] < 630))
    m = st & tu & so & ll & gp & ~allst; m = np.nan_to_num(m).astype(bool)
    return m & ~np.pad(m[:, :-1], ((0, 0), (1, 0)))


EP = []
for si, sg in enumerate((1, -1)):
    k_, t_ = np.nonzero(rule(sg)); EP += [(a, b, si) for a, b in zip(k_, t_)]
EP = pd.DataFrame(EP, columns=["k", "ti", "si"]); EP["date"] = DAYS[EP.k]; EP["move"] = RET[0, EP.si, EP.k, EP.ti]


def stats(E):
    d = E.groupby("k").move.agg(["sum", "count"]); n = d["count"].sum(); mu = d["sum"].sum() / n; D = len(d)
    se = np.sqrt(((d["sum"] - mu * d["count"]) ** 2).sum() * D / (D - 1)) / n; return n, mu, mu / se


for name, lo, hi in (("FIND 2017-21 (check)", "2017-01-03", "2021-12-31"), ("CONFIRM 2022-24 (check)", "2022-01-03", "2024-12-31")):
    n, mu, t = stats(EP[(EP.date >= lo) & (EP.date <= hi)]); print(f"{name}: {n} trades, mean {mu:+.4f}%, t {t:.2f}")
E = EP[TEST[EP.k]].reset_index(drop=True); n, mu, t = stats(E)
rgn = np.random.default_rng(29); rt = RET[0, E.si.values[None, :], E.k.values[None, :], rgn.integers(0, NT, (2000, len(E)))].mean(1); beat = float(np.mean(mu > rt))
ok = mu > 0 and t >= 1.65 and beat >= 0.95
print(f"\nTEST 2025-26: {n} trades on {E.k.nunique()} days ({(E.si == 0).sum()} long / {(E.si == 1).sum()} short), mean {mu:+.4f}% , right {np.mean(E.move > 0):.0%}, "
      f"day-clustered t {t:.2f}, beats random timing in {beat:.1%} (random mean {rt.mean():+.4f}%) -> SPY {'PASS' if ok else 'FAIL'}")
pd.DataFrame(dict(date=E.date, t=TT[E.ti], side=np.where(E.si == 0, 1, -1), exit_minute=EXM[0, E.si, E.k, E.ti], spy_move=E.move)).to_csv("mb1_1_test_trades.csv", index=False)
print("wrote mb1_1_test_trades.csv")
