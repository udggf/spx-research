#!/usr/bin/env python3
"""PREREG_2026-12-06_rare-setup-scoreboard_v1.md (+ Amendment 1): combinations (1-3) of 32 daily conditions at the close; outcome = +-0.5 ATR20 first touch within 2 sessions.
Discovery SPY 2010-2017; confirmation 2018-2025 on eight funds (moomoo daily qfq); luck check by 20 time-shifted outcome runs (one shared offset per segment across funds). Writes rss/rss_result_v1.json, rss/rss_survivors_v1.csv."""
import os, sys, json, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); OUT = os.path.join(HERE, "rss"); os.makedirs(OUT, exist_ok=True); T00 = time.time()
X_ATR, HZ, NPLAC = 0.5, 2, 20
FUNDS = ["SPY", "QQQ", "DIA", "IWM", "XLE", "XLF", "XLK", "SMH"]
D_LO, D_HI, D_MID, C_LO, C_HI = 20100101, 20171231, 20131231, 20180101, 20251119            # Amendment 1 (owner: "no need pre 2010")
NAMES = ["T1", "T2", "T3", "T4", "T5", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "V1", "V2", "V3", "V4", "V5", "D1", "D2", "R1", "R2"]   # R1 / R2: Amendment 1 (owner: "RSI 30 daily")
CONTRA = [("T1", "T2"), ("T3", "T4"), ("S1", "S2"), ("S3", "S4"), ("S5", "S6"), ("S7", "S8"), ("C3", "C4"), ("C5", "C6"), ("C7", "C8"), ("V1", "V2"), ("V3", "V4"), ("R1", "R2")]
di = lambda s: pd.to_datetime(s).dt.strftime("%Y%m%d").astype(np.int64)                                   # noqa: E731


def load():
    vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = di(pd.to_datetime(vx.DATE, format="%m/%d/%Y")); vx = vx[HO.keep(vx["d"].to_numpy())]
    VIX = dict(zip(vx["d"], vx["CLOSE"].astype(float)))
    data = {}                                                                   # Amendment 1: every fund, SPY included, from moomoo daily qfq (2010 on)
    for f in FUNDS:
        m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", f"{f}_qfq.parquet")); m["d"] = di(m["time_key"])
        m = m[HO.keep(m["d"].to_numpy())][["d", "open", "high", "low", "close"]].drop_duplicates("d").sort_values("d").reset_index(drop=True); data[f] = m
    # Amendment 2: moomoo SPY lacks 18-27 Jul 2011 (8 sessions); filled from the Yahoo raw daily file, scaled by the qfq / raw close ratio of 15 Jul 2011
    # (no SPY ex-dividend date between 17 Jun and 16 Sep 2011, so one factor holds across the hole; checked against 28 Jul below).
    y = pd.read_csv(os.path.join(H, "mm", "in", "long_hist", "spy_daily_1993_2014_yahoo.csv")); y["d"] = di(y["date"]); s = data["SPY"]
    k = float(s.loc[s["d"] == 20110715, "close"].iloc[0]) / float(y.loc[y["d"] == 20110715, "close"].iloc[0])
    k2 = float(s.loc[s["d"] == 20110728, "close"].iloc[0]) / float(y.loc[y["d"] == 20110728, "close"].iloc[0]); assert abs(k2 / k - 1) < 0.001, (k, k2)
    fill = y[(y["d"] >= 20110718) & (y["d"] <= 20110727)][["d", "open", "high", "low", "close"]].copy(); assert len(fill) == 8 and not fill["d"].isin(s["d"]).any()
    for c in ("open", "high", "low", "close"): fill[c] = fill[c] * k
    data["SPY"] = pd.concat([s, fill]).sort_values("d").reset_index(drop=True)
    return data, VIX


def rsi2(c):
    d = np.diff(c, prepend=np.nan); g = pd.Series(np.where(d > 0, d, 0.0)); l = pd.Series(np.where(d < 0, -d, 0.0))
    ag, al = g.ewm(alpha=0.5, adjust=False).mean().to_numpy(), l.ewm(alpha=0.5, adjust=False).mean().to_numpy()
    r = 100 - 100 / (1 + ag / np.where(al > 0, al, np.nan)); r[(al == 0) & (ag > 0)] = 100.0; r[:3] = np.nan; return r


def rsi14(c):
    """Wilder RSI(14) (Amendment 1); the first 28 values are left out while the averages settle."""
    d = np.diff(c, prepend=np.nan); g = pd.Series(np.where(d > 0, d, 0.0)); l = pd.Series(np.where(d < 0, -d, 0.0))
    ag, al = g.ewm(alpha=1 / 14, adjust=False).mean().to_numpy(), l.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    r = 100 - 100 / (1 + ag / np.where(al > 0, al, np.nan)); r[(al == 0) & (ag > 0)] = 100.0; r[:28] = np.nan; return r


