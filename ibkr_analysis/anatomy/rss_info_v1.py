# Information only, after the result (NOT FOUND): the best discovery rates any combination reached, and how those did in 2018-2025.
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import rss_train2_v1 as R
o = json.load(open("rss/rss_result_v1.json")); print("base discovery", o["base_discovery"], "ambiguous", o["ambiguous_days"])
data, VIX = R.load(); cs = R.combos()
disc = R.build(data["SPY"][(data["SPY"]["d"] >= R.D_LO) & (data["SPY"]["d"] <= R.D_HI)].reset_index(drop=True), VIX)
conf = {f: R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX) for f in R.FUNDS}
d, M, up, dn, _ = (np.concatenate([p[i] for p in disc]) for i in range(5)); A = R.fire(M, cs).astype(np.int32); n = A.sum(0)
for dirn, y in (("UP", up), ("DOWN", dn)):
    h = (A * y[:, None]).sum(0); r = np.where(n > 0, h / np.maximum(n, 1), 0)
    print("==", dirn, "combos with >= 40 cases:", int((n >= 40).sum()), " >=60%:", int(((n >= 40) & (r >= .6)).sum()), " >=65%:", int(((n >= 40) & (r >= .65)).sum()), " best:")
    for j in np.argsort(-np.where(n >= 40, r, 0))[:6]:
        c = cs[j]; out = []
        for f, parts in conf.items():
            dd, MM, uu, nn_, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); w = (dd >= R.C_LO) & (dd <= R.C_HI); a = MM[w][:, list(c)].all(1); yy = (uu if dirn == "UP" else nn_)[w]
            out.append((int(a.sum()), float(yy[a].mean()) if a.sum() else np.nan, float(yy.mean())))
        tot = sum(x[0] for x in out); pr = np.nansum([x[0] * x[1] for x in out]) / max(tot, 1); pb = np.mean([x[2] for x in out])
        print("   %-14s 2010-17 SPY %d cases %.0f%%  |  2018-25 all funds %d cases %.0f%% (base %.0f%%), SPY %d cases %.0f%%" % ("+".join(R.NAMES[k] for k in c), n[j], 100 * r[j], tot, 100 * pr, 100 * pb, out[0][0], 100 * (out[0][1] if out[0][0] else 0)))
