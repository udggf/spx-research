"""OPT-B Part AR: high-VIX dip calls - unseen 1994-2013 (shares + Black-Scholes estimate), threshold sensitivity, status now. Laptop.
py -3.14 -I -X utf8 optB_partAR_highvix_explore_v1.py <anatomy dir> <spy option parquet>"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAN_bigday_calls_v1.py"), encoding="utf-8").read().split("# ---- supporting check")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "an", "exec"), G); sys.argv = argv0
g = G["G"]; d, c, ac, B0, ex5 = G["d"], G["c"], G["ac"], G["B0"], G["ex5"]; cum = g["cum"]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
dt_ = pd.to_datetime(pd.Series(d))


def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_call(S, K, T, sig, r=0.02):
    if T <= 0:
        return max(S - K, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return S * N(d1) - K * math.exp(-r * T) * N(d1 - v)


def trades(thr, lo, hi):
    sig = B0((cum < 35) & (vix >= thr)); t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]:
            continue
        k = next((k for k in range(i + 1, min(i + 60, len(d))) if ex5[k]), None)
        if k is None:
            continue
        out.append((i, k)); busy = k
    return out


def est(i, k):
    S0, K = c[i], c[i]; T0 = 7 / 365
    el = (dt_[k] - dt_[i]).days; T1 = max(7 - el, 0) / 365
    if el > 7:                                              # expiry passed before the exit: value at the expiry day (last close within 7 days)
        kk = max(j for j in range(i + 1, k + 1) if (dt_[j] - dt_[i]).days <= 7); return (max(c[kk] - K, 0) * 0.97 - bs_call(S0, K, T0, vix[i] / 100) * 1.03) / (bs_call(S0, K, T0, vix[i] / 100) * 1.03)
    p0 = bs_call(S0, K, T0, vix[i] / 100) * 1.03; p1 = bs_call(c[k], K, T1, vix[k] / 100) * 0.97
    return (p1 - p0) / p0


def summ(rows):
    r = np.array([x["call_est"] for x in rows]); s = np.array([x["share"] for x in rows])
    wo = np.sort(r)[:-2] if len(r) > 2 else np.array([np.nan])
    return dict(n=len(rows), share_mean=round(float(s.mean() * 100), 2), share_win=round(float((s > 0).mean() * 100)),
                call_est_mean=round(float(r.mean() * 100), 1), call_est_win=round(float((r > 0).mean() * 100)), call_est_wo2=round(float(np.nanmean(wo) * 100), 1))


RES = {}
# ---- AR1: estimator check on 2014-2025, then 1994-2013 ----
REAL = pd.read_csv(os.path.join(OUTD, "optB_partAQ_trades_v1.csv")); REAL = REAL[REAL.cell == "1.00 x | >=7d | X_rule"]
rows14 = [dict(signal=d[i], share=ac[k] / ac[i] - 1 - COMM / c[i], call_est=est(i, k)) for i, k in trades(30, "2014-01-02", "2025-12-23")]
s14 = summ(rows14); real_mean = float(REAL.r.mean() * 100)
P(f"AR1 estimator check 2014-2025 (VIX >= 30): estimate mean {s14['call_est_mean']:+.1f}% (n {s14['n']}, win {s14['call_est_win']}%) vs REAL quotes {real_mean:+.1f}% (n {len(REAL)}, win {(REAL.r > 0).mean() * 100:.0f}%)")
reliable = s14["call_est_mean"] - real_mean <= 15
P(f"   estimate reliable (not > 15 points above real): {reliable}")
rows94 = [dict(signal=d[i], exit=d[k], vix=round(float(vix[i]), 1), spy=round(float((c[k] / c[i] - 1) * 100), 2), share=ac[k] / ac[i] - 1 - COMM / c[i], call_est=est(i, k))
          for i, k in trades(30, "1994-01-03", "2013-12-31")]
s94 = summ(rows94)
holds = s94["share_mean"] > 0 and s94["share_win"] >= 60 and s94["call_est_mean"] > 0 and s94["call_est_wo2"] > 0
P(f"AR1 UNSEEN 1994-2013 (VIX >= 30): {s94['n']} trades | SPY shares mean {s94['share_mean']:+.2f}% a trade, win {s94['share_win']}% | "
  f"ESTIMATED ATM 1-week call mean {s94['call_est_mean']:+.1f}% (win {s94['call_est_win']}%, without 2 best {s94['call_est_wo2']:+.1f}%) -> HOLDS: {holds}"
  + ("" if reliable else " (estimate flagged unreliable)"))
T94 = pd.DataFrame(rows94); T94["y"] = T94.signal.str[:4]
P("   by year: " + " | ".join(f"{y}: n {len(h)} shares {h.share.mean() * 100:+.2f}% call~ {h.call_est.mean() * 100:+.0f}%" for y, h in T94.groupby("y")))
worst = T94.sort_values("share").head(4)
P("   worst share trades: " + "; ".join(f"{r.signal}->{r.exit} VIX {r.vix} SPY {r.spy:+.1f}%" for r in worst.itertuples()))
T94.to_csv(os.path.join(OUTD, "optB_partAR_1994_2013_trades_v1.csv"), index=False)
RES["AR1"] = dict(check_2014_25=s14, real_2014_25=round(real_mean, 1), reliable=bool(reliable), unseen_1994_2013=s94, holds=bool(holds))

# ---- AR2: threshold sensitivity on real quotes ----
sigs = {thr: trades(thr, "2014-01-02", "2025-12-23") for thr in (20, 25, 30, 35, 40)}
need = set()
for thr in sigs:
    for i, k in sigs[thr]:
        need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
P("\nAR2 threshold sensitivity (real quotes 2014-2025, ATM >= 7 d, sold at the dip-buy exit)")
RES["AR2"] = {}
for thr, TT in sigs.items():
    rr = []
    for i, k in TT:
        if d[i] not in qd:
            continue
        day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= 7)
        ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
        K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[i]))]); ea = float(np.atleast_1d(ch.loc[K, "ask"])[0])
        kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
        try:
            b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
        except KeyError:
            continue
        rr.append((b - ea - 2 * CO) / ea)
    rr = np.array(rr); wo = np.sort(rr)[:-2]
    RES["AR2"][thr] = dict(n=len(rr), mean=round(float(rr.mean() * 100), 1), win=round(float((rr > 0).mean() * 100)), wo2=round(float(wo.mean() * 100), 1))
    P(f"   VIX >= {thr}: n {len(rr):3d} | mean {rr.mean() * 100:+6.1f}% | winners {(rr > 0).mean() * 100:3.0f}% | without 2 best {wo.mean() * 100:+6.1f}%")

# ---- AR3: status now ----
last = int(np.where(np.isfinite(vix))[0][-1])
P(f"\nAR3 status at the last close with both SPY and VIX ({d[last]}): 2-day RSI sum {cum[last]:.1f} (dip < 35: {cum[last] < 35}), VIX {vix[last]:.2f} (>= 30: {vix[last] >= 30}) -> signal {bool(cum[last] < 35 and vix[last] >= 30)}")
for j in range(last - 4, last + 1):
    P(f"   {d[j]} close {c[j]:.2f} day {(ac[j] / ac[j - 1] - 1) * 100:+.2f}% RSI2 sum {cum[j]:.1f} VIX {vix[j]:.2f}")
P(f"   SPY data ends {d[-1]}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAR_result_v1.json"), "w"), indent=1, default=str)
P("done")
