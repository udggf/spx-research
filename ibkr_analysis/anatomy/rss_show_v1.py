# Information only: the 67% combination (T3+S3+C3) and the lead (S5+C7) on 2022-2023 (already-read years), SPY dates listed.
import sys, numpy as np, pandas as pd
sys.path.insert(0, "."); import rss_train2_v1 as R
data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
conf = {f: R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX) for f in R.FUNDS}
for name, c in (("T3+S3+C3 (67% one)", ["T3", "S3", "C3"]), ("S5+C7 (lead)", ["S5", "C7"])):
    print("==", name); tot = hits = base = 0
    for f, parts in conf.items():
        dd, MM, uu, _, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); w = (dd >= 20220101) & (dd <= 20231231)
        a = MM[w][:, [ix[k] for k in c]].all(1); y = uu[w]; tot += a.sum(); hits += y[a].sum()
        if f == "SPY":
            print("   SPY base %.0f%%, fired %d, up first %d" % (100 * y.mean(), a.sum(), y[a].sum()))
            print("   ", " ".join("%s%s" % (str(x)[2:], "+" if v else "-") for x, v in zip(dd[w][a], y[a])))
    print("   all 8 funds 2022-23: %d cases, up first %.0f%%" % (tot, 100 * hits / max(tot, 1)))
