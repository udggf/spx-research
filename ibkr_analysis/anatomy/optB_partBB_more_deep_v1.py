"""OPT-B Part BB: more deep-dip trades (looser depth / bases / trend), SPY. Laptop."""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
src = open(os.path.join(A, "optB_partAX_far_otm_v1.py"), encoding="utf-8").read().split("need = set()")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "ax", "exec"), G); sys.argv = argv0
d, c, ac, vix, ex5, B0, hv, VER, BIG = G["d"], G["c"], G["ac"], G["vix"], G["ex5"], G["B0"], G["hv"], G["VER"], G["BIG"]
GN = G["G"]["G"]; cum = G["cum"]; two, skip12, book, rtr = GN["two"], GN["skip12"], GN["book"], GN["rtr"]
n = len(d); sma200 = pd.Series(ac).rolling(200).mean().values; above = B0(ac > sma200)
ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
sdr = pd.Series(rtr).rolling(20).std().shift(1).values
deep0 = B0(ac < ma20 - 2 * sd20) | B0(rtr <= -1.5 * sdr); deep1 = B0(ac < ma20 - 1.5 * sd20) | B0(rtr <= -1.0 * sdr)
emaok = ~two & ~skip12
V = {"B0 current": VER["v1.2"] & deep0, "B1 looser depth": VER["v1.2"] & deep1, "B2 v1.1 base": (book & ~two) & deep0,
     "B3 book base": book & deep0, "B4 looser dip (RSI2 sum < 50)": B0(cum < 50) & above & emaok & deep0, "B5 any trend": B0(cum < 35) & emaok & deep0}
V = {k: v & ~hv for k, v in V.items()}
def trades(sig, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, t1 + 1):
        if i <= busy or not sig[i]: continue
        k = next((k for k in range(i + 1, min(i + 11, n)) if ex5[k]), min(i + 10, n - 1)); out.append((i, k)); busy = k
    return out
TT = {k: trades(v, "2014-01-02", "2025-12-23") for k, v in V.items()}
need = set(); [need.update(d[i:k + 1]) for v in TT.values() for i, k in v]
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
def call(i, k, m=1.02, md=7):
    if d[i] not in qd: return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))])
    if abs(K - m * c[i]) > max(2.0, 0.006 * c[i]): return None
    a = float(np.atleast_1d(ch.loc[K, "ask"])[0]); kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try: b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError: return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None
RES = {}
print("variant: trades/yr | winners | mean a trade 2014-19 / 2020-25 / all | money a year at 10% sizing 2014-19 / 2020-25 | shares 1994-2013 mean, winners (n)")
for k, v in V.items():
    rows = [(d[i], call(i, kk)) for i, kk in TT[k]]; rows = [(t, r) for t, r in rows if r is not None]
    a = np.array([r for t, r in rows if t < "2020"]); b = np.array([r for t, r in rows if t >= "2020"]); al = np.r_[a, b]
    ga = np.log(1 + 0.10 * a).sum() / 6 * 100; gb = np.log(1 + 0.10 * b).sum() / 6 * 100
    old = trades(v, "1994-01-03", "2013-12-31"); sh = np.array([ac[kk] / ac[i] - 1 - COMM / c[i] for i, kk in old])
    R = RES[k] = dict(n=len(al), per_year=round(len(al) / 12, 1), win=round(float((al > 0).mean() * 100)), a=round(float(a.mean() * 100), 1), b=round(float(b.mean() * 100), 1),
                      all=round(float(al.mean() * 100), 1), money_a=round(float(ga), 2), money_b=round(float(gb), 2), sh_old=round(float(sh.mean() * 100), 2), sh_win=round(float((sh > 0).mean() * 100)), sh_n=len(sh))
    print(f"  {k:30s} {R['per_year']:4.1f}/yr | {R['win']}% | {R['a']:+6.1f}% / {R['b']:+6.1f}% / {R['all']:+6.1f}% | {R['money_a']:+5.2f}% / {R['money_b']:+5.2f}% a year | {R['sh_old']:+.2f}%, {R['sh_win']}% ({R['sh_n']})")
b0 = RES["B0 current"]; best = None
for k, R in RES.items():
    if k == "B0 current": continue
    ok = R["money_a"] > b0["money_a"] and R["money_b"] > b0["money_b"] and R["a"] > 0 and R["b"] > 0 and R["sh_old"] > 0 and R["sh_win"] >= 60
    R["better"] = bool(ok); print(f"  {k}: BETTER {ok}")
    if ok and (best is None or R["per_year"] > RES[best]["per_year"]): best = k
print("RECOMMENDATION:", best or "keep B0")
json.dump(RES, open(os.path.join(OUTD, "optB_partBB_result_v1.json"), "w"), indent=1)
