"""One-shot test of the frozen v3 candidate on clean Pool D. See PREREG_2026-12-01_v3-oneshot-poolD_v1.md. Local only."""
import os, sys, math, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import claude_spy0dte_quotes_v1 as Q
P2 = os.path.join(AN, "ag_colab_chart_encoder_v1", "ag_m2_stage2_laptop_v1.py")
src = open(P2, encoding="utf8").read()
hooks = [("        ps = ms.predict(fR[te])\n", "        MODELS[tag] = (ms, mt)\n        ps = ms.predict(fR[te])\n"),
         ("    res_p = os.path.join(KIT_DIR, \"ag_m2_stage2_results_v3.json\")\n",
          "    CAP.update(dict(EMAP=EMAP, proj=proj, n_e=n_e, sim=sim, bw=band_walk_ema5_exit, tpx=tp_band_exit_min, bb5=bb5_map, bb15=bb15_map, rate_tr=rate_tr, ud=ud, C=C))\n    res_p = os.path.join(KIT_DIR, \"claude_v3_oneshot_rerun_results.json\")\n")]
for a, b in hooks:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
G = {"__file__": P2, "__name__": "oneshot", "MODELS": {}, "CAP": {}}
exec(compile(src, P2, "exec"), G); G["main"]()
C_ = G["CAP"]; ms, mt = G["MODELS"]["A100_v3_Emb_Only (27)"]
EMAP, proj, sim, bw = C_["EMAP"], C_["proj"], C_["sim"], C_["bw"]
dcs = G["day_clustered_stats"]
def feats(pts): return proj(np.array([EMAP[p] for p in pts], float))
# --- TRAIN-only threshold
tr_pts = [(d, t) for d in C_["ud"] if d < C_["C"] for t in range(600, 931, 5) if (d, t) in EMAP]
pg_tr = mt.predict(np.c_[feats(tr_pts), np.zeros(len(tr_pts))]); thr = float(np.quantile(pg_tr, 1.0 - C_["rate_tr"]))
print(f"\nTRAIN grid points {len(tr_pts)} | rate_tr {C_['rate_tr']:.4f} | threshold {thr:.4f}")
# --- Pool D (same construction as ag_v4_part1)
P1G = {"__file__": os.path.join(AN, "ag_v4_part1_market_poolD_v1.py"), "__name__": "p1"}
p1src = open(P1G["__file__"], encoding="utf8").read(); p1src = p1src.replace('if __name__ == "__main__":\n    main()', "")
exec(compile(p1src, P1G["__file__"], "exec"), P1G)
spy = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
pool_D, _ = P1G["build_pools"](spy)
pool = [d for d in pool_D if d in sim.by and any((d, t) in EMAP for t in range(600, 931, 5))]
print(f"Pool D {len(pool_D)} days | with v3 embeddings {len(pool)} ({pool[0]}..{pool[-1]})")
GRID = list(range(600, 931, 5))
R = {}   # (d, t) -> dict(p, s, ret by side for bandwalk, exm by side, e2_60, tp95)
for d in pool:
    pts = [(d, t) for t in GRID if (d, t) in EMAP]
    if not pts: continue
    F = feats(pts); p = mt.predict(np.c_[F, np.zeros(len(F))]); s = np.where(ms.predict(F) >= 0.5, 1, -1)
    for (dd, t), pi, si in zip(pts, p, s):
        rec = dict(p=float(pi), s=int(si))
        for sg in (1, -1):
            x = bw(d, t, sg, cap=60, thr=0.95); rec[f"bw{sg}"] = (sim.signed_ret(d, t, sg, x), x)
            x2 = sim.e2_exit_min(d, t, sg, cap=60); rec[f"e2{sg}"] = (sim.signed_ret(d, t, sg, x2), x2)
            x3 = C_["tpx"](sim, C_["bb5"], C_["bb15"], d, t, sg, cap=60, thr=0.95, use_15m=True); rec[f"tp{sg}"] = (sim.signed_ret(d, t, sg, x3), x3)
        R[(d, t)] = rec
