#!/usr/bin/env python3
"""PREREG_2026-12-06_cross-asset-scoreboard_v1.md: the daily scoreboard plus 6 cross-asset stress conditions (HYG, TLT, GLD); only combinations with >= 1 of them.
Writes rss/rssx_result_v1.json, rss/rssx_detail_v1.csv."""
import os, sys, json, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rss_train2_v1 as R
H = os.path.expanduser("~")
BN = ["X1", "X2", "X3", "X4", "X5", "X6"]; NB = len(R.NAMES); BASE = list(R.NAMES); R.D_MID = 20141231          # halves 2012-2014 / 2015-2017
def series(f):
    m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", f"{f}_qfq.parquet")); m["d"] = pd.to_datetime(m["time_key"]).dt.strftime("%Y%m%d").astype(np.int64)
    m = m[HO.keep(m["d"].to_numpy())].drop_duplicates("d").sort_values("d"); return m["d"].to_numpy(), m["close"].to_numpy(float)
SES = np.array(sorted(pd.to_datetime(pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", "SPY_qfq.parquet"))["time_key"]).dt.strftime("%Y%m%d").astype(np.int64)))
def feats(f):
    """Per date: return in sd units (sd of the 20 returns before), and 'lowest close of 20'; a return needs the previous row to be the previous session."""
    d, c = series(f); p = np.searchsorted(SES, d); prev = np.r_[False, np.diff(p) == 1] & np.isin(d, SES); r = np.r_[np.nan, c[1:] / c[:-1] - 1]; r[~prev] = np.nan
    sd = pd.Series(r).shift(1).rolling(20).std(ddof=1).to_numpy(); low20 = c <= pd.Series(c).rolling(20).min().to_numpy()
    return dict(zip(d, r / sd)), dict(zip(d, low20 & np.isfinite(sd)))
HZ_, HL_ = feats("HYG"); TZ_, _ = feats("TLT"); GZ_, _ = feats("GLD")


def add_b(parts):
    out = []
    for d, M, up, dn, amb in parts:
        g = lambda S_: np.array([S_.get(int(x), np.nan) for x in d], float)  # noqa: E731
        hz, tz, gz = g(HZ_), g(TZ_), g(GZ_); hl = np.array([bool(HL_.get(int(x), False)) for x in d])
        Bm = np.column_stack([hz <= -1.0, hz >= 1.0, tz >= 1.0, tz <= -1.0, hl, gz >= 1.0])
        ok = np.isfinite(hz) & np.isfinite(tz) & np.isfinite(gz)
        out.append((d[ok], np.concatenate([M[ok], Bm[ok]], 1), up[ok], dn[ok], amb[ok]))
    return out


def combos():
    ix = {k: i for i, k in enumerate(R.NAMES)}; bad = {frozenset((ix[a], ix[b])) for a, b in R.CONTRA + [("X1", "X2"), ("X3", "X4")]}; bset = set(range(NB, NB + len(BN))); out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(R.NAMES)), r):
            if set(c) & bset and not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


if __name__ == "__main__":
    data, VIX = R.load()
    disc = add_b(R.build(data["SPY"][(data["SPY"]["d"] >= R.D_LO) & (data["SPY"]["d"] <= R.D_HI)].reset_index(drop=True), VIX))
    conf = {f: add_b(R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX)) for f in R.FUNDS}
    R.NAMES = BASE + BN; cs = combos()                                                                         # build used the 32 base names; labels and combos use all 38
    print("[rssx] combos", len(cs), "| discovery", [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in disc], "| conf", {f: [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in v] for f, v in conf.items()},
          "| X shares (disc %)", {BN[i]: round(float(np.concatenate([p[1][:, NB + i] for p in disc]).mean() * 100), 1) for i in range(len(BN))}, flush=True)
    assert len(disc) == 1 and disc[0][0][0] <= 20120215, "discovery must start in early 2012"   # review
    assert {len(v) for v in conf.values()} == {2}, "two confirmation segments per fund"
    for k in range(2):
        for j in (0, -1): assert max(int(v[k][0][j]) for v in conf.values()) - min(int(v[k][0][j]) for v in conf.values()) < 100, "segment misaligned"
    for v in list(conf.values()) + [disc]:
        for p in v: assert HO.keep(p[0]).all()
    _ = R.shifted_conf(conf, np.random.default_rng(0)); _ = R.shifted(disc, np.random.default_rng(0))
    if os.environ.get("RSSX_DRY") == "1": raise SystemExit("dry run")
    res, surv, detail, base_d = R.run(disc, conf, cs, keep_detail=True); print(f"[rssx] real: discovery passes {len(res)}, survivors {len(surv)}", flush=True)
    rng = np.random.default_rng(2026); plac = []
    for r in range(R.NPLAC):
        rr, rs, _, _ = R.run(R.shifted(disc, rng), R.shifted_conf(conf, rng), cs); plac.append([len(rr), len(rs)]); print(f"[rssx] shifted {r + 1}: {len(rr)} / {len(rs)}", flush=True)
    D = pd.DataFrame(detail)
    if len(D): D.to_csv(os.path.join(R.OUT, "rssx_detail_v1.csv"), index=False)
    out = dict(combos=len(cs), discovery_passes=len(res), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base_d, survivor_list=D[D.survivor].to_dict("records") if len(D) else [])
    json.dump(out, open(os.path.join(R.OUT, "rssx_result_v1.json"), "w"), indent=1, default=float); print("RSSX_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
