# Information only (owner: "no 4hr, 1hr only"): combinations built from 1-hour conditions (with time-of-day and daily allowed, no 4-hour): best discovery rates and their later rates.
import numpy as np, hss_train2_v1 as S
cs = [c for c in S.combos() if not any(S.NAMES[k].startswith("F") for k in c) and any(S.NAMES[k].startswith("H") for k in c)]
disc = S.build("SPY", S.D_LO, S.D_HI); conf = {f: S.build(f, S.C_LO, S.C_HI) for f in S.FUNDS}
st, base = S.disc_stats(disc, cs)
for dirn, key in (("UP", "up"), ("DOWN", "dn")):
    n, h = st[dirn][:, 0], st[dirn][:, 1]; r = np.where(n >= 40, h / np.maximum(n, 1), 0); top = np.argsort(-r)[:8]
    print(f"== {dirn}: {len(cs)} 1h-only combos, {int((n >= 40).sum())} with >= 40 days; base {base[dirn] * 100:.0f}%; >= 60%: {int((r >= .6).sum())}, >= 65%: {int((r >= .65).sum())}, >= 70%: {int((r >= .7).sum())}")
    for j in top:
        tot = hit = 0; bs = []
        for f, v in conf.items():
            fm, y = S.first_cases(v[0], [cs[j]], v[0][key]); tot += int(fm.sum()); hit += int(y.sum())
            bs.append(v[0][key][v[0]["ok"] & v[0]["fe"]].mean())
        print("   %-24s 2016-20 SPY %3d days %.0f%%  |  2022-25 8 funds %4d days %.0f%% (base %.0f%%)" % ("+".join(S.NAMES[k] for k in cs[j]), n[j], 100 * r[j], tot, 100 * hit / max(tot, 1), 100 * np.mean(bs)))
