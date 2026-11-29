"""PREREG_2026-11-28_must-haves-bot_v1.md: the copy bot on the owner's 8 must-haves (16 inputs) + his no-chase entry gate. Laptop only."""
import os, sys
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
cr = open(os.path.join(AN, "chart_reader_bot_v1.py"), encoding="utf8").read()
exec(cr.split("# ---- Test A")[0])                    # data with volume, read_tf, reader, v1_inputs, rules, fit, SPEC

MH = ["htf_band", "htf_slope", "m1_band", "m5_band", "mid_state", "body1", "body5", "brk", "lvl", "n_up_str", "n_dn_str", "flip", "gap",
      "since_open", "trend", "trend_abs"]
I = {tag: k for k, (*_, tag) in enumerate(SPEC)}; RI = {n: i for i, n in enumerate(RN)}


def must_haves(d, t):
    v1 = v1_inputs(d, t); ru = rules(d, t)[0]; rd = reader(d, t)
    V = lambda tf, k: v1[I[tf] * 10 + k]; R = lambda tf, n: rd[I[tf] * 26 + RI[n]]
    T = BY[d]; prevc = BY[days[di[d] - 1]].c.iloc[-1]; o0 = T.o.iloc[0]; last = T[T.m < t].c.iloc[-1]
    B15 = bars(d, t, 15, 8, False); atr15 = max(np.mean((B15.h - B15.l).values[-20:]), 1e-9)
    trend = R("1m", "struct") + R("15m", "struct") + R("1h", "struct")
    return [V("4h", 0) + V("D", 0), V("4h", 1) + V("D", 1), V("1m", 0), V("5m", 0),
            (ru[3] - ru[2]) + (R("5m", "reclaim_mid") - R("5m", "lost_mid")), V("1m", 6), V("5m", 6),
            (R("5m", "brk_up") - R("5m", "brk_dn")) + (R("15m", "brk_up") - R("15m", "brk_dn")),
            float(R("15m", "to_sup") < 0.5) - float(R("15m", "to_res") < 0.5), ru[0], ru[1], ru[5] - ru[4],
            (o0 / prevc - 1) * 100, (last - o0) / atr15, trend, abs(trend)]


# ---- Test A: 470 examples, 10 folds
exec(src.split("# ---- examples")[1].split("S, F = [], []")[0])
y = E.y.values
XA = np.nan_to_num(np.array([must_haves(r.date, r.t) for r in E.itertuples()], float), posinf=10, neginf=-10)
XV = np.nan_to_num(np.array([v1_inputs(r.date, r.t) for r in E.itertuples()], float))
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values; pA, pV = np.zeros(len(y)), np.zeros(len(y))
for k in range(10):
    tr, te = fold != k, fold == k; pA[te] = fit(XA[tr], y[tr], 1.0)(XA[te]); pV[te] = fit(XV[tr], y[tr], 0.2)(XV[te])
for nm, p in (("v1", pV), ("must-haves", pA)):
    ok = (p > 0.5) == (y == 1); print(f"TEST A {nm:11s} all {ok.mean():.1%} | desk {ok[E.src.values == 'desk'].mean():.1%}")
mu, sd = XA.mean(0), XA.std(0) + 1e-9
dz = (XA[y == 1].mean(0) - XA[y == 0].mean(0)) / sd
print("   buys vs sells (standardised difference, + = higher on his buys):", {n: round(float(z), 2) for n, z in sorted(zip(MH, dz), key=lambda a: -abs(a[1]))})

# ---- Test B: 96 full-screen moments
_b = cr.split("# ---- Test B: 96 full-screen moments, 3-class leave-one-out")[1].split("print(f\"\\nTEST B")[0]
exec(_b.split("FB = np.nan_to_num")[0]); exec("def loo3(" + _b.split("def loo3(")[1])   # moments M, labels yv, loo3, kappa, boot_kappa
XB = np.nan_to_num(np.array([must_haves(r.date, r.t) for r in M.itertuples()], float), posinf=10, neginf=-10)
m1b, m5b = XB[:, 2], XB[:, 3]
pv = loo3(XB, 1.0)
gate = pv.copy(); gate[(pv == 0) & ((m1b >= 1) | (m5b >= 1))] = 1; gate[(pv == 2) & ((m1b <= -1) | (m5b <= -1))] = 1
print(f"\nTEST B: {len(yv)} moments, mix {np.bincount(yv, minlength=3).tolist()} (bar kappa +0.338; v1 + rules was +0.249)")
for nm, p in (("must-haves", pv), ("must-haves + no-chase gate", gate)):
    lo, hi = boot_kappa(yv, p); print(f"   {nm:28s} exact {np.mean(p == yv):.1%} | kappa {kappa(yv, p):+.3f} (90% {lo:+.2f}..{hi:+.2f}) | bot calls {np.bincount(p, minlength=3).tolist()}")
own_chase = ((yv == 0) & ((m1b >= 1) | (m5b >= 1))) | ((yv == 2) & ((m1b <= -1) | (m5b <= -1)))
print(f"   his own Buy / Sell clicks that chased a stretch (the gate would hold): {int(own_chase.sum())} of {int((yv != 1).sum())}")
wfull = []
for k in range(3):
    Xa = XB; mu_, sd_ = Xa.mean(0), Xa.std(0) + 1e-9; Z = (Xa - mu_) / sd_; yy = (yv == k).astype(float)
    w = np.linalg.lstsq(Z.T @ Z + 96 * np.eye(Z.shape[1]), Z.T @ (yy - yy.mean()), rcond=None)[0]; wfull.append(w)
print("   what pushes the bot to Buy (vs Sell), ridge weights on all 96:", {n: round(float(a - b), 2) for n, a, b in sorted(zip(MH, wfull[0], wfull[2]), key=lambda z: -abs(z[1] - z[2]))[:8]})

# ---- Test C: money, fixed 60
exec(cr.split("# ---- Test C: money of the reader bot's calls (fixed 60), report only")[1].split("pv = PB[")[0])
for nm, p in (("must-haves", pv), ("+ gate", gate)):
    calls = [(r, CL[q]) for r, q in zip(M.itertuples(), p) if CL[q] != "hold"]
    C = np.array([f60(r.id, r.t, "C") for r, _ in calls]); P_ = np.array([f60(r.id, r.t, "P") for r, _ in calls])
    bot = np.where(np.array([c == "buy" for _, c in calls]), C, P_); ok = np.isfinite(C) & np.isfinite(P_)
    rg = np.random.default_rng(20261128); rnd = np.array([np.where(rg.random(ok.sum()) < 0.5, C[ok], P_[ok]).mean() for _ in range(10000)])
    print(f"TEST C {nm:11s}: {ok.sum()} priced calls, fixed 60 {bot[ok].mean():+.1f}% a trade | random 95th {np.percentile(rnd, 95):+.1f}% | beats {np.mean(rnd < bot[ok].mean()):.0%} of random")
pd.DataFrame(XB, columns=MH).assign(id=M.id.values, dir=M.dir.values, bot=[CL[q] for q in pv], bot_gate=[CL[q] for q in gate]).to_csv(
    os.path.join(AN, "must_haves_bot_v1_96.csv"), index=False)
