#!/usr/bin/env python3
"""PREREG S3 (`s3_scorecard_train2_v1.py build | dry | read`): the scorecard of the same-day-option era.
  build : allowed rows 10 Jan 2022 to 19 Nov 2025; keeps the votes that are above zero overall and in both halves; writes s3_frozen.json
  dry   : the read path on allowed data (2024 to 19 Nov 2025): inputs identical to the old file, and the same figure as the build path
  read  : the ONE read of the reserved year, 2 Dec 2025 to 25 Nov 2026 (needs HOLDOUT_READ=1 and s3_frozen.json)
Votes coded exactly as in s2_scorecard_train2_v1.py. Equal points. Nothing is fitted."""
import glob, hashlib, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MODE = sys.argv[1]; MM = os.path.expanduser("~/mm"); COST = 9.0
OLD = os.path.join(HERE, "ag_a12_dataset.npz"); NEW = os.path.join(HERE, "s3_reserved_prep.npz"); FROZEN = os.path.join(HERE, "s3_frozen.json")
FOMC = set(int(x.replace("-", "")) for x in """2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10""".split())
NAMES = ["F1 hourly candle turn", "F3 solid candle through mid", "F4 short stretch, daily far side", "G1 VWAP reclaim", "G2 contraction-day breakout",
         "G3 with a heavy-volume candle", "G4 against a quiet wide bar", "G5 pre-FOMC"]


def load_bars(m0, m1, d_lo, d_hi):
    fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw["di"] >= d_lo) & (raw["di"] <= d_hi)]
    H.refuse(raw["di"].to_numpy(), "S3 price bars (%s)" % MODE)
    return raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)


