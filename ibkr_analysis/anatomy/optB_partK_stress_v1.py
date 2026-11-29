"""OPT-B Part K: crash-stress gauges as a skip on the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part K). Laptop.
python -I optB_partK_stress_v1.py <anatomy dir> <hf_gemini dir> <VIX_History.csv>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A, HF, VIXF = sys.argv[1:4]; OUTD = os.path.join(A, "optB_out_v1"); COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div.csv"))
d = S.date.astype(str).str[:10].values; n = len(S); c = S.close.values.astype(float)
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


nz = lambda x, v: np.nan_to_num(x, nan=v)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1)
sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (nz(cum, 1e9) < 35) & (nz(ac - sma200, -1) > 0); ex5 = nz(ac - sma5, -1) > 0


def series(frames, col, datecol="DATE", fmt=None):
    s = pd.concat(frames, ignore_index=True)
    dd = pd.to_datetime(s[datecol], format=fmt) if fmt else pd.to_datetime(s[datecol])
    s = pd.Series(s[col].values.astype(float), index=dd.dt.strftime("%Y-%m-%d")); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(d).values                                 # same-day value; NaN where the gauge has no row


rd = lambda f: pd.read_csv(os.path.join(HF, f))  # noqa: E731
vix = series([pd.read_csv(VIXF)], "CLOSE", fmt="%m/%d/%Y")
vix3m = series([rd("cboe_vix3m_daily_pre20251103.csv"), rd("ext_20260114/cboe_vix3m_daily_20251103_20260114.csv")], "CLOSE")
vix9d = series([rd("cboe_vix9d_daily_pre20251103.csv"), rd("ext_20260114/cboe_vix9d_daily_20251103_20260114.csv")], "CLOSE")
vvix = series([rd("cboe_vvix_daily_pre20251103.csv"), rd("ext_20260114/cboe_vvix_daily_20251103_20260114.csv")], "VVIX")
skew = series([rd("cboe_skew_daily_pre20251103.csv"), rd("ext_20260114/cboe_skew_daily_20251103_20260114.csv")], "SKEW")
gex = series([rd("batch4/squeezemetrics_dix_gex.csv")], "gex", datecol="date")
pcr = series([rd("batch3/cboe_putcall_daily.csv")], "total_pc_ratio", datecol="date")
h = pd.concat([pd.read_parquet(os.path.join(HF, "hyg_stock_1m_pre20251103.parquet")), pd.read_parquet(os.path.join(HF, "ext_20260114/hyg_stock_1m_20251103_20260114.parquet"))])
ts = pd.to_datetime(h.ts, utc=True).dt.tz_convert("America/New_York"); h = h.assign(day=ts.dt.strftime("%Y-%m-%d"), mins=ts.dt.hour * 60 + ts.dt.minute)
h = h[(h.mins >= 570) & (h.mins < 960)].sort_values("ts").groupby("day").close.last()
hyg = h.reindex(d).values; hyg50 = pd.Series(hyg).rolling(50, min_periods=45).mean().values


def p90(x):
    return pd.Series(x).rolling(252, min_periods=200).quantile(0.9).values


FL = {"K1 VIX >= VIX3M (inverted)": (nz(vix - vix3m, -1e9) >= 0, np.isfinite(vix3m)), "K2 VIX9D >= VIX": (nz(vix9d - vix, -1e9) >= 0, np.isfinite(vix9d)),
      "K3 VIX up 30%+ in 5 days": (nz(vix / shift(vix, 5) - 1, -1) >= 0.30, np.isfinite(vix)), "K4 GEX < 0 (dealers short gamma)": (nz(gex, 1) < 0, np.isfinite(gex)),
      "K5 VVIX above its 1-year 90th pct": (nz(vvix - p90(vvix), -1e9) > 0, np.isfinite(vvix)), "K6 SKEW above its 1-year 90th pct": (nz(skew - p90(skew), -1e9) > 0, np.isfinite(skew)),
      "K7 put/call above its 1-year 90th pct": (nz(pcr - p90(pcr), -1e9) > 0, np.isfinite(pcr)), "K8 HYG below its 50-day average": (nz(hyg50 - hyg, -1e9) > 0, np.isfinite(hyg50))}
k9 = FL["K1 VIX >= VIX3M (inverted)"][0] | FL["K2 VIX9D >= VIX"][0] | FL["K4 GEX < 0 (dealers short gamma)"][0]
FL["K9 any of K1, K2, K4"] = (k9, np.isfinite(vix3m) & np.isfinite(vix9d) & np.isfinite(gex))
WIN = (("W1 May 2011-2015", "2011-05-02", "2015-12-31"), ("W2 2016-2023", "2016-01-01", "2023-12-31"), ("W3 2024-Jan 2026", "2024-01-01", "2026-01-14"))


def run(lo, hi, mask):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25; T = []; pos = None
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos and ex5[t]:
            i = pos; raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; T.append(dict(entry=d[i], exit=d[t], i=i, raw=raw, exc=raw - (t - i) * mu252[i])); pos = None; done = True
        if pos is None and not done and mask[t] and t < t1:
            pos = t
    return pd.DataFrame(T), yrs


RES = {}; BOOKT = {}
for wn, lo, hi in WIN:
    T, yrs = run(lo, hi, book); BOOKT[wn] = (T, yrs)
    RES.setdefault("book", {})[wn] = dict(trades=len(T), mean=round(float(T.raw.mean() * 100), 3), E=round(float(T.exc.sum() * 100 / yrs), 2))
P("BOOK by window: " + " | ".join(f"{w}: n {v['trades']} mean {v['mean']:+.2f}% edge {v['E']:+.2f}" for w, v in RES["book"].items()))
P("\nGAUGES (flagged = the book rule's trades whose signal day showed stress; 'with skip' = the rule rerun skipping flagged days)")
for g, (flag, have) in FL.items():
    RES[g] = {}; ok_all = True; any_w = False
    for wn, lo, hi in WIN:
        T, yrs = BOOKT[wn]; hv = have[T.i.values]
        if hv.mean() < 0.9:
            P(f"  {g:38s} {wn}: no data"); continue
        any_w = True
        f = flag[T.i.values]; Tf, Tu = T[f], T[~f]
        T2, _ = run(lo, hi, book & ~flag); E2 = float(T2.exc.sum() * 100 / yrs) if len(T2) else 0.0
        r = dict(flagged=int(f.sum()), flagged_mean=round(float(Tf.raw.mean() * 100), 3) if len(Tf) else None, unflagged_mean=round(float(Tu.raw.mean() * 100), 3),
                 flagged_losers=int((Tf.raw < 0).sum()), E_book=RES["book"][wn]["E"], E_skip=round(E2, 2), trades_skip=int(len(T2)))
        RES[g][wn] = r
        good = (r["flagged"] > 0 and r["flagged_mean"] is not None and r["flagged_mean"] < 0 and E2 > RES["book"][wn]["E"]); ok_all &= good
        P(f"  {g:38s} {wn}: flagged {r['flagged']:2d} of {len(T):2d} (losers {r['flagged_losers']}) | flagged mean {(r['flagged_mean'] if r['flagged_mean'] is not None else float('nan')):+.2f}% vs others {r['unflagged_mean']:+.2f}% | edge a year {RES['book'][wn]['E']:+.2f} -> {E2:+.2f} with the skip")
    RES[g]["useful"] = bool(ok_all and any_w)
    P(f"  {g:38s} -> USEFUL: {ok_all and any_w}\n")
ALLB = pd.concat([BOOKT[w][0].assign(win=w) for w, _, _ in WIN]).sort_values("raw").head(10)
P("THE TEN WORST TRADES IN THESE WINDOWS: which gauges flagged them (Y = flagged, . = not, - = no data)")
P("   entry       result   " + " ".join(g.split()[0] for g in FL))
for x in ALLB.itertuples():
    i = x.i; P(f"   {x.entry} {x.raw * 100:+6.2f}%   " + "  ".join(("Y " if FL[g][0][i] else ". ") if FL[g][1][i] else "- " for g in FL) +
              f"   VIX {vix[i]:.1f} VIX3M {vix3m[i]:.1f} VIX9D {vix9d[i]:.1f} GEX {gex[i] / 1e9:+.1f}bn")
json.dump(RES, open(os.path.join(OUTD, "optB_partK_result_v1.json"), "w"), indent=1)
P("\ndone")
