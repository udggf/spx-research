#!/usr/bin/env python3
"""Diagnostic for the sc6 v2 rehearsal (a) draws (coordinator, 10 Dec): power path only, dry run (train years, day-shuffled outcomes).
For A 30m and B 30m all days: 100 draws with the (a) seed scheme (default_rng([cell seed, k]), k = 0..99; k < 20 are the v2 (a) draws)
and 100 with the power seed scheme (one stream default_rng(cell seed + 333), the first 100 of the 500 power draws), at the v2 strength
(as stored, rounded to 5 decimals). Per draw: judged gap, word, planted numbers, planted IDs, whether C38 / C31 / C33 are planted.
No rule changes, no `run`. Writes sc6_diag_a_v1.json.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc6_diag_a_v1.py"""
import json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fs2_train2_v1 as F2
import sc6_train2_v1 as S6

R2 = json.load(open(os.path.join(HERE, "sc6_rehearsal_v2.json")))
OUT = os.path.join(HERE, "sc6_diag_a_v1.json"); N = 100


def draws(pre, T, h, src, edge, d, rngs, big):
    rows = []
    for rng in rngs:
        Z, pf = S6.plant_draw(pre, rng); r = S6.evaluate(pre, S6.yof(pre, S6.noise_grid(T, h, src, rng)) + d * Z, edge, "all")
        ids = sorted({pre["ids"][g] for g in np.unique(pre["gid"][pf])})
        rows.append(dict(gap=r.get("gap_raw"), word=r["WORD"], planted_numbers=int(pf.sum()), planted_ids=len(ids), **{k: k in ids for k in big}))
    g = np.array([x["gap"] for x in rows], float); n = np.array([x["planted_numbers"] for x in rows])
    summ = dict(draws=len(rows), median_gap=round(float(np.nanmedian(g)), 3), mean_gap=round(float(np.nanmean(g)), 3), PASS_share=round(float(np.mean([x["word"] == "PASS" for x in rows])), 3),
                planted_numbers_median=float(np.median(n)), planted_numbers_mean=round(float(n.mean()), 1),
                share_with={k: round(float(np.mean([x[k] for x in rows])), 3) for k in big},
                median_gap_by={k: {"planted": round(float(np.nanmedian(g[[x[k] for x in rows]])), 3) if any(x[k] for x in rows) else None,
                                   "not": round(float(np.nanmedian(g[[not x[k] for x in rows]])), 3) if not all(x[k] for x in rows) else None} for k in big},
                corr_gap_planted_numbers=round(float(np.corrcoef(g, n)[0, 1]), 3))
    first20 = dict(median_gap=round(float(np.nanmedian(g[:20])), 3), PASS=int(sum(x["word"] == "PASS" for x in rows[:20])))
    return summ, first20, rows


def main():
    t0 = time.time(); info = F2.year_info(); T = S6.build6(S6.DRY); out = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), n=N, cells={})
    big = ["C38", "C31", "C33", "C26", "C34"]
    for fm in ("A", "B"):
        PT, src = S6.pseudo(T, fm, info); pre = S6.prep(PT, fm); h = 30; cell = S6.cname(fm, h, "all"); cs = S6.cseed(fm, h, "all")
        d = R2["power"][cell]["strength_bp_per_vote"]; edge = S6.EDGE[h]
        sa, fa, ra = draws(pre, T, h, src, edge, d, [np.random.default_rng([cs, k]) for k in range(N)], big)
        g = np.random.default_rng(cs + 333); sp, fp, rp = draws(pre, T, h, src, edge, d, [g] * N, big)
        out["cells"][cell] = dict(strength=d, ids_with_cut=int(len(np.unique(pre["gid"]))), numbers_per_id={k: int((pre["gid"] == pre["ids"].index(k)).sum()) for k in big},
                                  a_scheme=sa, a_scheme_first20=fa, power_scheme=sp, power_scheme_first20=fp,
                                  v2_record=dict(a_PASS=R2["rehearsal_a"][cell]["PASS"], power=R2["power"][cell]["power"], power_median_gap=R2["power"][cell]["median_judged_gap"]),
                                  draws_a=ra, draws_power=rp)
        S6.LOG(cell, "a-scheme", sa, "power-scheme", sp, "a first 20", fa)
        del pre, PT
    out["seconds"] = round(time.time() - t0)
    json.dump(out, open(OUT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))


if __name__ == "__main__":
    main()
