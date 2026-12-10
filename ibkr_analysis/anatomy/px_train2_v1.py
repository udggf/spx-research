#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, section 7: PX re-entry breakout test (Perdomo 2026, adapted), wick-map machinery.
Modes: dry  -> counts and the distance terciles over all breakout bars (no outcome), lw_out/px_dry_v1.json
       real -> PX1 (1m, H = 10) and PX5 (5m, H = 15) after the audit; lw_out/px_results_v1.json"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
W = LC.W; OUT = os.path.join(HERE, "lw_out"); MODE = sys.argv[1]; SEED, NB = 20261204, 20000
assert MODE in ("dry", "noise", "real")
if MODE == "real": assert os.path.exists(os.path.join(OUT, "REAL_RUN_ALLOWED"))
R7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]; RES = {"mode": MODE}
TF = {"PX1": (1, 10, (590, 945)), "PX5": (5, 15, (590, 925))}; DROPS = {}


def events(sym, k, win, closes_only=False):
    """all breakout bars (up / down) with event flag; P = max high (min low) of the previous 20 same-session bars"""
    r = LC.data(sym); a = W.features(W.bars(r, k, 0, closes_only), same_session=True, floor=0.0).reset_index(drop=True)
    g = a.groupby(["era", "di"], sort=False)
    a["Pu"] = g["h"].transform(lambda x: x.shift(1).rolling(20, min_periods=20).max()); a["Pd"] = g["l"].transform(lambda x: x.shift(1).rolling(20, min_periods=20).min())
    up = a["h"] > a["Pu"]; dn = a["l"] < a["Pd"]; both = up & dn
    rg = a["h"] - a["l"]; uw = a["h"] - np.maximum(a["o"], a["c"]); lw = np.minimum(a["o"], a["c"]) - a["l"]; fl = 0.03 if (sym == "SPY" and k == 1) else 0.0
    ev_u = up & (a["c"] <= a["Pu"]) & (uw >= 0.4 * a["atr"]) & (uw >= 0.4 * rg) & (uw >= fl - 1e-9) & (uw > lw)
    ev_d = dn & (a["c"] >= a["Pd"]) & (lw >= 0.4 * a["atr"]) & (lw >= 0.4 * rg) & (lw >= fl - 1e-9) & (lw > uw)
    a["s"] = np.where(up, 1, np.where(dn, -1, 0)); a["event"] = np.where(up, ev_u, ev_d)
    hmax = g["h"].transform(lambda x: x.rolling(6, min_periods=1).max()); lmin = g["l"].transform(lambda x: x.rolling(6, min_periods=1).min())
    a["pdist"] = np.where(a["s"] > 0, hmax - a["c"], a["c"] - lmin) / a["atr"]; a["pierce"] = np.where(a["s"] > 0, a["h"] - a["Pu"], a["Pd"] - a["l"]) / a["atr"]
    a["small_body"] = (a["c"] - a["o"]).abs() <= 0.35 * rg; a["P"] = np.where(a["s"] > 0, a["Pu"], a["Pd"])
    m = a[(up | dn) & ~both & (a["atr"] > 0) & (a["m"] >= win[0]) & (a["m"] <= win[1])].copy()
    sess = a.groupby("era")["di"].transform(lambda x: x.rank(method="dense")); m = m[sess.loc[m.index] >= 23]
    px = LC.Px(r); E = np.minimum(960, 570 + k * (m["b"].to_numpy() + 1)); lo_ = np.maximum(570, E - 4 * k)          # audit F7: > 2 missing minutes in t-3..t
    dr = m["di"].map(px.row).to_numpy(); got = px.cs[dr, E - 571] - np.where(lo_ > 570, px.cs[dr, np.maximum(lo_, 571) - 571], 0)
    keep = (E - lo_) - got <= 2; DROPS[f"{sym}_{k}_{int(closes_only)}"] = int((~keep).sum()); m = m[keep].copy(); m["E"] = E[keep]
    m = W.regime_at(m, W.vol_regime(r)); m = m[m["v"].notna()].copy(); m["hiv"] = m["v"] >= 1.0; m["sym"] = sym
    return m, int(both.sum())


PERM = {}
if MODE == "noise":                                                                            # rehearsal: another kept day's outcomes, same era and minute
    sd_ = np.sort(LC.data("SPY")["di"].unique()); rng_ = np.random.default_rng(SEED + 5)
    for lo_e, hi_e in ((0, 20201222), (20220110, 99999999)):
        ds_ = sd_[(sd_ >= lo_e) & (sd_ <= hi_e)]; sh_ = ds_.copy(); rng_.shuffle(sh_)
        while np.any(sh_ == ds_): rng_.shuffle(sh_)
        PERM.update(dict(zip(ds_, sh_)))


