"""PREREG_2026-11-29_two-part-bot_v1.md: TP1 = side bot + timing bot. Laptop only (real entries via the 470-set loader; never printed).
py -3.14 -X utf8 bot_tp1_two_part_v1.py"""
import glob, json, os, sys, time
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); PB = os.path.join(IB, "paper_bots"); sys.path.insert(0, AN)
V = {"__name__": "botv3", "__file__": os.path.join(AN, "bot_v3_owner_reads_v1.py")}
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split(chr(10) + 'if __name__ == "__main__":')[0], V)
exec(V["src"].split("# ---- examples")[1].split("S, F = [], []")[0], V)                 # E: desk + his real US-hours entries
bars, v3, shape, BY, days, di = V["bars"], V["v3"], V["shape"], V["BY"], V["days"], V["di"]
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read(); exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0], V)
kap = V["kap"]; CL = ["buy", "hold", "sell"]
SP = (8, 20, 60, 120, 250)


def ema(c, s): return pd.Series(c).ewm(span=s, adjust=False).mean().values


def ema_feats(B, hold=True):
    c, h, l = (B[k].values.astype(float) for k in "chl"); E5 = np.array([ema(c, s)[-1] for s in SP])
    stack = float(sum(np.sign(E5[k] - E5[k + 1]) for k in range(4)))
    if not hold: return [stack]
    atr = max(np.mean((h - l)[-20:]), 1e-9); k = int(np.argmin(np.abs(E5 - c[-1]))); e = E5[k]; hl = 0
    if c[-1] > e and (l[-3:] <= e + 0.15 * atr).any(): hl = 1
    elif c[-1] < e and (h[-3:] >= e - 0.15 * atr).any(): hl = -1
    return [stack, hl, float(np.clip((c[-1] - e) / atr, -5, 5))]


def new_feats(d, t):
    B1, B5, B15 = bars(d, t, 1, 2, False), bars(d, t, 5, 6, False), bars(d, t, 15, 20, False)
    BH, BD = bars(d, t, 60, 60, False), bars(d, t, 390, 300, True)
    f = ema_feats(B1) + ema_feats(B5) + ema_feats(B15) + ema_feats(BH, False) + ema_feats(BD, False)
    cD = BD.c.values.astype(float); atrD = max(np.mean((BD.h - BD.l).values[-15:-1]), 1e-9); f.append(float(np.clip((cD[-1] - ema(cD, 60)[-1]) / atrD, -10, 10)))
    for B in (B1, B5): f += list(shape(B))
    return f


def feats(d, t): return v3(d, t) + new_feats(d, t)


# ---------------- labels ----------------
KD = json.load(open(os.path.join(PB, "replay_desk_key_v1.json"))); KS = json.load(open(os.path.join(PB, "spx_desk_key_LOCAL_ONLY.json")))
KT = json.load(open(os.path.join(PB, "teachback_key_v1_LOCAL_ONLY.json"))); KB = json.load(open(os.path.join(PB, "botcheck_key_LOCAL_ONLY.json")))
EDITED = {"s014", "s016", "s022", "s024", "s040", "s041"}
desk = []
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8")); desk.append(dict(id=a["mid"], date=KD[a["mid"]]["date"], t=int(KD[a["mid"]]["t"]), dir=a["dir"]))
for i in range(45):
    j = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json"), encoding="utf8")); a = j.get("data", j)
    desk.append(dict(id=a["mid"], date=KS[a["mid"]]["date"], t=int(KS[a["mid"]]["t"]), dir=a["dir"]))
