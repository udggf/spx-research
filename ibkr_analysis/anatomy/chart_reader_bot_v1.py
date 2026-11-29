"""PREREG_2026-11-28_chart-reader-bot_v1.md: the copy bot with a chart reader (120+ candles a timeframe, Nison candle patterns, earlier
levels, swing structure, trend, band history, gaps, volume). Laptop only."""
import json, os, sys, glob, math
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
CM = r"C:\Users\ZheZheng Xin\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\rpm\b331ffcb\051d14be\plugin_01179tWxL8TwZa7MupTwaieP\skills\japanese-candlestick-agent\scripts"
sys.path.insert(0, CM)
import candle_metrics as cm  # noqa: E402  (Nison detector, unmodified)

# ---- unified clean 1m source, now with volume
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
top = src.split("# ---- examples")[0]
for a, b in (("c=h.close.values))", "c=h.close.values, v=h.volume.values))"), ("c=MM.close.values))", "c=MM.close.values, v=MM.volume.values))"),
             ('[["m", "o", "h", "l", "c"]]', '[["m", "o", "h", "l", "c", "v"]]'), ("c=gg.c.last()))", "c=gg.c.last(), v=gg.v.sum()))")):
    assert top.count(a) == 1, a; top = top.replace(a, b)
exec(top)
exec("def fit(" + src.split("def fit(")[1].split("ud = np.array")[0])
src2 = open(os.path.join(AN, "copy_model_v2_rules.py"), encoding="utf8").read()
exec("def rules(" + src2.split("def rules(")[1].split("\n\n\nexec(")[0])

RN = ["pat_bull", "pat_bear", "pat_indec", "pat_window", "to_res", "to_sup", "res_tests", "sup_tests", "brk_up", "brk_dn", "struct",
      "slope100", "r2_100", "vs_sma50", "bp_1ago", "bp_5ago", "reclaim_mid", "lost_mid", "squeeze", "gap_last", "gap_max10",
      "vol_last", "vol_3", "upvol20", "bp_now", "body_now"]
TFN = [tag for *_, tag in SPEC]


def pivots(x, kind, upto):
    out = []
    for i in range(5, upto):
        w = x[i - 5:i + 6]
        if (kind == "hi" and x[i] == w.max()) or (kind == "lo" and x[i] == w.min()): out.append(i)
    return out


def read_tf(B):
    n = 150 if len(B) > 600 else 120; B = B.iloc[-n:].reset_index(drop=True)
    o, h, l, c, v = (B[k].values.astype(float) for k in "ohlcv"); N = len(c)
    atr = max(np.mean((h - l)[-20:]), 1e-9)
    # 1. candle patterns (Nison), last 3 candles, context satisfied
    W = B.iloc[-40:].reset_index(drop=True)
    bars_ = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(W.itertuples())]
    sig = [s for s in cm.detect(bars_, cm.Context(bars_, dict(cm.DEFAULTS))) if s.bar_index >= len(bars_) - 3]
    pb = sum(s.direction == "bullish" and s.context_satisfied and "window" not in s.name for s in sig)
    pr = sum(s.direction == "bearish" and s.context_satisfied and "window" not in s.name for s in sig)
    pi = sum(s.direction == "indecision" for s in sig)
    pw = sum(s.name == "rising_window" for s in sig) - sum(s.name == "falling_window" for s in sig)
    # 2-3. levels and structure over the last 100 (pivots need 5 candles after them)
    L0 = max(0, N - 100); hh, ll = h[L0:], l[L0:]; ph, pl = pivots(hh, "hi", len(hh) - 5), pivots(ll, "lo", len(ll) - 5)
    above = [hh[i] for i in ph if hh[i] > c[-1]]; below = [ll[i] for i in pl if ll[i] < c[-1]]
    r_ = min(above) if above else None; s_ = max(below) if below else None
    to_res = min((r_ - c[-1]) / atr, 10) if r_ else 10.0; to_sup = min((c[-1] - s_) / atr, 10) if s_ else 10.0
    rt = sum(abs(hh[i] - r_) <= 0.25 * atr for i in ph) if r_ else 0; stt = sum(abs(ll[i] - s_) <= 0.25 * atr for i in pl) if s_ else 0
    lastph = hh[ph[-1]] if ph else np.inf; lastpl = ll[pl[-1]] if pl else -np.inf
    brk_up = int(any(c[-k] > lastph >= c[-k - 1] for k in range(1, 6))); brk_dn = int(any(c[-k] < lastpl <= c[-k - 1] for k in range(1, 6)))
    st = (np.sign(ll[pl[-1]] - ll[pl[-2]]) if len(pl) >= 2 else 0) + (np.sign(hh[ph[-1]] - hh[ph[-2]]) if len(ph) >= 2 else 0)
    # 4. trend
    y = c[-100:]; x = np.arange(len(y)); sl, ic = np.polyfit(x, y, 1); fitv = sl * x + ic
    r2 = 1 - np.sum((y - fitv) ** 2) / max(np.sum((y - y.mean()) ** 2), 1e-12); vs50 = (c[-1] - c[-50:].mean()) / atr
    # 5. band history
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values
    bp = (c - mid) / np.maximum(2 * sd, 1e-9); side = np.sign(c - mid)
    rec = int(side[-1] > 0 and any(side[-k] > 0 and side[-k - 1] <= 0 for k in range(1, 6)))
    lost = int(side[-1] < 0 and any(side[-k] < 0 and side[-k - 1] >= 0 for k in range(1, 6)))
    bw = 4 * sd; sq = bw[-1] / max(np.nanmedian(bw[-100:]), 1e-9)
    # 6. gaps
    gaps = (o[1:] - c[:-1]) / atr; gm = gaps[-10:][np.argmax(np.abs(gaps[-10:]))]
    # 7. volume
    med = max(np.median(v[-21:-1]), 1e-9); up = v[-20:][c[-20:] >= o[-20:]].sum() / max(v[-20:].sum(), 1e-9)
    rg = max(h[-1] - l[-1], 1e-9)
    return [pb, pr, pi, pw, to_res, to_sup, rt, stt, brk_up, brk_dn, st, sl * 100 / atr, r2, vs50, bp[-2], bp[-6], rec, lost, sq,
            gaps[-1], gm, v[-1] / med, v[-3:].mean() / med, up, bp[-1], (c[-1] - o[-1]) / rg]


