"""OPT-B Part BF: trigger D, calm dip BELOW the 200-day average (VIX < 30). PREREG ..., Part BF. Laptop.
py -3.14 -I -X utf8 optB_partBF_below200_calm_v1.py <anatomy dir> <spy option parquet>
Primary (unseen for this rule) 1994-2015: shares + Black-Scholes call estimate. 2016-2025 (seen): real SPY quotes, reported only."""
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
g = G["G"]; d, c, ac, B0, ex5, above200, two, skip12, trades_an = G["d"], G["c"], G["ac"], G["B0"], G["ex5"], G["above200"], G["two"], G["skip12"], G["trades"]
cum = g["cum"]; sma200 = g["sma200"]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
dt_ = pd.to_datetime(pd.Series(d))
below = B0(np.isfinite(sma200) & (ac < sma200))
D_SIG = B0((cum < 35) & below & (vix < 30))
D_SKIP = D_SIG & ~two & ~skip12
# sanity: F2 (no VIX condition) on 2016-23 must give Part F's 33 trades
F2 = B0((cum < 35) & below)
nF2 = len(trades_an(F2, "2016-01-04", "2023-12-29"))
P(f"CHECK: F2 rebuilt on 2016-23 = {nF2} trades (Playbook F reported 33)")
if nF2 != 33:
    sys.exit("STOP: engine does not reproduce F2")


