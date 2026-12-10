#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 7: the card traded every hour (decisions 10:35 .. 14:35, 60-minute hold), three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs8_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
G = S.G; RES = os.path.join(HERE, "svs8_result_v1.json"); ALL = W.OLD_VOTES + list(W.NEW); SLOTS = (635, 695, 755, 815, 875); NM = V.CTX + V.M1; COST = 9.0
YEARS = dict(build=3.86, check=1.97, early=1.99); CLOSE_CARD = dict(build=1097.0, check=2286.0, early=646.0); LADDER = (1, 1.5, 2, 2.5, 3, 4)


def load(kind, lo, hi, m0, m1, blo):
    old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 61])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1.0) * 68000.0
    sl = np.isin(tm, SLOTS) & np.isfinite(rem); D = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl])); D["exc"] = D.rem - D.groupby("t").rem.transform("mean")
    return D, np.column_stack([X[:, :46], X1[:, :12]]).astype(np.float64)[sl], {k: np.asarray(Vv[k], int)[sl] for k in ALL}


def score(x, d):
    """mean over its noise with the day as the unit"""
    x = np.asarray(x, float); n = len(x)
    if n < 20: return 0.0
    m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / n))


if __name__ == "__main__":
    assert not os.path.exists(RES), "the hourly card has been run"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {k: load(*v) for k, v in V.PERIODS.items()}; out = dict(slots=list(SLOTS), rows={k: int(len(P[k][0])) for k in P}, typical_abs_move_c={k: round(float(P[k][0].rem.abs().median()), 1) for k in P})
    def pool(masks, sign=1.0):
        xs = [P[k][0].exc.to_numpy()[masks[k]] * sign for k in P]; ds = [P[k][0].d.to_numpy()[masks[k]] for k in P]
        return dict(score=round(score(np.concatenate(xs), np.concatenate(ds)), 2), mean=round(float(np.concatenate(xs).mean()), 1) if sum(map(len, xs)) else None, n=[int(len(x)) for x in xs], means=[round(float(x.mean()), 1) if len(x) else None for x in xs])
    # step 1: the nine votes
    votes = {}; WU, WD = {}, {}
    for k in ALL:
        up = pool({p: P[p][2][k] == 1 for p in P}); dn = pool({p: P[p][2][k] == -1 for p in P}, -1.0); votes[k] = dict(up=up, down=dn); WU[k] = round(max(up["score"], 0.0), 1); WD[k] = round(max(dn["score"], 0.0), 1)
    out["votes"] = votes; out["weights_up"] = WU; out["weights_down"] = WD
    # step 2: the 58 measures as hourly states and hourly turns
    Fb = P["build"][1]; rows = []
    prev = {p: np.r_[False, (P[p][0].d.to_numpy()[1:] == P[p][0].d.to_numpy()[:-1]) & (P[p][0].t.to_numpy()[1:] - P[p][0].t.to_numpy()[:-1] == 60)] for p in P}
    for j, nm in enumerate(NM):
        col = Fb[:, j]; col = col[np.isfinite(col)]; lo, hi = np.quantile(col, [1 / 3, 2 / 3]) if len(np.unique(col)) > 6 else (0.0, 0.0)
        for state, f in (("HIGH", lambda a, hi=hi: a > hi), ("LOW", lambda a, lo=lo: a < lo)):
            st = {p: f(P[p][1][:, j]) for p in P}
            for form, masks in (("is", st), ("turns", {p: st[p] & prev[p] & ~np.r_[False, st[p][:-1]] for p in P})):
                if not all(m.sum() >= 40 for m in masks.values()): continue
                r = pool(masks); same = all(x > 0 for x in r["means"]) or all(x < 0 for x in r["means"])
                rows.append(dict(measure=nm, state="%s %s" % (form, state), same_sign=bool(same), word=(("PASS" if abs(r["score"]) >= 3.3 else "LEAN") if (same and abs(r["score"]) >= 2.5) else "-"), **r))
    R = pd.DataFrame(rows).sort_values("score", key=lambda s: -s.abs()).reset_index(drop=True); out["screen"] = dict(tried=int(len(R)), passes=R[R.word == "PASS"].to_dict("records"), leans=R[R.word == "LEAN"].to_dict("records"), top=R.head(15).to_dict("records"))
    # step 3: the hourly card
    card = {}
    for p in P:
        D, F, Vd = P[p]; net = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in ALL); filt = (F[:, NM.index("day push from the open")] > 0) & (F[:, NM.index("price against VWAP")] > 0); card[p] = {}
        for bar in LADDER:
            for lab, m in (("all", net >= bar - 1e-9), ("day filter", (net >= bar - 1e-9) & filt)):
                x = D[m]; card[p]["%s | %s" % (bar, lab)] = dict(n=int(len(x)), a_year=round(len(x) / YEARS[p], 1), exc=round(float(x.exc.mean()), 1) if len(x) else None, after_cost=round(float(x.rem.mean() - COST), 1) if len(x) else None, right=round(float((x.rem > 0).mean() * 100)) if len(x) else None,
                                                             money_a_year=round(float((x.rem - COST).sum() / YEARS[p])) if len(x) else 0, score=round(score(x.exc.to_numpy(), x.d.to_numpy()), 2))
            x = D[net <= -bar + 1e-9]; card[p]["%s | down" % bar] = dict(n=int(len(x)), exc=round(float(-x.exc.mean()), 1) if len(x) else None, after_cost=round(float(-x.rem.mean() - COST), 1) if len(x) else None, money_a_year=round(float((-x.rem - COST).sum() / YEARS[p])) if len(x) else 0)
    out["card"] = card; out["READING"] = "HOURLY WINS" if all(card[p]["2.5 | day filter"]["money_a_year"] > CLOSE_CARD[p] for p in P) else "HOLD-TO-CLOSE STAYS"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("hourly rows", out["rows"], "| typical one-hour move (cents)", out["typical_abs_move_c"])
    for k in ALL: print("  %-36s UP score %+5.2f mean %s n %s | DOWN score %+5.2f mean %s n %s" % (k[:36], votes[k]["up"]["score"], votes[k]["up"]["means"], votes[k]["up"]["n"], votes[k]["down"]["score"], votes[k]["down"]["means"], votes[k]["down"]["n"]))
    print("screen tried", len(R), "PASS", len(out["screen"]["passes"]), "LEAN", len(out["screen"]["leans"]))
    for r in R.head(10).to_dict("records"): print("  %-30s %-11s score %+5.2f means %s n %s %s" % (r["measure"][:30], r["state"], r["score"], r["means"], r["n"], r["word"] + (" *same sign" if r["same_sign"] else "")))
    for p in P:
        print("==", p)
        for kk, v in card[p].items():
            if "down" not in kk: print("   bar %-17s n %4d (%5.1f a year) exc %6s after cost %6s right %s%% money a year %6s score %s" % (kk, v["n"], v["a_year"], v["exc"], v["after_cost"], v["right"], v["money_a_year"], v["score"]))
    print("hold-to-close card money a year:", CLOSE_CARD, "| READING:", out["READING"])
