#!/usr/bin/env python3
"""PREREG_2026-12-06_vix-curve-scoreboard_v1.md: the daily scoreboard (rss_train2_v1.py) plus 6 VIX-curve conditions; only combinations with >= 1 of them.
Writes rss/rssb_result_v1.json, rss/rssb_detail_v1.csv."""
import os, sys, json, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rss_train2_v1 as R
H = os.path.expanduser("~"); VF = os.path.join(H, "mm", "in", "vix_family_yahoo")
BN = ["B1", "B2", "B3", "B4", "B5", "B6"]; NB = len(R.NAMES)
BASE = list(R.NAMES)                                                                                  # review: discovery keeps D_LO 2010 for warm-up; rows before VIX9D are dropped by add_b
def series(nm):
    x = pd.read_csv(os.path.join(VF, f"{nm}_daily.csv")); x["d"] = pd.to_datetime(x["date"]).dt.strftime("%Y%m%d").astype(np.int64)
    x = x[HO.keep(x["d"].to_numpy())].drop_duplicates("d"); return dict(zip(x["d"], x["close"].astype(float)))
V, V9, V3, V6, VV = (series(n) for n in ("VIX", "VIX9D", "VIX3M", "VIX6M", "VVIX"))


def add_b(parts):
    out = []
    for d, M, up, dn, amb in parts:
        g = lambda S_: np.array([S_.get(int(x), np.nan) for x in d])  # noqa: E731
        v, v9, v3, v6, vv = g(V), g(V9), g(V3), g(V6), g(VV); r = v / v3; rp = np.r_[np.nan, r[:-1]]
        cal = np.array(sorted(V)); p = np.searchsorted(cal, d); prev_ok = np.r_[False, np.diff(p) == 1]                 # review: previous row = previous VIX session
        Bm = np.column_stack([r >= 1.0, r <= 0.85, v9 / v >= 1.05, (r - rp >= 0.05) & prev_ok, vv >= 110, v3 / v6 >= 1.0])
        ok = np.isfinite(v) & np.isfinite(v9) & np.isfinite(v3) & np.isfinite(v6) & np.isfinite(vv)
        out.append((d[ok], np.concatenate([M[ok], Bm[ok]], 1), up[ok], dn[ok], amb[ok]))
    return out


def combos():
    ix = {k: i for i, k in enumerate(R.NAMES)}; bad = {frozenset((ix[a], ix[b])) for a, b in R.CONTRA + [("B1", "B2")]}; bset = set(range(NB, NB + len(BN))); out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(R.NAMES)), r):
            if set(c) & bset and not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


if __name__ == "__main__":
    data, VIX = R.load()
    disc = add_b(R.build(data["SPY"][(data["SPY"]["d"] >= R.D_LO) & (data["SPY"]["d"] <= R.D_HI)].reset_index(drop=True), VIX))
    conf = {f: add_b(R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX)) for f in R.FUNDS}
    R.NAMES = BASE + BN; cs = combos()                                                                         # build used the 32 base names; labels and combos use all 38
    print("[rssb] combos", len(cs), "| discovery", [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in disc], "| conf", {f: [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in v] for f, v in conf.items()},
          "| B shares (disc %)", {BN[i]: round(float(np.concatenate([p[1][:, NB + i] for p in disc]).mean() * 100), 1) for i in range(len(BN))}, flush=True)
    assert len(disc) == 1 and disc[0][0][0] <= 20110110, "discovery must start in early 2011"   # review
    assert {len(v) for v in conf.values()} == {2}, "two confirmation segments per fund"
    for k in range(2):
        for j in (0, -1): assert max(int(v[k][0][j]) for v in conf.values()) - min(int(v[k][0][j]) for v in conf.values()) < 100, "segment misaligned"
    for v in list(conf.values()) + [disc]:
        for p in v: assert HO.keep(p[0]).all()
    _ = R.shifted_conf(conf, np.random.default_rng(0)); _ = R.shifted(disc, np.random.default_rng(0))
    if os.environ.get("RSSB_DRY") == "1": raise SystemExit("dry run")
    res, surv, detail, base_d = R.run(disc, conf, cs, keep_detail=True); print(f"[rssb] real: discovery passes {len(res)}, survivors {len(surv)}", flush=True)
    rng = np.random.default_rng(2026); plac = []
    for r in range(R.NPLAC):
        rr, rs, _, _ = R.run(R.shifted(disc, rng), R.shifted_conf(conf, rng), cs); plac.append([len(rr), len(rs)]); print(f"[rssb] shifted {r + 1}: {len(rr)} / {len(rs)}", flush=True)
    D = pd.DataFrame(detail)
    if len(D): D.to_csv(os.path.join(R.OUT, "rssb_detail_v1.csv"), index=False)
    out = dict(combos=len(cs), discovery_passes=len(res), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base_d, survivor_list=D[D.survivor].to_dict("records") if len(D) else [])
    json.dump(out, open(os.path.join(R.OUT, "rssb_result_v1.json"), "w"), indent=1, default=float); print("RSSB_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
