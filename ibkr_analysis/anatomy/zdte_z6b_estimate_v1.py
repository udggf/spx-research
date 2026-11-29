"""Z6b: formula estimate of the morning-after-fear same-day call on 1994-2015 (PREREG_2026-11-26_zdte-search_v1.md, section Z6b). Laptop.
py -3.14 -I -X utf8 zdte_z6b_estimate_v1.py <anatomy dir> <spy option parquet>"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd

A, OPT = sys.argv[1:3]; OUT = os.path.join(A, "optB_out_v1", "zdte_v1")
LOG = open(os.path.join(OUT, "z6b.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, TR, vix = NS["d"], NS["c"], NS["TR"], NS["vix"]; sig = np.asarray(TR["A"]["sig"], bool); n = len(d)
px = pd.read_csv(os.path.join(A, "optB_out_v1", "stitched_daily_now.csv")); o = px.open.values.astype(float)
Z = pd.read_csv(os.path.join(OUT, "z6_trades.csv")); Z = Z[Z.sig].dropna(subset=["0935_1555_r"])
unit = Z.vix_sig / 100 / np.sqrt(252); k = float((Z["0935_pct_spot"] / unit).mean())
P(f"k from the {len(Z)} real trades: call ask = {k:.3f} x one-day sigma implied by the signal day's VIX (range {float((Z['0935_pct_spot'] / unit).min()):.2f} .. {float((Z['0935_pct_spot'] / unit).max()):.2f})")
est = (np.maximum(Z.spy_0935_1555, 0) * 0.99 - k * unit) / (k * unit)
P(f"estimator check on the 15 real days: estimated mean {100 * est.mean():+.1f}% against the real {100 * Z['0935_1555_r'].mean():+.1f}% (difference {100 * (est.mean() - Z['0935_1555_r'].mean()):+.1f} points); "
  f"day-by-day correlation {np.corrcoef(est, Z['0935_1555_r'])[0, 1]:.2f}")
reliable = abs(100 * (est.mean() - Z["0935_1555_r"].mean())) <= 15
rng = np.random.default_rng(26)


def run(lo, hi, lab):
    ks = [i for i in range(n - 1) if sig[i] and lo <= d[i] <= hi and np.isfinite(vix[i])]
    if len(ks) < 5:
        P(f"{lab}: {len(ks)} days"); return None
    roc = np.array([c[i + 1] / o[i + 1] - 1 for i in ks]); u = np.array([vix[i] / 100 / np.sqrt(252) for i in ks]); r = (np.maximum(roc, 0) * 0.99 - k * u) / (k * u)
    ep = []; e = 0; last = None
    for i in ks:
        if last is not None and i - last >= 10:
            e += 1
        ep.append(e); last = i
    g = pd.DataFrame(dict(r=r, ep=ep)).groupby("ep").r.agg(["sum", "size"]); S_, N_ = g["sum"].values, g["size"].values; m = len(g)
    idx = rng.integers(0, m, (10000, m)); bm = S_[idx].sum(1) / N_[idx].sum(1)
    s = dict(n=len(ks), episodes=m, mean=round(100 * float(r.mean()), 1), median=round(100 * float(np.median(r)), 1), win=round(100 * float((r > 0).mean()), 1), lb95=round(100 * float(np.percentile(bm, 5)), 1),
             wo2=round(100 * float(np.sort(r)[:-2].mean()), 1), ep_pos=round(100 * float((g["sum"] > 0).mean()), 0), spy_oc_bp=round(1e4 * float(roc.mean()), 1), up_days=round(100 * float((roc > 0).mean()), 0),
             premium_pct=round(100 * float((k * u).mean()), 2))
    P(f"{lab}: N {s['n']} ({s['episodes']} episodes) | SPY open->close {s['spy_oc_bp']:+.1f} bp, up {s['up_days']:.0f}% | premium {s['premium_pct']}% of SPY | est. return mean {s['mean']:+.1f}% median {s['median']:+.1f}% "
      f"winners {s['win']}% | bound95 {s['lb95']:+.1f} | wo2 {s['wo2']:+.1f} | episodes positive {s['ep_pos']:.0f}%")
    return s


RES = dict(k=k, reliable=bool(reliable))
for lo, hi, lab in (("1994-01-01", "2015-12-31", "1994-2015 (the test)"), ("1994-01-01", "2004-12-31", "  1994-2004"), ("2005-01-01", "2015-12-31", "  2005-2015"),
                    ("2016-01-01", "2023-12-31", "2016-2023, all 29 signal days (estimate; 15 of them are the real trades)"), ("2024-01-01", "2026-12-31", "2024-2026 (estimate)")):
    RES[lab.strip()] = run(lo, hi, lab)
a, h1, h2 = RES["1994-2015 (the test)"], RES["1994-2004"], RES["2005-2015"]
sup = bool(reliable and a and a["mean"] > 0 and a["lb95"] > 0 and a["wo2"] > 0 and h1 and h2 and h1["mean"] > 0 and h2["mean"] > 0)
RES["SUPPORTS"] = sup; P(f"\nestimator reliable: {reliable}; Z6b SUPPORTS the lead: {sup}")
json.dump(RES, open(os.path.join(OUT, "z6b_result.json"), "w"), indent=1, default=str); P("done")
