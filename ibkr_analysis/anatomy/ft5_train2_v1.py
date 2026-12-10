#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-every-5-minutes-and-premarket_v1.md: part 4 read every 5 minutes, and before 10:30 with pre-market bars. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ft5_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
G = S.G; RES = os.path.join(HERE, "ft5_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 7.86
HOUR = (635, 695, 755, 815, 875); T5 = tuple(range(630, 900, 5)); EARLY = tuple(range(585, 630, 5)); PMP = ("check", "build"); PMY = 5.83
UP3 = ("G2", "F4", "N1", "F3"); DN3 = ("N2", "N3", "N4")


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def rv60_pm(p, T):
    """last-60-bar movement with pre-market bars in the window; NaN under 50 bars"""
    kind, lo, hi, m0, m1, blo = V.PERIODS[p]; root = Z.ROOT[kind] if kind else G["MM"]
    fs = [f for f in sorted(glob.glob(os.path.join(root, "in", "moomoo", "1m", "SPY", "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw["time_key"].astype(str))
    raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw.di >= lo) & (raw.di <= hi) & (raw.m >= 511) & (raw.m <= 660)].drop_duplicates(["di", "m"]); HO.refuse(raw.di.to_numpy(), "pre-market bars")
    days = np.sort(T.d.unique()); Cc = raw.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(511, 661)).to_numpy(float)
    lr = np.diff(np.log(Cc), axis=1, prepend=np.nan); di = np.searchsorted(days, T.d.to_numpy()); k = T.t.to_numpy() - 511; out = np.full(len(T), np.nan)
    for q, (i, j) in enumerate(zip(di, k)):
        w = lr[i, j - 59:j + 1]
        if np.isfinite(w).sum() >= 50: out[q] = np.sqrt(np.nansum(w ** 2))
    return out


def take(C, blocked):
    keep = []; last = {}
    for r in C.itertuples():
        d, t = int(r.d), int(r.t); ok = all(abs(t - x) >= 60 for x in blocked.get(d, [])) and (t - last.get(d, -999) >= 60); keep.append(ok)
        if ok: last[d] = t
    return C[np.array(keep, bool)] if len(C) else C


def word(c, per, need):
    pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in need); sc = c.get("score") or 0.0
    return "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in PER}; assert tuple(H.SLOTS) == HOUR

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    WT = {p: weights([q for q in PER if q != p]) for p in PER}; up3 = [k for k in H.ALL if k[:2] in UP3]; dn3 = [k for k in H.ALL if k[:2] in DN3]; assert len(up3) == 4 and len(dn3) == 3
    H.SLOTS = list(EARLY + T5); rows = []
    try:
        for p in PER:
            D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL)
            D["v3"] = np.any([Vd[k] == 1 for k in up3], axis=0) & ~np.any([Vd[k] == -1 for k in dn3], axis=0); D["p"] = p; D["rv60"] = np.nan; late = (D.t >= 630).to_numpy()
            D.loc[late, "rv60"] = B.rv60_of(p, D[late]); D["rvpm"] = rv60_pm(p, D) if p in PMP else np.nan; rows.append(D)
    finally: H.SLOTS = list(HOUR)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "5-minute slots"); A["y"] = A.d // 10000; scr = np.zeros(len(A), bool)
    for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
    rec = {s: float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3)) for s in T5}; cut = {s: (B.CUT[s][1] if s in HOUR else rec[s]) for s in T5}
    cpm = {s: float(np.quantile(A.rvpm[scr & (A.t == s).to_numpy() & np.isfinite(A.rvpm).to_numpy()], 2 / 3)) for s in EARLY}
    A["busy"] = A.rv60 > A.t.map(cut); A["busypm"] = A.rvpm > A.t.map(cpm); sig = lambda X, v3: X[(X.v3 if v3 else (X.net >= 1 - 1e-9))]   # noqa: E731
    out = dict(cut_frozen_vs_recipe={int(s): [round(float(B.CUT[s][1]), 6), round(rec[s], 6)] for s in HOUR}, A={}, B={})
    # ---- A: every 5 minutes
    L = A[A.t.isin(T5)]; out["A"]["baseline_every_busy_slot"] = cell(L[L.busy]); out["A"]["baseline_busy_35"] = cell(L[L.busy & L.t.isin(HOUR)])
    for nm, v3 in (("1 point", False), ("card v3", True)):
        Sg = sig(L[L.busy], v3).sort_values(["d", "t"]); ph = {}
        for f in range(0, 60, 5):
            X = Sg[Sg.t % 60 == f]; ph[f] = dict(slots=int(sum(1 for s in T5 if s % 60 == f)), **cell(X), period={p: cell(X[X.p == p]) for p in PER})
        oth = [ph[f]["after"] for f in ph if f != 35]; base = ph[35]["after"]; npos = int(sum(a > 0 for a in oth)); med = float(np.median(oth))
        grid = "ROBUST" if (npos >= 9 and base > 0 and med >= 0.5 * base) else "GRID-SPECIFIC" if (npos <= 5 or med <= 0) else "MIXED"
        hour = Sg[Sg.t.isin(HOUR)]; ht = {int(d): sorted(g.t.astype(int)) for d, g in hour.groupby("d")}; add = take(Sg[~Sg.t.isin(HOUR)], ht); first = take(Sg, {})
        near = Sg[~Sg.t.isin(HOUR)]; nr = np.array([any(abs(int(t) - x) < 60 for x in ht.get(int(d), [])) for d, t in zip(near.d, near.t)], bool)
        per = {p: cell(add[add.p == p]) for p in PER}; c = cell(add); new = add[~add.d.isin(set(hour.d))]
        out["A"][nm] = dict(GRID=grid, others_positive=npos, others_median=round(med, 1), filed_35=base, phase=ph, time={int(s): cell(Sg[Sg.t == s]) for s in T5},
                            ADDED=word(c, per, PER), added=c, added_period=per, added_a_year=round(len(add) / YRS, 1), added_year={int(y): cell(g) for y, g in add.groupby("y")},
                            added_new_days=cell(new), added_new_days_a_year=round(new.d.nunique() / YRS, 1), other_times_near_a_35_signal=cell(near[nr]), other_times_stand_alone=cell(near[~nr]),
                            hourly=cell(hour), hourly_period={p: cell(hour[hour.p == p]) for p in PER}, hourly_a_year=round(len(hour) / YRS, 1), hourly_money_a_year=round(float((hour.rem - COST).sum() / YRS)),
                            earliest_first=cell(first), earliest_first_period={p: cell(first[first.p == p]) for p in PER}, earliest_first_a_year=round(len(first) / YRS, 1), earliest_first_money_a_year=round(float((first.rem - COST).sum() / YRS)),
                            earliest_first_year={int(y): cell(g) for y, g in first.groupby("y")}, earliest_first_days_a_year=round(first.d.nunique() / YRS, 1), hourly_days_a_year=round(hour.d.nunique() / YRS, 1))
        print("A", nm, "GRID", grid, "others positive", npos, "median", round(med, 1), "| :35", base, "| ADDED", out["A"][nm]["ADDED"], c, per)
        print("   phases", {f: (ph[f]["n"], ph[f]["after"], ph[f]["score"]) for f in ph}); print("   earliest first", out["A"][nm]["earliest_first"], out["A"][nm]["earliest_first_period"], "money/yr", out["A"][nm]["earliest_first_money_a_year"], "vs hourly", out["A"][nm]["hourly"], out["A"][nm]["hourly_money_a_year"])
        print("   near", out["A"][nm]["other_times_near_a_35_signal"], "stand-alone", out["A"][nm]["other_times_stand_alone"], "new days", out["A"][nm]["added_new_days"])
    # ---- B: before 10:30 with pre-market bars
    E = A[A.t.isin(EARLY) & A.p.isin(PMP)]; out["B"]["coverage"] = dict(rows=int(len(E)), with_measure=int(np.isfinite(E.rvpm).sum())); out["B"]["cuts"] = cpm
    out["B"]["baseline_every_busy_early_slot"] = cell(E[E.busypm]); out["B"]["baseline_every_early_slot"] = cell(E); s35 = A[(A.t == 635) & A.busy]
    for nm, v3 in (("1 point", False), ("card v3", True)):
        Sg = sig(E[E.busypm], v3).sort_values(["d", "t"]); fst = Sg.groupby("d", as_index=False).first(); per = {p: cell(fst[fst.p == p]) for p in PMP}; c = cell(fst); d35 = set(sig(s35, v3).d)
        nb = sig(E, v3).sort_values(["d", "t"]).groupby("d", as_index=False).first()
        out["B"][nm] = dict(WORD=word(c, per, PMP), first_signal=c, period=per, a_year=round(len(fst) / PMY, 1), year={int(y): cell(g) for y, g in fst.groupby("y")}, slot={int(s): cell(g) for s, g in fst.groupby("t")},
                            all_signals=cell(Sg), with_1035_signal=cell(fst[fst.d.isin(d35)]), without_1035_signal=cell(fst[~fst.d.isin(d35)]), no_busy_condition_first_signal=cell(nb), no_busy_period={p: cell(nb[nb.p == p]) for p in PMP})
        print("B", nm, out["B"][nm]["WORD"], c, per, "| by year", out["B"][nm]["year"]); print("   slot", out["B"][nm]["slot"]); print("   with 10:35", out["B"][nm]["with_1035_signal"], "without", out["B"][nm]["without_1035_signal"], "| no busy condition", out["B"][nm]["no_busy_condition_first_signal"])
    print("baselines A", out["A"]["baseline_every_busy_slot"], "B", out["B"]["baseline_every_busy_early_slot"], out["B"]["baseline_every_early_slot"], "coverage", out["B"]["coverage"]); print("cuts frozen vs recipe", out["cut_frozen_vs_recipe"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
