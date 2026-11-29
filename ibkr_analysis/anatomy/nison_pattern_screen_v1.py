"""PREREG_2026-11-28_nison-pattern-screen_v1.md. Laptop only."""
import os, sys, json, math
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split('if __name__ == "__main__":')[0])   # BY, bars, cm, levels()
used = set()
for k in ("replay_desk_key_v1.json", "spx_desk_key_LOCAL_ONLY.json", "teachback_key_v1_LOCAL_ONLY.json"):
    used |= {v["date"] for v in json.load(open(os.path.join(IB, "paper_bots", k))).values()}
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read(); exec(src.split("# ---- examples")[1].split("S, F = [], []")[0]); used |= set(E.date)
pool = [d for d in days[230:] if d >= "2022-01-01" and d not in used]          # amendment 1: 2022+ only
rg = np.random.default_rng(20261129); pick = list(rg.permutation(pool)); half = {d: ("FIND" if i < len(pick) // 2 else "CONFIRM") for i, d in enumerate(pick)}
print("days", len(pick))
TF = [("1m", 1, 1), ("5m", 5, 3), ("15m", 15, 8), ("1h", 60, 30), ("4h", 240, 60), ("D", 390, 200)]
pts, sig = [], []
for d in sorted(pick):
    T = BY[d]
    for t in range(600, 901, 30):
        pre = T[T.m < t]; c0 = float(pre.c.iloc[-1]); a15 = T[(T.m >= t) & (T.m < t + 15)]; a60 = T[(T.m >= t) & (T.m < t + 60)]
        m15 = (float(a15.c.iloc[-1]) / c0 - 1) * 100; m60 = (float(a60.c.iloc[-1]) / c0 - 1) * 100
        k = len(pts); pts.append(dict(k=k, date=d, half=half[d], t=t, m15=m15, m60=m60))
        sup_d, res_d, _, _ = levels(d, t)
        for tag, w, nd in TF:
            B = bars(d, t, w, nd, False).iloc[-40:].reset_index(drop=True)
            if len(B) < 25: continue
            bb = [cm.Bar(i, None, float(r.o), float(r.h), float(r.l), float(r.c), float(r.v)) for i, r in enumerate(B.itertuples())]
            seen = set()
            for s in cm.detect(bb, cm.Context(bb, dict(cm.DEFAULTS))):
                if s.bar_index < len(bb) - 3 or s.direction not in ("bullish", "bearish") or not s.context_satisfied: continue
                key = (s.name, s.direction, tag)
                if key in seen: continue
                seen.add(key); lvl = (s.direction == "bullish" and sup_d < 1.0) or (s.direction == "bearish" and res_d < 1.0)
                sig.append(dict(k=k, name=s.name, dirn=s.direction, tf=tag, at_level=lvl))
P = pd.DataFrame(pts); S = pd.DataFrame(sig).merge(P, on="k"); S.to_csv(os.path.join(AN, "nison_pattern_screen_v1_signals.csv"), index=False); P.to_csv(os.path.join(AN, "nison_pattern_screen_v1_points.csv"), index=False)
print(f"points {len(P)} on {P.date.nunique()} days | signals {len(S)}")


def binom_p(k, n, p):     # two-sided normal approximation
    if n == 0: return 1.0
    z = (k - n * p) / math.sqrt(n * p * (1 - p)); return math.erfc(abs(z) / math.sqrt(2))


def cells(Sh, Ph):
    out = []
    for loc in ("anywhere", "at level"):
        X = Sh if loc == "anywhere" else Sh[Sh.at_level]
        for (nm, dr, tf), g in X.groupby(["name", "dirn", "tf"]):
            for h in ("m15", "m60"):
                sgn = 1 if dr == "bullish" else -1; base = np.mean(sgn * Ph[h] > 0); fol = np.mean(sgn * g[h] > 0)
                out.append(dict(name=nm, dirn=dr, tf=tf, loc=loc, h=h, n=len(g), follow=fol, base=base, eff=fol - base, p=binom_p(int(np.sum(sgn * g[h] > 0)), len(g), base)))
    return pd.DataFrame(out)


F = cells(S[S.half == "FIND"], P[P.half == "FIND"]); F = F[F.n >= 40].copy()
F = F.sort_values("p").reset_index(drop=True); m = len(F); F["bh"] = F.p <= (np.arange(1, m + 1) / m) * 0.10
F["bh"] = F.bh[::-1].cummax()[::-1]                         # step-up: everything up to the largest passing rank
cand = F[F.bh & (F.eff >= 0.05)]
print(f"\nFIND: {m} cells tested (n >= 40) | candidates after the 10% false-discovery cut and +5 points: {len(cand)}")
print(F.head(12)[["name", "dirn", "tf", "loc", "h", "n", "follow", "base", "eff", "p", "bh"]].round(3).to_string())
Pc = P[P.half == "CONFIRM"]; Sc = S[S.half == "CONFIRM"]; g = np.random.default_rng(20261129); res = []
dd = Pc.date.unique()
for r in cand.itertuples():
    X = Sc[(Sc.name == r.name) & (Sc.dirn == r.dirn) & (Sc.tf == r.tf)]
    if r.loc == "at level": X = X[X.at_level]
    sgn = 1 if r.dirn == "bullish" else -1
    fol = np.mean(sgn * X[r.h] > 0) if len(X) else np.nan; base = np.mean(sgn * Pc[r.h] > 0)
    G = pd.DataFrame(dict(date=Pc.date, u=(sgn * Pc[r.h] > 0).astype(float))).groupby("date").agg(n=("u", "size"), u=("u", "sum")).loc[dd]
    Gx = pd.DataFrame(dict(date=X.date, u=(sgn * X[r.h] > 0).astype(float))).groupby("date").agg(na=("u", "size"), ua=("u", "sum")).reindex(dd).fillna(0)
    A = np.c_[G.to_numpy(float), Gx.to_numpy(float)]; ix = g.integers(0, len(dd), (10000, len(dd))); Sm = A[ix].sum(1)
    bs = Sm[:, 3] / np.maximum(Sm[:, 2], 1) - Sm[:, 1] / Sm[:, 0]
    ok = len(X) >= 40 and fol - base >= 0.03 and np.mean(bs > 0) >= 0.95
    res.append(dict(name=r.name, dirn=r.dirn, tf=r.tf, loc=r.loc, h=r.h, find_eff=r.eff, n_conf=len(X), conf_eff=fol - base, boot=np.mean(bs > 0), PASS=ok))
C = pd.DataFrame(res); print("\nCONFIRM:"); print(C.round(3).to_string() if len(C) else "  no candidates to confirm")
C.to_csv(os.path.join(AN, "nison_pattern_screen_v1_confirm.csv"), index=False); F.to_csv(os.path.join(AN, "nison_pattern_screen_v1_find.csv"), index=False)
