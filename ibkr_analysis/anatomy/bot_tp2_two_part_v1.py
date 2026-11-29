"""PREREG_2026-11-29_two-part-bot-tp2_v1.md: TP2 = side bot + timing bot with the 5 fixes. Laptop only (real trades via
owner_real_trades_decompose_v2.csv; never printed row by row).  py -3.14 -X utf8 bot_tp2_two_part_v1.py"""
import glob, json, os, sys, time
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); PB = os.path.join(IB, "paper_bots"); sys.path.insert(0, AN)
V = {"__name__": "botv3", "__file__": os.path.join(AN, "bot_v3_owner_reads_v1.py")}
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split(chr(10) + 'if __name__ == "__main__":')[0], V)
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read(); exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0], V)
hb = open(os.path.join(AN, "bot_rerun_clarif5_7_v1.py"), encoding="utf8").read()
V["HR"] = {}; exec("def hours_before(" + hb.split("def hours_before(")[1].split("\n\n\n")[0], V)
exec("def e2_exit(" + au.split("def e2_exit(")[1].split("\n\n\nrows = []")[0], V)
bars, v3, shape, BY, days, di, kap, e2_exit = (V[k] for k in ("bars", "v3", "shape", "BY", "days", "di", "kap", "e2_exit"))
CL = ["buy", "hold", "sell"]; SP = (8, 20, 60, 120, 250)


def ema(c, s): return pd.Series(c).ewm(span=s, adjust=False).mean().values
def cs(x, N): return pd.Series(x).ewm(alpha=1 / N, adjust=False).mean().values
def atr_of(B, n=20): return max(float(np.mean((B.h - B.l).values[-n:])), 1e-9)


def ema_feats(B, hold=True):
    c, h, l = (B[k].values.astype(float) for k in "chl"); E5 = np.array([ema(c, s)[-1] for s in SP])
    stack = float(sum(np.sign(E5[k] - E5[k + 1]) for k in range(4)))
    if not hold: return [stack]
    atr = atr_of(B); k = int(np.argmin(np.abs(E5 - c[-1]))); e = E5[k]; hl = 0
    if c[-1] > e and (l[-3:] <= e + 0.15 * atr).any(): hl = 1
    elif c[-1] < e and (h[-3:] >= e - 0.15 * atr).any(): hl = -1
    return [stack, hl, float(np.clip((c[-1] - e) / atr, -5, 5))]


def rsi(c, n=6):
    d = np.diff(c, prepend=c[0]); up, dn = cs(np.maximum(d, 0), n), cs(np.maximum(-d, 0), n); return float(100 * up[-1] / max(up[-1] + dn[-1], 1e-12))


def macd_h(B):
    c = B.c.values.astype(float); m = ema(c, 12) - ema(c, 26); return float(np.clip((m - ema(m, 9))[-1] / atr_of(B), -5, 5))


