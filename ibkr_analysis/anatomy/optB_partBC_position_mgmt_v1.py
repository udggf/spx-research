"""OPT-B Part BC: position management for the deep-dip trigger (and the fear trigger, information only). Laptop.
py -3.14 -I -X utf8 optB_partBC_position_mgmt_v1.py <anatomy dir> <spy option parquet>"""
import io, contextlib, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partBB_more_deep_v1.py"), encoding="utf-8").read().split("TT = {k:")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "bb", "exec"), G)
sys.argv = argv0
d, c, ac, vix, ex5, B0, rtr, V, hv = G["d"], G["c"], G["ac"], G["vix"], G["ex5"], G["B0"], G["rtr"], G["V"], G["hv"]
GA = G["G"]; bs_call, dt_ = GA["bs_call"], GA["dt_"]; cum = G["cum"]
n = len(d); SIG_B = V["B0 current"]; SIG_A = B0(cum < 35) & hv


def x0(i):
    return next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1))


def exit_k(i, mode, tgt=0.01):
    k0 = x0(i) if mode["base"] == "X0" else min(i + 5, n - 1)
    k = k0
    if mode.get("target"):
        kt = next((j for j in range(i + 1, k0 + 1) if c[j] >= c[i] * (1 + tgt)), None)
        if kt is not None:
            k = min(k, kt)
    if mode.get("tstop"):
        k = min(k, i + 3)
    return k


B_MODES = {
    "M0 base": dict(m=1.02, md=7, base="X0"), "M1 fall >= 1%": dict(m=1.02, md=7, base="X0", minfall=True),
    "M2a ATM >= 14d": dict(m=1.00, md=14, base="X0"), "M2b 0.97x >= 21d": dict(m=0.97, md=21, base="X0"),
    "M3 time stop day 3": dict(m=1.02, md=7, base="X0", tstop=True), "M4 SPY +1% target": dict(m=1.02, md=7, base="X0", target=True),
    "M5 target + time stop": dict(m=1.02, md=7, base="X0", target=True, tstop=True),
    "M6 fall>=1% + ATM14d + target + stop": dict(m=1.00, md=14, base="X0", minfall=True, target=True, tstop=True)}
A_MODES = {"A base (5 days)": dict(m=1.05, md=30, base="X4"), "A time stop day 3": dict(m=1.05, md=30, base="X4", tstop=True),
           "A SPY +2% target": dict(m=1.05, md=30, base="X4", target=True), "A target + stop": dict(m=1.05, md=30, base="X4", target=True, tstop=True)}


def trades(sig, mode, lo, hi, tgt=0.01):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i] or (mode.get("minfall") and rtr[i] > -0.01):
            continue
        k = exit_k(i, mode, tgt); out.append((i, k)); busy = k
    return out


def skew(S, K, v):
    return v / 100 * min(max(0.80 - 2 * (K / S - 1), 0.55), 1.0)


def est(i, k, mode):
    K = round(mode["m"] * c[i]); T0 = (mode["md"] + 2) / 365; el = (dt_[k] - dt_[i]).days
    p0 = bs_call(c[i], K, T0, skew(c[i], K, vix[i])) * 1.03; p1 = bs_call(c[k], K, max(T0 - el / 365, 0), skew(c[k], K, vix[k])) * 0.97
    return (p1 - p0) / p0


ALLT = {}
for name, mode in list(B_MODES.items()) + list(A_MODES.items()):
    sig = SIG_A if name.startswith("A ") else SIG_B; tgt = 0.02 if name.startswith("A ") else 0.01
    ALLT[name] = (trades(sig, mode, "2014-01-02", "2025-12-23", tgt), mode)
need = set(); [need.update(d[i:k + 1]) for tl, _ in ALLT.values() for i, k in tl]
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def real(i, k, mode):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= mode["md"])
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mode["m"] * c[i]))])
    if abs(K - mode["m"] * c[i]) > max(2.0, 0.006 * c[i]):
        return None
    a = float(np.atleast_1d(ch.loc[K, "ask"])[0]); kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


RES = {}
P("1994-2013 (estimate) | 2014-2025 real quotes: n, winners, mean, money a year at 10% sizing 2014-19 / 2020-25, days held")
best = None
for name, (tl, mode) in ALLT.items():
    sig = SIG_A if name.startswith("A ") else SIG_B; tgt = 0.02 if name.startswith("A ") else 0.01
    old = trades(sig, mode, "1994-01-03", "2013-12-31", tgt); e = np.array([est(i, k, mode) for i, k in old]); e = e[np.isfinite(e)]
    rows = [(d[i], real(i, k, mode), k - i) for i, k in tl]; rows = [x for x in rows if x[1] is not None]
    a = np.array([r for t, r, _ in rows if t < "2020"]); b = np.array([r for t, r, _ in rows if t >= "2020"]); al = np.r_[a, b]
    ga = np.log(1 + 0.10 * a).sum() / 6 * 100; gb = np.log(1 + 0.10 * b).sum() / 6 * 100
    R = RES[name] = dict(est_n=len(e), est_mean=round(float(e.mean() * 100), 1), est_win=round(float((e > 0).mean() * 100)), n=len(al), win=round(float((al > 0).mean() * 100)),
                         mean=round(float(al.mean() * 100), 1), money_a=round(float(ga), 2), money_b=round(float(gb), 2), days=round(float(np.mean([h for _, _, h in rows])), 1))
    P(f"   {name:38s} est {R['est_mean']:+6.1f}% (win {R['est_win']}%, n {R['est_n']}) | real n {R['n']:3d} win {R['win']}% mean {R['mean']:+6.1f}% | money {R['money_a']:+5.2f}% / {R['money_b']:+5.2f}% a year | held {R['days']} d")
    if not name.startswith("A ") and name != "M0 base" and (best is None or R["est_mean"] > RES[best]["est_mean"]):
        best = name
m0 = RES["M0 base"]; ch = RES[best]
ok = ch["money_a"] > m0["money_a"] and ch["money_b"] > m0["money_b"]
RES["verdict"] = dict(chosen=best, confirmed=bool(ok))
P(f"\nCHOSEN on 1994-2013: {best} -> CONFIRMED vs M0 on real quotes (money a year in both halves): {ok}")
json.dump(RES, open(os.path.join(OUTD, "optB_partBC_result_v1.json"), "w"), indent=1)
P("done")
