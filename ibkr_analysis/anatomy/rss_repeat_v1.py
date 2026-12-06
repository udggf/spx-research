# Information only: do combinations that beat the base rate in 2010-17 (SPY) also beat it in 2018-25 (8 funds)? Counts vs a shuffled baseline.
import sys, numpy as np, pandas as pd
sys.path.insert(0, "."); import rss_train2_v1 as R
data, VIX = R.load(); cs = R.combos()
disc = R.build(data["SPY"][(data["SPY"]["d"] >= R.D_LO) & (data["SPY"]["d"] <= R.D_HI)].reset_index(drop=True), VIX)
conf = {f: R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX) for f in R.FUNDS}
def disc_stats(parts):
    d, M, up, dn, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); A = R.fire(M, cs).astype(np.int32); n = A.sum(0)
    return n, {"UP": (A * up[:, None]).sum(0), "DOWN": (A * dn[:, None]).sum(0)}, {"UP": up.mean(), "DOWN": dn.mean()}
def conf_stats(cf):
    n = 0; h = {"UP": 0, "DOWN": 0}; b = {"UP": [], "DOWN": []}
    for f, parts in cf.items():
        dd, MM, uu, nn_, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); w = (dd >= R.C_LO) & (dd <= R.C_HI)
        A = R.fire(MM[w], cs).astype(np.int32); n = n + A.sum(0); h["UP"] = h["UP"] + (A * uu[w][:, None]).sum(0); h["DOWN"] = h["DOWN"] + (A * nn_[w][:, None]).sum(0)
        b["UP"].append(uu[w].mean()); b["DOWN"].append(nn_[w].mean())
    return n, h, {k: np.mean(v) for k, v in b.items()}
def report(dp, cp, label):
    nd, hd, bd = dp; nc, hc, bc = cp; out = []
    for dirn in ("UP", "DOWN"):
        ok = (nd >= 40) & (nc >= 100); ed = hd[dirn] / np.maximum(nd, 1) - bd[dirn]; ec = hc[dirn] / np.maximum(nc, 1) - bc[dirn]
        sel = ok & (ed >= 0.10)
        out.append("%s %s: %d combos +10pts in 2010-17; of them %d also +5pts later, mean later edge %+.1f pts; corr(early,later edge) %.2f"
                   % (label, dirn, sel.sum(), (sel & (ec >= 0.05)).sum(), 100 * ec[sel].mean() if sel.any() else 0, np.corrcoef(ed[ok], ec[ok])[0, 1]))
        if label == "REAL":
            for j in np.where(sel & (ec >= 0.05))[0]:
                out.append("     %-14s 2010-17 %d cases %.0f%% (base %.0f%%) | 2018-25 %d fund-days %.0f%% (base %.0f%%)" % ("+".join(R.NAMES[k] for k in cs[j]), nd[j], 100 * hd[dirn][j] / nd[j], 100 * bd[dirn], nc[j], 100 * hc[dirn][j] / nc[j], 100 * bc[dirn]))
    print("\n".join(out))
cp = conf_stats(conf); report(disc_stats(disc), cp, "REAL")
rng = np.random.default_rng(7)
for r in range(5): report(disc_stats(R.shifted(disc, rng)), conf_stats(R.shifted_conf(conf, rng)), "SHUFFLED%d" % r)