def outcome(m, sym, H):
    px = LC.Px(LC.data(sym)); U = px.U(H); rows = []
    for d, mm, s, o_, P_ in zip(m["di"], m["m"], m["s"], m["o"], m["P"]):
        dr = px.row.get(PERM.get(d, d)); j1 = mm + 1 - 571; jE = j1 + H
        if dr is None or jE > 389 or not (np.isfinite(px.CM[dr, j1]) and np.isfinite(px.CM[dr, jE])): rows.append((np.nan,) * 6); continue
        u = U[dr, mm - 571]
        if not (np.isfinite(u) and u > 0): rows.append((np.nan,) * 6); continue
        p0 = px.CM[dr, j1]; hh = px.HM[dr, j1 + 1:jE + 1]; ll = px.LM[dr, j1 + 1:jE + 1]
        upb, dnb = hh >= p0 + u, ll <= p0 - u; ch, rv = (upb, dnb) if s > 0 else (dnb, upb)
        fc = int(np.argmax(ch)) if ch.any() else 10 ** 9; fr = int(np.argmax(rv)) if rv.any() else 10 ** 9
        end = px.CM[dr, jE]; mv = s * (end - p0) / u
        rows.append((float(np.clip(mv, -4, 4)), float(np.clip(s * (end - p0) * 100, -400 * u, 400 * u)), float(fr < fc), float(s * (end - o_) / u), float(s * (end - P_) / u), u))
    o = pd.DataFrame(rows, columns=["mv", "cents", "rev_first", "mv_from_open", "mv_from_P", "u"], index=m.index)
    return pd.concat([m, o], axis=1).dropna(subset=["mv"])


def codes(x, cut): return x["hiv"].astype(str) + "|" + pd.Series(np.digitize(x["pdist"], cut), index=x.index).astype(str)


def used_strata(x, cut):
    """strata with >= 20 events and >= 20 other breakout bars, fixed once from the full SPY sample (audit F7)"""
    c = codes(x, cut); return sorted(u for u in c.unique() if (x["event"] & (c == u)).sum() >= 20 and (~x["event"] & (c == u)).sum() >= 20)


def D_of(x, val, cut, used):
    code = codes(x, cut); num = 0.0; w = 0.0
    for c in used:
        k = code == c; a, b = x.loc[k & x["event"], val], x.loc[k & ~x["event"], val]
        if len(a) and len(b): num += len(a) * (a.mean() - b.mean()); w += len(a)
    return num / w if w else np.nan, w / max(int(x["event"].sum()), 1)


if MODE == "dry":
    for name, (k, H, win) in TF.items():
        m, nb = events("SPY", k, win); cut = [float(v) for v in np.quantile(m["pdist"].dropna(), [1 / 3, 2 / 3])]; us = used_strata(m, cut)
        RES[name] = {"breakout_bars": int(len(m)), "events": int(m["event"].sum()), "event_days": int(m.loc[m["event"], "di"].nunique()), "both_sides_excluded": nb,
                     "terciles": cut, "used_strata": us, "used_share_counts": round(float((m["event"] & codes(m, cut).isin(us)).sum() / max(int(m["event"].sum()), 1)), 4),
                     "missing_minute_drops": DROPS.get(f"SPY_{k}_0"), "events_by_era": {int(e): int(v) for e, v in m[m["event"]].groupby("era").size().items()}}
        print(name, RES[name], flush=True)
    RES["missing_minute_drops"] = DROPS; json.dump(RES, open(os.path.join(OUT, "px_dry_v1.json"), "w"), indent=1); print("PX_DRY_END"); sys.exit(0)

