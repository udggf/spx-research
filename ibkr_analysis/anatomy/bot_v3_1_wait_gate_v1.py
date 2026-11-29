"""PREREG_2026-11-28_bot-v3-1-wait-gate_v1.md: frozen v3 + the owner's wait gate. Descriptive report on the 96, then freeze. Laptop only."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_owner_reads_v1.py"), encoding="utf8").read().split('if __name__ == "__main__":')[0])   # v3(), bars, band_slope
au = open(os.path.join(AN, "audit_ag_task3_v1.py"), encoding="utf8").read()
exec("def knnP(" + au.split("def knnP(")[1].split("\n\n\ndef hybrid_nested(")[0])
I = {n: k for k, n in enumerate(NAMES)}


def gate(f, side, b5):
    """side 0 = buy, 2 = sell; returns (hold?, reasons)."""
    sg = 1 if side == 0 else -1; why = []
    if f[I["solid1"]] != sg and f[I["solid5"]] != sg: why.append("no solid candle")
    if sg > 0 and f[I["res_d"]] < 1 and not f[I["res_broken"]]: why.append("level in the way")
    if sg < 0 and f[I["sup_d"]] < 1 and not f[I["sup_broken"]]: why.append("level in the way")
    if sg * f[I["m1_band"]] >= 1 or sg * b5 >= 1: why.append("chasing a stretch")
    if f[I["short_dir"]] == -2 * sg: why.append("against short frames")
    return bool(why), why


def b5_of(d, t): return band_slope(bars(d, t, 5, 3, False))[0]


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
    X = np.nan_to_num(np.array([v3(r.date, r.t) for r in M.itertuples()], float)); XT = np.nan_to_num(np.array([v3(r.date, r.t) for r in TB.itertuples()], float))
    B5 = np.array([b5_of(r.date, r.t) for r in M.itertuples()])
    y = np.array([CL.index(x) for x in M.dir]); yt = np.array([CL.index(x) for x in TB.dir])
    base = np.zeros(len(y), int)
    for i in range(len(y)):
        tr = np.arange(len(y)) != i; Xa, ya = np.vstack([X[tr], XT]), np.r_[y[tr], yt]
        base[i] = (0.5 * knnP(Xa, ya, X[i:i + 1], 5) + 0.5 * logP(Xa, ya, X[i:i + 1], 1.5, it=500)).argmax()
    out = base.copy(); reasons = []
    for i in range(len(y)):
        if base[i] != 1:
            h, why = gate(X[i], base[i], B5[i]); reasons += why
            if h: out[i] = 1
    un = ~M.edited.values
    for nm, p in (("v3 (frozen)", base), ("v3.1 = v3 + wait gate", out)):
        both = (y != 1) & (p != 1)
        print(f"{nm:22s} kappa {kap(y, p):+.3f} | unedited 90 {kap(y[un], p[un]):+.3f} | exact {np.mean(y == p):.1%} | calls {np.bincount(p, minlength=3).tolist()} (his {np.bincount(y, minlength=3).tolist()}) | "
              f"holds on his holds {np.mean(p[y == 1] == 1):.0%}, on his trades {np.mean(p[y != 1] == 1):.0%} | same side where both trade {np.mean(p[both] == y[both]):.0%} ({int(both.sum())})")
    print("   gate reasons fired (on v3's Buy / Sell calls):", pd.Series(reasons).value_counts().to_dict())
    json.dump(dict(frozen="2026-11-28", prereg="PREREG_2026-11-28_bot-v3-1-wait-gate_v1.md", base="FROZEN_2026-11-28_bot-v3.json",
                   gate="gate() in bot_v3_1_wait_gate_v1.py, 5m band from b5_of()"), open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3-1.json"), "w"))
    print("FROZEN_2026-11-28_bot-v3-1.json written.")