for m, v in sorted(KT.items()):
    desk.append(dict(id=m, date=v["date"], t=int(v["t"]), dir=json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{m}.json"), encoding="utf8"))["own"]))
D = pd.DataFrame(desk); D["src"] = "desk"; D["edited"] = D.id.isin(EDITED)
D["is96"] = D.id.str.match(r"^s0[0-4]\d$") | (D.id.str.startswith("m") & (D.id.str[1:].astype(int) >= 69) & D.id.str.match(r"^m\d{3}$"))
BC = pd.DataFrame([dict(id=a["mid"], date=KB[a["mid"]]["date"], t=int(KB[a["mid"]]["t"]), dir=a["dir"], bot=a["bot_call"])
                   for a in (json.load(open(f, encoding="utf8")) for f in sorted(glob.glob(os.path.join(AN, "botcheck_answers", "data", "users", "me", "b*.json"))))])
E = V["E"]; R = E[E.src != "desk"][["date", "t", "y"]].drop_duplicates(["date", "t"]).reset_index(drop=True)
R = R[R.date.map(lambda d: d in di and di[d] >= 300)]
waits = []
for d, g in R.groupby("date"):
    ent = g.t.values; lo, hi = max(600, ent.min() - 30), min(950, ent.max() + 30)
    for m in range(lo - lo % 5, hi + 1, 5):
        if m >= 600 and np.abs(ent - m).min() > 10: waits.append(dict(date=d, t=m))
W = pd.DataFrame(waits)
print(f"labels: desk {len(D)} (96-set {int(D.is96.sum())}), real entries {len(R)} on {R.date.nunique()} days, waits {len(W)}, bot check {len(BC)}")

# ---------------- features (cached) ----------------
CACHE = os.path.join(AN, "tp1_feats_v1.parquet")
pts = pd.concat([D[["date", "t"]], R[["date", "t"]], W[["date", "t"]], BC[["date", "t"]]]).drop_duplicates().reset_index(drop=True)
if os.path.exists(CACHE):
    FC = pd.read_parquet(CACHE)
else:
    t0 = time.time(); rows = []
    for k, r in enumerate(pts.itertuples()):
        rows.append([r.date, r.t] + feats(r.date, r.t))
        if k % 500 == 0: print(f"  features {k}/{len(pts)}  {time.time() - t0:.0f}s", flush=True)
    FC = pd.DataFrame(rows, columns=["date", "t"] + [f"x{i}" for i in range(len(rows[0]) - 2)]); FC.to_parquet(CACHE)
FX = {(r[0], int(r[1])): np.nan_to_num(np.array(r[2:], float)) for r in FC.itertuples(index=False)}
X = lambda df: np.array([FX[(d, int(t))] for d, t in zip(df.date, df.t)])
XD, XR, XW, XB = X(D), X(R), X(W), X(BC)
print("inputs:", XD.shape[1])


def fitlog(Xa, ya, lam=1.0, it=800, lr=0.05):
    mu, sd = Xa.mean(0), Xa.std(0) + 1e-9; Z = (Xa - mu) / sd; w = np.zeros(Z.shape[1]); b = 0.0
    sw = np.where(ya == 1, 0.5 / max(ya.mean(), 1e-9), 0.5 / max(1 - ya.mean(), 1e-9))
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b))); g = (p - ya) * sw; w -= lr * (Z.T @ g / len(ya) + lam * w); b -= lr * g.mean()
    return lambda Xb: 1 / (1 + np.exp(-(((Xb - mu) / sd) @ w + b)))


def train(mD, mR, mW):
    """mD / mR / mW: boolean masks of the desk / real / wait rows allowed in training. Returns predict(Xq, is_desk) -> calls."""
    dd = D[mD]; xd = XD[mD]
    sd_ = dd.dir != "hold"
    Xs = np.vstack([xd[sd_.values], XR[mR]]); ys = np.r_[(dd.dir[sd_] == "buy").astype(float).values, R.y.values[mR].astype(float)]
    side = fitlog(Xs, ys)
    Xt = np.vstack([np.c_[xd, np.ones(len(xd))], np.c_[XR[mR], np.zeros(mR.sum())], np.c_[XW[mW], np.zeros(mW.sum())]])
    yt = np.r_[(dd.dir != "hold").astype(float).values, np.ones(mR.sum()), np.zeros(mW.sum())]
    timing = fitlog(Xt, yt)
    ptr = timing(np.c_[xd, np.ones(len(xd))]); thr = np.quantile(ptr, (dd.dir == "hold").mean())
    def predict(Xq):
        pt = timing(np.c_[Xq, np.ones(len(Xq))]); ps = side(Xq)
        return np.where(pt < thr, 1, np.where(ps >= 0.5, 0, 2))
    return predict, timing, side