dry = json.load(open(os.path.join(OUT, "px_dry_v1.json")))
for name, (k, H, win) in TF.items():
    cut = dry[name]["terciles"]; mraw = events("SPY", k, win)[0]; spy = outcome(mraw, "SPY", H); used = dry[name]["used_strata"]   # fixed in the dry run (recheck m1)
    r7 = pd.concat([outcome(events(s, k, win)[0], s, H) for s in R7], ignore_index=True)
    D, used_share = D_of(spy, "mv", cut, used); Dc, _ = D_of(spy, "cents", cut, used); Drev, _ = D_of(spy, "rev_first", cut, used)
    # block bootstrap of D (5-session blocks within era; strata set fixed from the full sample)
    days = np.sort(LC.data("SPY")["di"].unique()); blk = {}
    for e, (lo, hi) in ((1, (0, 20201222)), (2, (20220110, 99999999))):
        ds = days[(days >= lo) & (days <= hi)]
        for i, d in enumerate(ds): blk[int(d)] = (e, i // 5)
    bids = sorted(set(blk.values())); bix = {b: i for i, b in enumerate(bids)}; bera = np.array([b[0] for b in bids])
    x = spy.copy(); x["code"] = codes(x, cut)
    x = x[x["code"].isin(used)]; ci = {c: i for i, c in enumerate(used)}; cc = x["code"].map(ci).to_numpy() * 2 + x["event"].astype(int).to_numpy()
    bk = np.array([bix[blk[int(d)]] for d in x["di"]]); S = np.zeros((len(bids), 2 * len(used))); N = np.zeros_like(S)
    np.add.at(S, (bk, cc), x["mv"].to_numpy()); np.add.at(N, (bk, cc), 1.0); rng = np.random.default_rng(SEED); bad = 0
    for _ in range(NB // 2000):
        C = np.zeros((2000, len(bids)))
        for e in (1, 2):
            ix = np.where(bera == e)[0]; C[:, ix] = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=2000)
        Ss, Nn = C @ S, C @ N; n0, n1 = Nn[:, 0::2], Nn[:, 1::2]; ok = (n0 > 0) & (n1 > 0)
        m1 = np.where(ok, Ss[:, 1::2] / np.where(n1 > 0, n1, 1), 0); m0 = np.where(ok, Ss[:, 0::2] / np.where(n0 > 0, n0, 1), 0); ww = np.where(ok, n1, 0)
        bad += int((((ww * (m1 - m0)).sum(1) / np.maximum(ww.sum(1), 1e-12)) >= 0).sum())
    p = (1 + bad) / (NB + 1)
    o = {"events": int(spy["event"].sum()), "event_days": int(spy.loc[spy["event"], "di"].nunique()), "D": D, "D_cents": Dc, "D_rev_first": Drev, "p": p, "used_share": used_share}
    for e in (1, 2): o[f"D_E{e}"] = D_of(spy[spy["era"] == e], "mv", cut, used)[0]
    o["D_R7"] = D_of(r7, "mv", cut, used)[0]
    size_ok = (D <= -0.15) if name == "PX1" else (D <= -0.10 and Dc <= -12)
    cond = [p < 0.01, size_ok, Drev > 0, o["D_E1"] < 0, o["D_E2"] < 0, o["D_R7"] < 0, o["events"] >= 300 and o["event_days"] >= 150, used_share >= 0.8]
    if name == "PX5":
        co = outcome(events("SPY", k, win, closes_only=True)[0], "SPY", H); o["D_closes_only"] = D_of(co, "mv", cut, used)[0]; cond.append(o["D_closes_only"] < 0)
    o["pass"] = bool(all(cond))
    o["shown"] = {"raw_gap": float(spy.loc[spy["event"], "mv"].mean() - spy.loc[~spy["event"], "mv"].mean()),
                  "from_open_gap": float(spy.loc[spy["event"], "mv_from_open"].mean() - spy.loc[~spy["event"], "mv_from_open"].mean()),
                  "from_P_gap": float(spy.loc[spy["event"], "mv_from_P"].mean() - spy.loc[~spy["event"], "mv_from_P"].mean()),
                  "D_small_body_events": D_of(spy[~spy["event"] | spy["small_body"]], "mv", cut, used)[0],
                  "by_pierce": spy[spy["event"]].groupby(pd.cut(spy.loc[spy["event"], "pierce"], [0, 0.25, 0.5, 1, 99]))["mv"].agg(["size", "mean"]).reset_index().astype(str).values.tolist()}
    if name == "PX5":                                                                         # shown: N6 entries with an event in the last 3 closed 5m bars
        g6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); g6["net"] = g6["result_c"] - 9.0
        if MODE != "real": g6["net"] = np.random.default_rng(SEED + 9).permutation(g6["net"].to_numpy())
        g6["d"] = np.where(g6["action"] == 1, 1, -1)
        ev = mraw[mraw["event"]]; sup, agn = [], []
        for d, tm, dd in zip(g6["date"], g6["tm"], g6["d"]):
            e = ev[(ev["di"] == d) & (ev["E"] <= tm) & (ev["E"] > tm - 15)]; sup.append(bool((-e["s"] == dd).any())); agn.append(bool((e["s"] == dd).any()))
        sup, agn = np.array(sup), np.array(agn); f = lambda k: {"n": int(k.sum()), "mean_net_c": float(g6.loc[k, "net"].mean()) if k.any() else None}  # noqa: E731
        o["shown"]["n6_last3_event_for_trade"] = f(sup); o["shown"]["n6_last3_event_against_trade"] = f(agn); o["shown"]["n6_no_event"] = f(~sup & ~agn)
    RES[name] = o; print(name, {kk: v for kk, v in o.items() if kk != "shown"}, flush=True)
RES["missing_minute_drops"] = DROPS; json.dump(RES, open(os.path.join(OUT, "px_results_v1.json" if MODE == "real" else "px_noise_v1.json"), "w"), indent=1, default=str); print("PX_END")