def reader(d, t):
    out = []
    for w, nd, fm, tag in SPEC: out += read_tf(bars(d, t, w, nd, fm))
    return out


def v1_inputs(d, t):
    fv = []
    for w, nd, fm, tag in SPEC: fv += feats64(bars(d, t, w, nd, fm))
    return fv


NAMES = [f"{tf}_{n}" for tf in TFN for n in RN]

# ---- Test A: same 470 examples / folds
exec(src.split("# ---- examples")[1].split("S, F = [], []")[0])          # builds E (desk + his real US-hours entries; local only)
y = E.y.values; FA = []
for r in E.itertuples(): FA.append(v1_inputs(r.date, r.t) + rules(r.date, r.t)[0] + reader(r.date, r.t))
FA = np.nan_to_num(np.array(FA, float), posinf=10, neginf=-10)
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values
sets = {"v1": (list(range(60)), 0.2), "reader only": (list(range(70, FA.shape[1])), 1.0), "v1+rules+reader": (list(range(FA.shape[1])), 1.0),
        "v1+rules+reader (L2 0.2)": (list(range(FA.shape[1])), 0.2)}
print("examples", len(E), "| inputs", FA.shape[1])
print("TEST A held-out agreement (bar 68.8%):")
for nm, (cols, lam) in sets.items():
    p = np.zeros(len(y))
    for k in range(10):
        tr, te = fold != k, fold == k; p[te] = fit(FA[tr][:, cols], y[tr], lam)(FA[te][:, cols])
    ok = (p > 0.5) == (y == 1); print(f"   {nm:26s} all {ok.mean():.1%} | desk {ok[E.src.values == 'desk'].mean():.1%}")
R_ = FA[:, 70:]; mu, sdv = R_.mean(0), R_.std(0) + 1e-9; dz = (R_[y == 1].mean(0) - R_[y == 0].mean(0)) / sdv
top = np.argsort(-np.abs(dz))[:10]
print("   reader inputs that differ most between his buys and sells (standardised difference, + = higher on buys):")
for i in top: print(f"      {NAMES[i]:22s} {dz[i]:+.2f}   buys {R_[y == 1, i].mean():+.2f} | sells {R_[y == 0, i].mean():+.2f}")

# ---- Test B: 96 full-screen moments, 3-class leave-one-out
M = []
KD = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8"))
    if int(a["mid"][1:]) >= 69: M.append(dict(id=a["mid"], date=KD[a["mid"]]["date"], t=KD[a["mid"]]["t"], dir=a["dir"]))
KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
for f in sorted(glob.glob(os.path.join(AN, "spx_desk_answers", "data", "users", "me", "s*.json"))):
    j = json.load(open(f, encoding="utf8")); a = j.get("data", j)
    if int(a["mid"][1:]) <= 44: M.append(dict(id=a["mid"], date=KS[a["mid"]]["date"], t=KS[a["mid"]]["t"], dir=a["dir"]))
M = pd.DataFrame(M); CL = ["buy", "hold", "sell"]; yv = np.array([CL.index(x) for x in M.dir])
FB = np.nan_to_num(np.array([v1_inputs(r.date, r.t) + rules(r.date, r.t)[0] + reader(r.date, r.t) for r in M.itertuples()], float), posinf=10, neginf=-10)


def loo3(X, lam):
    n = len(yv); P = np.zeros((n, 3))
    for i in range(n):
        tr = np.arange(n) != i
        for k in range(3): P[i, k] = fit(X[tr], (yv[tr] == k).astype(float), lam)(X[i:i + 1])[0]
    return P.argmax(1)


def kappa(a, b):
    po = np.mean(a == b); pe = sum(np.mean(a == k) * np.mean(b == k) for k in range(3)); return (po - pe) / (1 - pe)


def boot_kappa(a, b, n=5000):
    rg = np.random.default_rng(20261128); ks = []
    for _ in range(n):
        ix = rg.integers(0, len(a), len(a)); ks.append(kappa(a[ix], b[ix]))
    return np.percentile(ks, [5, 95])


print(f"\nTEST B: {len(yv)} full-screen moments, mix buy/hold/sell {np.bincount(yv, minlength=3).tolist()} (bar kappa +0.338)")
PB = {}
for nm, cols, lam in (("v1+rules", list(range(70)), 0.2), ("v1+rules+reader", list(range(FB.shape[1])), 1.0),
                      ("v1+rules+reader (L2 0.2)", list(range(FB.shape[1])), 0.2), ("reader only", list(range(70, FB.shape[1])), 1.0)):
    pv = loo3(FB[:, cols], lam); PB[nm] = pv; lo, hi = boot_kappa(yv, pv)
    print(f"   {nm:26s} exact {np.mean(pv == yv):.1%} | kappa {kappa(yv, pv):+.3f} (90% {lo:+.2f}..{hi:+.2f}) | bot calls {np.bincount(pv, minlength=3).tolist()}")

# ---- Test C: money of the reader bot's calls (fixed 60), report only
QR = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v2.parquet"))
QS = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_spxdesk_v1.parquet"))


def f60(mid, t, right):
    Q = QS if mid.startswith("s") else QR; q = Q[Q.id == mid]; q1 = q[q.minute == t + 1]
    if not len(q1): return np.nan
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        jj = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(jj): return np.nan
        k0 = (jj.C - jj.P).abs().idxmin(); S0 = k0 + jj.loc[k0, "C"] - jj.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0)); s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    if (t + 1) not in s.index: return np.nan
    a0 = float(s.loc[t + 1].ask); x = s[(s.index <= t + 61) & (s.ask > 0)]
    return (max(np.nan_to_num(float(x.iloc[-1].bid)), 0) - a0) / a0 * 100 if a0 > 0 and len(x) else np.nan


pv = PB["v1+rules+reader"]; calls = [(r, CL[p]) for r, p in zip(M.itertuples(), pv) if CL[p] != "hold"]
C = np.array([f60(r.id, r.t, "C") for r, _ in calls]); P_ = np.array([f60(r.id, r.t, "P") for r, _ in calls])
bot = np.where(np.array([c == "buy" for _, c in calls]), C, P_); ok = np.isfinite(C) & np.isfinite(P_)
rg = np.random.default_rng(20261128); rnd = [np.where(rg.random(ok.sum()) < 0.5, C[ok], P_[ok]).mean() for _ in range(10000)]
print(f"\nTEST C reader bot: {ok.sum()} priced calls, fixed 60: {bot[ok].mean():+.1f}% a trade | random direction 95th pct {np.percentile(rnd, 95):+.1f}% | beats {np.mean(np.array(rnd) < bot[ok].mean()):.0%} of random")
pd.DataFrame(FB, columns=[f"v1_{i}" for i in range(60)] + [f"rule_{i}" for i in range(10)] + NAMES).assign(id=M.id.values, dir=M.dir.values).to_csv(
    os.path.join(AN, "chart_reader_bot_v1_inputs96.csv"), index=False)