if __name__ == "__main__":
    # ---- Test 1: leave-one-out on the 96 (every label on the held-out moment's date left out)
    i96 = np.where(D.is96.values)[0]; pred = []
    for i in i96:
        dte = D.date.iloc[i]; p, _, _ = train(D.date.values != dte, R.date.values != dte, W.date.values != dte); pred.append(p(XD[i:i + 1])[0])
    pred = np.array(pred); y = np.array([CL.index(x) for x in D.dir.values[i96]]); un = ~D.edited.values[i96]; tr_ = (y != 1) & (pred != 1)
    k96, k90 = kap(y, pred), kap(y[un], pred[un])
    print(f"\nTEST 1, the 96 (leave-one-out): kappa {k96:+.3f} | unedited 90 {k90:+.3f} | calls {np.bincount(pred, minlength=3).tolist()} (his {np.bincount(y, minlength=3).tolist()}) | "
          f"same side where both trade {np.mean(y[tr_] == pred[tr_]):.0%} ({int(tr_.sum())})   [v3 +0.286 / +0.317; Antigravity +0.325]")
    # ---- Test 2: Bot Check 40
    p, timing, side = train(np.ones(len(D), bool), np.ones(len(R), bool), np.ones(len(W), bool))
    pb = p(XB); yb = np.array([CL.index(x) for x in BC.dir]); vb = np.array([CL.index(x) for x in BC.bot])
    kb, kv = kap(yb, pb), kap(yb, vb)
    print(f"TEST 2, Bot Check 40: TP1 kappa {kb:+.3f} | v3 (the call he saw) {kv:+.3f} | TP1 calls {np.bincount(pb, minlength=3).tolist()} (his {np.bincount(yb, minlength=3).tolist()})")
    # ---- diagnostics: held-out real-trade days
    ud = np.array(sorted(R.date.unique())); rg = np.random.default_rng(29); rg.shuffle(ud); fo = {d: k % 5 for k, d in enumerate(ud)}
    fr, fw = R.date.map(fo).values, W.date.map(fo).fillna(-1).values
    auc, acc = [], []
    for k in range(5):
        _, tm, sd2 = train(np.ones(len(D), bool), fr != k, fw != k)
        s1 = tm(np.c_[XR[fr == k], np.zeros((fr == k).sum())]); s0 = tm(np.c_[XW[fw == k], np.zeros((fw == k).sum())])
        auc.append(np.mean(s1[:, None] > s0[None, :]) + 0.5 * np.mean(s1[:, None] == s0[None, :])); acc.append(np.mean((sd2(XR[fr == k]) >= 0.5) == (R.y.values[fr == k] == 1)))
    print(f"diagnostics (held-out real-trade days): timing AUC {np.mean(auc):.3f} {np.round(auc, 3).tolist()} | side accuracy {np.mean(acc):.1%} (buy share {R.y.mean():.1%})")
    ok = k96 >= 0.336 and kb >= kv
    print("\nRESULT:", "PASS" if ok else "FAIL")
    degenerate = np.bincount(pred, minlength=3).max() / len(pred) > 0.85
    if not degenerate:
        Xs_all = None
        json.dump(dict(frozen="2026-11-29", prereg="PREREG_2026-11-29_two-part-bot_v1.md", result="PASS" if ok else "FAIL", k96=k96, k90=k90, k_botcheck=kb,
                       note="rebuild with train(all) in bot_tp1_two_part_v1.py; features cached in tp1_feats_v1.parquet"),
                  open(os.path.join(AN, "FROZEN_2026-11-29_bot-tp1.json"), "w"), indent=1)
        print("FROZEN_2026-11-29_bot-tp1.json written")
