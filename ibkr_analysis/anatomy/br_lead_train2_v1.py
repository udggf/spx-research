#!/usr/bin/env python3
"""PREREG_2026-12-05_brent-leads-spy_v1.md: does Brent's past move (5/15/30 min) predict SPY's next 5/15/30 min, beyond SPY's own past move?
Brent bars start-stamped (known one minute later); SPY bars END-labelled (j = m - 571). Decisions every 5 minutes 09:45-15:30 New York.
Writes br_out/br_result.json. Mode BR_PLANT=1 adds a planted lead to one cell in a copy (rehearsal)."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
OUT = os.path.join(HERE, "br_out"); os.makedirs(OUT, exist_ok=True); KS, HS = (5, 15, 30), (5, 15, 30); PLANT = os.environ.get("BR_PLANT") == "1"; STALE = 5
B = pd.read_parquet(os.path.expanduser("~/mm/in/brent/brent_brn_c0_1m_clean_v1.parquet")).sort_index(); assert not B.index.duplicated().any()
end = (B.index + pd.Timedelta(minutes=1)).tz_convert("America/New_York")
B = pd.DataFrame({"di": (end.year * 10000 + end.month * 100 + end.day).astype(np.int64), "m": (end.hour * 60 + end.minute).astype(int), "c": B["close"].to_numpy(float), "iid": B["instrument_id"].to_numpy()})
B = B[HO.keep(B["di"].to_numpy())]
BR = {d: (g["m"].to_numpy(), g["c"].to_numpy(), g["iid"].to_numpy()) for d, g in B.groupby("di")}
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[((r["di"] >= 20190101) & (r["di"] <= 20201231)) | ((r["di"] >= 20220110) & (r["di"] <= 20251119))]; r = r[HO.keep(r["di"].to_numpy())]
px = LC.Px(r); C = px.CM; days = [d for d in px.days if d in BR]; SLOTS = list(range(585, 931, 5))


def brent_at(d, m, br=None):
    """Last Brent close known at clock m (bar ending at or before m) with its bar end and instrument (Amendment 1: no staleness cut)."""
    mm, cc, ii = (br or BR)[d]; k = np.flatnonzero(mm <= m)
    if not len(k): return None, None, None
    k = k[-1]; return cc[k], ii[k], mm[k]


def inputs(d, m, Cd, br=None):
    j = m - 571; out = {}
    for k in KS:
        b1, i1, e1 = brent_at(d, m, br); b0, i0, e0 = brent_at(d, m - k, br); mm, _, ii = (br or BR)[d]
        same = b1 is not None and b0 is not None and e1 > e0 and len(set(ii[(mm > e0) & (mm <= e1)]) | {i0}) == 1   # a real span, one contract throughout
        out[f"b{k}"] = np.log(b1 / b0) * 1e4 if same else np.nan
        out[f"s{k}"] = np.log(Cd[j] / Cd[j - k]) * 1e4 if j - k >= 0 else np.nan
    return out


rows = []
for d in days:
    Cd = C[px.row[d]]
    for m in SLOTS:
        j = m - 571; x = inputs(d, m, Cd)
        for H in HS: x[f"f{H}"] = np.log(Cd[j + H] / Cd[j]) * 1e4 if j + H < 390 else np.nan
        x.update(di=int(d), m=m, year=int(d // 10000)); rows.append(x)
F = pd.DataFrame(rows); F["period"] = np.where(F["year"] <= 2020, "2019_2020", F["year"].astype(str)); assert not F.duplicated(["di", "m"]).any() and F[F["year"] == 2022]["di"].min() >= 20220110 and F["year"].min() >= 2019
rng = np.random.default_rng(20261205); la_bad = 0                                 # look-ahead: inputs with everything after the decision minute spoiled
for q in rng.choice(len(F), 300, replace=False):
    d, m = int(F.at[q, "di"]), int(F.at[q, "m"]); Cd = C[px.row[d]].copy(); Cd[m - 571 + 1:] = np.nan
    mm, cc, ii = BR[d]; cc2 = cc.copy(); cc2[mm > m] = cc2[mm > m] * 1.37; br2 = dict(BR); br2[d] = (mm, cc2, ii)   # Brent after m spoiled
    a = inputs(d, m, Cd, br2); b = {k: F.at[q, k] for k in a}
    la_bad += int(any(not ((np.isnan(a[k]) and np.isnan(b[k])) or abs(a[k] - b[k]) < 1e-9) for k in a))
assert la_bad == 0, f"look-ahead failed {la_bad}"
for k in KS:
    for v in (f"b{k}", f"s{k}"): F["z" + v] = F.groupby("year")[v].transform(lambda s: (s - s.mean()) / s.std())
if PLANT: F["f15"] = F["f15"] + 0.3 * F["f15"].std() * F["zb15"].fillna(0)


def ols_t(y, xb, xs, cl):
    ok = np.isfinite(y) & np.isfinite(xb) & np.isfinite(xs); y, xb, xs, cl = y[ok], xb[ok], xs[ok], cl[ok]
    X = np.column_stack([np.ones(len(y)), xb, xs]); XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    s = pd.DataFrame(X * e[:, None]).groupby(cl).sum().to_numpy(); V = XtX @ (s.T @ s) @ XtX; G = len(np.unique(cl)); V *= G / max(G - 1, 1)
    return float(b[1]), float(b[1] / np.sqrt(V[1, 1])), int(len(y))


res = {"mode": "plant" if PLANT else "real", "decisions": int(len(F)), "days": int(F["di"].nunique()), "lookahead_bad": la_bad, "cells": {}}
dix = F["di"].to_numpy(); udays = np.unique(dix); slot = F["m"].to_numpy()
pos = {(int(a), int(b)): q for q, (a, b) in enumerate(zip(dix, slot))}
for k in KS:
    zb = F[f"zb{k}"].to_numpy(); zs = F[f"zs{k}"].to_numpy()
    nulls = []                                                                      # day-shift null: each day's Brent column taken from a random other day, same clock slot
    for s in range(200):
        g_ = np.random.default_rng(1000 + s); p_ = g_.permutation(udays)
        while (p_ == udays).any(): fx = p_ == udays; p_[fx] = g_.permutation(udays)[: fx.sum()]
        perm = dict(zip(udays, p_))
        nulls.append(np.array([zb[pos[(int(perm[a]), int(b))]] if (int(perm[a]), int(b)) in pos else np.nan for a, b in zip(dix, slot)]))
    for H in HS:
        y = F[f"f{H}"].to_numpy(); b, t, n = ols_t(y, zb, zs, dix)
        nt = [abs(ols_t(y, zn, zs, dix)[1]) for zn in nulls]; p99 = float(np.percentile(nt, 99))
        per = {p: ols_t(y[F["period"] == p], zb[F["period"] == p], zs[F["period"] == p], dix[F["period"] == p])[:2] for p in sorted(F["period"].unique())}
        same = sum(np.sign(v[0]) == np.sign(b) for v in per.values())
        fh = (slot <= 630); tod = {"first_hour": ols_t(y[fh], zb[fh], zs[fh], dix[fh])[:2], "rest": ols_t(y[~fh], zb[~fh], zs[~fh], dix[~fh])[:2]}
        bv = F[f"b{k}"]; q05 = bv.groupby(F["year"]).transform(lambda s: s.quantile(0.05)).to_numpy(); q95 = bv.groupby(F["year"]).transform(lambda s: s.quantile(0.95)).to_numpy()
        okr = np.isfinite(y) & np.isfinite(zb) & np.isfinite(zs); big = okr & ((bv.to_numpy() <= q05) | (bv.to_numpy() >= q95))
        sgn = np.sign(b) * np.where(bv.to_numpy() >= q95, 1.0, -1.0); bigm = float(np.mean((sgn * y)[big]))
        lead = bool(abs(t) >= 3 and abs(t) > p99 and same >= 4)
        res["cells"][f"k{k}_H{H}"] = {"coef_bp_per_z": round(b, 3), "t": round(t, 2), "n": n, "null_p99_abs_t": round(p99, 2), "periods": {p: [round(v[0], 3), round(v[1], 2)] for p, v in per.items()},
                                      "same_sign_periods": int(same), "time_of_day": {kk: [round(v[0], 3), round(v[1], 2)] for kk, v in tod.items()}, "big_move_bp": round(bigm, 2), "big_move_bp_raw": bigm, "big_n": int(big.sum()), "lead": lead}
res["any_lead"] = any(v["lead"] for v in res["cells"].values()); res["lead_worth_money"] = any(v["lead"] and v["big_move_bp_raw"] >= 4 for v in res["cells"].values())
json.dump(res, open(os.path.join(OUT, "br_plant.json" if PLANT else "br_result.json"), "w"), indent=1)
print("written", res["mode"], "| decisions", len(F), "days", res["days"], "| look-ahead bad", la_bad, flush=True)
