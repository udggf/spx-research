"""Late-window step 2 follow-up (train2): is the locked-in chance honest on ALL new-rule windows (not only where someone bought)? Actual settlements.
  python crypto_newrule_lock_check_v1.py prints_dev_dec4_6_v1.json"""
import json, sys
import numpy as np
import pandas as pd
sys.argv_keep = sys.argv; import importlib.util
src = open("crypto_newrule_lock_v1.py").read().split("\nrows = []")[0]     # loader, Coin class, calibration map only
exec(compile(src, "lock_head", "exec"))
W = [w for w in json.load(open(f"{D}/{sys.argv[1]}")) if "err" not in w and w.get("new_wording")]
G = pd.DataFrame([(w["coin"], w["t0"], w["up"]) for w in W], columns=["coin", "t0", "up"]); out = []
for c, X in CO.items():
    g = G[G.coin == c]
    print(c, "rebuilt new-rule outcome equals actual settlement:", round(float(np.mean(X.up(g.t0.values) == g.up.values)), 4), "of", len(g))
    for s in GRID:
        z = X.z(g.t0.values, np.full(len(g), s)); out.append(pd.DataFrame(dict(coin=c, t0=g.t0.values, s=s, z=z, up=g.up.values)))
Z = pd.concat(out).dropna(); Z["chance"] = chance_lead(Z.z.abs()); Z["lead_won"] = ((Z.z > 0) == (Z.up == 1)).astype(int)
print("ALL new-rule windows, by second: n, mean chance of the leader, actual:", {int(s): (len(g), round(float(g.chance.mean()), 3), round(float(g.lead_won.mean()), 3)) for s, g in Z.groupby("s")})
b = pd.cut(Z.chance, [0.5, 0.6, 0.8, 0.9, 0.97, 1.0], include_lowest=True)
print("ALL new-rule windows, by chance band: n, chance, actual:", {str(k): (len(g), round(float(g.chance.mean()), 3), round(float(g.lead_won.mean()), 3)) for k, g in Z.groupby(b, observed=True)})
# the same states, where a BUY print of the leader exists within +-3 s: price paid
rows = []
for w in W:
    for ti, tk, sd, p, sz in w["prints"]:
        s = ti - w["t0"]
        if sd == "BUY" and 775 <= s < 897: rows.append((w["coin"], w["t0"], s, 1 if tk == w["tok_up"] else -1, p, sz * p))
P = pd.DataFrame(rows, columns=["coin", "t0", "ps", "sgn", "p", "usd"])
for s in (840, 850, 860, 870, 880):
    zs = Z[Z.s == s].assign(lead=lambda d: np.sign(d.z)); m = zs.merge(P[(P.ps >= s - 3) & (P.ps <= s + 3)], on=["coin", "t0"]); m = m[m.sgn == m.lead]
    pw = m.groupby(["coin", "t0"]).agg(price=("p", "mean"), chance=("chance", "first"), won=("lead_won", "first"), usd=("usd", "sum"))
    for lo, hi in ((0.6, 0.85), (0.85, 0.97), (0.97, 1.01)):
        q = pw[(pw.chance >= lo) & (pw.chance < hi)]; allz = zs[(zs.chance >= lo) & (zs.chance < hi)]
        print(f" second {s}, chance {lo}-{hi}: all windows {len(allz)} leader won {allz.lead_won.mean():.3f} | with a leader BUY print +-3 s: {len(q)} mean print price {q.price.mean():.3f} won {q.won.mean():.3f} median $ {q.usd.median():.0f}")
