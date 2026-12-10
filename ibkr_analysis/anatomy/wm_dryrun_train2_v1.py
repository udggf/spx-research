#!/usr/bin/env python3
"""PREREG_2026-12-03_wick-map-multitimeframe_v1.md, step 1: COUNT-ONLY dry run. No move from any moment's p0 is computed
anywhere in this file (no outcome, no u). Builds bars, push moments, classes, strata and flags, and reports counts.
Usage (train2): nice -n 10 ~/mm/venv/bin/python wm_dryrun_train2_v1.py  -> n6_out/wm_dryrun_v1.json"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
MM = os.path.expanduser("~/mm"); P = lambda *a: print(*a, flush=True)  # noqa: E731
SPY = "SPY"; R = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; SHOWN = ["GLD", "TLT", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK"]
Z = float(os.environ.get("WM_Z", "1.5")); RUN, WK, WSH, BODYA = 2.0, 0.4, 0.4, 0.6
WIN = {"1m": (590, 945), "5m": (590, 925), "15m": (630, 855), "1h": (630, 810)}     # signal-bar close windows (end minute)
OUT = {}


def load(sym):
    fs = sorted(f for f in glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11")
    r = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(r["time_key"]); r["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); r["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    r = r[(r["m"] >= 571) & (r["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"])
    r = r[H.keep(r["di"].to_numpy())]
    nb = r.groupby("di")["m"].size(); short = sorted(int(d) for d in nb.index[nb < 380]); r = r[r["di"].isin(nb.index[nb >= 380])].reset_index(drop=True)
    r["era"] = np.where(r["di"] <= 20201222, 1, 2)
    d = r.groupby("di").agg(o=("open", "first"), c=("close", "last")); ratio = (d["o"].shift(-1) / d["c"]).dropna()
    jumps = ratio[(ratio < 0.65) | (ratio > 1.5)]; fixed = []
    for day, q in jumps.items():                                        # unadjusted split: back-adjust every bar before the split session
        f = (1.0 / round(1.0 / q)) if q < 1 else float(round(q)); pre = r["di"] <= day
        r.loc[pre, ["open", "high", "low", "close"]] *= f; r.loc[pre, "volume"] /= f; fixed.append([int(day), round(float(q), 4), f])
    d = r.groupby("di").agg(o=("open", "first"), c=("close", "last")); ratio = (d["o"].shift(-1) / d["c"]).dropna()
    assert not ((ratio < 0.65) | (ratio > 1.5)).any(), sym + ": a split jump is left after adjustment"
    OUT.setdefault("split_fixes", {})[sym] = fixed
    return r, short, len(fixed)


def bars(r, k, off=0):
    """k-minute bars on a grid anchored at 09:30 (+off minutes); 'daily' when k is None. Returns one row per bar with era / day / end minute."""
    g = r.copy()
    g["b"] = 0 if k is None else np.floor_divide(g["m"].to_numpy() - 571 - off, k)
    a = g.groupby(["di", "b"], sort=True).agg(era=("era", "first"), o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "last"), n=("m", "size")).reset_index()
    return a


def features(a, same_session):
    """per bar: ATR, z, push sign, run, wicks for both signs, class pieces (sizes vs the signal bar's ATR)."""
    gE = a.groupby("era", sort=False); rng = (a["h"] - a["l"]).to_numpy()
    a["atr"] = pd.Series(rng, index=a.index).groupby(a["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    mu = gE["c"].transform(lambda x: x.rolling(20, min_periods=20).mean()); sd = gE["c"].transform(lambda x: x.rolling(20, min_periods=20).std(ddof=0))
    a["z"] = np.where(sd > 0, (a["c"] - mu) / sd.replace(0, np.nan), np.nan); a["s"] = np.sign(a["z"])
    G = a.groupby(["era", "di"], sort=False) if same_session else gE
    sh = lambda col, k: G[col].shift(k).to_numpy()  # noqa: E731
    lowmin = np.nanmin(np.column_stack([sh("l", k) for k in range(1, 7)]), axis=1); highmax = np.nanmax(np.column_stack([sh("h", k) for k in range(1, 7)]), axis=1)
    run = np.where(a["s"] > 0, a["c"] - lowmin, highmax - a["c"]) / a["atr"]
    a["pos"] = G.cumcount().to_numpy() if same_session else 99
    a["push"] = (np.abs(a["z"]) >= Z) & (run >= RUN) & (a["pos"] >= 3)
    hmax6 = np.nanmax(np.column_stack([a["h"].to_numpy()] + [sh("h", k) for k in range(1, 6)]), axis=1); lmin6 = np.nanmin(np.column_stack([a["l"].to_numpy()] + [sh("l", k) for k in range(1, 6)]), axis=1)
    a["dist"] = np.where(a["s"] > 0, hmax6 - a["c"], a["c"] - lmin6) / a["atr"]
    s = a["s"].to_numpy(); atr = a["atr"].to_numpy(); K = np.zeros(len(a)); bodies = []
    for k in range(4):                                                                   # bars t-k, sized against the signal bar's ATR
        o, h, l, c = (sh(x, k) if k else a[x].to_numpy() for x in ("o", "h", "l", "c"))
        rg = h - l; aw = np.where(s > 0, h - np.maximum(o, c), np.minimum(o, c) - l)
        big = (rg > 0) & (aw >= WK * atr) & (aw >= WSH * rg); K += np.nan_to_num(big.astype(float)); bodies.append(s * (c - o))
        if k == 0: big0, rg0 = big, rg; ww = np.where(s > 0, np.minimum(o, c) - l, h - np.maximum(o, c)); a["S5"] = (rg > 0) & (ww >= WK * atr) & (ww >= WSH * rg)
    a["K"] = K; b0 = bodies[0]; prior = np.column_stack(bodies[1:])
    shrink = np.abs(b0) < 0.5 * np.nanmean(np.abs(prior), axis=1)
    cls = np.full(len(a), "D", dtype=object)
    cls[(K == 0) & (rg0 > 0) & (b0 > 0) & (b0 >= BODYA * rg0)] = "A"
    cls[(K == 1) & big0 & shrink & np.all(prior > 0, axis=1)] = "B"; cls[K >= 2] = "C"
    if same_session: cls[G.cumcount().to_numpy() < 3] = "-"                               # t-3..t must lie in one session
    a["cls"] = cls; return a


def vol_regime(r):
    """v at each 5m close: session's mean 5m range so far / same-clock mean over the previous 20 kept sessions of the era."""
    b5 = bars(r, 5); b5["rg"] = b5["h"] - b5["l"]; b5["cm"] = b5.groupby("di")["rg"].transform(lambda x: x.expanding().mean())
    pv = b5.pivot_table(index="di", columns="m", values="cm"); era = b5.groupby("di")["era"].first().reindex(pv.index)
    base = pd.concat([g.rolling(20, min_periods=20).mean().shift(1) for _, g in pv.groupby(era)]).reindex(pv.index)
    v = (pv / base).stack().rename("v").reset_index(); return v                     # columns di, m, v


def regime_at(mom, v):
    """attach v from the last 5m close at or before the moment's minute"""
    mom = mom.copy(); mom["m5"] = 570 + 5 * ((mom["m"] - 570) // 5)
    return mom.merge(v.rename(columns={"m": "m5"}), on=["di", "m5"], how="left")


def strata_report(df, g1, strata):
    """counts for a test: group 1 vs group 2 per stratum, used strata (>= 20 each), share of group 1 in used strata, days"""
    t = df.groupby(strata + [g1]).size().unstack(fill_value=0)
    if True not in t.columns or False not in t.columns: return {"n_g1": int(df[g1].sum()), "used_share": 0.0}
    used = (t[True] >= 20) & (t[False] >= 20); n1 = int(t[True].sum())
    return {"n_g1": n1, "days_g1": int(df.loc[df[g1], "di"].nunique()), "n_g2": int(t[False].sum()), "strata_used": int(used.sum()), "strata_total": int(len(t)),
            "used_share": round(float(t.loc[used, True].sum() / max(n1, 1)), 3), "by_era_g1": {int(k): int(x) for k, x in df[df[g1]].groupby("era").size().items()}}


data = {}
for sym in [SPY] + R + SHOWN:
    r, short, splits = load(sym); data[sym] = r; OUT.setdefault("data", {})[sym] = {"days": int(r["di"].nunique()), "short_days_dropped": len(short), "split_jumps": splits}
    P("loaded", sym, OUT["data"][sym])
v_by = {s: vol_regime(data[s]) for s in [SPY] + R}

MOM = {}
for tf, k in (("1m", 1), ("5m", 5), ("15m", 15), ("1h", 60)):
    syms = ([SPY] + R) if tf in ("1m",) else ([SPY] + R + SHOWN)
    for sym in syms:
        a = features(bars(data[sym], k), same_session=tf in ("1m", "5m", "15m"))
        lo, hi = WIN[tf]; m = a[a["push"] & a["atr"].notna() & (a["m"] >= lo) & (a["m"] <= hi)].copy()
        if tf == "5m":                                                                     # 5m moments from the 23rd kept session of each era
            sess = a.groupby("era")["di"].transform(lambda x: x.rank(method="dense")); m = m[sess.loc[m.index] >= 23]
        m["sym"] = sym; m["tf"] = tf; MOM[(tf, sym)] = m
    P("built", tf)

# daily own map (1-minute-built) and the free-file check
dl = {}
for sym in [SPY]:
    a = features(bars(data[sym], None), same_session=False); dl[sym] = a
OUT["daily_1m_built"] = {"push_moments": int(dl[SPY]["push"].sum()), "classes": dl[SPY].loc[dl[SPY]["push"], "cls"].value_counts().to_dict()}
fa = pd.read_csv(os.path.join(MM, "in", "long_hist", "spy_daily_1993_2014_yahoo.csv")); fb = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_daily_current.csv"))
for x in (fa, fb): x.columns = [c.lower() for c in x.columns]; x["date"] = x["date"].astype(str).str[:10]
ff = pd.concat([fa[fa["date"] < fb["date"].min()], fb]).drop_duplicates("date").sort_values("date")
ff["di"] = ff["date"].str.replace("-", "").astype(np.int64); ff = ff[H.keep(ff["di"].to_numpy()) & (ff["di"] <= 20251119)]
b1 = bars(data[SPY], None).set_index("di"); j = ff.set_index("di").join(b1[["o", "h", "l", "c"]], how="inner", rsuffix="_1m")
dchk = {}
for side in ("upper", "lower"):
    def flag(o, h, l, c):
        rg = h - l; atr = rg.rolling(20, min_periods=20).mean(); w = (h - np.maximum(o, c)) if side == "upper" else (np.minimum(o, c) - l)
        return (w >= 0.4 * atr) & (w >= 0.4 * rg)
    f1 = flag(j["open"], j["high"], j["low"], j["close"]); f2 = flag(j["o"], j["h"], j["l"], j["c"]); either = (f1 | f2).sum()
    dchk[side] = round(float((f1 != f2).sum() / max(either, 1)), 3)
old = ff[ff["di"] < 20150101]
dchk["old_open_eq_prev_close_share"] = round(float((old["open"].to_numpy()[1:] == old["close"].to_numpy()[:-1]).mean()), 3)
dchk["old_inconsistent_hl"] = int(((old["high"] < old[["open", "close"]].max(axis=1)) | (old["low"] > old[["open", "close"]].min(axis=1))).sum())
OUT["daily_file_check"] = dchk; P("daily check", dchk)

# 5m tests: strata pieces and flags at SPY + R 5m moments
b1m = {s: bars(data[s], 1) for s in [SPY] + R}; b15 = {s: features(bars(data[s], 15), True) for s in [SPY] + R}
b60 = {s: bars(data[s], 60) for s in [SPY] + R}; bd = {s: bars(data[s], None) for s in [SPY] + R}
for s in [SPY] + R:
    for B_ in (b60[s], bd[s]): B_["atr"] = (B_["h"] - B_["l"]).groupby(B_["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())
    one = data[s]; hi_t = one.groupby(["di", (one["m"] - 571) // 60])["high"].idxmax(); lo_t = one.groupby(["di", (one["m"] - 571) // 60])["low"].idxmin()
    b60[s]["hm"] = one.loc[hi_t.values, "m"].to_numpy(); b60[s]["lm"] = one.loc[lo_t.values, "m"].to_numpy()
    b1m[s]["atr"] = (b1m[s]["h"] - b1m[s]["l"]).groupby(b1m[s]["era"]).transform(lambda x: x.rolling(20, min_periods=20).mean())


def flags_5m(m, s):
    one = data[s].reset_index(drop=True); key = pd.Series(np.arange(len(one)), index=pd.MultiIndex.from_arrays([one["di"], one["m"]]))
    H1 = one["high"].to_numpy(); L1 = one["low"].to_numpy(); m1 = b1m[s].set_index(["di", "m"]); B15 = b15[s].reset_index(drop=True); B60 = b60[s].reset_index(drop=True); BD = bd[s].reset_index(drop=True)
    i15 = pd.Series(np.arange(len(B15)), index=pd.MultiIndex.from_arrays([B15["di"], B15["m"]])); out = {"I1": [], "I15": [], "I60": [], "ID": []}
    k60 = (B60["di"] * 10000 + B60["m"]).to_numpy(); kD = BD["di"].to_numpy(); lastrow = one.reset_index().groupby("di")["index"].max()
    for _, q in m.iterrows():
        d, mm, sg, a5 = int(q["di"]), int(q["m"]), q["s"], q["atr"]; ix = key.get((d, mm))
        # I1: last four 1-minute bars ending at the signal minute, 1m ATR at that minute, wicks against the 5m push
        w = one.iloc[ix - 3:ix + 1]; atr1 = m1["atr"].get((d, mm), np.nan); rg = w["high"] - w["low"]
        aw = (w["high"] - np.maximum(w["open"], w["close"])) if sg > 0 else (np.minimum(w["open"], w["close"]) - w["low"])
        out["I1"].append(bool(w["di"].nunique() == 1 and np.isfinite(atr1) and ((rg > 0) & (aw >= WK * atr1) & (aw >= WSH * rg)).sum() >= 2))
        # I15: last 4 closed 15m bars class C against the 5m push sign (signal at or after 10:30)
        last15 = 570 + 15 * ((mm - 570) // 15); j15 = i15.get((d, last15))
        if mm < 630 or j15 is None: out["I15"].append(None)
        else:
            w4 = B15.iloc[j15 - 3:j15 + 1]; atr15 = B15["atr"].iloc[j15]; rg = w4["h"] - w4["l"]
            aw = (w4["h"] - np.maximum(w4["o"], w4["c"])) if sg > 0 else (np.minimum(w4["o"], w4["c"]) - w4["l"])
            out["I15"].append(bool(w4["di"].nunique() == 1 and ((rg > 0) & (aw >= WK * atr15) & (aw >= WSH * rg)).sum() >= 2))
        # zones: I60 (last 6 closed 1h bars) and ID (last 3 daily bars before the day)
        c0 = float(q["c"])
        p60 = int(np.searchsorted(k60, d * 10000 + mm, side="right")); pD = int(np.searchsorted(kD, d, side="left")); era = q["era"]
        c60 = B60.iloc[max(0, p60 - 6):p60]; cD = BD.iloc[max(0, pD - 3):pD]
        for nm, cand in (("I60", c60[c60["era"] == era]), ("ID", cD[cD["era"] == era])):
            on = False
            for _, z in cand.iterrows():
                rg = z["h"] - z["l"]
                if not (rg > 0 and np.isfinite(z["atr"])): continue
                aw = (z["h"] - max(z["o"], z["c"])) if sg > 0 else (min(z["o"], z["c"]) - z["l"])
                if not (aw >= WK * z["atr"] and aw >= WSH * rg): continue
                zlo, zhi = (max(z["o"], z["c"]), z["h"]) if sg > 0 else (z["l"], min(z["o"], z["c"]))
                if nm == "I60":
                    tx = z["hm"] if sg > 0 else z["lm"]
                    if int(z["di"]) == d and tx > mm - 30: continue
                    start = key.get((int(z["di"]), int(z["m"])))
                else:
                    start = int(lastrow.get(int(z["di"]), -1)); start = None if start < 0 else start
                if start is None: continue
                seg_h, seg_l = H1[start + 1:ix + 1], L1[start + 1:ix + 1]
                live = True if len(seg_h) == 0 else bool(seg_h.max() <= z["h"]) if sg > 0 else bool(seg_l.min() >= z["l"])
                inzone = (zlo - 0.5 * a5 <= c0 <= zhi) if sg > 0 else (zlo <= c0 <= zhi + 0.5 * a5)
                if live and inzone: on = True; break
            out[nm].append(on)
    for k_, v_ in out.items(): m[k_] = v_
    return m


five = []
for s in [SPY] + R:
    m = regime_at(MOM[("5m", s)], v_by[s]); m = flags_5m(m, s); five.append(m)
F = pd.concat(five, ignore_index=True); F = F[F["v"].notna()]
F["hiv"] = F["v"] >= 1.0
spy = F[F["sym"] == SPY].copy()
cuts = {"5m_terciles": [float(x) for x in np.quantile(spy["dist"], [1 / 3, 2 / 3])], "5m_median": float(np.median(spy["dist"]))}
F["dterc"] = np.digitize(F["dist"], cuts["5m_terciles"]); F["dhalf"] = (F["dist"] > cuts["5m_median"]).astype(int); spy = F[F["sym"] == SPY].copy()
# N6 side for H3
Zi = np.load(os.path.join(HERE, "ag_n6_inputs.npz")); D = np.load(os.path.join(HERE, "ag_n1_dataset.npz"))
side = pd.DataFrame({"di": D["dec_dt"].astype(np.int64), "m": D["dec_tm"].astype(int), "sym": D["dec_sym"].astype(int), "htf": Zi["X1"][:, 19]})
side = side[side["sym"] == 0].drop(columns="sym"); spy = spy.merge(side, on=["di", "m"], how="left"); spy["against"] = np.sign(spy["htf"]) * spy["s"] < 0
T = {}
for nm, g1 in (("H1", spy["cls"] == "C"), ("H2", spy["cls"] == "B"), ("S5", spy["S5"].astype(bool))):
    spy[nm] = g1; T[nm] = strata_report(spy, nm, ["hiv", "dterc"])
for nm in ("I1", "I15", "I60", "ID"):
    x = spy[spy[nm].notna()].copy(); x[nm] = x[nm].astype(bool); T[nm] = strata_report(x, nm, ["cls", "hiv", "dhalf"])
Rr = F[F["sym"].isin(R)].copy()
for nm, g1 in (("H1", Rr["cls"] == "C"), ("H2", Rr["cls"] == "B"), ("S5", Rr["S5"].astype(bool))): Rr[nm] = g1; T[nm + "_R"] = strata_report(Rr, nm, ["hiv", "dterc"])
T["H3_against"] = strata_report(spy[spy["against"] & spy["htf"].notna()], "H1", ["hiv", "dterc"]); T["H3_with"] = strata_report(spy[~spy["against"] & spy["htf"].notna() & (spy["htf"] != 0)], "H1", ["hiv", "dterc"])
# T1 (1m SPY) and T15 (15m pooled SPY + R)
m1 = regime_at(MOM[("1m", SPY)], v_by[SPY]); m1 = m1[m1["v"].notna()].copy(); m1["hiv"] = m1["v"] >= 1.0
m1 = m1[np.isfinite(m1["dist"])].copy(); c1 = [float(x) for x in np.quantile(m1["dist"], [1 / 3, 2 / 3])]; m1["dterc"] = np.digitize(m1["dist"], c1); m1["T1"] = m1["cls"] == "C"; T["T1"] = strata_report(m1, "T1", ["hiv", "dterc"])
m15 = pd.concat([regime_at(MOM[("15m", s)], v_by[s]) for s in [SPY] + R], ignore_index=True); m15 = m15[m15["v"].notna()].copy(); m15["hiv"] = m15["v"] >= 1.0
c15 = [float(x) for x in np.quantile(m15["dist"], [1 / 3, 2 / 3])]; m15["dterc"] = np.digitize(m15["dist"], c15); m15["T15"] = m15["cls"] == "C"; T["T15"] = strata_report(m15, "T15", ["hiv", "dterc"])
cuts.update({"1m_terciles": c1, "15m_terciles_pooled": c15}); OUT["cut_points"] = cuts; OUT["tests"] = T
OUT["vol_regime_share_high"] = {"5m_SPY": round(float(spy["hiv"].mean()), 3), "1m_SPY": round(float(m1["hiv"].mean()), 3), "15m_pooled": round(float(m15["hiv"].mean()), 3)}
OUT["classes"] = {f"{tf}_{s}": MOM[(tf, s)]["cls"].value_counts().to_dict() for (tf, s) in MOM if s in (SPY, "AAPL", "QQQ")}
OUT["moments"] = {f"{tf}_{s}": int(len(MOM[(tf, s)])) for (tf, s) in MOM}
# share of N6 gate entries that are push moments (5m bar closing at the decision minute, push sign = trade direction)
G6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); a5 = features(bars(data[SPY], 5), True).set_index(["di", "m"])
hit = [bool(a5["push"].get((int(d), int(t)), False) and a5["s"].get((int(d), int(t)), 0) == (1 if ac == 1 else -1)) for d, t, ac in zip(G6["date"], G6["tm"], G6["action"])]
OUT["n6_entries_push_share"] = round(float(np.mean(hit)), 3)
OUT["min_count_rule"] = "SPY: >= 300 moments from >= 150 days; pooled: >= 1,500 from >= 300 days; used strata >= 80% of group 1"
OUT["z_used"] = Z; json.dump(OUT, open(os.path.join(HERE, "n6_out", "wm_dryrun_v1_z%s.json" % Z), "w"), indent=1, default=str)
P(json.dumps({k: OUT[k] for k in ("tests", "cut_points", "vol_regime_share_high", "n6_entries_push_share")}, indent=1, default=str)); P("WM_DRYRUN_END")
