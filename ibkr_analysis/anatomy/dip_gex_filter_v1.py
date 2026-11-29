"""PREREG_2026-11-27_dip-gex-filter_v1.md.  py -3.14 -I -X utf8 dip_gex_filter_v1.py <anatomy dir> <spy option parquet> <gex csv>"""
import os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A_, OPT_, GEXF = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(A_, "optB_partBA_sizing_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
argv0 = sys.argv; sys.argv = ["x", A_, OPT_]; G = {}; exec(compile(src, "ba", "exec"), G); sys.argv = argv0
d, c, vix, bs_call, dt_, TRIG, exit_k, skew, CO, n = (G[k] for k in ("d", "c", "vix", "bs_call", "dt_", "TRIG", "exit_k", "skew", "CO", "n"))
rng = np.random.default_rng(5)


def book(lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, min(t1 + 1, n - 1)):
        if i <= busy:
            continue
        for tg in ("A", "B", "C"):
            if TRIG[tg][0][i]:
                k = exit_k(i, TRIG[tg][3]); out.append((i, k, tg)); busy = k; break
    return out


def est(i, k, tg):
    m, md = TRIG[tg][1], TRIG[tg][2]; K = round(m * c[i]); T0 = (md + 2) / 365; el = (dt_[k] - dt_[i]).days
    p0 = bs_call(c[i], K, T0, skew(c[i], K, vix[i])) * 1.03; p1 = bs_call(c[k], K, max(T0 - el / 365, 0), skew(c[k], K, vix[k])) * 0.97
    return (p1 - p0) / p0


TR = book("2011-05-03", "2025-12-23"); need = set()
for i, k, tg in TR:
    if d[i] >= "2014-01-01":
        need.update(d[i:k + 1])
Q = ds.dataset(OPT_, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                                 filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def real(i, k, tg):
    m, md = TRIG[tg][1], TRIG[tg][2]
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))]); a = float(np.atleast_1d(ch.loc[K, "ask"])[0])
    kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


X = pd.read_csv(GEXF); X["date"] = X.date.astype(str).str[:10]; gx = X.set_index("date").gex
rank = gx.rolling(252, min_periods=120).apply(lambda s: (s[:-1] < s[-1]).mean() if len(s) > 1 else np.nan, raw=True)
rows = []
for i, k, tg in TR:
    prev = d[i - 1]
    if prev not in gx.index:
        continue
    r = real(i, k, tg) if d[i] >= "2014-01-01" else est(i, k, tg)
    if r is None:
        continue
    rows.append(dict(date=d[i], tg=tg, call=r * 100, spy=(c[k] / c[i] - 1) * 100, gex=gx[prev], low=bool(rank.get(prev, np.nan) < 1 / 3), vix=vix[i]))
T = pd.DataFrame(rows); T["neg"] = T.gex < 0; T["half"] = np.where(T.date < "2019-01-01", "2011-2018", "2019-2025")
print(f"dip-buy v2.0 trades with a GEX value: {len(T)} ({T.date.min()} .. {T.date.max()}); GEX < 0 at entry: {int(T.neg.sum())}; low third: {int(T.low.sum())}")
for grp in ("neg", "low"):
    print(f"\n== {grp}: {'previous-day GEX < 0' if grp == 'neg' else 'previous-day GEX in its lowest third (1 year)'}")
    for h, g in list(T.groupby("half")) + [("all", T)]:
        a, z = g[g[grp]], g[~g[grp]]
        print(f"  {h:9s} in group n {len(a):3d}: call {a.call.mean():+6.1f}% SPY {a.spy.mean():+5.2f}% win {(a.call > 0).mean() * 100:3.0f}% | "
              f"others n {len(z):3d}: call {z.call.mean():+6.1f}% SPY {z.spy.mean():+5.2f}% win {(z.call > 0).mean() * 100:3.0f}%")
    m = T[grp].values; dlt = T.call[m].mean() - T.call[~m].mean(); sims = [T.call.values[p].mean() - T.call.values[~p].mean() for p in (rng.permutation(m) for _ in range(10000))]
    print(f"  pooled call-return difference {dlt:+.1f} points, permutation p {(np.array(sims) >= dlt).mean():.3f}")
    print("  by trigger:", {tg: f"in {int(g[grp].sum())} ({g[g[grp]].call.mean():+.1f}%) vs out {int((~g[grp]).sum())} ({g[~g[grp]].call.mean():+.1f}%)" for tg, g in T.groupby("tg")})
T.to_csv(os.path.join(A_, "optB_out_v1", "dip_gex_filter_v1_trades.csv"), index=False)
