#!/usr/bin/env python3
"""PREREG_2026-12-06_option-flow-scoreboard_v1.md: the daily scoreboard plus 6 SPY option-flow conditions; only combinations with >= 1 of them.
Writes rss/rsso_result_v1.json, rss/rsso_detail_v1.csv."""
import os, sys, json, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rss_train2_v1 as R
H = os.path.expanduser("~")
BN = ["O1", "O2", "O3", "O4", "O5", "O6"]; NB = len(R.NAMES); BASE = list(R.NAMES); R.D_MID = 20161231   # halves
FL = pd.read_parquet(os.path.join(H, "mm", "in", "options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet"))
EARLYD = {20151127, 20151224, 20161125, 20170703, 20171124, 20180703, 20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124}
FL = FL[(FL.symbol == "SPY") & (FL["mod"] >= 570) & (FL["mod"] <= 955)].copy(); FL["d"] = pd.to_datetime(FL["date"]).dt.strftime("%Y%m%d").astype(np.int64); FL = FL[HO.keep(FL["d"].to_numpy())]
FL = FL[~(FL["d"].isin(EARLYD) & (FL["mod"] > 775))]                                                  # review: bars START-labelled; regular session only (13:00 on half days)
G = FL.groupby("d").sum(numeric_only=True).sort_index()
pc = G.put_volume / G.call_volume.clip(lower=1); pn = (G.put_ask_volume - G.put_bid_volume) / G.put_volume.clip(lower=1); cn = (G.call_ask_volume - G.call_bid_volume) / G.call_volume.clip(lower=1)
def rank60(s):
    r = s.rolling(61, min_periods=21).apply(lambda w: (w[:-1] < w[-1]).mean(), raw=True); return dict(zip(s.index, r))     # Amendment 2: 20-60 sessions before
PC, PN, CN = rank60(pc), rank60(pn), rank60(cn)


def add_b(parts):
    out = []
    for d, M, up, dn, amb in parts:
        g = lambda S_: np.array([S_.get(int(x), np.nan) for x in d], float)  # noqa: E731
        a, b, c = g(PC), g(PN), g(CN)
        Bm = np.column_stack([a >= 0.8, a <= 0.2, b >= 0.8, b <= 0.2, c >= 0.8, c <= 0.2]); ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(c)
        out.append((d[ok], np.concatenate([M[ok], Bm[ok]], 1), up[ok], dn[ok], amb[ok]))
    return out


def combos():
    ix = {k: i for i, k in enumerate(R.NAMES)}; bad = {frozenset((ix[a], ix[b])) for a, b in R.CONTRA + [("O1", "O2"), ("O3", "O4"), ("O5", "O6")]}; bset = set(range(NB, NB + len(BN))); out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(R.NAMES)), r):
            if set(c) & bset and not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


if __name__ == "__main__":
    data, VIX = R.load()
    disc = add_b(R.build(data["SPY"][(data["SPY"]["d"] >= R.D_LO) & (data["SPY"]["d"] <= R.D_HI)].reset_index(drop=True), VIX))
    conf = {f: add_b(R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX)) for f in R.FUNDS}
    R.NAMES = BASE + BN; cs = combos()                                                                         # build used the 32 base names; labels and combos use all 38
    print("[rsso] combos", len(cs), "| discovery", [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in disc], "| conf", {f: [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in v] for f, v in conf.items()},
          "| O shares (disc %)", {BN[i]: round(float(np.concatenate([p[1][:, NB + i] for p in disc]).mean() * 100), 1) for i in range(len(BN))}, flush=True)
    assert len(disc) == 1 and disc[0][0][0] <= 20150915, "discovery must start in 2015"   # review
    assert {len(v) for v in conf.values()} == {2}, "two confirmation segments per fund"
    conf = {f: [v[0]] for f, v in conf.items()}; R.C_HI = 20201222                                                # Amendment 1: confirmation 2018-2020 only (2022-23 piece too short to shift)
    for k in range(1):
        for j in (0, -1): assert max(int(v[k][0][j]) for v in conf.values()) - min(int(v[k][0][j]) for v in conf.values()) < 100, "segment misaligned"
    for v in list(conf.values()) + [disc]:
        for p in v: assert HO.keep(p[0]).all()
    _ = R.shifted_conf(conf, np.random.default_rng(0)); _ = R.shifted(disc, np.random.default_rng(0))
    if os.environ.get("RSSO_DRY") == "1": raise SystemExit("dry run")
    res, surv, detail, base_d = R.run(disc, conf, cs, keep_detail=True); print(f"[rsso] real: discovery passes {len(res)}, survivors {len(surv)}", flush=True)
    rng = np.random.default_rng(2026); plac = []
    for r in range(R.NPLAC):
        rr, rs, _, _ = R.run(R.shifted(disc, rng), R.shifted_conf(conf, rng), cs); plac.append([len(rr), len(rs)]); print(f"[rsso] shifted {r + 1}: {len(rr)} / {len(rs)}", flush=True)
    D = pd.DataFrame(detail)
    if len(D): D.to_csv(os.path.join(R.OUT, "rsso_detail_v1.csv"), index=False)
    out = dict(combos=len(cs), discovery_passes=len(res), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base_d, survivor_list=D[D.survivor].to_dict("records") if len(D) else [])
    json.dump(out, open(os.path.join(R.OUT, "rsso_result_v1.json"), "w"), indent=1, default=float); print("RSSO_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
