"""OPT-B Part D (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md): the dip-buy rule decided 10 minutes before the close.
The three numbers are worked out with the price 10 minutes before the day's last bar (15:49 on a full day) standing in for the close;
the buy and the sell still fill at the official close. 2016-01-04 .. 2026-07-09, laptop.

python -I optB_partD_1549_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> - - - <out dir> <anatomy dir>
"""
import json
import os
import sys
import types

import numpy as np
import pandas as pd

HERE = sys.argv[10]; PANEL = sys.argv[5]
src = open(os.path.join(HERE, "playbook_F_below200_v1.py"), encoding="utf-8").read().splitlines()
cut = next(i for i, ln in enumerate(src) if ln.startswith("W = World(CUT)"))
F = types.ModuleType("playbook_F_defs"); sys.argv = sys.argv[:10]
exec(compile("\n".join(src[:cut]), "playbook_F_below200_v1.py", "exec"), F.__dict__)
P, COMM, OUT = F.P, F.COMM, sys.argv[9]
W = F.World(F.CUT); n = W.n; ac, c = W.ac, W.c

pan = pd.read_parquet(PANEL, columns=["d", "m", "close"]); pan["d"] = pan.d.astype(str)
last = pan.groupby("d").m.max(); pan = pan.merge(last.rename("mlast"), left_on="d", right_index=True)
early = pan[pan.m <= pan.mlast - 10].sort_values(["d", "m"]).groupby("d").tail(1).set_index("d")
pe = early.close.reindex(W.dates).values; em = early.m.reindex(W.dates).values
P(f"days with an early price: {int(np.isfinite(pe).sum())}; decision bar on a full day: minute {int(np.nanmax(em))} (15:49 = 949); short days: {int((early.mlast < 959).sum())}")

# official recursive pieces
s = pd.Series(ac); d = s.diff(); U = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean().values; D = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean().values
tr = ac                                                           # adjusted close = total-return index
cs = np.concatenate([[0.0], np.cumsum(ac)])
sig_e = np.zeros(n, bool); exit_e = np.zeros(n, bool); have = np.zeros(n, bool)
for t in range(200, n):
    if not np.isfinite(pe[t]):
        continue
    Pe = tr[t - 1] * (pe[t] + W.Dv[t]) / c[t - 1]; dd = Pe - ac[t - 1]
    u = 0.5 * U[t - 1] + 0.5 * max(dd, 0.0); dn = 0.5 * D[t - 1] + 0.5 * max(-dd, 0.0); r_e = 100 * u / (u + dn) if (u + dn) > 0 else 50.0
    sma200_e = (cs[t] - cs[t - 199] + Pe) / 200; sma5_e = (cs[t] - cs[t - 4] + Pe) / 5
    sig_e[t] = (r_e + W.r2[t - 1] < 35) and (Pe > sma200_e); exit_e[t] = Pe > sma5_e; have[t] = True
sig_o = (W.cum < 35) & (ac > W.sma200); exit_o = ac > W.sma5


def sim(sig, ex, t0, t1):
    T, pos = [], None
    for t in range(t0, t1 + 1):
        exited = False
        if pos is not None and t > pos[0]:
            pos[1] += W.Dv[t]
            if ex[t]:
                i = pos[0]; T.append(dict(entry_date=W.dates[i], exit_date=W.dates[t], raw_ret=(c[t] + pos[1] - c[i] - COMM) / c[i], hold=t - i)); pos = None; exited = True
        if pos is None and not exited and sig[t] and t < t1:
            pos = [t, 0.0]
    return pd.DataFrame(T)


RES = {}
for nm, lo, hi in (("2016-2023", "2016-01-01", "2023-12-31"), ("2024 - Jul 2026", "2024-01-01", F.CUT)):
    t0, t1 = W.span(lo, hi); a = sim(sig_o, exit_o, t0, t1); b = sim(sig_e, exit_e, t0, t1)
    A, B = set(a.entry_date), set(b.entry_date); both = A & B
    same_exit = int(sum(1 for d_ in both if a.set_index("entry_date").exit_date[d_] == b.set_index("entry_date").exit_date[d_]))
    days = np.arange(t0, t1 + 1); flips_in = int((sig_o[days] != sig_e[days])[have[days]].sum()); flips_out = int((exit_o[days] != exit_e[days])[have[days]].sum())
    r = dict(book_trades=int(len(a)), early_trades=int(len(b)), in_common=int(len(both)), same_exit_day=same_exit, only_book=sorted(A - B), only_early=sorted(B - A),
             book_mean_pct=round(float(a.raw_ret.mean() * 100), 3), early_mean_pct=round(float(b.raw_ret.mean() * 100), 3),
             book_total_pct=round(float((np.prod(1 + a.raw_ret) - 1) * 100), 1), early_total_pct=round(float((np.prod(1 + b.raw_ret) - 1) * 100), 1),
             book_winners=round(float((a.raw_ret > 0).mean() * 100), 1), early_winners=round(float((b.raw_ret > 0).mean() * 100), 1),
             days_buy_signal_differs=flips_in, days_sell_signal_differs=flips_out)
    RES[nm] = r
    P(f"\n{nm}: book rule {r['book_trades']} trades, mean {r['book_mean_pct']:+.3f}%, winners {r['book_winners']}%, total {r['book_total_pct']:+.1f}%")
    P(f"   decided 10 minutes early: {r['early_trades']} trades, mean {r['early_mean_pct']:+.3f}%, winners {r['early_winners']}%, total {r['early_total_pct']:+.1f}%")
    P(f"   same entry day {r['in_common']} (of those, same exit day {same_exit}); only in the book rule {r['only_book']}; only in the early rule {r['only_early']}")
    P(f"   days on which the buy signal differed {flips_in}; days on which the sell signal differed {flips_out}")
tb = sum(RES[k]["book_trades"] for k in RES); tc = sum(RES[k]["in_common"] for k in RES)
keep_tr = tc / tb; keep_tot = min(RES[k]["early_total_pct"] / RES[k]["book_total_pct"] for k in RES)
P(f"\nkept {tc} of {tb} trades ({keep_tr * 100:.0f}%); early total as a share of the book total, weaker period: {keep_tot * 100:.0f}%")
P(f"READING (fixed): at least 90% of trades and 80% of the total kept -> {'HOLDS when decided early' if keep_tr >= 0.9 and keep_tot >= 0.8 else 'DOES NOT HOLD when decided early'}")
os.makedirs(OUT, exist_ok=True); json.dump(RES, open(os.path.join(OUT, "optB_partD_result_v1.json"), "w"), indent=1)
