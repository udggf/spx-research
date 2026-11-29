"""PREREG_2026-11-28_bot-v3-2-own-misses_v1.md: bot v3.2. Bug check on the 96 (flattered, not evidence), then freeze. Laptop only."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split(chr(10) + 'if __name__ == "__main__":')[0])   # v3(), bars, cm
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])
NAMES2 = NAMES + ["abs_gap", "ext_max", "ext_min", "os_down", "ob_up", "mid_hold", "eng1", "eng5"]
I2 = {n: k for k, n in enumerate(NAMES2)}


def engulf(B):
    W = B.iloc[-40:].reset_index(drop=True)
    bb = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(W.itertuples())]
    for s in cm.detect(bb, cm.Context(bb, dict(cm.DEFAULTS))):
        if s.bar_index == len(bb) - 1 and s.context_satisfied and s.name in ("bullish_engulfing", "bearish_engulfing"):
            return 1 if s.name.startswith("bull") else -1
    return 0


def held_mid(B1, B5):
    def side(B):
        c = B.c.values.astype(float); mid = pd.Series(c).rolling(20).mean().values; return np.sign(c[-1] - mid[-1]), mid
    s1, mid1 = side(B1); s5, _ = side(B5)
    if s1 != s5 or s1 == 0: return 0
    c = B1.c.values.astype(float); sd = pd.Series(c).rolling(20).std(ddof=0).values; lo, hi = B1.l.values[-5:], B1.h.values[-5:]
    touch = np.any(lo - mid1[-5:] <= 0.1 * sd[-5:]) if s1 > 0 else np.any(mid1[-5:] - hi <= 0.1 * sd[-5:])
    return int(s1) if touch else 0


def v32(d, t):
    f = v3(d, t)
    B1, B5 = bars(d, t, 1, 1, False), bars(d, t, 5, 3, False)
    bps = [band_slope(bars(d, t, w, nd, fm))[0] for w, nd, fm in ((15, 8, False), (60, 30, False), (240, 60, True), (390, 200, True))]
    lp, sdir = f[NAMES.index("long_pos")], f[NAMES.index("short_dir")]
    return f + [abs(f[NAMES.index("gap")]), max(bps), min(bps), int(lp < -0.6 and sdir <= -1), int(lp > 0.6 and sdir >= 1), held_mid(B1, B5), engulf(B1), engulf(B5)]


def predict(Xtr, ytr, Xte):
    Pk = knnP(Xtr, ytr, Xte, 5); Pl = logP(Xtr, ytr, Xte, 1.5, it=500); P = 0.5 * Pk + 0.5 * Pl; out = P.argmax(1)
    for i in range(len(Xte)):
        strong = Xte[i, I2["solid1"]] != 0 or Xte[i, I2["eng1"]] != 0 or Xte[i, I2["eng5"]] != 0
        sk, sl = Pk[i].argmax(), Pl[i].argmax()
        if strong and sk != sl and 1 not in (sk, sl): out[i] = sl
    return out


if __name__ == "__main__":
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
    TB = pd.DataFrame([dict(date=v["date"], t=v["t"], dir=json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{m}.json"), encoding="utf8"))["own"]) for m, v in sorted(KT.items())])
    X = np.nan_to_num(np.array([v32(r.date, r.t) for r in M.itertuples()], float)); XT = np.nan_to_num(np.array([v32(r.date, r.t) for r in TB.itertuples()], float))
    y = np.array([CL.index(x) for x in M.dir]); yt = np.array([CL.index(x) for x in TB.dir]); p = np.zeros(len(y), int)
    for i in range(len(y)):
        tr = np.arange(len(y)) != i; p[i] = predict(np.vstack([X[tr], XT]), np.r_[y[tr], yt], X[i:i + 1])[0]
    un = ~M.edited.values; both = (y != 1) & (p != 1); mix = np.bincount(p, minlength=3)
    print(f"BUG CHECK on the 96 (FLATTERED - the fixes were designed on these misses; not evidence): kappa {kap(y, p):+.3f} | unedited {kap(y[un], p[un]):+.3f} | "
          f"calls {mix.tolist()} (his {np.bincount(y, minlength=3).tolist()}) | same side where both trade {np.mean(p[both] == y[both]):.0%} ({int(both.sum())}) | "
          f"degenerate (> 85% one class): {mix.max() / mix.sum() > 0.85}")
    print("   new inputs fire on the 96:", {n: f"{np.mean(X[:, I2[n]] != 0):.0%}" for n in ("os_down", "ob_up", "mid_hold", "eng1", "eng5")}, "| abs_gap mean", round(float(X[:, I2['abs_gap']].mean()), 2))
    keep = un
    json.dump(dict(frozen="2026-11-28", prereg="PREREG_2026-11-28_bot-v3-2-own-misses_v1.md", inputs=NAMES2, train_X=np.vstack([X[keep], XT]).tolist(),
                   train_y=np.r_[y[keep], yt].tolist(), model="predict() in bot_v3_2_own_misses_v1.py; inputs v32()"),
              open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3-2.json"), "w"))
    print("FROZEN_2026-11-28_bot-v3-2.json written (training = 90 unedited + TB 30).")