def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs_call(S, K, T, sig, r=0.02):
    if T <= 0:
        return max(S - K, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return S * N(d1) - K * math.exp(-r * T) * N(d1 - v)


def est(i, k):
    S0 = K = c[i]; p0 = bs_call(S0, K, 7 / 365, vix[i] / 100) * 1.03; el = (dt_[k] - dt_[i]).days
    if el > 7:
        kk = max(j for j in range(i + 1, k + 1) if (dt_[j] - dt_[i]).days <= 7); return (max(c[kk] - K, 0) * 0.97 - p0) / p0
    return (bs_call(c[k], K, max(7 - el, 0) / 365, vix[k] / 100) * 0.97 - p0) / p0


def boot_lo(x, n=10000, seed=1):
    r = np.random.default_rng(seed); m = np.array([x[r.integers(0, len(x), len(x))].mean() for _ in range(n)]); return float(np.quantile(m, 0.05))


def rows(mask, lo, hi):
    return [dict(signal=d[i], exit=d[k], days=k - i, vix=round(float(vix[i]), 1), share=ac[k] / ac[i] - 1 - COMM / c[i], call_est=est(i, k)) for i, k in trades_an(mask, lo, hi)]


RES = {}
R = pd.DataFrame(rows(D_SIG, "1994-01-03", "2015-12-31")); R["y"] = R.signal.str[:4]
s = R.share.values; ce = R.call_est.values
yrs = R.groupby("y").share.agg(["count", "sum"]); yq = yrs[yrs["count"] >= 5]
crit = {
    "1_n>=30": len(R) >= 30,
    "2_share_mean>0_bound>0": bool(s.mean() > 0 and boot_lo(s) > 0),
    "3_share_wo2>0": bool(np.sort(s)[:-2].mean() > 0),
    "4_years_2/3_positive": bool(len(yq) > 0 and (yq["sum"] > 0).mean() >= 2 / 3),
    "5_call_est>0_and_wo2>0": bool(ce.mean() > 0 and np.sort(ce)[:-2].mean() > 0),
}
P(f"\nPRIMARY 1994-2015 (unseen for this rule): {len(R)} trades | shares mean {s.mean() * 100:+.2f}% (bound {boot_lo(s) * 100:+.2f}%, win {(s > 0).mean() * 100:.0f}%, "
  f"without 2 best {np.sort(s)[:-2].mean() * 100:+.2f}%, worst {s.min() * 100:+.1f}%) | est. ATM 1-week call mean {ce.mean() * 100:+.1f}% (win {(ce > 0).mean() * 100:.0f}%, "
  f"without 2 best {np.sort(ce)[:-2].mean() * 100:+.1f}%) | mean hold {R.days.mean():.1f} days")
P("   by year (shares total %, n): " + " | ".join(f"{y} {h.share.sum() * 100:+.1f} ({len(h)})" for y, h in R.groupby("y")))
P("   criteria: " + ", ".join(f"{k} {v}" for k, v in crit.items()))
P("   worst share trades: " + "; ".join(f"{r.signal}->{r.exit} VIX {r.vix} {r.share * 100:+.1f}%" for r in R.sort_values("share").head(4).itertuples()))
for nm, a, b in (("1994-2004", "1994", "2004"), ("2005-2015", "2005", "2015")):
    h = R[(R.y >= a) & (R.y <= b)]
    P(f"   {nm}: n {len(h)} shares {h.share.mean() * 100:+.2f}% win {(h.share > 0).mean() * 100:.0f}% | call est {h.call_est.mean() * 100:+.1f}%")
R.to_csv(os.path.join(OUTD, "optB_partBF_1994_2015_trades_v1.csv"), index=False)

# ---- real SPY quotes 2014-2025 (2014-15 unseen, 2016-25 seen) + estimator check ----
TT = trades_an(D_SIG, "2014-01-02", "2025-12-23"); TS = trades_an(D_SKIP, "2014-01-02", "2025-12-23")
need = set()
for i, k in TT + TS:
    need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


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


for lbl, T in (("rule D", TT), ("rule D + v1.2 EMA skips (descriptive)", TS)):
    out = [dict(signal=d[i], share=ac[k] / ac[i] - 1 - COMM / c[i], est=est(i, k), real=real(i, k)) for i, k in T]
    X = pd.DataFrame(out); miss = int(X.real.isna().sum()); X = X.dropna(); X["y"] = X.signal.str[:4]
    P(f"\n{lbl}, real SPY quotes 2014-2025: {len(X)} trades priced ({miss} missing) | call real {X.real.mean() * 100:+.1f}% (win {(X.real > 0).mean() * 100:.0f}%, "
      f"without 2 best {np.sort(X.real.values)[:-2].mean() * 100:+.1f}%) | estimate on the same {X.est.mean() * 100:+.1f}% | shares {X.share.mean() * 100:+.2f}%")
    for nm, a, b in (("2014-15 unseen", "2014", "2015"), ("2016-19", "2016", "2019"), ("2020-25", "2020", "2025")):
        h = X[(X.y >= a) & (X.y <= b)]
        if len(h):
            P(f"   {nm}: n {len(h)} call {h.real.mean() * 100:+.1f}% win {(h.real > 0).mean() * 100:.0f}% | shares {h.share.mean() * 100:+.2f}%")
    P("   by year (call mean, n): " + " | ".join(f"{y} {h.real.mean() * 100:+.0f}% ({len(h)})" for y, h in X.groupby("y")))
    RES[lbl] = dict(n=len(X), missing=miss, call_real=round(float(X.real.mean() * 100), 1), call_est=round(float(X.est.mean() * 100), 1), shares=round(float(X.share.mean() * 100), 2))
    if lbl == "rule D":
        reliable = X.est.mean() * 100 - X.real.mean() * 100 <= 15
        P(f"   estimator check: estimate {X.est.mean() * 100:+.1f}% vs real {X.real.mean() * 100:+.1f}% -> reliable (not > 15 points above): {reliable}")
        X.to_csv(os.path.join(OUTD, "optB_partBF_2014_2025_trades_v1.csv"), index=False)

holds = all(crit.values()) and reliable
P(f"\nVERDICT (fixed): trigger D HOLDS on unseen 1994-2015 = {holds}")
RES.update(primary=dict(n=len(R), share_mean=round(float(s.mean() * 100), 2), share_bound=round(boot_lo(s) * 100, 2), call_est=round(float(ce.mean() * 100), 1)),
           criteria=crit, estimator_reliable=bool(reliable), holds=bool(holds))
json.dump(RES, open(os.path.join(OUTD, "optB_partBF_result_v1.json"), "w"), indent=1, default=str)
P("done")