def segment_features(g, VIX):
    """Features and outcomes for one contiguous segment (no gap of more than 10 calendar days inside)."""
    O, Hh, L, C = (g[k].to_numpy(float) for k in ("open", "high", "low", "close")); n = len(g); d = g["d"].to_numpy()
    S = lambda x: pd.Series(x)                                                                                     # noqa: E731
    Cp = np.r_[np.nan, C[:-1]]; tr = np.nanmax(np.c_[Hh - L, np.abs(Hh - Cp), np.abs(L - Cp)], axis=1); tr[0] = Hh[0] - L[0]
    atr = S(tr).rolling(20).mean().to_numpy(); sma200 = S(C).rolling(200).mean().to_numpy(); sma50 = S(C).rolling(50).mean().to_numpy()
    sma20 = S(C).rolling(20).mean().to_numpy(); sd20c = S(C).rolling(20).std(ddof=0).to_numpy(); ret = C / Cp - 1; sdr = S(ret).shift(1).rolling(20).std(ddof=1).to_numpy()
    r2 = rsi2(C); r14 = rsi14(C); lo5 = S(C).rolling(5).min().to_numpy(); hi5 = S(C).rolling(5).max().to_numpy(); rng = Hh - L; rng7 = S(rng).rolling(7).min().to_numpy()
    body = np.abs(C - O); lw = np.minimum(O, C) - L; uw = Hh - np.maximum(O, C); pos = np.where(rng > 0, (C - L) / np.where(rng > 0, rng, 1), np.nan)
    v = np.array([VIX.get(int(x), np.nan) for x in d]); vp = np.r_[np.nan, v[:-1]]; v10 = S(v).rolling(10).mean().to_numpy()
    c1, c2, c3 = np.r_[np.nan, C[:-1]], np.r_[np.nan, np.nan, C[:-2]], np.r_[np.nan, np.nan, np.nan, C[:-3]]
    Hp, Lp = np.r_[np.nan, Hh[:-1]], np.r_[np.nan, L[:-1]]
    wd = pd.to_datetime(pd.Series(d).astype(str)).dt.dayofweek.to_numpy(); mo = d // 100; last_m = np.r_[mo[:-1] != mo[1:], False]
    F = {"T1": C > sma200, "T2": C < sma200, "T3": C > sma50, "T4": C < sma50, "T5": sma50 > sma200,
         "S1": r2 < 10, "S2": r2 > 90, "S3": C <= lo5, "S4": C >= hi5, "S5": (C < c1) & (c1 < c2) & (c2 < c3), "S6": (C > c1) & (c1 > c2) & (c2 > c3),
         "S7": C < sma20 - 2 * sd20c, "S8": C > sma20 + 2 * sd20c,
         "C1": (lw >= 2 * body) & (pos >= 0.5), "C2": (uw >= 2 * body) & (pos <= 0.5), "C3": ret <= -1.5 * sdr, "C4": ret >= 1.5 * sdr, "C5": pos <= 0.2, "C6": pos >= 0.8,
         "C7": O / Cp - 1 <= -0.5 * sdr, "C8": O / Cp - 1 >= 0.5 * sdr, "C9": (Hh <= Hp) & (L >= Lp), "C10": rng <= rng7,
         "V1": v >= 25, "V2": v <= 13, "V3": v / vp - 1 >= 0.15, "V4": v / vp - 1 <= -0.10, "V5": v >= 1.1 * v10, "D1": wd == 4, "D2": last_m, "R1": r14 < 30, "R2": r14 > 70}
    inputs = [atr, sma200, sma50, sma20, sd20c, sdr, r2, r14, lo5, hi5, rng7, pos, v, vp, v10, c3, Hp]
    up, dn, amb = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool); has_out = np.zeros(n, bool)
    for t in range(n - HZ):
        X = X_ATR * atr[t]
        if not np.isfinite(X) or X <= 0: continue
        has_out[t] = True; ub, lb = C[t] + X, C[t] - X
        for k in range(1, HZ + 1):
            o, h, l = O[t + k], Hh[t + k], L[t + k]
            if o >= ub: up[t] = True; break
            if o <= lb: dn[t] = True; break
            hu, hd = h >= ub, l <= lb
            if hu and hd: amb[t] = True; break
            if hu: up[t] = True; break
            if hd: dn[t] = True; break
    elig = has_out & np.logical_and.reduce([np.isfinite(x) for x in inputs]) & (rng > 0)
    M = np.column_stack([np.asarray(F[k], bool) for k in NAMES]) & elig[:, None]
    return d[elig], M[elig], up[elig], dn[elig], amb[elig]


