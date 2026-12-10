#!/usr/bin/env python3
"""sc7 extra power line, SHOWN ONLY, not a rule of PREREG_2026-12-10_weighted-scorecard-60min_v1.md (coordinator's request, 10 Dec 2026):
power at a planted gap of twice the edge (6.8 bp, the size options need). Same dry run and machinery as sc7_train2_v1.py rehearse
(imported, not recoded): sc6's calibrate with sc7's own fit, 300 fixed draws to a median judged gap of 6.8 bp, then power = PASS share of
500 fresh draws by the power-line rule (one-sided p <= 0.005 and the 95% range reaching 3.4 bp; the 'above sc6' clause left out).
Also a path check (run path cell_report7 vs power path evaluate7) on 5 planted draws per cell. Writes sc7_power2x_v1.json.
[fill] seeds: calibration cseed + 7770, power cseed + 3330, path check [cseed, 1000 + k].
train2: cd ~/mm/ag_work && nohup nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc7_power2x_v1.py > sc7_power2x_v1.log 2>&1 &"""
import json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2
import sc6_train2_v1 as S6
import sc7_train2_v1 as S7
OUT = os.path.join(HERE, "sc7_power2x_v1.json"); TARGET = 2 * S7.EDGE; LOG = F2.LOG


def main():
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), note="shown only, not a rule", target_median_gap_bp=TARGET, edge_bp=S7.EDGE,
                                 alpha=S7.ALPHA, ncal=S6.NCAL, npow=S7.NPOW, md5=dict(sc7=S7.md5(S7.__file__), power2x=S7.md5(__file__), sc6=S7.md5(S6.__file__)))
    info = F2.year_info(); T = S6.build6(S6.DRY)
    if not set(np.unique(T["year"])) <= set(S6.DRY): raise SystemExit("sc7 power2x: a non-train year in the dry run")
    HO.refuse(F2.di_of(T["gdate"]), "sc7 power2x rows"); POW = {}
    for fm in S7.FORMS:
        PT, src = S6.pseudo(T, fm, info); pre = S6.prep(PT, fm); S7.precompute(pre); cell = f"{fm}|H60|all"; cs = S7.cseed(fm); t1 = time.time()
        orig = S6.evaluate; S6.evaluate = lambda p, y, e, s: S7.evaluate7(p, y)
        try: d, path = S6.calibrate(pre, T, S7.H, src, TARGET, cs + 7770, "all")
        finally: S6.evaluate = orig
        LOG("calibrated", cell, "strength bp/vote", round(d, 5), "path", path, round(time.time() - t1))
        rng = np.random.default_rng(cs + 3330); pas, gaps, ses = 0, [], []
        for k in range(S7.NPOW):
            Z, pf = S6.plant_draw(pre, rng); r = S7.evaluate7(pre, S6.yof(pre, S6.noise_grid(T, S7.H, src, rng)) + d * Z)
            pas += r["WORD_power"] == "PASS"; gaps.append(r.get("gap_raw", np.nan)); ses.append(r.get("se", np.nan))
        pc = []
        for k in range(5):
            ra = np.random.default_rng([cs, 1000 + k]); Z, pf = S6.plant_draw(pre, ra); Gn = S6.noise_grid(T, S7.H, src, ra); G = Gn.copy(); G[pre["day"], pre["slot"]] += d * Z
            r1, _ = S7.cell_report7(pre, G, PT["gyear"], 0, S7.SEED); r2 = S7.evaluate7(pre, S6.yof(pre, Gn) + d * Z)
            pc.append([r1["WORD_power"], r2["WORD_power"], float(abs(r1.get("gap_raw", np.nan) - r2.get("gap_raw", np.nan)))])
        POW[cell] = dict(power=round(pas / S7.NPOW, 3), draws=S7.NPOW, strength_bp_per_vote=round(d, 5), calibration_path=path,
                         median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3),
                         path_check=dict(draws=pc, exact=bool(all(w[0] == w[1] and w[2] <= 1e-6 for w in pc))), seconds=round(time.time() - t1))
        LOG("power 2x", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
        del pre, PT
    rep["power"] = POW; rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(OUT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("done", {c: v["power"] for c, v in POW.items()})


if __name__ == "__main__":
    main()
