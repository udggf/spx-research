#!/usr/bin/env python3
"""PREREG_2026-12-07_carbon-r2-hyg-shock_v1.md: a large HYG 5-minute bar against SPY in fast markets, SPY shares, 60-minute hold. Writes cid/hygs_result_v1.json.
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I hygs_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
OUT = os.path.join(HERE, "cid"); os.makedirs(OUT, exist_ok=True); LO, HI = 20181120, 20251119; CENTS = 6.8        # review 1: 1 bp of SPY at $680 = 6.8 cents
K0, K1 = 6, 62                                                                                        # 5-minute bars ending 10:05 .. 14:45 (bar k ends at minute 575 + 5k)


def five(sym, keep_days):
    """5-minute bars (n, 78) from the 1-minute arrays; a missing minute carries the last price. Returns O1 (1-minute opens, filled) too."""
    d, O, H, L, C = S.load_min(sym); m = np.isin(d, keep_days); d, O, H, L, C = d[m], O[m], H[m], L[m], C[m]
    Cf = pd.DataFrame(C).ffill(axis=1).bfill(axis=1).to_numpy(); O = np.where(np.isfinite(O), O, Cf); H = np.where(np.isfinite(H), H, Cf); L = np.where(np.isfinite(L), L, Cf)
    n = len(d); r = lambda A: A.reshape(n, 78, 5)                                                    # noqa: E731
    return d.astype(np.int64), r(O)[:, :, 0], r(H).max(2), r(L).min(2), r(Cf)[:, :, 4], O


def stat(bp, days=None):
    bp = np.asarray(bp, float)
    if len(bp) < 3: return dict(n=int(len(bp)))
    o = dict(n=int(len(bp)), mean_cents=round(float(bp.mean() * CENTS), 2), t=round(float(bp.mean() / (bp.std(ddof=1) / np.sqrt(len(bp)))), 2), right=round(float((bp > 0).mean()), 3))
    if days is not None:
        g = pd.Series(bp).groupby(np.asarray(days)).mean().to_numpy()
        if len(g) >= 3: o.update(days=int(len(g)), t_by_day=round(float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), 2))
    return o


def trades(D, thr, hold, gate, against=True):
    """One trade at a time. gate: 'fast' (range above its 90th percentile), 'slow' (at or below its median), 'none'."""
    d, C5, O1, rs, rh, R, q90, q50 = D; out = []
    for i in range(len(d)):
        if not (LO <= d[i] <= HI): continue
        free = 0
        for k in range(K0, K1 + 1):
            if k < free or not np.isfinite(q90[i, k]): continue
            if gate == "fast" and not R[i, k] > q90[i, k]: continue
            if gate == "slow" and not R[i, k] <= q50[i, k]: continue
            side = -1 if rh[i, k] <= -thr else (1 if rh[i, k] >= thr else 0)
            if side == 0 or (against and side * rs[i, k] > 0): continue
            if k + hold > 77: continue
            e = O1[i, 5 * (k + 1)]; x = C5[i, k + hold]
            base = O1[i, 0] if k == 6 else C5[i, k - 7]                                               # review 2: at 10:05 the 30 minutes before start at the 09:30 open
            pre = side * (C5[i, k - 1] / base - 1) * 1e4                                       # SPY over the 30 minutes before the shock bar, in HYG's direction
            out.append((int(d[i]), k, side, side * (x / e - 1) * 1e4, pre)); free = k + hold
    return pd.DataFrame(out, columns=["d", "k", "side", "bp", "pre_bp"])


if __name__ == "__main__":
    ds = S.load_min("SPY")[0]; dh = S.load_min("HYG")[0]; both = np.intersect1d(ds, dh)
    d, O5, H5, L5, C5, O1 = five("SPY", both); dH, _, _, _, C5h, _ = five("HYG", both); assert (d == dH).all() and HO.keep(d).all()
    rs = np.full(C5.shape, np.nan); rs[:, 1:] = C5[:, 1:] / C5[:, :-1] - 1; rh = np.full(C5.shape, np.nan); rh[:, 1:] = C5h[:, 1:] / C5h[:, :-1] - 1
    R = np.full(C5.shape, np.nan)
    for k in range(5, 78): R[:, k] = (H5[:, k - 5:k + 1].max(1) - L5[:, k - 5:k + 1].min(1)) / C5[:, k]
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(d).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    roll = lambda q: pd.DataFrame(R).groupby(seg).transform(lambda s: s.shift(1).rolling(60).quantile(q)).to_numpy()   # noqa: E731  previous 60 sessions, same bar, no bridge
    q90, q50 = roll(0.9), roll(0.5); D = (d, C5, O1, rs, rh, R, q90, q50)
    el = d[np.isfinite(q90[:, K0]) & (d >= LO) & (d <= HI)]; pos = {x: i for i, x in enumerate(S.SES)}; p = np.array([pos[x] for x in el])
    cut = np.r_[0, np.where(np.diff(p) > 20)[0] + 1, len(p)]; yrs = float(sum(p[b - 1] - p[a] + 1 for a, b in zip(cut[:-1], cut[1:])) / 252.0)
    T = trades(D, 0.0020, 12, "fast")
    by_year = {str(int(y)): [int(len(g)), round(float(g.bp.mean() * CENTS), 1), round(float((g.bp > 0).mean()), 2)] for y, g in T.groupby(T.d // 10000)}
    out = dict(first_day=int(el[0]), last_day=int(el[-1]), years=round(yrs, 2), hyg_bars_abs_ge_020pct_in_window=int((np.abs(rh[np.isin(d, el)][:, K0:K1 + 1]) >= 0.0020).sum()),
               verdict_rule=stat(T.bp, T.d), per_year=round(len(T) / yrs, 1), by_year=by_year, up=stat(T.bp[T.side > 0]), down=stat(T.bp[T.side < 0]),
               spy_30min_before_shock_in_hyg_direction=stat(T.pre_bp), without_march_2020=stat(T.bp[(T.d < 20200224) | (T.d > 20200430)]))
    b = T.bp.to_numpy(); ym = [g.bp.mean() for _, g in T.groupby(T.d // 10000) if len(g) >= 5]
    out["FOUND"] = bool(len(b) >= 3 and len(b) / yrs >= 15 and b.mean() * CENTS >= 20 and b.mean() / (b.std(ddof=1) / np.sqrt(len(b))) >= 2.5 and (b > 0).mean() >= 0.535
                        and len(ym) > 0 and sum(1 for v in ym if v > 0) >= 0.6 * len(ym))
    prof = {}
    for thr in (0.0010, 0.0015, 0.0020, 0.0025):
        for hold, lab in ((1, "5m"), (2, "10m"), (3, "15m"), (6, "30m"), (12, "60m"), (18, "90m")):
            t = trades(D, thr, hold, "fast"); prof[f"fast_thr{thr * 100:.2f}_{lab}"] = stat(t.bp, t.d) | dict(per_year=round(len(t) / yrs, 1))
    for gate in ("slow", "none"):
        for thr in (0.0010, 0.0020):
            t = trades(D, thr, 12, gate); prof[f"{gate}_thr{thr * 100:.2f}_60m"] = stat(t.bp, t.d) | dict(per_year=round(len(t) / yrs, 1))
    t = trades(D, 0.0020, 12, "fast", against=False); prof["fast_thr0.20_60m_any_spy_bar"] = stat(t.bp, t.d) | dict(per_year=round(len(t) / yrs, 1))
    out["profile_info"] = prof; out["trade_list"] = T.round(1).to_dict("records")
    json.dump(out, open(os.path.join(OUT, "hygs_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "trade_list"}, indent=1, default=float))
