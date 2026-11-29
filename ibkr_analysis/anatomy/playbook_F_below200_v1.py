"""Playbook F candidates for markets below the 200-day average (PREREG_2026-11-24_playbook-F-below-200-day_v1.md).
F1 rally fade (short, B's mirror), F2 dip-buy below the average (B's trigger), F3 trend day (with a strong morning move to 15:55).
The daily engine copies playbook_B_v1.py's definitions; before any F rule runs it must reproduce Playbook B's own trades exactly.

python -I playbook_F_below200_v1.py <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <combined 1m panel> <B blotter 2016-23>
    <B lockbox trades> <B massive trades> <out dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

DAILY, VIXF, DIV15, DIV24, PANEL, BB1, BB2, BB3, OUT = sys.argv[1:10]
CUT = "2026-07-09"
TEST = ("2016-01-01", "2023-12-31"); CHECK = ("2024-01-01", CUT)
COMM, SLIP, BORROW = 0.009, 0.01, 0.003
P = lambda *a: print(*a, flush=True)  # noqa: E731
os.makedirs(OUT, exist_ok=True)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


class World:
    """Daily prices and indicators exactly as playbook_B_v1.World (forward total-return adjustment, Wilder RSI(2), SMA 5 / 200, ATR 14)."""
    def __init__(self, cut):
        S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]
        S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
        self.dates = S.date.values; n = self.n = len(S); self.yr = S.date.str[:4].values
        self.o, self.h, self.l, self.c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
        dv = pd.concat([pd.read_csv(DIV15), pd.read_csv(DIV24)], ignore_index=True)
        dv = dv[dv.ex_date <= cut].drop_duplicates("ex_date").sort_values("ex_date"); self.Dv = np.zeros(n)
        for e, a in zip(dv.ex_date, dv.amount):
            k = int(np.searchsorted(self.dates, e))
            if k < n:
                self.Dv[k] += a
        tr = np.empty(n); tr[0] = self.c[0]
        for k in range(1, n):
            tr[k] = tr[k - 1] * (self.c[k] + self.Dv[k]) / self.c[k - 1]
        self.fac = tr / self.c
        self.ao, self.ah, self.al, self.ac = (x * self.fac for x in (self.o, self.h, self.l, self.c))
        ac, ah, al = self.ac, self.ah, self.al
        self.r2 = rsi(ac, 2); self.cum = self.r2 + shift(self.r2, 1)
        self.sma5 = pd.Series(ac).rolling(5).mean().values; self.sma200 = pd.Series(ac).rolling(200).mean().values
        pc = shift(ac, 1); trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc)))
        self.atr14 = pd.Series(trr).rolling(14).mean().values
        self.ix = {d: i for i, d in enumerate(self.dates)}

    def span(self, lo, hi):
        t0 = int(np.argmax(self.dates >= lo)); t1 = int(np.where(self.dates <= hi)[0][-1])
        return t0, t1


def simulate(W, m, side, t0, t1):
    """One position at a time; entry at the signal close; exit at the close of the first day the close is back across SMA(5)
    (above for a long, below for a short); no re-entry on an exit day; a position still open on the last day is closed there."""
    T, pos = [], None
    for t in range(t0, t1 + 1):
        exited = False
        if pos is not None and t > pos["i"]:
            if W.Dv[t] > 0:
                pos["div"] += W.Dv[t]
            back = (W.ac[t] > W.sma5[t]) if side == 1 else (W.ac[t] < W.sma5[t])
            reason = ("close>SMA5" if side == 1 else "close<SMA5") if back else ("end of data" if t == t1 else None)
            if reason:
                i = pos["i"]; ex = W.c[t]
                if side == 1:
                    raw = (ex + pos["div"] - W.c[i] - COMM) / W.c[i]
                else:
                    nights = (pd.Timestamp(W.dates[t]) - pd.Timestamp(W.dates[i])).days
                    raw = (W.c[i] - ex - pos["div"] - COMM) / W.c[i] - BORROW * nights / 365.0
                T.append(dict(entry_date=W.dates[i], exit_date=W.dates[t], side=side, entry_px=round(W.c[i], 2), exit_px=round(ex, 2), hold_days=t - i,
                              raw_ret=raw, exit_reason=reason, cum_rsi2=round(float(W.cum[i]), 1), yr=W.yr[i]))
                pos = None; exited = True
        if pos is None and not exited and bool(m[t]) and t < t1:
            pos = dict(i=t, div=0.0)
    return T


W = World(CUT)
P(f"daily data {W.dates[0]} .. {W.dates[-1]} ({W.n} days)")

# ---------------- engine check: Playbook B's own trades, three periods, must match exactly
mB = (W.cum < 35) & (W.ac > W.sma200)
b1 = pd.read_csv(BB1); b1 = b1[b1.config.astype(str).str.startswith("BASE (")]
refs = [("2016-23", b1, ("2016-01-01", "2023-12-31")), ("2024-25 lockbox", pd.read_csv(BB2), ("2024-01-01", "2025-10-31")), ("2025-26 Massive", pd.read_csv(BB3), ("2025-11-03", CUT))]
ok_all = True
for nm, ref, (lo, hi) in refs:
    t0, t1 = W.span(lo, hi); mine = pd.DataFrame(simulate(W, mB, 1, t0, t1))
    same = len(mine) == len(ref) and (mine.entry_date.values == ref.entry_date.astype(str).str[:10].values).all() and (mine.exit_date.values == ref.exit_date.astype(str).str[:10].values).all()
    diff = float(np.max(np.abs(mine.raw_ret.values - ref.raw_ret.values))) if same else float("nan")
    ok = bool(same and diff < 1e-9); ok_all &= ok
    P(f"ENGINE CHECK {nm}: B trades {len(ref)}, mine {len(mine)}, same dates {same}, largest return difference {diff:.2e} -> {'PASS' if ok else 'FAIL'}")
if not ok_all:
    P("REFUSED: the engine does not reproduce Playbook B; no F rule is run"); sys.exit(2)

# ---------------- the rules
below = W.ac < W.sma200
RULES = {"F1 rally fade (short)": ((W.cum > 165) & below, -1), "F2 dip-buy below the average (long)": ((W.cum < 35) & below, 1)}


def f3(lo, hi):
    pan = pd.read_parquet(PANEL, columns=["d", "m", "open", "close"]); pan["d"] = pan.d.astype(str); pan = pan[(pan.d >= lo) & (pan.d <= hi)]
    o930 = pan[pan.m == 570].set_index("d").open; c1059 = pan[pan.m == 659].set_index("d").close
    o1100 = pan[pan.m == 660].set_index("d").open; c1554 = pan[pan.m == 954].set_index("d").close
    T = []
    for d in o930.index:
        t = W.ix.get(d)
        if t is None or t < 1 or d not in c1059.index or d not in o1100.index or d not in c1554.index:
            continue
        if not (np.isfinite(W.sma200[t - 1]) and W.ac[t - 1] < W.sma200[t - 1] and np.isfinite(W.atr14[t - 1])):
            continue
        thr = 0.25 * W.atr14[t - 1] / W.ac[t - 1]; mv = c1059[d] / o930[d] - 1.0
        if abs(mv) < thr:
            continue
        side = 1 if mv > 0 else -1; e, x = float(o1100[d]), float(c1554[d])
        T.append(dict(entry_date=d, exit_date=d, side=side, entry_px=round(e, 2), exit_px=round(x, 2), hold_days=0, raw_ret=side * (x - e) / e - (COMM + 2 * SLIP) / e,
                      exit_reason="15:55", morning_move_pct=round(mv * 100, 3), threshold_pct=round(thr * 100, 3), yr=d[:4]))
    return T


def stats(T, test):
    if not T:
        return dict(trades=0, passed=False if test else None)
    d = pd.DataFrame(T); r = d.raw_ret.values.astype(float); rs = np.random.default_rng(5)
    boot = np.array([r[rs.integers(0, len(r), len(r))].mean() for _ in range(10000)])
    lo = float(np.percentile(boot, 5)); ex2 = np.sort(r)[:-2] if len(r) > 2 else np.array([])
    by = d.groupby("yr").raw_ret.agg(["count", "sum"]); big = by[by["count"] >= 5]
    out = dict(trades=int(len(r)), winners=round(float((r > 0).mean()), 3), mean_pct=round(float(r.mean() * 100), 3), median_pct=round(float(np.median(r) * 100), 3),
               lower_bound_pct=round(lo * 100, 3), total_pct=round(float(r.sum() * 100), 1), compounded_pct=round(float((np.prod(1 + r) - 1) * 100), 1),
               mean_without_2_best_pct=round(float(ex2.mean() * 100), 3) if len(ex2) else None, worst_pct=round(float(r.min() * 100), 2), best_pct=round(float(r.max() * 100), 2),
               mean_days_held=round(float(d.hold_days.mean()), 1), by_year={y: f"{v['sum'] * 100:+.1f}% ({int(v['count'])})" for y, v in by.iterrows()},
               years_5plus=int(len(big)), years_5plus_positive=int((big["sum"] > 0).sum()))
    if test:
        c = [out["trades"] >= 30, r.mean() > 0 and lo > 0, len(ex2) > 0 and ex2.mean() > 0, len(big) > 0 and (big["sum"] > 0).sum() >= np.ceil(2 * len(big) / 3)]
        out["conditions"] = dict(trades_30=bool(c[0]), mean_and_bound_above_zero=bool(c[1]), without_2_best_above_zero=bool(c[2]), two_thirds_of_years_positive=bool(c[3]))
        out["passed"] = bool(all(c))
    return out


RES = {}; ALLT = []
for nm in list(RULES) + ["F3 trend day (with the morning move)"]:
    RES[nm] = {}
    for per, (lo, hi), is_test in (("TEST 2016-2023", TEST, True), ("CHECK 2024-01 .. 2026-07", CHECK, False)):
        if nm.startswith("F3"):
            T = f3(lo, hi)
        else:
            t0, t1 = W.span(lo, hi); T = simulate(W, RULES[nm][0], RULES[nm][1], t0, t1)
        s = stats(T, is_test); RES[nm][per] = s
        for t_ in T:
            ALLT.append(dict(rule=nm, period=per, **t_))
        if not s["trades"]:
            P(f"\n{nm} | {per}: no trades"); continue
        P(f"\n{nm} | {per}: {s['trades']} trades | winners {s['winners']:.3f} | mean {s['mean_pct']:+.3f}% a trade (one-sided 95% bound {s['lower_bound_pct']:+.3f}%) | median {s['median_pct']:+.3f}% | "
          f"total {s['total_pct']:+.1f}% | without the 2 best {s['mean_without_2_best_pct']}% | worst {s['worst_pct']:+.2f}%, best {s['best_pct']:+.2f}% | days held {s['mean_days_held']}")
        P(f"    by year: {s['by_year']}")
        if is_test:
            P(f"    conditions {s['conditions']} -> {'PASS' if s['passed'] else 'FAIL'}")
        if nm.startswith("F3"):
            d = pd.DataFrame(T)
            for sd, lab in ((1, "long (morning up)"), (-1, "short (morning down)")):
                g = d[d.side == sd]
                if len(g):
                    P(f"    {lab}: {len(g)} trades, mean {g.raw_ret.mean() * 100:+.3f}%, winners {float((g.raw_ret > 0).mean()):.3f}, total {g.raw_ret.sum() * 100:+.1f}%")
t0, t1 = W.span(*TEST); c0, c1 = W.span(*CHECK)
P(f"\ndays below the 200-day average (decided at that day's close): test {int(below[t0:t1 + 1].sum())} of {t1 - t0 + 1}; check {int(below[c0:c1 + 1].sum())} of {c1 - c0 + 1}")
pd.DataFrame(ALLT).to_csv(os.path.join(OUT, "playbook_F_trades_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUT, "playbook_F_result_v1.json"), "w"), indent=1)
P("written", OUT)