def build(g, VIX):
    gaps = np.where(np.diff(pd.to_datetime(g["d"].astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)[0]
    parts, start = [], 0
    for e in list(gaps + 1) + [len(g)]:
        if e - start > 260: parts.append(segment_features(g.iloc[start:e].reset_index(drop=True), VIX))
        start = e
    return parts                                                                                                  # list of (d, M, up, dn, amb) per segment


def combos():
    idx = {k: i for i, k in enumerate(NAMES)}; bad = {frozenset((idx[a], idx[b])) for a, b in CONTRA}; out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(NAMES)), r):
            if not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


def fire(M, cs):
    """Boolean matrix days x combos."""
    A = np.ones((M.shape[0], len(cs)), bool)
    for j, c in enumerate(cs):
        a = M[:, c[0]].copy()
        for k in c[1:]: a &= M[:, k]
        A[:, j] = a
    return A


def shifted(parts, rng):
    out = []
    for d, M, up, dn, amb in parts:
        n = len(d); assert n > 600; s = int(rng.integers(250, n - 250))                                     # review 5
        out.append((d, M, np.roll(up, s), np.roll(dn, s), np.roll(amb, s)))
    return out


def shifted_conf(conf, rng):
    """Review 1 (must-fix): ONE offset per segment per run, shared by all funds on a common date grid, so the funds still move together on a date."""
    assert len({len(v) for v in conf.values()}) == 1
    out = {f: [] for f in conf}
    for k in range(len(conf["SPY"])):
        grid = np.unique(np.concatenate([conf[f][k][0] for f in conf])); n = len(grid); assert n > 600; s = int(rng.integers(250, n - 250))
        for f in conf:
            d, M, up, dn, amb = conf[f][k]; src = grid[(np.searchsorted(grid, d) - s) % n]
            i = np.minimum(np.searchsorted(d, src), len(d) - 1); ok = d[i] == src
            out[f].append((d[ok], M[ok], up[i][ok], dn[i][ok], amb[i][ok]))
    return out


def run(disc, conf, cs, keep_detail=False):
    d, M, up, dn, _ = (np.concatenate([p[i] for p in disc]) for i in range(5)); A = fire(M, cs).astype(np.int32)
    n = A.sum(0); half1 = d <= D_MID; n1, n2 = A[half1].sum(0), A[~half1].sum(0)
    res = []
    for dirn, y in (("UP", up), ("DOWN", dn)):
        h = (A * y[:, None]).sum(0); h1 = (A[half1] * y[half1, None]).sum(0); h2 = (A[~half1] * y[~half1, None]).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            ok = (n >= 40) & (h / n >= 0.70) & (n1 >= 10) & (n2 >= 10) & (h1 / np.maximum(n1, 1) >= 0.60) & (h2 / np.maximum(n2, 1) >= 0.60)
        res += [(dirn, j, int(n[j]), float(h[j] / n[j])) for j in np.where(ok)[0]]
    base_d = {"UP": float(up.mean()), "DOWN": float(dn.mean())}
    # confirmation: one long table of (date, fund, fires, up, dn) per selected combo
    sel = sorted({j for _, j, _, _ in res}); surv, detail = [], []
    if sel:
        tabs = []
        for f, parts in conf.items():
            dd, MM, uu, nn_, _ = (np.concatenate([p[i] for p in parts]) for i in range(5)); w = (dd >= C_LO) & (dd <= C_HI)
            tabs.append((f, dd[w], fire(MM[w], [cs[j] for j in sel]), uu[w], nn_[w]))
        base_c = {f: {"UP": float(uu.mean()), "DOWN": float(nn_.mean())} for f, _, _, uu, nn_ in tabs}
        col = {j: i for i, j in enumerate(sel)}
        for dirn, j, nd, rd in res:
            rows = []
            for f, dd, FF, uu, nn_ in tabs:
                m = FF[:, col[j]]; y = (uu if dirn == "UP" else nn_)[m]
                rows.append(pd.DataFrame({"d": dd[m], "f": f, "y": y.astype(float), "b": base_c[f][dirn]}))
            R = pd.concat(rows, ignore_index=True)
            if not len(R): continue
            g = R.groupby("d").agg(y=("y", "mean"), b=("b", "mean")); yy, bb = g["y"].to_numpy(), g["b"].to_numpy()
            bi = np.random.default_rng(j * 2 + (dirn == "UP")).integers(0, len(yy), (2000, len(yy))); lo = float(np.percentile(yy[bi].mean(1), 2.5))
            rate, base = float(yy.mean()), float(bb.mean()); per = R.groupby("f").agg(n=("y", "size"), r=("y", "mean"), b=("b", "first"))
            spy = per.loc["SPY"] if "SPY" in per.index else None; above = int(((per["n"] >= 5) & (per["r"] > per["b"])).sum())
            ok = rate >= 0.60 and lo >= base + 0.05 and spy is not None and spy["n"] >= 15 and spy["r"] >= 0.55 and above >= 5
            if ok: surv.append((dirn, j))
            if keep_detail: detail.append(dict(dir=dirn, combo="+".join(NAMES[k] for k in cs[j]), disc_n=nd, disc_rate=rd, disc_base=base_d[dirn], conf_dates=int(len(yy)),
                                               conf_rate=rate, conf_lo95=lo, conf_base=base, spy_n=int(spy["n"]) if spy is not None else 0,
                                               spy_rate=float(spy["r"]) if spy is not None else None, funds_above=above, survivor=bool(ok),
                                               per_fund={k: [int(v.n), round(float(v.r), 3), round(float(v.b), 3)] for k, v in per.iterrows()}))
    return res, surv, detail, base_d


