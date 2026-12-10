#!/usr/bin/env python3
"""PREREG_2026-12-07_hourly-option-hour-votes_v1.md: hourly votes from the option market's own hour (four measures, 16 tries), three periods. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hoo_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C                                                       # FILES swapped per period before the workers fork (as svs9)
import sfo_train2_v1 as O                                                       # reviewed: valid(), level()
import sfi_train2_v1 as I                                                       # reviewed: load(), atm_pair()
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5                                                     # SPAN, HALF
import svs8_train2_v1 as H                                                      # load(), score(), ALL, SLOTS, COST
G = S.G; RES = os.path.join(HERE, "hoo_result_v1.json"); STAMPS = sorted({m for s in H.SLOTS for m in (s, s - 60)})
NAMES = ["options dearer over the last hour", "options dear against the last hour's movement", "put protection against calls (skew)", "skew change over the last hour"]


def day(ds):
    Q = I.load("SPY", ds, STAMPS); out = {}
    for m in STAMPS:
        lv = O.level(Q, m)
        if lv is None: continue
        g0 = O.valid(Q[Q.qm == m]); g = g0[g0.bid > 0]; c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = np.array(sorted(c.index.intersection(p.index)))
        if not len(ks): continue
        K = float(ks[int(np.argmin(np.abs(ks - lv)))]); pair = float((c.bid[K] + c.ask[K]) / 2 + (p.bid[K] + p.ask[K]) / 2)
        if abs(K - lv) >= 1.0 or pair <= abs(lv - K): continue
        pl = I.atm_pair(pair, abs(lv - K)); r = dict(iv=pl / lv / np.sqrt(960 - m)); out[m] = r
        pp = g0[g0.cp == "P"].sort_values("K"); cc = g0[g0.cp == "C"].sort_values("K")
        if len(pp) >= 2 and len(cc) >= 2 and pp.K.min() <= lv - pl <= pp.K.max() and cc.K.min() <= lv + pl <= cc.K.max():
            a = float(np.interp(lv - pl, pp.K.to_numpy(), ((pp.bid + pp.ask) / 2).to_numpy())); b = float(np.interp(lv + pl, cc.K.to_numpy(), ((cc.bid + cc.ask) / 2).to_numpy()))
            if a > 0 and b > 0: r["skew"] = float(np.log(a / b))
    return ds, out


def realised(args, d, t):
    """root of the summed squared 1-minute SPY moves over the 60 minutes to t, per sqrt-minute"""
    kind, lo, hi, m0, m1, blo = args; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try: bars = G["load_bars"](m0, m1, blo, hi)
    finally: G["OLD"], G["MM"] = old
    bars = bars[bars.di.isin(set(d))]; HO.refuse(bars.di.to_numpy(), "option-hour bars"); wide = bars.set_index(["di", "m"]).close.astype(float).unstack("m").reindex(columns=range(571, 961)).ffill(axis=1, limit=5)
    A = wide.to_numpy(); r2 = (A[:, 1:] / A[:, :-1] - 1.0) ** 2; cs = np.c_[np.zeros(len(A)), np.cumsum(r2, axis=1)]; row = {di: i for i, di in enumerate(wide.index)}; i = np.array([row[x] for x in d])
    return np.sqrt((cs[i, t - 571] - cs[i, t - 60 - 571]) / 60.0)


if __name__ == "__main__":
    assert not os.path.exists(RES), "the option-hour screen has been run"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; R9 = json.load(open(os.path.join(HERE, "svs9_result_v1.json"))); PER = list(V.PERIODS); P, YRS = {}, {}
    for k in PER:
        D, F, Vd = H.load(*V.PERIODS[k]); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(x.startswith("2021") for x in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(D.ds) & set(files) - S5.HALF); YRS[k] = len(qdays) / 252.0
        D = D[D.ds.isin(qdays)].reset_index(drop=True); D["exc"] = D.rem - D.groupby("t").rem.transform("mean")
        assert int((D.net >= 3 - 1e-9).sum()) == R9["periods"][k]["ladder"]["3 | all"]["trades"] and len(qdays) == R9["periods"][k]["quote_days"], ("parity with the filed option run failed", k)
        with Pool(4) as pool_: q = dict(pool_.map(day, qdays, chunksize=4))
        d, t = D.d.to_numpy(), D.t.to_numpy(int); get = lambda key, mm: np.array([q[ds].get(int(m), {}).get(key, np.nan) for ds, m in zip(D.ds, mm)], float)   # noqa: E731
        iv, iv0, sk, sk0 = get("iv", t), get("iv", t - 60), get("skew", t), get("skew", t - 60); rv = realised(V.PERIODS[k], d, t)
        P[k] = [D, np.column_stack([iv / iv0 - 1.0, iv / np.where(rv > 0, rv, np.nan), sk, sk - sk0])]; print(k, "quote days", len(qdays), "rows", len(D), flush=True)
    out = dict(periods=PER, rows={k: int(len(P[k][0])) for k in PER}, quote_days={k: round(YRS[k] * 252) for k in PER}, have_value_pct={k: {nm: round(float(np.isfinite(P[k][1][:, j]).mean() * 100), 1) for j, nm in enumerate(NAMES)} for k in PER})

    def pool(masks, sign=1.0):
        xs = [P[k][0].exc.to_numpy()[masks[k]] * sign for k in PER]; ds = [P[k][0].d.to_numpy()[masks[k]] for k in PER]
        return dict(score=round(H.score(np.concatenate(xs), np.concatenate(ds)), 2), mean=round(float(np.concatenate(xs).mean()), 1), n=[int(len(x)) for x in xs], means=[round(float(x.mean()), 1) for x in xs])
    prev = {k: np.r_[False, (P[k][0].d.to_numpy()[1:] == P[k][0].d.to_numpy()[:-1]) & (P[k][0].t.to_numpy()[1:] - P[k][0].t.to_numpy()[:-1] == 60)] for k in PER}; rows, ST, CUTS, HI, LO = [], {}, {}, {}, {}
    for j, nm in enumerate(NAMES):
        col, tb = P["build"][1][:, j], P["build"][0].t.to_numpy(int); cut = {s: np.quantile(col[(tb == s) & np.isfinite(col)], [1 / 3, 2 / 3]) for s in H.SLOTS}; CUTS[nm] = {str(s): [float(c[0]), float(c[1])] for s, c in cut.items()}
        lo_ = {k: np.array([cut[s][0] for s in P[k][0].t.to_numpy(int)]) for k in PER}; hi_ = {k: np.array([cut[s][1] for s in P[k][0].t.to_numpy(int)]) for k in PER}; HI[nm] = {k: P[k][1][:, j] > hi_[k] for k in PER}; LO[nm] = {k: P[k][1][:, j] < lo_[k] for k in PER}
        for state, st in (("HIGH", HI[nm]), ("LOW", LO[nm])):
            for form, masks in (("is", st), ("turns", {k: st[k] & prev[k] & ~np.r_[False, st[k][:-1]] for k in PER})):
                key = "%s | %s %s" % (nm, form, state)
                if not all(m.sum() >= 40 for m in masks.values()): rows.append(dict(measure=nm, state="%s %s" % (form, state), word="too few rows", n=[int(m.sum()) for m in masks.values()])); continue
                r = pool(masks); same = all(x > 0 for x in r["means"]) or all(x < 0 for x in r["means"]); ST[key] = masks
                rows.append(dict(measure=nm, state="%s %s" % (form, state), key=key, same_sign=bool(same), word=(("PASS" if abs(r["score"]) >= 3.3 else "LEAN") if (same and abs(r["score"]) >= 2.5) else "-"), **r))
    out["cuts_build_per_slot"] = CUTS; out["screen"] = dict(tries=sum(r["word"] != "too few rows" for r in rows), all=rows, passes=[r for r in rows if r["word"] == "PASS"], leans=[r for r in rows if r["word"] == "LEAN"])

    def card(net, k):
        D = P[k][0]; o = {}
        for bar in (3, 4):
            x = D[net >= bar - 1e-9]; o[str(bar)] = dict(n=int(len(x)), a_year=round(len(x) / YRS[k], 1), after_cost=round(float(x.rem.mean() - H.COST), 1) if len(x) else None, right=round(float((x.rem > 0).mean() * 100)) if len(x) else None, money_a_year=round(float((x.rem - H.COST).sum() / YRS[k])) if len(x) else 0)
        return o
    base = {k: card(P[k][0].net.to_numpy(), k) for k in PER}; out["card_frozen"] = base
    if out["screen"]["passes"]:
        N2 = {k: P[k][0].net.to_numpy() + sum(np.where(ST[r["key"]][k], round(r["score"], 1), 0.0) for r in out["screen"]["passes"]) for k in PER}; v2 = {k: card(N2[k], k) for k in PER}; out["card_v2"] = v2
        out["READING"] = "BIGGER EDGE" if all(v2[k]["3"]["n"] and v2[k]["3"]["after_cost"] >= base[k]["3"]["after_cost"] + 2 and v2[k]["3"]["money_a_year"] >= base[k]["3"]["money_a_year"] for k in PER) else "VOTE PASSES, CARD NOT BETTER"
    else: out["READING"] = "NO NEW VOTE"
    split = {}
    for nm in NAMES:
        split[nm] = {}
        for k in PER:
            D = P[k][0]; T9 = pd.read_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k), usecols=["d", "t", "ITM"]); itm = D[["d", "t"]].merge(T9, on=["d", "t"], how="left", validate="1:1").ITM.to_numpy(float)
            m = D.net.to_numpy() >= 3 - 1e-9; x = D.rem.to_numpy() - H.COST; j = NAMES.index(nm); has = np.isfinite(P[k][1][:, j]); split[nm][k] = {}
            for lab, mm in (("LOW", LO[nm][k]), ("MID", has & ~LO[nm][k] & ~HI[nm][k]), ("HIGH", HI[nm][k])):
                s = m & mm; c = s & np.isfinite(itm); split[nm][k][lab] = dict(n=int(s.sum()), after_cost=round(float(x[s].mean()), 1) if s.sum() else None, call_n=int(c.sum()), call_pct=round(float(itm[c].mean()), 1) if c.sum() else None)
    out["frozen_card_trades_by_thirds"] = split
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("rows", out["rows"], "| rows with a value %:", out["have_value_pct"])
    for r in sorted([r for r in rows if "score" in r], key=lambda r: -abs(r["score"])): print("  %-46s %-11s score %+5.2f means %s n %s %s" % (r["measure"][:46], r["state"], r["score"], r["means"], r["n"], r["word"] + (" *same sign" if r["same_sign"] else "")))
    for r in rows:
        if "score" not in r: print("  %-46s %-11s too few rows %s" % (r["measure"][:46], r["state"], r["n"]))
    print("tries", out["screen"]["tries"], "PASS", len(out["screen"]["passes"]), "LEAN", len(out["screen"]["leans"]), "| frozen card:", base, "| v2:", out.get("card_v2")); print("READING:", out["READING"])
    for nm in NAMES: print("  split %-46s %s" % (nm[:46], {k: {lab: (v["n"], v["after_cost"], v["call_n"], v["call_pct"]) for lab, v in split[nm][k].items()} for k in PER}))
