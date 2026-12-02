"""Cycle 44 (design: CYCLE_LOG_0dte_v1.md, "Cycle 44 design"; committed to git BEFORE the first run). Pure market data, train2, free.
The one input class on data already held that has not been used as a signal: the SPX option quotes themselves. End-of-day readings of the
option surface at 15:55 New York (mid prices; the first of 15:55-15:57 with a valid call and put at one strike), May 2022 - Nov 2026:
  IMPL   the next-session at-the-money straddle as % of the forward (the implied move for tomorrow)
  SKEW   the put 1% below the forward over the call 1% above it, next-session expiry (how much dearer downside is)
  RR2    (put 2% below minus call 2% above) as % of the forward, next-session expiry
  TERM   the next-session straddle against the straddle five sessions out, each divided by the square root of its days (front-loaded fear)
  CHG    the day's change in IMPL
  USED   today's absolute SPY move divided by yesterday's IMPL (did the day use up its implied move)
Events: IMPL / SKEW / RR2 / TERM / USED in the top or bottom fifth of their own last 60 days; CHG up or down by 1.5 x its prior 60-day sd. 12 events.
Outcome: SPY's move from that day's close to the next close (dividends included), minus its average; also the overnight part.
With only 4.5 years there is no room for a walk-forward. Test: each event's mean next-day move over the whole span, and the LARGEST |t| of the
12 compared with the largest |t| of 500 runs with outcomes shuffled within year x VIX range x trend (so trying 12 events is paid for).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle44_option_surface_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H}/fwdV"); rng = np.random.default_rng(20261202)
FILES = {}
for sub in ("friend2_spx", "friend_spx"):
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); osi = lambda d: d[2:4] + d[5:7] + d[8:10]                # noqa: E731
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin([955, 956, 957]) & (s.str[:6].str.strip() == "SPXW") & (Q.ask > 0) & (Q.bid >= 0) & (Q.bid <= Q.ask); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["mid"] = (Q.bid + Q.ask) / 2; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); i = DAYS.index(d)

    def surf(k):
        if i + k >= len(DAYS): return None
        for m in (955, 956, 957):
            g = Q[(Q.exp == osi(DAYS[i + k])) & (Q.qm == m)]; c = g[g.cp == "C"].set_index("K").mid; p = g[g.cp == "P"].set_index("K").mid; ks = c.index.intersection(p.index)
            if len(ks):
                K0 = (c.reindex(ks) - p.reindex(ks)).abs().idxmin(); return c, p, float(K0 + c[K0] - p[K0]), float(c[K0] + p[K0])
        return None

    def near(x, target, F):
        K = x.index[np.argmin(np.abs(x.index.to_numpy() - target))]; return float(x[K]) if abs(K - target) <= 0.003 * F else np.nan
    a = surf(1)
    if a:
        c, p, F, strad = a; out.update(F=F, IMPL=strad / F * 100, SKEW=near(p, F * 0.99, F) / max(near(c, F * 1.01, F), 1e-9) if np.isfinite(near(c, F * 1.01, F)) else np.nan,
                                         RR2=(near(p, F * 0.98, F) - near(c, F * 1.02, F)) / F * 100)
        b = surf(5)
        if b: out["TERM"] = strad / (b[3] / np.sqrt(5))
    return out


if __name__ == "__main__":
    import fwd_v20_tracker_v1 as trk
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    T = pd.DataFrame(R).set_index("date"); DD = os.path.join(H, "mm", "conf_v1", "c37", "data")
    D = pd.read_csv(os.path.join(DD, "SPY_daily.csv")); D["date"] = D.date.astype(str).str[:10]; D = D[D.date <= "2026-11-25"].drop_duplicates("date").reset_index(drop=True)
    dv = pd.read_csv(os.path.join(DD, "SPY_div.csv")); vxd = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vix = D.date.map(dict(zip(vxd.date.astype(str).str[:10], vxd.close))).to_numpy(float)
    G = trk.signals(D, dv, vix); ac = G["ac"]; f_ = ac / D.close.to_numpy(float); ret = (ac / sh(ac, 1) - 1) * 100
    X = pd.DataFrame(dict(date=D.date, y=sh(ret, -1), on=(sh(D.open.to_numpy(float) * f_, -1) / ac - 1) * 100, absret=np.abs(ret), vb=np.digitize(np.nan_to_num(vix, nan=0), [16, 22]),
                          tr=(ac > S(ac).rolling(200).mean().to_numpy()).astype(int))).set_index("date")
    T = T.join(X, how="inner"); T = T[T.y.notna()].copy(); T["CHG"] = T.IMPL - T.IMPL.shift(1); T["USED"] = T.absret / T.IMPL.shift(1)
    ev = {}
    for nm in ("IMPL", "SKEW", "RR2", "TERM", "USED"):
        r = T[nm].rolling(60, min_periods=40).rank(pct=True); ev[nm + "_high"], ev[nm + "_low"] = BL(r >= 0.8), BL(r <= 0.2)
    sdc = T.CHG.rolling(60, min_periods=40).std().shift(1); ev["CHG_up"], ev["CHG_down"] = BL(T.CHG >= 1.5 * sdc), BL(T.CHG <= -1.5 * sdc)
    ok = BL(T.IMPL.rolling(60, min_periods=40).count().shift(1) >= 40); T = T[ok].copy(); ev = {k_: v[ok] for k_, v in ev.items()}; T.to_csv(os.path.join(HERE, "cycle44_sessions_v1.csv"))
    y = T.y.to_numpy(float) - T.y.mean(); on = T.on.to_numpy(float) - T.on.mean(); half = (T.index < "2024-07-01")

    def tstat(v):
        return float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))) if len(v) >= 30 else 0.0
    res = dict(days=int(len(T)), span=[T.index[0], T.index[-1]], coverage={k_: int(T[k_].notna().sum()) for k_ in ("IMPL", "SKEW", "RR2", "TERM")}, events={})
    for k_, m in ev.items():
        res["events"][k_] = dict(n=int(m.sum()), next_day_pct=round(float(y[m].mean()), 3) if m.sum() else None, t=round(tstat(y[m]), 2), overnight_pct=round(float(on[m].mean()), 3) if m.sum() else None,
                                 first_half=[int((m & half).sum()), round(float(y[m & half].mean()), 3) if (m & half).sum() else None], second_half=[int((m & ~half).sum()), round(float(y[m & ~half].mean()), 3) if (m & ~half).sum() else None])
        print(k_, res["events"][k_], flush=True)
    grp = (pd.to_datetime(T.index).year * 10 + T.vb.to_numpy() * 2 + T.tr.to_numpy()); mx = np.empty(500); idx = np.arange(len(y))
    for j in range(500):                                                        # outcomes shuffled within year x VIX range x trend; the largest |t| of the 12 each time
        pm = idx.copy()
        for g_ in np.unique(grp):
            w = np.flatnonzero(grp == g_); pm[w] = w[rng.permutation(len(w))]
        ys = y[pm]; mx[j] = max(abs(tstat(ys[m])) for m in ev.values())
    best = max(res["events"], key=lambda k_: abs(res["events"][k_]["t"])); b = res["events"][best]; p95 = float(np.percentile(mx, 95))
    same = b["first_half"][1] is not None and b["second_half"][1] is not None and np.sign(b["first_half"][1]) == np.sign(b["second_half"][1])
    res["largest"] = dict(event=best, t=b["t"], null_largest_abs_t_95th=round(p95, 2), null_largest_abs_t_median=round(float(np.median(mx)), 2), share_of_shuffles_with_a_larger_t_pct=round(float((mx >= abs(b["t"])).mean() * 100), 1), same_sign_in_both_halves=bool(same))
    res["verdict"] = "LEAD" if abs(b["t"]) > p95 and same else "NO LEAD"
    print(res["largest"], res["verdict"], res["coverage"], res["days"]); json.dump(res, open(os.path.join(HERE, "cycle44_results_v1.json"), "w"), indent=1)