def new0(B):
    hi, lo, cl = (B[k].values.astype(float) for k in "hlc")
    def rsv(k):
        hh, ll = pd.Series(hi).rolling(k).max().values, pd.Series(lo).rolling(k).min().values
        return np.where(hh > ll, (cl - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    return cs(cs(rsv(8), 3), 3)[-1], cs(rsv(21), 5)[-1], cs(rsv(55), 5)[-1]


def boll(B):
    c = B.c.values.astype(float); mid = pd.Series(c).rolling(20).mean().values[-1]; sd = pd.Series(c).rolling(20).std(ddof=0).values[-1]
    return float(np.clip((c[-1] - mid) / max(2 * sd, 1e-9), -5, 5)), float(4 * sd / atr_of(B))


def swing_levels(B, tol_k=0.25):
    o, h, l, c = (B[k].values.astype(float) for k in "ohlc"); atr = atr_of(B, 14); lo, hi = [], []
    for k in range(1, len(B) - 1):
        rg = max(h[k] - l[k], 1e-9)
        if l[k] <= l[k - 1] and l[k] <= l[k + 1]: lo.append((l[k], (min(o[k], c[k]) - l[k]) / rg >= 0.4))
        if h[k] >= h[k - 1] and h[k] >= h[k + 1]: hi.append((h[k], (h[k] - max(o[k], c[k])) / rg >= 0.4))
    keep = lambda L: [v for v, t in L if t or sum(abs(v - w) <= tol_k * atr for w, _ in L) >= 2]
    return keep(lo), keep(hi), atr


def dist(p, lows, highs, atr):
    a = [x for x in highs if x > p]; b = [x for x in lows if x < p]
    return (min(10.0, (min(a) - p) / atr) if a else 10.0), (min(10.0, (p - max(b)) / atr) if b else 10.0)


def new_feats(d, t):
    B1, B5, B15 = bars(d, t, 1, 2, False), bars(d, t, 5, 6, False), bars(d, t, 15, 20, False)
    BH, BD = bars(d, t, 60, 60, False), bars(d, t, 390, 300, True)
    f = ema_feats(B1) + ema_feats(B5) + ema_feats(B15) + ema_feats(BH, False) + ema_feats(BD, False)
    cD = BD.c.values.astype(float); atrD = max(np.mean((BD.h - BD.l).values[-15:-1]), 1e-9); f.append(float(np.clip((cD[-1] - ema(cD, 60)[-1]) / atrD, -10, 10)))
    for B in (B1, B5): f += list(shape(B))
    # TP2 additions (22)
    p5, w5 = boll(B5); p15, w15 = boll(B15); f += [p5, p15, w15]
    f += [rsi(B1.c.values.astype(float)), rsi(B5.c.values.astype(float)), rsi(B15.c.values.astype(float))]
    f += [macd_h(B5), macd_h(B15), macd_h(BH)]
    n1, n5, n15 = new0(B1), new0(B5), new0(B15); f += [n1[1], n5[1], n15[0], n15[1], n15[2], float(max(n15) < 15), float(min(n15) > 85)]
    p = float(B1.c.values[-1]); Y = BY[days[di[d] - 1]]; yh, yl = float(Y.h.max()), float(Y.l.min())
    lo, hi, a1 = swing_levels(bars(d, t, 60, 20, False)); f += list(dist(p, lo + [yl], hi + [yh], a1))
    lo4, hi4, a4 = swing_levels(bars(d, t, 240, 10, False)); f += list(dist(p, lo4, hi4, a4))
    f += [float(np.clip((yh - p) / atrD, -10, 10)), float(np.clip((p - yl) / atrD, -10, 10))]
    return f


def feats(d, t): return v3(d, t) + new_feats(d, t)


# ---------------- labels ----------------
KD = json.load(open(os.path.join(PB, "replay_desk_key_v1.json"))); KS = json.load(open(os.path.join(PB, "spx_desk_key_LOCAL_ONLY.json")))
KT = json.load(open(os.path.join(PB, "teachback_key_v1_LOCAL_ONLY.json"))); KB = json.load(open(os.path.join(PB, "botcheck_key_LOCAL_ONLY.json")))
desk = []
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8")); desk.append(dict(id=a["mid"], date=KD[a["mid"]]["date"], t=int(KD[a["mid"]]["t"]), dir=a["dir"]))
for i in range(45):
    j = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json"), encoding="utf8")); a = j.get("data", j)
    desk.append(dict(id=a["mid"], date=KS[a["mid"]]["date"], t=int(KS[a["mid"]]["t"]), dir=a["dir"]))
for m, v in sorted(KT.items()):
    desk.append(dict(id=m, date=v["date"], t=int(v["t"]), dir=json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{m}.json"), encoding="utf8"))["own"]))
D = pd.DataFrame(desk)
BC = pd.DataFrame([dict(id=a["mid"], date=KB[a["mid"]]["date"], t=int(KB[a["mid"]]["t"]), dir=a["dir"])
                   for a in (json.load(open(f, encoding="utf8")) for f in sorted(glob.glob(os.path.join(AN, "botcheck_answers", "data", "users", "me", "b*.json"))))])
P = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv"))
P = P[(P.zone == "US hours") & (P.m > 570) & P.date.map(lambda d: d in di and di[d] >= 300)]
P["exm"] = P.exm.clip(upper=960)
R = P.drop_duplicates(["date", "m"])[["date", "m", "exm", "dr"]].rename(columns={"m": "t"}).reset_index(drop=True); R["t"] = R.t.astype(int)
ud = sorted(R.date.unique()); C = ud[int(0.7 * len(ud))]                                        # cutoff = first TEST day
R["test"] = R.date >= C
waits = []
for d, g in P.groupby("date"):
    if d not in set(R.date): continue
    pos = list(zip(g.m.astype(int), g.exm.astype(int))); ent = g.m.astype(int).values
    for e in ent:
        for k in range(5, 31, 5):
            m = e - k
            if m >= 575 and not any(a <= m < b for a, b in pos) and np.abs(ent - m).min() >= 4: waits.append(dict(date=d, t=m))
W = pd.DataFrame(waits).drop_duplicates().reset_index(drop=True); W["test"] = W.date >= C
Dtr = D[D.date < C].reset_index(drop=True)
GRID = pd.DataFrame([dict(date=d, t=m) for d in ud if d >= C for m in range(600, 931, 5)])
print(f"cutoff C = {C} | real entries train {int((~R.test).sum())} / test {int(R.test.sum())} on {len(ud)} days | waits train {int((~W.test).sum())} / test {int(W.test.sum())} "
      f"| desk in training {len(Dtr)} of {len(D)} | test grid {len(GRID)} | bot check {len(BC)}")

# ---------------- features (cached) ----------------
CACHE = os.path.join(AN, "tp2_feats_v1.parquet")
pts = pd.concat([D[["date", "t"]], R[["date", "t"]], W[["date", "t"]], BC[["date", "t"]], GRID]).drop_duplicates().reset_index(drop=True)
FC = pd.read_parquet(CACHE) if os.path.exists(CACHE) else None
if FC is None or len(FC) < len(pts):
    t0 = time.time(); rows = []
    for k, r in enumerate(pts.itertuples()):
        rows.append([r.date, int(r.t)] + feats(r.date, int(r.t)))
        if k % 1000 == 0: print(f"  features {k}/{len(pts)}  {time.time() - t0:.0f}s", flush=True)
    FC = pd.DataFrame(rows, columns=["date", "t"] + [f"x{i}" for i in range(len(rows[0]) - 2)]); FC.to_parquet(CACHE)
FX = {(r[0], int(r[1])): np.nan_to_num(np.array(r[2:], float), posinf=10, neginf=-10) for r in FC.itertuples(index=False)}
X = lambda df: np.array([FX[(d, int(t))] for d, t in zip(df.date, df.t)])
XD, XR, XW, XB, XG = X(Dtr), X(R), X(W), X(BC), X(GRID)
print("inputs:", XD.shape[1])


def fitlog(Xa, ya, lam=1.0, it=800, lr=0.05):
    mu, sd = Xa.mean(0), Xa.std(0) + 1e-9; Z = (Xa - mu) / sd; w = np.zeros(Z.shape[1]); b = 0.0
    sw = np.where(ya == 1, 0.5 / max(ya.mean(), 1e-9), 0.5 / max(1 - ya.mean(), 1e-9))
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b))); g = (p - ya) * sw; w -= lr * (Z.T @ g / len(ya) + lam * w); b -= lr * g.mean()
    return lambda Xb: 1 / (1 + np.exp(-(((Xb - mu) / sd) @ w + b)))


def auc(s1, s0): s1, s0 = np.asarray(s1), np.asarray(s0); return float(np.mean(s1[:, None] > s0[None, :]) + 0.5 * np.mean(s1[:, None] == s0[None, :]))
def ap(score, y):
    o = np.argsort(-score); y = np.asarray(y)[o]; tp = np.cumsum(y); return float(np.sum((tp / np.arange(1, len(y) + 1))[y == 1]) / max(y.sum(), 1))


tr = ~R.test.values; trw = ~W.test.values
sd_ = Dtr.dir != "hold"
side = fitlog(np.vstack([XD[sd_.values], XR[tr]]), np.r_[(Dtr.dir[sd_] == "buy").astype(float).values, (R.dr.values[tr] > 0).astype(float)])
XT = np.vstack([np.c_[XD, np.ones(len(XD))], np.c_[XR[tr], np.zeros(tr.sum())], np.c_[XW[trw], np.zeros(trw.sum())]])
yT = np.r_[(Dtr.dir != "hold").astype(float).values, np.ones(tr.sum()), np.zeros(trw.sum())]
timing = fitlog(XT, yT)
pnow = lambda Xq, desk=0: timing(np.c_[Xq, np.full(len(Xq), desk)])

if __name__ == "__main__":
    te = R.test.values; tew = W.test.values
    # ---- 1. cloning on TEST days
    ps = side(XR[te]); yb = R.dr.values[te] > 0
    FZ = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"))); Xf, yf = np.array(FZ["train_X"]), np.array(FZ["train_y"])
    P3 = 0.5 * V["knnP"](Xf, yf, XR[te][:, :22], 5) + 0.5 * V["logP"](Xf, yf, XR[te][:, :22], 1.5, it=500); p3 = P3[:, 0] / np.maximum(P3[:, 0] + P3[:, 2], 1e-9)
    s_auc, s_acc, v3_auc = auc(ps[yb], ps[~yb]), float(np.mean((ps >= 0.5) == yb)), auc(p3[yb], p3[~yb])
    sc = np.r_[pnow(XR[te]), pnow(XW[tew])]; yy = np.r_[np.ones(te.sum()), np.zeros(tew.sum())]; t_ap, base = ap(sc, yy), yy.mean()
    print(f"\n1. CLONING (TEST days from {C}): side AUC {s_auc:.3f} acc {s_acc:.1%} (buy share {yb.mean():.1%}; frozen v3 AUC {v3_auc:.3f}) | "
          f"timing PR-AUC {t_ap:.3f} vs chance {base:.3f} (x{t_ap / base:.2f}), timing AUC {auc(sc[yy == 1], sc[yy == 0]):.3f}")
    clone_ok = s_auc >= 0.60 and t_ap >= 1.25 * base
    # ---- 2. economic on the TEST-day grid
    rate = len(R[~R.test & (R.t >= 600) & (R.t <= 930)]) / (len(ud[:ud.index(C)]) * len(range(600, 931, 5)))
    pg = pnow(XG); thr = np.quantile(pg, 1 - rate); sg = np.where(side(XG) >= 0.5, 1, -1)
    c1 = {d: BY[d].set_index("m").c for d in GRID.date.unique()}
    mv = lambda d, a, b: (c1[d].get(min(b, 959)) / c1[d].get(a) - 1) * 100
    E2 = {}
    for k, r in enumerate(GRID.itertuples()):
        for s in (1, -1):
            ex = e2_exit(r.date, int(r.t), s); E2[(r.date, int(r.t), s)] = (s * mv(r.date, r.t - 1, ex - 1), s * mv(r.date, r.t - 1, r.t + 14), s * mv(r.date, r.t - 1, r.t + 59), ex)
    trades = []
    for d, g in GRID.assign(p=pg, s=sg).groupby("date"):
        flat = 0
        for r in g.itertuples():
            if r.t >= flat and r.p >= thr:
                e = E2[(d, int(r.t), int(r.s))]; trades.append(dict(date=d, t=int(r.t), s=int(r.s), e2=e[0], m15=e[1], m60=e[2])); flat = e[3]
    T = pd.DataFrame(trades); rg = np.random.default_rng(20261129); per = T.groupby("date").size()
    gl = {d: g for d, g in GRID.assign(s=sg).groupby("date")}
    rt = []
    for _ in range(2000):
        v = []
        for d, n in per.items():
            g = gl[d].iloc[rg.choice(len(gl[d]), n, replace=False)]; v += [E2[(d, int(a), int(b))][0] for a, b in zip(g.t, g.s)]
        rt.append(np.mean(v))
    rs = [np.mean([E2[(r.date, r.t, int(rg.choice([-1, 1])))][0] for r in T.itertuples()]) for _ in range(2000)]
    m_e2 = T.e2.mean(); p_t, p_s = float(np.mean(m_e2 > np.array(rt))), float(np.mean(m_e2 > np.array(rs)))
    print(f"2. ECONOMIC (TEST days): bot trades {len(T)} on {T.date.nunique()} days ({len(T) / GRID.date.nunique():.1f}/day; his train rate {rate * 67:.1f}/day) | "
          f"E2 mean {m_e2:+.3f}% right {np.mean(T.e2 > 0):.0%} | 15m {T.m15.mean():+.3f}% | 60m {T.m60.mean():+.3f}% | "
          f"beats random timing in {p_t:.1%} (random mean {np.mean(rt):+.3f}%), random side in {p_s:.1%}")
    edge_ok = m_e2 > 0 and p_t >= 0.95 and p_s >= 0.95
    # ---- Bot Check (descriptive)
    thr_d = np.quantile(pnow(XD, 1), (Dtr.dir == "hold").mean()); pb = np.where(pnow(XB, 1) < thr_d, 1, np.where(side(XB) >= 0.5, 0, 2))
    print(f"Bot Check 40 (descriptive, anchored to v3): kappa {kap(np.array([CL.index(x) for x in BC.dir]), pb):+.3f}, calls {np.bincount(pb, minlength=3).tolist()}")
    print(f"\nRESULT: CLONE {'PASS' if clone_ok else 'FAIL'} | EDGE {'PASS' if edge_ok else 'FAIL'} -> TP2 {'GOOD' if clone_ok and edge_ok else 'NOT GOOD'}")
    json.dump(dict(frozen="2026-11-29", prereg="PREREG_2026-11-29_two-part-bot-tp2_v1.md", cutoff=C, side_auc=s_auc, v3_side_auc=v3_auc, timing_ap=t_ap, timing_base=base,
                   e2_mean=m_e2, n_trades=len(T), p_random_timing=p_t, p_random_side=p_s, clone=clone_ok, edge=edge_ok,
                   note="rebuild: train on dates < cutoff with bot_tp2_two_part_v1.py; features cached in tp2_feats_v1.parquet"),
              open(os.path.join(AN, "FROZEN_2026-11-29_bot-tp2.json"), "w"), indent=1)