if __name__ == "__main__":
    data, VIX = load(); cs = combos()
    disc = build(data["SPY"][(data["SPY"]["d"] >= D_LO) & (data["SPY"]["d"] <= D_HI)].reset_index(drop=True), VIX)
    c0 = 20130701                                       # re-review 2 + Amendment 2: one common start for the confirmation funds (SMH trades only sparsely before July 2013)
    conf = {f: build(data[f][data[f]["d"] >= c0].reset_index(drop=True), VIX) for f in FUNDS}
    for f, parts in conf.items():
        for p in parts: assert HO.keep(p[0]).all()
    print(f"[rss] combos {len(cs)}; discovery days {sum(len(p[0]) for p in disc)}; confirmation days " + str({f: int(sum(((p[0] >= C_LO) & (p[0] <= C_HI)).sum() for p in v)) for f, v in conf.items()}) + f" [{time.time() - T00:.0f}s]", flush=True)
    print("[rss] segments (first eligible, last eligible, days): disc", [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in disc], "conf start", c0, flush=True)   # re-review 1, 3
    for f, parts in conf.items(): print("   ", f, [(int(p[0][0]), int(p[0][-1]), len(p[0])) for p in parts], flush=True)
    nseg = {len(v) for v in conf.values()}; assert nseg == {2}, nseg                                                                        # re-review 1: checked BEFORE any rate
    for k in range(2):                                                                                       # segment k covers the same span in every fund
        for j in (0, -1): assert len({int(v[k][0][j]) for v in conf.values()}) <= 3 and max(int(v[k][0][j]) for v in conf.values()) - min(int(v[k][0][j]) for v in conf.values()) < 100, "segment %d misaligned" % k
    assert len(disc) == 1, "discovery must be one segment"
    _ = shifted_conf(conf, np.random.default_rng(0)); _ = shifted(disc, np.random.default_rng(0))                                           # smoke test of the luck-check code
    if os.environ.get("RSS_DRY") == "1": raise SystemExit("dry run: data and features only, no rates computed")
    res, surv, detail, base_d = run(disc, conf, cs, keep_detail=True)
    print(f"[rss] real: discovery passes {len(res)}, survivors {len(surv)} [{time.time() - T00:.0f}s]", flush=True)
    rng = np.random.default_rng(2026); plac = []
    for r in range(NPLAC):
        r_res, r_surv, _, _ = run(shifted(disc, rng), shifted_conf(conf, rng), cs)
        plac.append([len(r_res), len(r_surv)]); print(f"[rss] shifted run {r + 1}: discovery {len(r_res)}, survivors {len(r_surv)} [{time.time() - T00:.0f}s]", flush=True)
    D = pd.DataFrame(detail)
    if len(D): D.to_csv(os.path.join(OUT, "rss_detail_v1.csv"), index=False); D[D.survivor].to_csv(os.path.join(OUT, "rss_survivors_v1.csv"), index=False)   # review 2
    amb = {"disc": int(sum(p[4].sum() for p in disc)), "conf": {f: int(sum(p[4].sum() for p in v)) for f, v in conf.items()}}
    out = dict(combos=len(cs), discovery_passes=len(res), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base_d, ambiguous_days=amb,
               survivor_list=D[D.survivor].to_dict("records") if len(D) else [])
    json.dump(out, open(os.path.join(OUT, "rss_result_v1.json"), "w"), indent=1, default=float); print("RSS_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
