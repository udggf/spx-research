"""OPT-B Part BG: puts on failed rallies below the 200-day average (P1 rally fade, P2 EMA20/60 rejection). PREREG ..., Part BG. Laptop.
py -3.14 -I -X utf8 optB_partBG_below200_puts_v1.py <anatomy dir> <spy option parquet>"""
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
g = G["G"]; d, c, ac, B0 = G["d"], G["c"], G["ac"], G["B0"]
cum, sma200, sma5, REJ = g["cum"], g["sma200"], g["sma5"], g["REJ"]
n = len(d)
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
dt_ = pd.to_datetime(pd.Series(d))
below = B0(np.isfinite(sma200) & (ac < sma200)); exb5 = B0(ac < sma5)
RULES = {"P1 rally fade": B0(below & (cum > 165)), "P2 EMA20/60 rejection": B0(below & (REJ[20] | REJ[60]))}


def trades(mask, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos, T = None, []
    for t in range(t0, n):
        done = False
        if pos is not None and t > pos and exb5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and t <= t1 and mask[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


# sanity: F1 on 2016-23 must give Playbook F's 25 trades, +0.81% (short, F had borrow; here without borrow, so slightly higher)
f1 = [(-(ac[k] / ac[i] - 1)) for i, k in trades(RULES["P1 rally fade"], "2016-01-04", "2023-12-29")]
P(f"CHECK: F1 rebuilt on 2016-23 = {len(f1)} trades, short mean {np.mean(f1) * 100:+.2f}% before costs (Playbook F: 25 trades, +0.81% after costs and borrow)")
if len(f1) != 25:
    sys.exit("STOP: engine does not reproduce F1")


def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_put(S, K, T, sig, r=0.02):
    if T <= 0:
        return max(K - S, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return K * math.exp(-r * T) * N(-(d1 - v)) - S * N(-d1)


def est(i, k):
    S0 = K = c[i]; p0 = bs_put(S0, K, 7 / 365, vix[i] / 100) * 1.03; el = (dt_[k] - dt_[i]).days
    if el > 7:
        kk = max(j for j in range(i + 1, k + 1) if (dt_[j] - dt_[i]).days <= 7); return (max(K - c[kk], 0) * 0.97 - p0) / p0
    return (bs_put(c[k], K, max(7 - el, 0) / 365, vix[k] / 100) * 0.97 - p0) / p0


def boot_lo(x, q=0.025, nb=10000, seed=1):
    r = np.random.default_rng(seed); m = np.array([x[r.integers(0, len(x), len(x))].mean() for _ in range(nb)]); return float(np.quantile(m, q))


ALL = {}
for nm, m in RULES.items():
    ALL[nm] = dict(primary=trades(m, "1994-01-03", "2015-12-31"), real=trades(m, "2014-01-02", "2025-12-23"))
need = set()
for v in ALL.values():
    for i, k in v["real"]:
        need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "put") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
P(f"put quotes loaded: {len(Q):,}")


def real(i, k):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= 7)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - c[i]))])
    if abs(K - c[i]) > 2.0:
        return None
    ea = float(np.atleast_1d(ch.loc[K, "ask"])[0]); kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - ea - 2 * CO) / ea


RES = {}
for nm, v in ALL.items():
    R = pd.DataFrame([dict(signal=d[i], exit=d[k], days=k - i, vix=round(float(vix[i]), 1), short=-(ac[k] / ac[i] - 1) - COMM / c[i], put_est=est(i, k)) for i, k in v["primary"]])
    R["y"] = R.signal.str[:4]; s = R.short.values; pe = R.put_est.values
    yq = R.groupby("y").short.agg(["count", "sum"]); yq = yq[yq["count"] >= 5]
    X = pd.DataFrame([dict(signal=d[i], short=-(ac[k] / ac[i] - 1) - COMM / c[i], est=est(i, k), real=real(i, k)) for i, k in v["real"]])
    miss = int(X.real.isna().sum()); X = X.dropna(); X["y"] = X.signal.str[:4]
    reliable = bool(len(X) and X.est.mean() - X.real.mean() <= 0.15)
    crit = {"1_n>=30": len(R) >= 30, "2_short_mean>0_bound97.5>0": bool(s.mean() > 0 and boot_lo(s) > 0), "3_short_wo2>0": bool(np.sort(s)[:-2].mean() > 0),
            "4_years_2/3": bool(len(yq) > 0 and (yq["sum"] > 0).mean() >= 2 / 3), "5_put_est>0_wo2>0": bool(pe.mean() > 0 and np.sort(pe)[:-2].mean() > 0),
            "6_estimator_ok": reliable}
    holds = all(crit.values())
    P(f"\n######## {nm}")
    P(f"PRIMARY 1994-2015 (unseen): {len(R)} trades | short shares {s.mean() * 100:+.2f}% (97.5% bound {boot_lo(s) * 100:+.2f}%, win {(s > 0).mean() * 100:.0f}%, "
      f"without 2 best {np.sort(s)[:-2].mean() * 100:+.2f}%, worst {s.min() * 100:+.1f}%) | est. ATM 1-week put {pe.mean() * 100:+.1f}% (win {(pe > 0).mean() * 100:.0f}%, "
      f"without 2 best {np.sort(pe)[:-2].mean() * 100:+.1f}%) | hold {R.days.mean():.1f} days")
    P("   by year (short total %, n): " + " | ".join(f"{y} {h.short.sum() * 100:+.1f} ({len(h)})" for y, h in R.groupby("y")))
    for a, b in (("1994", "2004"), ("2005", "2015")):
        h = R[(R.y >= a) & (R.y <= b)]
        P(f"   {a}-{b}: n {len(h)} short {h.short.mean() * 100:+.2f}% win {(h.short > 0).mean() * 100:.0f}% | put est {h.put_est.mean() * 100:+.1f}%")
    P(f"REAL SPY puts 2014-2025: {len(X)} priced ({miss} missing) | put {X.real.mean() * 100:+.1f}% (win {(X.real > 0).mean() * 100:.0f}%, without 2 best "
      f"{np.sort(X.real.values)[:-2].mean() * 100:+.1f}%) | estimate on the same {X.est.mean() * 100:+.1f}% | short shares {X.short.mean() * 100:+.2f}%")
    for a, b in (("2014", "2015"), ("2016", "2019"), ("2020", "2025")):
        h = X[(X.y >= a) & (X.y <= b)]
        if len(h):
            P(f"   {a}-{b}: n {len(h)} put {h.real.mean() * 100:+.1f}% win {(h.real > 0).mean() * 100:.0f}%")
    P("   criteria: " + ", ".join(f"{k} {vv}" for k, vv in crit.items()) + f" -> HOLDS {holds}")
    R.to_csv(os.path.join(OUTD, f"optB_partBG_{nm.split()[0]}_1994_2015_trades_v1.csv"), index=False)
    X.to_csv(os.path.join(OUTD, f"optB_partBG_{nm.split()[0]}_2014_2025_trades_v1.csv"), index=False)
    RES[nm] = dict(n=len(R), short=round(float(s.mean() * 100), 2), bound=round(boot_lo(s) * 100, 2), put_est=round(float(pe.mean() * 100), 1),
                   real_n=len(X), put_real=round(float(X.real.mean() * 100), 1), criteria=crit, holds=bool(holds))
json.dump(RES, open(os.path.join(OUTD, "optB_partBG_result_v1.json"), "w"), indent=1, default=str)
P("done")
