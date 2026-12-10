#!/usr/bin/env python3
"""PREREG_2026-12-06_setup1-overnight-call_v1.md: setup 1 days priced with cycle 38's overnight SPXW call; control = every other session. Run from ~/mm/conf_v1."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser("~/mm/ag_work"))
import holdout_2021 as HO
import rss_train2_v1 as R
import cycle38_exit_time_v1 as c38
data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
parts = R.build(data["SPY"], VIX); dd, MM = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
SIG = {"%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100) for d, a in zip(dd, MM[:, ix["S5"]] & MM[:, ix["C7"]]) if a}
first_elig = "%d-%02d-%02d" % (dd[dd >= 20220101].min() // 10000, dd[dd >= 20220101].min() // 100 % 100, dd[dd >= 20220101].min() % 100)
DS = [d for d in c38.DAYS[:-1] if first_elig <= d <= "2025-11-18"]; XS = sorted({c38.NEXT[d] for d in DS})
assert HO.keep(np.array([int(x.replace("-", "")) for x in DS + XS])).all() and max(XS) <= "2025-11-19"
spy = [int(x) for x in data["SPY"]["d"]]; assert all(int(c38.NEXT[d].replace("-", "")) == spy[spy.index(int(d.replace("-", ""))) + 1] for d in DS), "an SPX file is missing: X would skip a session"   # review 1
EL = {"%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100) for d in dd}                                                                          # review 3: same eligibility for the control
if __name__ == "__main__":
    import multiprocessing as _mp; _mp.set_start_method("fork", force=True)                                                          # review 4
    need = sorted(set(DS) | set(XS))
    with Pool(4) as p: Rr = {r["date"]: r for r in p.map(c38.one, need, chunksize=8)}
    rows, drop = [], {}
    cnt = lambda k: drop.__setitem__(k, drop.get(k, 0) + 1)                          # noqa: E731
    for d in DS:
        x = c38.NEXT[d]; g = "SIG" if d in SIG else "CTL"
        if d not in EL: cnt("inelig_" + g); continue
        if d in c38.HALF or x in c38.HALF: cnt("half_" + g); continue
        r = Rr[d]; row = dict(date=d, grp=g)
        for e in c38.EXP:
            if e not in r: cnt(f"{e}_no_entry_{g}"); continue
            ex, K, ask, F = r[e]
            for xn in c38.EXITS:
                b = Rr[x]["exit"][xn].get((ex, K))
                if b is None: cnt(f"{e}_{xn}_no_exit_{g}"); continue
                row[f"{e}_{xn}"] = (b - ask - c38.COMM) / ask * 100
        rows.append(row)
    T = pd.DataFrame(rows).set_index("date"); S, C = T[T.grp == "SIG"], T[T.grp == "CTL"]
    res = dict(signal_days=sorted(SIG & set(DS)), first_eligible=first_elig, drops=drop, n=dict(SIG=int(len(S)), CTL=int(len(C))))
    res["sig_no_spx_file"] = sorted(s for s in SIG if first_elig <= s <= "2025-11-18" and s not in c38.DAYS)                                # review 2
    for c in [f"{e}_{xn}" for e in c38.EXP for xn in c38.EXITS]:
        a = c38.st(S[c]); a["welch_vs_control"] = c38.welch(S[c], C[c]); a["control"] = c38.st(C[c]).get("mean")
        a["by_year"] = {y: [int(q.notna().sum()), round(float(q.mean()), 1)] for y, q in S[c].groupby(S.index.str[:4])}; a.pop("raw", None); res[c] = a
    p = res["E1_X1555"]; yrs = p["by_year"]
    res["PASS"] = bool(p.get("mean", -1) > 0 and p.get("mean", -1) > (p["control"] or 0) and p.get("without_best_3", -1) > 0 and sum(1 for v in yrs.values() if v[1] > 0) >= 2)
    res["trades"] = S["E1_X1555"].round(1).to_dict()
    json.dump(res, open("setup1_call_result_v1.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