def compute(dt, tm, X, X1, rth):
    """Votes (dict of arrays) and outcomes at 15 / 30 / 60 minutes for the decision rows given."""
    N = len(dt); px = rth.set_index(["di", "m"])["close"]
    at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([dt, mm])).to_numpy()  # noqa: E731
    ent = at(tm + 1); F = {h: (at(tm + 1 + h) / ent - 1.0) * 68000.0 for h in (15, 30, 60)}
    o_, h_, l_, c_, v_ = (rth[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
    a1_ = np.maximum(pd.Series(h_ - l_).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
    ma_ = pd.Series(c_).rolling(20, min_periods=10).mean().to_numpy()
    mb_ = np.maximum(pd.Series(np.abs(c_ - o_)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
    mv_ = np.maximum(pd.Series(v_).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
    di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
    ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
    day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}; nxt = {int(a): int(b) for a, b in zip(ud[:-1], ud[1:])}
    dd = rth.groupby("di", sort=True).agg(h=("high", "max"), l=("low", "min")).reset_index()
    Hh, Ll, days = dd["h"].to_numpy(), dd["l"].to_numpy(), dd["di"].to_numpy(); rg = Hh - Ll; contr = {}
    r2 = np.full(len(dd), np.nan); r3 = np.full(len(dd), np.nan)
    for i in range(2, len(dd)):
        r2[i] = max(Hh[i - 1:i + 1]) - min(Ll[i - 1:i + 1]); r3[i] = max(Hh[i - 2:i + 1]) - min(Ll[i - 2:i + 1])
    for i in range(24, len(dd)):
        if (pd.Timestamp(str(days[i])) - pd.Timestamp(str(days[i - 24]))).days > 60: continue          # a gap in the data: no lookback across it
        pv = i - 1
        contr[int(days[i])] = bool(rg[pv] < rg[pv - 3:pv].min() or rg[pv] < rg[pv - 6:pv].min() or r2[pv] < np.nanmin(r2[pv - 20:pv]) or r3[pv] < np.nanmin(r3[pv - 20:pv]))
    htf_dn, htf_up = X[:, 5], X[:, 6]
    rside = np.where((htf_up >= 1) & (htf_dn == 0), -1, np.where((htf_dn >= 1) & (htf_up == 0), 1, 0))
    f3 = np.zeros(N, int); g1 = np.zeros(N, int); g2 = np.zeros(N, int); g3 = np.zeros(N, int); g4 = np.zeros(N, int); g5 = np.zeros(N, int)
    for d, rows in pd.Series(np.arange(N)).groupby(dt).indices.items():
        d = int(d); s0, s1 = day_slice[d]
        o, h, l, c, v, ma, mb, mv, a1, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], v_[s0:s1], ma_[s0:s1], mb_[s0:s1], mv_[s0:s1], a1_[s0:s1], m_[s0:s1]
        n = len(c); body = c - o; rng = h - l
        cv = np.cumsum(v); vw = np.where(cv > 0, np.cumsum((h + l + c) / 3.0 * v) / np.maximum(cv, 1.0), c)
        g1bar = np.zeros(n, int)
        if n > 121 and mm[0] == 571:
            below = bool((c[:30] < vw[:30]).any()); above = bool((c[:30] > vw[:30]).any()); jc = -1; sd = 0
            for j in range(30, 121):
                if below and c[j - 1] < vw[j - 1] and c[j] > vw[j]: jc, sd = j, 1; break
                if above and c[j - 1] > vw[j - 1] and c[j] < vw[j]: jc, sd = j, -1; break
                below |= c[j] < vw[j]; above |= c[j] > vw[j]
            if sd != 0:
                back = np.nonzero((c[jc + 1:] - vw[jc + 1:]) * sd < 0)[0]; end = jc + 1 + int(back[0]) if len(back) else n
                g1bar[jc:end] = sd
        g2bar = np.zeros(n, int)
        if contr.get(d, False):
            up, dn = o[0] * 1.003, o[0] * 0.997
            ju = np.nonzero(h >= up)[0]; jd = np.nonzero(l <= dn)[0]
            ju = int(ju[0]) if len(ju) else 10 ** 9; jd = int(jd[0]) if len(jd) else 10 ** 9
            if ju != jd and min(ju, jd) < n:
                sd = 1 if ju < jd else -1; j0 = min(ju, jd)
                opp = np.nonzero((l[j0 + 1:] <= dn) if sd == 1 else (h[j0 + 1:] >= up))[0]; end = j0 + 1 + int(opp[0]) if len(opp) else n
                g2bar[j0:end] = sd
        pre = d in FOMC; eve = nxt.get(d, 0) in FOMC
        pos = np.searchsorted(mm, tm[rows])
        for r, p in zip(rows, pos):
            if p >= n or mm[p] != tm[r] or p < 5: continue
            sdr = rside[r]
            if sdr != 0:
                for j in range(p - 2, p + 1):
                    b = body[j] * sdr
                    if b > 0 and b >= 0.6 * max(rng[j], 1e-9) and b >= mb[j] and (o[j] - ma[j]) * sdr < 0 and (c[j] - ma[j]) * sdr > 0:
                        f3[r] = sdr; break
            g1[r] = g1bar[p]; g2[r] = g2bar[p]
            w = np.arange(p - 4, p + 1); j = w[np.argmax(np.abs(body[w]))]
            if body[j] != 0 and v[j] >= 2.0 * mv[j]: g3[r] = int(np.sign(body[j]))
            if rng[p] >= 1.5 * a1[p] and body[p] != 0 and v[p] <= 0.7 * mv[p]: g4[r] = -int(np.sign(body[p]))
            if (pre and tm[r] < 825) or (eve and tm[r] >= 825): g5[r] = 1
    b1, b5, bdp = X1[:, 5], X1[:, 6], X[:, 4]
    f4 = np.where((b1 >= 0.85) & (b5 >= 0.85) & (bdp <= -0.3), 1, np.where((b1 <= -0.85) & (b5 <= -0.85) & (bdp >= 0.3), -1, 0)).astype(int)
    return dict(zip(NAMES, [X[:, 37].astype(int), f3, f4, g1, g2, g3, g4, g5])), F


def cmean(y, d):
    ok = np.isfinite(y); y, d = y[ok], d[ok]
    if len(y) < 50 or len(np.unique(d)) < 30: return {"n": int(len(y)), "days": int(len(np.unique(d)))}
    m = y.mean(); se = np.sqrt((pd.Series(y - m).groupby(d).sum() ** 2).sum()) / len(y)
    return {"n": int(len(y)), "days": int(len(np.unique(d))), "mean_c": round(float(m), 2), "t": round(float(m / se), 2), "se": round(float(se), 2)}


def rows_of(path, lo, hi, allowed_only):
    D = np.load(path); dt0 = D["dec_dt"].astype(np.int64); m = (dt0 >= lo) & (dt0 <= hi)
    if allowed_only: m &= H.keep(dt0)
    dt = dt0[m]; H.refuse(dt, "S3 decisions (%s)" % MODE)
    return dt, D["dec_tm"].astype(np.int64)[m], D["Xctx"].astype(np.float32)[m], D["X1m"][D["dec_gk"].astype(np.int64)[m]].astype(np.float32)


def score_of(V, kept):
    s = np.column_stack([V[k] for k in kept]).sum(axis=1); return np.sign(s), np.abs(s)


if MODE == "build":
    dt, tm, X, X1 = rows_of(OLD, 20220110, 20251119, True)
    V, F = compute(dt, tm, X, X1, load_bars("2022-01", "2025-11", 20220103, 20251119))
    halves = (("2022_2023", dt < 20240101), ("2024_Nov2025", dt >= 20240101)); kept = []; out = {"rows": int(len(dt)), "days": int(len(np.unique(dt))), "votes": {}}
    print("build rows %d on %d days (%d to %d)" % (len(dt), out["days"], dt.min(), dt.max()), flush=True)
    for nm in NAMES:
        v = V[nm]; m = v != 0; al = cmean(v[m] * F[60][m], dt[m]); hv = [cmean(v[m & hm] * F[60][m & hm], dt[m & hm]) for _, hm in halves]
        ok = al.get("mean_c", -1) > 0 and all(x.get("mean_c", -1) > 0 for x in hv)
        if ok: kept.append(nm)
        out["votes"][nm] = {"votes_pct": round(100 * float(m.mean()), 2), "all": al, "halves": hv, "kept": bool(ok)}
        print("  %-34s votes %5.2f%% | all %7s (t %5s) | halves %7s / %7s | %s" % (nm, 100 * m.mean(), al.get("mean_c"), al.get("t"), hv[0].get("mean_c"), hv[1].get("mean_c"), "KEPT" if ok else "dropped"), flush=True)
    side, size = score_of(V, kept)
    for k in (1, 2, 3):
        m = size == k if k < 3 else size >= 3; print("  size %s: %s | halves %s / %s" % (k if k < 3 else "3+", cmean(side[m] * F[60][m], dt[m]), cmean(side[m & halves[0][1]] * F[60][m & halves[0][1]], dt[m & halves[0][1]]).get("mean_c"), cmean(side[m & halves[1][1]] * F[60][m & halves[1][1]], dt[m & halves[1][1]]).get("mean_c")), flush=True)
    m = size >= 2; out["size2plus_build"] = cmean(side[m] * F[60][m], dt[m]); print("  size 2+: %s" % out["size2plus_build"], flush=True)
    frozen = {"kept": kept, "rule": "act when the net count of kept votes is 2 or more; side = its sign; equal points", "built_on": "allowed rows 2022-01-10 .. 2025-11-19", "cost_c": COST}
    json.dump(frozen, open(FROZEN, "w"), indent=1); json.dump(out, open(os.path.join(HERE, "s3_build_results_v1.json"), "w"), indent=1)
    print("FROZEN %s sha256 %s" % (kept, hashlib.sha256(open(FROZEN, "rb").read()).hexdigest()[:16]), flush=True)

elif MODE == "dry":
    kept = json.load(open(FROZEN))["kept"]
    a = rows_of(OLD, 20240102, 20251119, True); b = rows_of(NEW, 20240102, 20251119, True)
    assert len(a[0]) == len(b[0]) and (a[0] == b[0]).all() and (a[1] == b[1]).all(), "the two files do not hold the same decision rows on the shared days"
    dX = float(np.nanmax(np.abs(a[2][:, [4, 5, 6, 37]] - b[2][:, [4, 5, 6, 37]]))); dX1 = float(np.nanmax(np.abs(a[3][:, [5, 6]] - b[3][:, [5, 6]])))
    print("shared rows %d; largest input difference: context %.6f, one-minute %.6f" % (len(a[0]), dX, dX1), flush=True)
    bars = load_bars("2023-11", "2025-11", 20231101, 20251119); res = []
    for nm_, (dt, tm, X, X1) in (("old file", a), ("new file", b)):
        V, F = compute(dt, tm, X, X1, bars); side, size = score_of(V, kept); m = size >= 2
        res.append(cmean(side[m] * F[60][m], dt[m])); print("  %s: size 2+ on 2024 to 19 Nov 2025: %s" % (nm_, res[-1]), flush=True)
    ok = dX == 0 and dX1 == 0 and res[0] == res[1]
    print("DRY RUN %s" % ("PASS: the read path reproduces the build path" if ok else "FAIL: do not read"), flush=True)
    json.dump({"input_diff_ctx": dX, "input_diff_1m": dX1, "old": res[0], "new": res[1], "pass": bool(ok)}, open(os.path.join(HERE, "s3_dry_results_v1.json"), "w"), indent=1)

elif MODE == "read":
    assert os.environ.get("HOLDOUT_READ") == "1", "the read needs HOLDOUT_READ=1"
    assert json.load(open(os.path.join(HERE, "s3_dry_results_v1.json")))["pass"], "the dry run has not passed"
    fz = json.load(open(FROZEN)); kept = fz["kept"]
    print("frozen rule sha256 %s; kept %s" % (hashlib.sha256(open(FROZEN, "rb").read()).hexdigest()[:16], kept), flush=True)
    dt, tm, X, X1 = rows_of(NEW, 20251202, 20261125, False)
    V, F = compute(dt, tm, X, X1, load_bars("2025-10", "2026-11", 20251001, 20261125))
    side, size = score_of(V, kept); out = {"rows": int(len(dt)), "days": int(len(np.unique(dt))), "first": int(dt.min()), "last": int(dt.max()), "kept": kept}
    print("reserved window: %d decisions on %d days (%d to %d)" % (len(dt), out["days"], dt.min(), dt.max()), flush=True)
    for nm in kept:
        m = V[nm] != 0; out[nm] = cmean(V[nm][m] * F[60][m], dt[m]); print("  %-34s %s" % (nm, out[nm]), flush=True)
    m1 = size == 1; m2 = size >= 2
    one = cmean(side[m1] * F[60][m1], dt[m1]); two = cmean(side[m2] * F[60][m2], dt[m2])
    print("  exactly 1 vote : %s" % one); print("  2 or more votes: %s | 30m %s | 15m %s" % (two, cmean(side[m2] * F[30][m2], dt[m2]).get("mean_c"), cmean(side[m2] * F[15][m2], dt[m2]).get("mean_c")), flush=True)
    y = side[m2] * F[60][m2]; d2 = dt[m2]; okf = np.isfinite(y); daysum = pd.Series(y[okf]).groupby(d2[okf]).sum().sort_values(ascending=False)
    drop = set(daysum.index[:2].tolist()); mk = okf & ~np.isin(d2, list(drop)); wo = float(y[mk].mean()) if mk.any() else float("nan")
    trades = []
    for d in np.unique(dt):
        idx = np.where((dt == d) & m2)[0]; idx = idx[np.argsort(tm[idx])]; last = -10 ** 9
        for i in idx:
            if tm[i] >= last + 60 and np.isfinite(F[60][i]): trades.append((int(d), float(side[i] * F[60][i]))); last = tm[i]
    tv = np.array([x[1] for x in trades]); td = np.array([x[0] for x in trades]); st = cmean(tv, td) if len(tv) else {"n": 0}
    print("  without its 2 best days: %.2f | one position at a time: %s, %.2f trades a day" % (wo, st, len(tv) / out["days"]), flush=True)
    c1 = "mean_c" in two and two["mean_c"] > COST and two["t"] >= 2.0; c2 = "mean_c" in two and "mean_c" in one and two["mean_c"] > one["mean_c"]; c3 = wo > COST
    verdict = "PASS" if (c1 and c2 and c3) else ("FAIL" if ("mean_c" in two and two["mean_c"] <= 0) else "UNCLEAR")
    out.update({"one": one, "two_plus": two, "without_2_best_days_c": round(wo, 2), "trades": st, "trades_a_day": round(len(tv) / out["days"], 2), "conditions": {"above_cost_t2": bool(c1), "above_one_vote": bool(c2), "without_2_best_days_above_cost": bool(c3)}, "verdict": verdict})
    print("CONDITIONS %s -> S3 READ: %s" % (out["conditions"], verdict), flush=True)
    json.dump(out, open(os.path.join(HERE, "s3_read_results_v1.json"), "w"), indent=1)
else:
    raise SystemExit("usage: s3_scorecard_train2_v1.py build | dry | read")
