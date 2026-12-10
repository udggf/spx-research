#!/usr/bin/env python3
"""PREREG_2026-12-05_v4b-opening-drive_v1.md, stage 1 (SPY only, 2018-2020; 2022-2025 counts only). Prints counts first, then the 2018-2020 result and the gate."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "v4b_out"); os.makedirs(OUT, exist_ok=True); SEED = 20261212
HD = {20181123, 20181224, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}


def build(r):
    px = LC.Px(r); days = px.days; ERA = px.era
    def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)
    O, H, L, C = mat("open"), px.HM, px.LM, px.CM; return days, ERA, O, H, L, C


def run_day(k, j0, O, H, L, C, R5med, exit_j, hold=None):
    """Opening-style rule on the 5-minute bar of minutes j0..j0+4: direction = close - open; entry at its close; stop on a 5-minute close beyond entry -/+ R; time exit.
    Returns dict with D and T results in R, or None."""
    o, h, l, c = O[k, j0], np.nanmax(H[k, j0:j0 + 5]), np.nanmin(L[k, j0:j0 + 5]), C[k, j0 + 4]
    if not all(np.isfinite([o, h, l, c, R5med])) or c == o or R5med <= 0: return None
    d = 1.0 if c > o else -1.0; R = float(np.clip(h - l, 0.5 * R5med, 2 * R5med)); je = exit_j if hold is None else min(j0 + 4 + hold, 384)
    def leg(js, entry):
        for j in range(js + 5, je + 1, 5):                                                      # 5-minute closes after entry
            cj = C[k, j]
            if np.isfinite(cj) and d * (cj - entry) <= -R: return j, d * (cj - entry) / R, "stop"
        ce = C[k, je] if np.isfinite(C[k, je]) else C[k, np.flatnonzero(np.isfinite(C[k, :je + 1]))[-1]]; return je, d * (ce - entry) / R, "time"
    js, rD, why = leg(j0 + 4, c); out = dict(dir=d, R=R, D=rD, D_why=why, T=np.nan)
    if why == "stop" and js <= 44 and j0 == 0:                                                   # re-entry only for the opening rule, stop before 10:15
        for j in range(js + 5, min(js + 10, je) + 1, 5):
            if np.isfinite(C[k, j]) and d * (C[k, j] - c) > 0: _, rT, _ = leg(j, C[k, j]); out["T"] = rT; break
    return out


def day_rows(days, ERA, O, H, L, C, exit_j, j0=0, hold=None):
    rows = []; R5 = np.array([np.nanmax(H[k, j0:j0 + 5]) - np.nanmin(L[k, j0:j0 + 5]) for k in range(len(days))])
    for k in range(len(days)):
        if int(days[k]) in HD or not np.isfinite(C[k, 379]): continue
        p = [q for q in range(k - 20, k) if q >= 0 and ERA[q] == ERA[k]]
        if len(p) < 20: continue
        x = run_day(k, j0, O, H, L, C, float(np.nanmedian(R5[p])), exit_j, hold)
        if x: rows.append(dict(di=int(days[k]), **x))
    return pd.DataFrame(rows)


def tstat(v, di):
    s = pd.Series(v).groupby(di).sum(); return float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))) if len(s) > 2 else np.nan


if __name__ == "__main__":
    r = LC.data("SPY"); days, ERA, O, H, L, C = build(r); res = {}
    # counts only, all usable years (no returns printed)
    cnt = day_rows(days, ERA, O, H, L, C, exit_j=119); cnt["yr"] = cnt["di"] // 10000
    res["counts_D"] = cnt.groupby("yr").size().to_dict(); res["counts_T"] = cnt.groupby("yr")["T"].apply(lambda s: int(s.notna().sum())).to_dict(); print("counts", res["counts_D"], "re-entries", res["counts_T"], flush=True)
    # 2018-2020 only from here
    pre = days < 20210101
    for nm, ej in (("1130", 119), ("1555", 384)):
        D = day_rows(days[pre], ERA[pre], O[pre], H[pre], L[pre], C[pre], exit_j=ej); D["yr"] = D["di"] // 10000
        res["exit_" + nm] = dict(n=int(len(D)), mean_R=float(D["D"].mean()), t=tstat(D["D"].to_numpy(), D["di"]), by_year={int(y): round(float(g["D"].mean()), 3) for y, g in D.groupby("yr")}, T_n=int(D["T"].notna().sum()), T_mean_R=float(D["T"].mean()) if D["T"].notna().any() else None, stop_share=float((D["D_why"] == "stop").mean()))
    pick = "1130" if res["exit_1130"]["mean_R"] >= res["exit_1555"]["mean_R"] else "1555"; ej = 119 if pick == "1130" else 384; hold = ej - 4; res["exit_chosen"] = pick
    D = day_rows(days[pre], ERA[pre], O[pre], H[pre], L[pre], C[pre], exit_j=ej); D["yr"] = D["di"] // 10000
    Pc = day_rows(days[pre], ERA[pre], O[pre], H[pre], L[pre], C[pre], exit_j=ej, j0=150, hold=hold)            # placebo clock: the 12:00-12:04 bar, same holding length (capped at 15:55)
    g = np.random.default_rng(SEED); base = D["D"].to_numpy() * D["dir"].to_numpy()                   # result of always-long in R units: flip sign with a random direction per day
    rd = np.array([float(np.mean(base * g.choice([-1, 1], len(base)))) for _ in range(1000)])
    res["placebo_clock"] = dict(n=int(len(Pc)), mean_R=float(Pc["D"].mean()), t=tstat(Pc["D"].to_numpy(), Pc["di"]))
    res["random_direction"] = dict(mean=float(rd.mean()), p95=float(np.percentile(rd, 95)), p_value=float((1 + (rd >= D["D"].mean()).sum()) / 1001))
    m = float(D["D"].mean()); yrs = {int(y): float(gg["D"].mean()) for y, gg in D.groupby("yr")}
    res["gate"] = {"mean>=0.10R": m >= 0.10, "t>=2": res["exit_" + pick]["t"] >= 2, "beats_placebo_clock": m > res["placebo_clock"]["mean_R"], "beats_random_dir_p<0.05": res["random_direction"]["p_value"] < 0.05, "2_of_3_years_positive": sum(v > 0 for v in yrs.values()) >= 2}
    res["pass"] = bool(all(res["gate"].values()))
    json.dump(res, open(os.path.join(OUT, "stage1.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float)); print("V4B_S1_END")
