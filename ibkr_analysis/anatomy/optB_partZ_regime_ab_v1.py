"""OPT-B Part Z: A/B of the downtrend prediction and regime module (regime_module_v1.py) on the v1.1 dip-buy
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part Z). Laptop.  python -I optB_partZ_regime_ab_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); COMM = 0.009
sys.path.insert(0, A)
import regime_module_v1 as RM  # noqa: E402

P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily_now.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div_now.csv"))
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = ac / c; ao, ah, al = o * fac, h * fac, l * fac; cumDv = np.cumsum(Dv)
ADJ = pd.DataFrame(dict(open=ao, high=ah, low=al, close=ac, volume=S.volume.values.astype(float)), index=pd.Index(d, name="date"))


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in (20, 60, 120, 250)}
for L in EMA:
    EMA[L][:L] = np.nan
pc = shift(ac, 1)
broke2 = sum(B0((pc > shift(EMA[L], 1)) & (ac < EMA[L])).astype(int) for L in EMA) >= 2
v11 = book & ~broke2
F = {th: RM.build(ADJ, th=th) for th in (2, 3)}
blocked = {th: F[th].blocked.values.astype(bool) for th in F}
entry_ok = {th: F[th].entry_ok.values.astype(bool) for th in F}
wait_only = (F[2].green & F[2].kdj_hook.fillna(False)).values.astype(bool)
exit_warn = F[2].exit_warn.values.astype(bool); exit_e120 = F[2].exit_ema120.values.astype(bool); atr = F[2].atr14.values


def run(lo, hi, sig, cond=None, wait=False, new_exits=False, nxt=False):
    """sig: v1.1-type signal mask; cond: extra mask the entry day must meet; wait: look for cond from the signal day to 5 days later.
    new_exits: EMA120 close, warning >= 3, 1.5 ATR hard stop. nxt: decisions at the close executed at the next open."""
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pos, T, pend, EQ, go_in, go_out = 1.0, None, [], None, [], None, None
    for t in range(t0, t1 + 1):
        if nxt and go_in is not None and pos is None:                   # fill a pending next-open entry
            sg = go_in; go_in = None
            pos = dict(i=t, sig=sg, px=o[t], adj=ao[t], eq0=eq, stop=RM.hard_stop(ao[t], atr[t - 1]) if new_exits else None)
        if nxt and go_out is not None and pos is not None:              # fill a pending next-open exit
            why = go_out; go_out = None; i = pos["i"]
            raw = (o[t] + cumDv[t] - cumDv[i] - pos["px"] - COMM) / pos["px"]; eq = pos["eq0"] * (1 + raw)
            T.append(dict(entry=d[i], signal=d[pos["sig"]], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None
        done = False
        if pos is not None and (t > pos["i"] or nxt):
            i = pos["i"]; why = None; fill = None
            if new_exits and pos["stop"] is not None and al[t] <= pos["stop"]:
                fill = min(ao[t], pos["stop"]) if t > i else pos["stop"]; why = "atr_stop"
            else:                                                       # close-based exits: from the first close after the fill
                if ex5[t]:
                    why = "normal"
                elif new_exits and exit_e120[t]:
                    why = "ema120"
                elif new_exits and exit_warn[t]:
                    why = "warning3"
            if why == "atr_stop":
                px_raw = fill / fac[t]; raw = (px_raw + cumDv[t] - cumDv[i] - pos["px"] - COMM) / pos["px"]; eq = pos["eq0"] * (1 + raw)
                T.append(dict(entry=d[i], signal=d[pos["sig"]], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            elif why and not nxt:
                raw = (c[t] + cumDv[t] - cumDv[i] - pos["px"] - COMM) / pos["px"]; eq = pos["eq0"] * (1 + raw)
                T.append(dict(entry=d[i], signal=d[pos["sig"]], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why)); pos = None; done = True
            elif why and nxt and t < t1:
                go_out = why
        EQ.append(eq if pos is None else pos["eq0"] * ac[t] / pos["adj"])
        if pos is None and not done and go_in is None and t < t1:
            enter = None
            if not wait:
                if sig[t] and (cond is None or cond[t]):
                    enter = t
            else:
                if pend is None and sig[t]:
                    pend = t
                if pend is not None:
                    if cond[t]:
                        enter = pend; pend = None
                    elif t - pend >= 5:
                        pend = None
            if enter is not None:
                if nxt:
                    go_in = enter
                else:
                    pos = dict(i=t, sig=enter, px=c[t], adj=ac[t], eq0=eq, stop=RM.hard_stop(ac[t], atr[t]) if new_exits else None)
    D = pd.DataFrame(T, columns=["entry", "signal", "exit", "raw", "exc", "why"]); E = pd.Series(EQ)
    dr = E.pct_change().fillna(0); dd = float((1 - E / E.cummax()).max())
    g, ls = D.raw[D.raw > 0].sum(), -D.raw[D.raw <= 0].sum()
    st = dict(trades=int(len(D)), total=round(float((E.iloc[-1] - 1) * 100), 1), cagr=round(float((E.iloc[-1] ** (1 / yrs) - 1) * 100), 2), maxdd=round(dd * 100, 1),
              win=round(float((D.raw > 0).mean() * 100), 1) if len(D) else 0.0, pf=round(float(g / ls), 2) if ls > 0 else None,
              sharpe=round(float(dr.mean() / dr.std() * np.sqrt(252)), 2) if dr.std() > 0 else 0.0,
              E=round(float(D.exc.sum() * 100 / yrs), 2), worst=round(float(D.raw.min() * 100), 2) if len(D) else 0.0,
              exits=D.why.value_counts().to_dict())
    return st, D


PER = (("Full 1994-20 Nov 2026", "1994-01-01", "2026-11-20"), ("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"))
LINES = (("v1.0 book", dict(sig=book)), ("v1.1 baseline", dict(sig=v11)),
         ("Module (threshold 2)", dict(sig=v11, cond=entry_ok[2], wait=True, new_exits=True)),
         ("Module (threshold 3)", dict(sig=v11, cond=entry_ok[3], wait=True, new_exits=True)),
         ("Entry block only", dict(sig=v11, cond=~blocked[2])), ("Green + KDJ wait only", dict(sig=v11, cond=wait_only, wait=True)),
         ("New exits only", dict(sig=v11, new_exits=True)))
RES, ALLT = {}, {}
for mode in ("close", "next open"):
    P(f"\n================ EXECUTION AT THE {'SIGNAL CLOSE' if mode == 'close' else 'NEXT OPEN (signals shifted one bar)'} ================")
    for lab, kw in LINES:
        key = f"{lab} | {mode}"; RES[key] = {}; ALLT[key] = {}
        P(f"\n{lab}")
        for nm, lo, hi in PER:
            s, D = run(lo, hi, nxt=(mode != "close"), **kw); RES[key][nm] = s; ALLT[key][nm] = D
            P(f"   {nm:22s} trades {s['trades']:3d} | total {s['total']:+7.1f}% | CAGR {s['cagr']:+5.2f}% | max drop {s['maxdd']:5.1f}% | win {s['win']:5.1f}% | PF {s['pf']}"
              f" | Sharpe {s['sharpe']:+.2f} | edge/yr {s['E']:+5.2f} | worst {s['worst']:+6.2f}% | exits {s['exits']}")
P4 = [p[0] for p in PER[1:5]]
P("\nREADING (fixed): better = edge a year above v1.1's in all four periods AND worst trade no worse in any (close execution)")
base = RES["v1.1 baseline | close"]
for lab, _ in LINES[2:]:
    r = RES[f"{lab} | close"]; e4 = sum(r[p]["E"] > base[p]["E"] for p in P4); w4 = all(r[p]["worst"] >= base[p]["worst"] for p in P4)
    r["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    P(f"   {lab:24s} edge above in {e4}/4 | worst no worse: {w4} -> BETTER: {e4 == 4 and w4}")

P("\nFALSE POSITIVES: v1.1 winning trades the module did not take (close execution)")
for lab in ("Module (threshold 2)", "Module (threshold 3)", "Entry block only"):
    for nm in P4 + ["R 2020-20 Nov 2026"]:
        b = ALLT["v1.1 baseline | close"][nm]; z = ALLT[f"{lab} | close"][nm]
        miss = b[~b.signal.isin(z.signal)]; w = miss[miss.raw > 0]; ls = miss[miss.raw <= 0]
        P(f"   {lab:22s} {nm:20s} v1.1 trades {len(b):3d}: winners dropped {len(w):3d} of {int((b.raw > 0).sum()):3d} (gave up {w.raw.sum() * 100:+6.1f}%)"
          f" | losers avoided {len(ls):3d} of {int((b.raw <= 0).sum()):3d} (saved {-ls.raw.sum() * 100:+6.1f}%)")

P("\nJAN 2022: the module day by day (warning parts a b c d, score, regime parts, entry_ok)")
f2 = F[2]
for day in ("2022-01-12", "2022-01-13", "2022-01-14", "2022-01-18", "2022-01-19", "2022-01-20", "2022-01-21", "2022-01-24", "2022-01-25", "2022-01-26", "2022-01-27", "2022-01-28"):
    r = f2.loc[day]
    P(f"   {day}: v1.1 signal {bool(v11[np.where(d == day)[0][0]])!s:5s} | warn {int(r.warn_rollover)}{int(r.warn_macd)}{int(r.warn_distrib)}{int(r.warn_volexp)} = {int(r.warning)}"
      f" | structure {bool(r.dt_structure)!s:5s} trend {bool(r.dt_trend)!s:5s} -> confirmed {bool(r.downtrend_confirmed)!s:5s} | green {bool(r.green)!s:5s} hook {bool(r.kdj_hook)!s:5s}"
      f" | entry_ok {bool(r.entry_ok)!s:5s} | EMAs above {int(r.ema_count)} | ADX {r.adx14:4.1f} +DI {r.pdi:4.1f} -DI {r.mdi:4.1f}")
for key in ("v1.1 baseline | close", "Module (threshold 2) | close", "Module (threshold 3) | close", "Entry block only | close", "New exits only | close"):
    D = ALLT[key]["R 2020-20 Nov 2026"]; x = D[(D.signal >= "2022-01-01") & (D.signal <= "2022-02-28")]
    P(f"   {key:32s}: " + ("; ".join(f"signal {r.signal} bought {r.entry} sold {r.exit} {r.raw * 100:+.2f}% ({r.why})" for r in x.itertuples()) or "no trade Jan-Feb 2022"))

P("\nHOW OFTEN THE REGIME IS ON (share of days, 1994-2026): confirmed downtrend "
  f"{F[2].downtrend_confirmed.mean() * 100:.0f}% | warning >= 2 {(F[2].warning >= 2).mean() * 100:.0f}% | blocked (threshold 2) {blocked[2].mean() * 100:.0f}%"
  f" | on v1.1 signal days: blocked {blocked[2][v11].mean() * 100:.0f}% (threshold 2), {blocked[3][v11].mean() * 100:.0f}% (threshold 3)")
json.dump(RES, open(os.path.join(OUTD, "optB_partZ_result_v1.json"), "w"), indent=1, default=str)
for key in ("v1.1 baseline | close", "Module (threshold 2) | close", "Module (threshold 3) | close"):
    ALLT[key]["Full 1994-20 Nov 2026"].to_csv(os.path.join(OUTD, f"optB_partZ_trades_{key.split(' |')[0].replace(' ', '_').replace('(', '').replace(')', '')}_v1.csv"), index=False)
P("\ndone")
