#!/usr/bin/env python3
"""PREREG_2026-12-05_v3.1-sweep-reclaim_v1.md, stage 1 (SPY only). Counts for every usable year first; then results on 2018-2020 only, the gate and the controls."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "vr_out"); os.makedirs(OUT, exist_ok=True); BP = 0.5e-4
HD = {20181123, 20181224, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
r = LC.data("SPY"); px = LC.Px(r); days = px.days; ERA = px.era
def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)
O, H, L, C = mat("open"), px.HM, px.LM, px.CM; nd = len(days)
RG5 = np.full((nd, 78), np.nan)
for b in range(78): RG5[:, b] = np.nanmax(H[:, 5 * b:5 * b + 5], 1) - np.nanmin(L[:, 5 * b:5 * b + 5], 1)


def events(k, first_b, last_b, exit_j, shift=0.0, slow=False):
    """Impulse candles (5-minute candle index b, end minute j = 5b+4) from first_b..last_b; virtual stop at the far end (shifted further by shift x range for the fake-level control);
    sweep within 15 minutes, not deeper than 0.75 x range; reclaim = two 1-minute closes beyond stop + 0.25 x range within 10 minutes of the breach (slow: 15-35 minutes)."""
    p = [q for q in range(k - 20, k) if q >= 0 and ERA[q] == ERA[k]]
    if len(p) < 20: return []
    out = []
    for b in range(first_b, last_b + 1):
        j = 5 * b + 4; o, c = O[k, 5 * b], C[k, j]; h, l = np.nanmax(H[k, 5 * b:j + 1]), np.nanmin(L[k, 5 * b:j + 1]); rg = h - l; med = np.nanmedian(RG5[p, b])
        if not (np.isfinite(o) and np.isfinite(c) and rg > 0 and med > 0): continue
        if abs(c - o) < 0.5 * rg or rg < 0.5 * med: continue
        d = 1.0 if c > o else -1.0; stop = (l if d > 0 else h) - d * (BP * c + shift * rg); deep = stop - d * 0.75 * rg; need = stop + d * 0.25 * rg
        brk = None
        for m_ in range(j + 1, min(j + 16, 390)):
            lo = L[k, m_] if d > 0 else -H[k, m_]
            if np.isfinite(lo) and lo <= d * stop: brk = m_; break
        if brk is None: continue
        ext = brk; win = range(brk + 15, min(brk + 36, 390)) if slow else range(brk, min(brk + 11, 390)); rec = None; prev_ok = False
        for m_ in range(brk, (brk + 36 if slow else brk + 11)):
            if m_ >= 390: break
            lo = L[k, m_] if d > 0 else -H[k, m_]
            if np.isfinite(lo) and lo <= d * deep: rec = None; break                              # too deep: a real failure, not a sweep
            if np.isfinite(lo) and lo < (L[k, ext] if d > 0 else -H[k, ext]): ext = m_
            ok = np.isfinite(C[k, m_]) and d * (C[k, m_] - need) >= 0
            if ok and prev_ok and m_ in win: rec = m_; break
            prev_ok = ok
        if rec is None or rec + 1 >= exit_j: continue
        sw = L[k, ext] if d > 0 else H[k, ext]; out.append(dict(b=b, j=j, d=d, stop=stop, rg=rg, brk=brk, rec=rec, sweep=sw))
    return out


def trade(k, e, exit_j, late=0):
    a = e["rec"] + 1 + late; ent = O[k, a] if a < 390 else np.nan
    if not np.isfinite(ent): return None
    d = e["d"]; stp = e["sweep"] - d * BP * ent
    for m_ in range(a, exit_j + 1):
        if np.isfinite(C[k, m_]) and d * (C[k, m_] - stp) < 0: return m_, d * (C[k, m_] - ent) / ent * 1e4
    ce = C[k, exit_j]; return exit_j, d * (ce - ent) / ent * 1e4 if np.isfinite(ce) else np.nan


def run_day(k, first_b, last_b, exit_j, late=0, shift=0.0, slow=False, virtual=False):
    ev = sorted(events(k, first_b, last_b, exit_j, shift, slow), key=lambda x: x["rec"] if not virtual else x["j"]); res = []; free = -1; dead = set(); n = 0
    for e in ev:
        if n >= 2 or e["d"] in dead: continue
        if virtual:                                                                              # control: the first (virtual) trade entered directly at the impulse candle's close, stop at the virtual stop
            a = e["j"] + 1; ent = O[k, a]; d = e["d"]
            if not np.isfinite(ent) or a <= free: continue
            out = None
            for m_ in range(a, exit_j + 1):
                if np.isfinite(C[k, m_]) and d * (C[k, m_] - e["stop"]) < 0: out = (m_, d * (C[k, m_] - ent) / ent * 1e4); break
            if out is None: out = (exit_j, d * (C[k, exit_j] - ent) / ent * 1e4)
        else:
            if e["rec"] + 1 <= free: continue
            out = trade(k, e, exit_j, late)
            if out is None: continue
        free = out[0]; n += 1; res.append(dict(di=int(days[k]), d=e["d"], bp=out[1], entry_j=(e["rec"] + 1 + late) if not virtual else e["j"] + 1, exit_j=exit_j))
        if out[1] < 0: dead.add(e["d"])
    return res


def collect(mask, **kw):
    rows = []
    for k in np.flatnonzero(mask):
        if int(days[k]) in HD or not np.isfinite(C[k, 379]): continue
        rows += run_day(k, **kw)
    return pd.DataFrame(rows)


def st(Dx):
    if not len(Dx): return dict(n=0)
    s = Dx.groupby("di")["bp"].sum(); yr = Dx["di"] // 10000
    return dict(n=int(len(Dx)), mean_bp=float(Dx["bp"].mean()), t=float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))) if len(s) > 2 else None, by_year={int(y): (int(len(g)), round(float(g["bp"].mean()), 2)) for y, g in Dx.groupby(yr)}, win=float((Dx["bp"] > 0).mean()))


if __name__ == "__main__":
    res = {}; MORN = dict(first_b=1, last_b=14, exit_j=119)                                       # candles ending 09:35..10:45, exit 11:30
    allc = collect(np.ones(nd, bool), **MORN); res["counts"] = allc.groupby(allc["di"] // 10000).size().to_dict() if len(allc) else {}; print("counts", res["counts"], flush=True)
    pre = days < 20210101
    E = collect(pre, **MORN); res["event"] = st(E)
    res["late"] = st(collect(pre, late=1, **MORN)); res["ex_covid"] = st(E[~((E["di"] >= 20200224) & (E["di"] <= 20200430))])
    C1 = collect(pre, virtual=True, **MORN); C2 = collect(pre, shift=0.5, **MORN); C3 = collect(pre, slow=True, **MORN); C4 = collect(pre, first_b=30, last_b=44, exit_j=269)   # midday: candles ending 12:05..13:15, exit 14:00
    res["ctrl_virtual_first_trade"], res["ctrl_fake_stop"], res["ctrl_slow_reclaim"], res["ctrl_midday"] = st(C1), st(C2), st(C3), st(C4)
    base = []                                                                                     # same-minute same-side moves on days without the event, same year
    ev_days = set(E["di"]); pre_days = [int(d) for d in days[pre]]; kp = {int(d): i for i, d in enumerate(days)}
    for row in E.itertuples():
        yy = row.di // 10000; vals = []
        for d2 in pre_days:
            if d2 // 10000 != yy or d2 in ev_days: continue
            k2 = kp[d2]; a, b_ = O[k2, row.entry_j] if row.entry_j < 390 else np.nan, C[k2, row.exit_j]
            if np.isfinite(a) and np.isfinite(b_): vals.append(row.d * (b_ - a) / a * 1e4)
        base.append(np.mean(vals) if vals else np.nan)
    res["ctrl_same_minute_other_days"] = dict(mean_bp=float(np.nanmean(base)))
    def tdiff(A, B):
        if not len(A) or not len(B): return None
        a, b = A["bp"].to_numpy(), B["bp"].to_numpy(); return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))
    ev = res["event"]; yrs = [v[1] for y, v in ev.get("by_year", {}).items() if v[0] >= 20]
    res["gate"] = {"counts>=80_a_year": all(v >= 80 for y, v in res["counts"].items() if y in (2019, 2020)), "mean>=6bp": ev.get("mean_bp", -1) >= 6, "t>=3": (ev.get("t") or 0) >= 3, "each_year_positive": bool(yrs) and all(v > 0 for v in yrs),
                   "ex_covid>=4bp": res["ex_covid"].get("mean_bp", -1) >= 4, "late>=4bp": res["late"].get("mean_bp", -1) >= 4,
                   "beats_virtual_t2": (tdiff(E, C1) or 0) >= 2, "beats_fake_t2": (tdiff(E, C2) or 0) >= 2, "beats_slow_t2": (tdiff(E, C3) or 0) >= 2, "beats_midday_t2": (tdiff(E, C4) or 0) >= 2,
                   "beats_same_minute": ev.get("mean_bp", -1) > res["ctrl_same_minute_other_days"]["mean_bp"]}
    res["diff_t"] = {"virtual": tdiff(E, C1), "fake": tdiff(E, C2), "slow": tdiff(E, C3), "midday": tdiff(E, C4)}
    res["pass"] = bool(all(res["gate"].values()))
    json.dump(res, open(os.path.join(OUT, "stage1.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float)); print("VR_S1_END")
