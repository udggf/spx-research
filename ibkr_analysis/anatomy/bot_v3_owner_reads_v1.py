"""PREREG_2026-11-28_bot-v3-owner-reads_v1.md: bot v3 on the owner's reads + Nison at his levels. Builds inputs, writes the descriptive
leave-one-out report on the 96, then freezes (FROZEN_2026-11-28_bot-v3.json). Never reads s045-s079 answers. Laptop only."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
cr = open(os.path.join(AN, "chart_reader_bot_v1.py"), encoding="utf8").read()
exec(cr.split("# ---- Test A")[0])                       # data with volume, bars, feats64, rules, read_tf, pivots, cm (Nison detector)
NAMES = ["solid1", "solid5", "star1", "short_dir", "long_dir", "long_pos", "rev_setup", "sup_d", "res_d", "sup_broken", "res_broken", "unclear",
         "D_body", "D_tails", "4h_body", "4h_tails", "1h_body", "1h_tails", "nison15", "nison1h", "m1_band", "gap"]


def solid(B):
    o, h, l, c = (B[k].values.astype(float) for k in "ohlc"); body = np.abs(c - o); rg = max(h[-1] - l[-1], 1e-9); med = max(np.median(body[-21:-1]), 1e-9)
    s = int(np.sign(c[-1] - o[-1])) if body[-1] / rg >= 0.6 and body[-1] >= 1.2 * med else 0
    star = int(body[-1] / rg <= 0.25 and body[-1] <= 0.5 * med); return s, star


def band_slope(B):
    c = B.c.values.astype(float); mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values
    return (c[-1] - mid[-1]) / max(2 * sd[-1], 1e-9), np.sign(mid[-1] - mid[-6])


def shape(B):
    o, h, l, c = B.o.values[-1], B.h.values[-1], B.l.values[-1], B.c.values[-1]; rg = max(h - l, 1e-9)
    return (c - o) / rg, ((min(o, c) - l) - (h - max(o, c))) / rg


def levels(d, t):
    B = bars(d, t, 15, 8, False).reset_index(drop=True); o, h, l, c = (B[k].values.astype(float) for k in "ohlc"); n = len(c)
    atr = max(np.mean((h - l)[-20:]), 1e-9); rg = np.maximum(h - l, 1e-9)
    Y = BY[days[di[d] - 1]]; lows, highs = [float(Y.l.min())], [float(Y.h.max())]
    pl = [i for i in range(5, n - 5) if l[i] == l[i - 5:i + 6].min()]; ph = [i for i in range(5, n - 5) if h[i] == h[i - 5:i + 6].max()]
    for i in pl:
        if (np.minimum(o[i], c[i]) - l[i]) / rg[i] >= 0.4 or sum(abs(l[j] - l[i]) <= 0.25 * atr for j in pl if j != i) >= 1: lows.append(l[i])
    for i in ph:
        if (h[i] - np.maximum(o[i], c[i])) / rg[i] >= 0.4 or sum(abs(h[j] - h[i]) <= 0.25 * atr for j in ph if j != i) >= 1: highs.append(h[i])
    last = float(BY[d][BY[d].m < t].c.iloc[-1])
    below = [x for x in lows if x < last]; above = [x for x in highs if x > last]
    sup_d = min((last - max(below)) / atr, 10) if below else 10.0; res_d = min((min(above) - last) / atr, 10) if above else 10.0
    sb = int(any(c[k] < L <= c[k - 1] for L in lows for k in range(n - 3, n))); rb = int(any(c[k] > H >= c[k - 1] for H in highs for k in range(n - 3, n)))
    return sup_d, res_d, sb, rb


def nison(B, sup_d, res_d):
    W = B.iloc[-40:].reset_index(drop=True)
    bb = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(W.itertuples())]
    sig = [s for s in cm.detect(bb, cm.Context(bb, dict(cm.DEFAULTS))) if s.bar_index >= len(bb) - 3 and s.context_satisfied and "window" not in s.name]
    if any(s.direction == "bullish" for s in sig) and sup_d < 1.0: return 1
    if any(s.direction == "bearish" for s in sig) and res_d < 1.0: return -1
    return 0


def v3(d, t):
    B1, B5, B15, B60, B240, BD = (bars(d, t, w, nd, fm) for w, nd, fm in ((1, 1, False), (5, 3, False), (15, 8, False), (60, 30, False), (240, 60, True), (390, 200, True)))
    s1, st1 = solid(B1); s5, _ = solid(B5)
    b1, sl1 = band_slope(B1); _, sl5 = band_slope(B5); b15, _ = band_slope(B15)
    bh, slh = band_slope(B60); b4, sl4 = band_slope(B240); bd, sld = band_slope(BD)
    short_dir = sl1 + sl5; long_dir = slh + sl4 + sld; long_pos = (bh + b4 + bd) / 3
    rev = 1 if (short_dir >= 1 and long_dir <= -1 and long_pos < 0) else -1 if (short_dir <= -1 and long_dir >= 1 and long_pos > 0) else 0
    sup_d, res_d, sb, rb = levels(d, t)
    unclear = int(abs(short_dir) < 2 and abs(b15) < 0.6 and s1 == 0 and sb == 0 and rb == 0)
    Db, Dt = shape(BD); Hb, Ht = shape(B240); hb, ht = shape(bars(d, t, 60, 30, True))
    T = BY[d]; gap = (T.o.iloc[0] / BY[days[di[d] - 1]].c.iloc[-1] - 1) * 100
    return [s1, s5, st1, short_dir, long_dir, long_pos, rev, sup_d, res_d, sb, rb, unclear, Db, Dt, Hb, Ht, hb, ht,
            nison(B15, sup_d, res_d), nison(B60, sup_d, res_d), b1, gap]


if __name__ == "__main__":
    au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
    exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])        # knnP, logP, kap (Claude's own code)
    EDITED = {"s014", "s016", "s022", "s024", "s040", "s041"}; CL = ["buy", "hold", "sell"]
    KD = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json"))); KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
    KT = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))
    rows = []
    for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
        a = json.load(open(f, encoding="utf8"))
        if int(a["mid"][1:]) >= 69: rows.append(dict(id=a["mid"], date=KD[a["mid"]]["date"], t=KD[a["mid"]]["t"], dir=a["dir"]))
    for i in range(45):
        j = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json"), encoding="utf8")); a = j.get("data", j)
        rows.append(dict(id=a["mid"], date=KS[a["mid"]]["date"], t=KS[a["mid"]]["t"], dir=a["dir"]))
    M = pd.DataFrame(rows); M["edited"] = M.id.isin(EDITED)
    TB = pd.DataFrame([dict(id=m, date=v["date"], t=v["t"], dir=json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{m}.json"), encoding="utf8"))["own"]) for m, v in sorted(KT.items())])
    X = np.nan_to_num(np.array([v3(r.date, r.t) for r in M.itertuples()], float)); XT = np.nan_to_num(np.array([v3(r.date, r.t) for r in TB.itertuples()], float))
    y = np.array([CL.index(x) for x in M.dir]); yt = np.array([CL.index(x) for x in TB.dir])
    pred = np.zeros(len(y), int)
    for i in range(len(y)):
        tr = np.arange(len(y)) != i; Xa, ya = np.vstack([X[tr], XT]), np.r_[y[tr], yt]
        pred[i] = (0.5 * knnP(Xa, ya, X[i:i + 1], 5) + 0.5 * logP(Xa, ya, X[i:i + 1], 1.5, it=500)).argmax()
    un = ~M.edited.values; tr_ = (y != 1) & (pred != 1)
    print(f"BOT v3 leave-one-out on the 96 (descriptive; frozen whatever it shows): kappa {kap(y, pred):+.3f} | unedited 90 {kap(y[un], pred[un]):+.3f} | "
          f"exact {np.mean(y == pred):.1%} | calls {np.bincount(pred, minlength=3).tolist()} (his {np.bincount(y, minlength=3).tolist()}) | same side where both trade {np.mean(y[tr_] == pred[tr_]):.0%} ({int(tr_.sum())})")
    print(f"   (references: v1 + rules +0.249 | Claude bot v2 +0.183 | Antigravity hybrid +0.325 / +0.344)")
    sd = X.std(0) + 1e-9; dz = (X[y == 0].mean(0) - X[y == 2].mean(0)) / sd
    print("   buys vs sells (standardised difference, + = higher on buys):", {n: round(float(z), 2) for n, z in sorted(zip(NAMES, dz), key=lambda a: -abs(a[1]))[:10]})
    print("   how often each read fires on the 96:", {n: f"{np.mean(X[:, k] != 0):.0%}" for k, n in enumerate(NAMES) if n in ("solid1", "solid5", "star1", "rev_setup", "sup_broken", "res_broken", "unclear", "nison15", "nison1h")})
    print("   holds: unclear fires on his holds", f"{np.mean(X[y == 1, 11]):.0%}", "vs his trades", f"{np.mean(X[y != 1, 11]):.0%}")
    keep = un; Xf, yf = np.vstack([X[keep], XT]), np.r_[y[keep], yt]
    json.dump(dict(frozen="2026-11-28", prereg="PREREG_2026-11-28_bot-v3-owner-reads_v1.md", inputs=NAMES, train_X=Xf.tolist(), train_y=yf.tolist(),
                   model="0.5*knnP(k=5) + 0.5*logP(L2=1.5, it=500), argmax over [buy, hold, sell]; functions in audit_ag_task3_v1.py; inputs v3() in bot_v3_owner_reads_v1.py"),
              open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"), "w"))
    print("FROZEN_2026-11-28_bot-v3.json written (training = 90 unedited + TB 30).")