def run(ex="bw", shift=None, side_override=None):
    out = []
    for d in pool:
        ts = [t for t in GRID if (d, t) in R]; flat = 0
        sel = [(t, R[(d, t)]["s"]) for t in ts if R[(d, t)]["p"] >= thr]
        if shift is not None and sel:   # day-block circular shift of the selected minutes, sides kept
            k = shift[d]; n = len(ts); sel = sorted((ts[(ts.index(t) + k) % n], s0) for t, s0 in sel)
        for t, s0 in sel:
            if t < flat: continue
            sg = side_override or s0
            r, x = R[(d, t)][f"{ex}{sg}"]
            if np.isfinite(r): out.append((d, t, sg, r, x)); flat = x
    return pd.DataFrame(out, columns=["date", "t", "s", "ret", "exm"])
T = run("bw")
mu, se, tcl, pv, nd = dcs(T.date.values, T.ret.values)
L = run("bw", side_override=1)
print(f"\n=== v3 one-shot, BandWalk exit: n={len(T)} trades on {T.date.nunique()} days | mean {mu:+.4f}% | t {tcl:+.2f} | win {(T.ret>0).mean():.0%} | long {(T.s>0).mean():.0%}")
# same minutes always long
same_long = np.array([R[(d, t)]["bw1"][0] for d, t in zip(T.date, T.t)])
print(f"    always-long at the same minutes {np.nanmean(same_long):+.4f}% -> model side minus always-long {mu - np.nanmean(same_long):+.4f}%")
rg = np.random.default_rng(20261201); null = []
for _ in range(2000):
    sh = {d: int(rg.integers(1, max(2, len([t for t in GRID if (d, t) in R])))) for d in pool}
    Z = run("bw", shift=sh); null.append(Z.ret.mean() if len(Z) else np.nan)
null = np.array(null); pb = float(np.nanmean(null >= mu))
print(f"    day-block shift null mean {np.nanmean(null):+.4f}% -> p = {pb:.3f}")
ds = T.groupby("date").ret.sum().sort_values(ascending=False); W = T[~T.date.isin(ds.index[:2])]
print(f"    without best 2 days: {W.ret.mean():+.4f}% (t {dcs(W.date.values, W.ret.values)[2]:+.2f})")
h = pool[len(pool) // 2]; print(f"    halves: {T[T.date < h].ret.mean():+.4f}% / {T[T.date >= h].ret.mean():+.4f}%")
for ex in ("e2", "tp"):
    X = run(ex); print(f"    [info] exit {ex}: n={len(X)} mean {X.ret.mean():+.4f}% t {dcs(X.date.values, X.ret.values)[2]:+.2f}")
CL = {(d, int(t)): float(c) for d, t, c in zip(spy.date, spy.m, spy.c)}
for lag in (0, 1):
    o = []
    for r in T.itertuples():
        if r.date < "2025-11-03": continue
        q = Q.load_day(r.date)
        if q is None: continue
        p = Q.price(q, int(r.t) + lag, min(int(r.exm) + lag, 959), "C" if r.s > 0 else "P", CL[(r.date, int(r.t) - 1)])
        if p: o.append(p["ret"])
    o = np.sort(np.array(o))
    if len(o) > 3:
        print(f"    options lag{lag}: n={len(o)} mean {o.mean():+.1f}% median {np.median(o):+.1f}% win {(o>0).mean():.0%} | without best 3 {o[:-3].mean():+.1f}% | flat $ {o.sum()/100*2305:+,.0f}")
passed = mu > 0 and tcl >= 2 and pb <= 0.05 and mu - np.nanmean(same_long) > 0
print(f"\nSPY-side pass conditions met: {passed} (option condition: see lag1 'without best 3' > 0)")
