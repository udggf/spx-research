#!/usr/bin/env python3
"""Diagnosis only (owner, 7 Dec 2026: "why 2024 failed; what's the dependency on a rule"). The frozen follow-through trade of sft_train2_v1.py on the
ALLOWED rows (build Feb 2022 - 19 Nov 2025, check 2019 - 22 Dec 2020): year by year, and what each vote / gate / exit contributes. Description only: no
rule is chosen here, nothing reserved is opened, not independently reviewed. Self-check: reproduces sft_result_v1.json's gated figures.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sft_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sft_train2_v1 as S
G, COST = S.G, S.COST; VOTES = S.kept_votes; KG = ["A", "C", "D", "E"]
vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_yahoo_daily.csv")); VIX = {int(str(a)[:10].replace("-", "")): float(b) for a, b in zip(vx.date, vx.close)}


def prep(lo, hi, m0, m1, blo):
    dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); V, F = G["compute"](dt, tm, X, X1, bars)
    dd = bars.groupby("di", sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")).reset_index(); Hh, Ll, days = dd["h"].to_numpy(), dd["l"].to_numpy(), dd["di"].to_numpy(); rg = Hh - Ll; contr = {}
    r2 = np.full(len(dd), np.nan); r3 = np.full(len(dd), np.nan)
    for i in range(2, len(dd)):
        r2[i] = max(Hh[i - 1:i + 1]) - min(Ll[i - 1:i + 1]); r3[i] = max(Hh[i - 2:i + 1]) - min(Ll[i - 2:i + 1])
    for i in range(24, len(dd)):
        if (pd.Timestamp(str(days[i])) - pd.Timestamp(str(days[i - 24]))).days > 60: continue
        pv = i - 1; contr[int(days[i])] = bool(rg[pv] < rg[pv - 3:pv].min() or rg[pv] < rg[pv - 6:pv].min() or r2[pv] < np.nanmin(r2[pv - 20:pv]) or r3[pv] < np.nanmin(r3[pv - 20:pv]))
    ma20 = dd["c"].rolling(20).mean().shift(1).to_numpy(); pc_ = dd["c"].shift(1).to_numpy(); prev = {int(d): (ma20[i], pc_[i], int(days[i - 1]) if i else 0) for i, d in enumerate(days)}
    oth = {tk: S.load_other(tk, m0, m1, blo, hi) for tk in ("QQQ", "IWM")}
    return dict(dt=dt, tm=tm, V=V, contr=contr, oth=oth, prev=prev, day={int(d): g for d, g in bars.groupby("di", sort=True)})


def make(P, votes, thr=2):
    dt, tm = P["dt"], P["tm"]; side, size = G["score_of"](P["V"], votes); rows = []
    for d, g in P["day"].items():
        idx = np.where((dt == d) & (size >= thr))[0]
        if not len(idx) or d not in P["contr"]: continue
        i = idx[np.argmin(tm[idx])]; t0 = int(tm[i]); s = int(side[i]); m = g["m"].to_numpy(); o, h, l, c, v = (g[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
        def pos(mm):
            k = int(np.searchsorted(m, mm)); return k if (k < len(m) and m[k] == mm) else -1
        p, pe, pc = pos(t0), pos(t0 + 1), pos(955)
        if m[0] != 571 or p < 0 or pe < 0 or pc < 0 or pc <= pe: continue
        e = c[pe]; cents = lambda px: (px / e - 1.0) * 68000.0 * s   # noqa: E731
        ex = {}
        for hold in (60, 120, 180):
            k = pos(t0 + 1 + hold); ex[hold] = cents(c[k]) if (k > 0 and k <= pc) else cents(c[pc])          # a hold that would pass 15:55 ends at 15:55
        opp = np.where((dt == d) & (size >= thr) & (side == -s) & (tm > t0))[0]; pf = pos(int(tm[opp].min()) + 1) if len(opp) else -1; rf = cents(c[pf]) if (pf > 0 and pf < pc) else cents(c[pc])
        sofar = c[p] - o[0]; hs, ls = h[:p + 1].max(), l[:p + 1].min(); cv = np.cumsum(v[:p + 1]); vw = np.where(cv > 0, np.cumsum((h[:p + 1] + l[:p + 1] + c[:p + 1]) / 3.0 * v[:p + 1]) / np.maximum(cv, 1.0), c[:p + 1])
        sg = np.sign(c[:p + 1] - vw); sg = sg[sg != 0]; crosses = int((sg[1:] != sg[:-1]).sum()) if len(sg) > 1 else 0
        om = [(P["oth"][tk][1].get((d, t0)), P["oth"][tk][0].get(d)) for tk in ("QQQ", "IWM")]
        if any(a is None or b is None for a, b in om): continue
        hi_after = h[pe + 1:pc + 1].max() if pc > pe else e; lo_after = l[pe + 1:pc + 1].min() if pc > pe else e
        mfe = cents(hi_after if s > 0 else lo_after); mae = cents(lo_after if s > 0 else hi_after); ma20, pcl, pd_ = P["prev"][d]
        rows.append(dict(d=d, t0=t0, s=s, rc=cents(c[pc]), r60=ex[60], r120=ex[120], r180=ex[180], rf=rf, mfe=mfe, mae=mae,
                         A=bool(np.sign(sofar) == s), C=bool((c[p] - vw[p]) * s > 0 and crosses <= 2), D=bool(P["contr"][d]), E=bool(all(np.sign(a - b) == s for a, b in om)),
                         eff=abs(c[-1] - o[0]) / max(h.max() - l.min(), 1e-9), day_dir=int(np.sign(c[-1] - o[0])), vix=VIX.get(pd_, np.nan), up20=bool(pcl > ma20) if np.isfinite(ma20) else None,
                         sofar_pct=sofar / o[0] * 100 * s, **{"v_" + nm.split()[0]: bool(P["V"][nm][i] == s) for nm in S.kept_votes}))
    T = pd.DataFrame(rows); return T[np.isfinite(T.rc)].reset_index(drop=True)


def q(a, cost=COST):
    a = np.asarray(a, float); a = a[np.isfinite(a)] - cost
    return [int(len(a)), None, None, None] if len(a) < 5 else [int(len(a)), round(float(a.mean()), 1), round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), round(float((a > 0).mean() * 100), 0)]


def gated(T, gates=KG, need=2): return T[T[gates].sum(axis=1) >= need] if gates else T


if __name__ == "__main__":
    PB = prep(20220110, 20251119, "2022-01", "2025-11", 20220103); PC = prep(20190102, 20201222, "2018-11", "2020-12", 20181101)
    TB, TC = make(PB, VOTES), make(PC, VOTES); GB, GC = gated(TB), gated(TC); ref = json.load(open(os.path.join(HERE, "sft_result_v1.json")))
    assert len(GB) == ref["build"]["gated"]["to_1555"]["n"] and abs(GB.rc.mean() - COST - ref["build"]["gated"]["to_1555_after_cost"]["mean_raw"]) < 1e-6, "build not reproduced"
    assert len(GC) == ref["check_2019_2020"]["gated"]["to_1555"]["n"] and abs(GC.rc.mean() - COST - ref["check_2019_2020"]["gated"]["to_1555_after_cost"]["mean_raw"]) < 1e-6, "check not reproduced"
    ALL = pd.concat([GC, GB], ignore_index=True); ALL["yr"] = ALL.d // 10000; out = {"legend": "[n, mean cents after 9, t, winners %]"}
    yt = {}
    for y_, g in ALL.groupby("yr"):
        yt[int(y_)] = dict(all=q(g.rc), calls=q(g.rc[g.s > 0]), puts=q(g.rc[g.s < 0]), h1=q(g.rc[(g.d // 100) % 100 <= 6]), h2=q(g.rc[(g.d // 100) % 100 > 6]),
                           day_ended_trades_way_pct=round(float((g.day_dir == g.s).mean() * 100), 0), when_day_ended_trades_way=q(g.rc[g.day_dir == g.s]), when_day_ended_against=q(g.rc[g.day_dir != g.s]),
                           one_way_days_pct=round(float((g.eff >= 0.6).mean() * 100), 0), back_and_forth_days_pct=round(float((g.eff <= 0.3).mean() * 100), 0),
                           best_inside_median_c=round(float(g.mfe.median()), 0), worst_inside_median_c=round(float(g.mae.median()), 0), was_100c_up_then_closed_negative_pct=round(float(((g.mfe >= 100) & (g.rc < 0)).mean() * 100), 0),
                           was_100c_up_at_some_point_pct=round(float((g.mfe >= 100).mean() * 100), 0), vix_median=round(float(g.vix.median()), 1), spy_above_20d_pct=round(float(g.up20.astype(float).mean() * 100), 0),
                           calls_when_above_20d=q(g.rc[(g.s > 0) & (g.up20 == True)]), puts_when_above_20d=q(g.rc[(g.s < 0) & (g.up20 == True)]), calls_when_below_20d=q(g.rc[(g.s > 0) & (g.up20 == False)]), puts_when_below_20d=q(g.rc[(g.s < 0) & (g.up20 == False)]),   # noqa: E712
                           move_so_far_at_entry_median_pct=round(float(g.sofar_pct.median()), 2), entry_time_median=int(g.t0.median()),
                           by_gate_pass_fail={k: [q(g.rc[g[k]])[1], q(g.rc[~g[k]])[1]] for k in KG}, by_vote_present={k: [q(g.rc[g[k]])[0], q(g.rc[g[k]])[1]] for k in g.columns if k.startswith("v_")})
    out["by_year_frozen_trade"] = yt
    out["by_vix_all_years"] = {lab: dict(all=q(ALL.rc[mk]), y2024=q(ALL.rc[mk & (ALL.yr == 2024)]), not_2024=q(ALL.rc[mk & (ALL.yr != 2024)])) for lab, mk in (("vix under 15", ALL.vix < 15), ("15 to 20", (ALL.vix >= 15) & (ALL.vix < 20)), ("20 to 28", (ALL.vix >= 20) & (ALL.vix < 28)), ("over 28", ALL.vix >= 28))}
    out["by_trend_all_years"] = {"with the 20-day trend (call above / put below)": q(ALL.rc[((ALL.s > 0) & (ALL.up20 == True)) | ((ALL.s < 0) & (ALL.up20 == False))]), "against it": q(ALL.rc[((ALL.s > 0) & (ALL.up20 == False)) | ((ALL.s < 0) & (ALL.up20 == True))])}   # noqa: E712
    out["by_entry_time_all_years"] = {lab: q(ALL.rc[(ALL.t0 >= a) & (ALL.t0 < b)]) for lab, a, b in (("09:45-10:00", 0, 601), ("10:05-10:30", 601, 631), ("10:35-12:00", 631, 721), ("after 12:00", 721, 2000))}
    dep = {}

    def line(TBx, TCx):
        return dict(build=q(TBx.rc), check=q(TCx.rc), y2024=q(TBx.rc[TBx.d // 10000 == 2024]), calls=q(pd.concat([TBx.rc[TBx.s > 0], TCx.rc[TCx.s > 0]])), puts=q(pd.concat([TBx.rc[TBx.s < 0], TCx.rc[TCx.s < 0]])))
    dep["FROZEN (5 votes, 2 of 4 gates, to 15:55)"] = line(GB, GC); dep["no gate at all"] = line(TB, TC)
    for k in KG: dep[f"gate {k} alone"] = line(TB[TB[k]], TC[TC[k]])
    for k in KG:
        rest = [x for x in KG if x != k]; dep[f"without gate {k} (2 of the other 3)"] = line(gated(TB, rest, 2), gated(TC, rest, 2))
    for need in (1, 3, 4): dep[f"at least {need} of the 4 gates"] = line(gated(TB, KG, need), gated(TC, KG, need))
    for nm in VOTES:
        rest = [x for x in VOTES if x != nm]; dep[f"without vote {nm}"] = line(gated(make(PB, rest)), gated(make(PC, rest)))
    dep["3 votes needed instead of 2"] = line(gated(make(PB, VOTES, 3)), gated(make(PC, VOTES, 3)))
    for col, lab in (("r60", "sold after 60 minutes"), ("r120", "after 120"), ("r180", "after 180"), ("rf", "until the card flips")):
        dep[f"exit: {lab}"] = dict(build=q(GB[col]), check=q(GC[col]), y2024=q(GB[col][GB.d // 10000 == 2024]))
    out["dependency"] = dep
    json.dump(out, open(os.path.join(HERE, "sft_diag_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, default=float))
