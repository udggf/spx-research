#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 2: the 58 measures as EVENTS (state on now, off 5 minutes earlier the same day).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs3_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
RES = os.path.join(HERE, "svs3_result_v1.json"); NM = V.CTX + V.M1
if __name__ == "__main__":
    assert not os.path.exists(RES), "the event screen has been run"
    P = {k: V.load(*v) for k, v in V.PERIODS.items()}; Fb = P["build"][1]; rows = []
    prev_ok = {k: np.r_[False, (P[k][0].d.to_numpy()[1:] == P[k][0].d.to_numpy()[:-1]) & (P[k][0].t.to_numpy()[1:] - P[k][0].t.to_numpy()[:-1] == 5)] for k in P}
    def event(k, m): return m & prev_ok[k] & ~np.r_[False, m[:-1]]
    def judge(name, state, masks):
        tr = {k: V.first(P[k][0], event(k, masks[k])) for k in P}
        if not all(len(tr[k]) >= 40 for k in P): return
        al = np.concatenate([tr[k].exc.to_numpy() for k in P]); t = float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))); ms = [float(tr[k].exc.mean()) for k in P]
        same = all(m > 0 for m in ms) or all(m < 0 for m in ms); word = (("PASS " if abs(t) >= 3.3 else "LEAN ") + ("up vote" if t > 0 else "down vote")) if (same and abs(t) >= 2.5) else "-"
        rows.append(dict(measure=name, state=state, pooled_t=round(t, 2), pooled_mean_c=round(float(al.mean()), 1), same_sign=bool(same), word=word, **{k: dict(n=int(len(tr[k])), exc=round(float(tr[k].exc.mean()), 1), raw=round(float(tr[k].rem.mean()), 1), median_t=int(tr[k].t.median())) for k in P}))
    for j, nm in enumerate(NM):
        col = Fb[:, j]; col = col[np.isfinite(col)]; lo, hi = np.quantile(col, [1 / 3, 2 / 3]) if len(np.unique(col)) > 6 else (0.0, 0.0)
        judge(nm, "turns HIGH", {k: P[k][1][:, j] > hi for k in P}); judge(nm, "turns LOW", {k: P[k][1][:, j] < lo for k in P})
    for nm in list(P["build"][2]):
        for state, sg in (("starts saying up", 1), ("starts saying down", -1)): judge(("VOTE " + nm) if not nm.startswith("CARD") else nm, state, {k: P[k][2][nm] == sg for k in P})
    R = pd.DataFrame(rows).sort_values("pooled_t", key=lambda s: -s.abs()).reset_index(drop=True)
    json.dump(dict(states_tried=int(len(R)), passes=R[R.word.str.startswith("PASS")].to_dict("records"), leans=R[R.word.str.startswith("LEAN")].to_dict("records"), all=R.to_dict("records")), open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    f = lambda r, k: "%s n %d exc %+.0f raw %+.0f" % (k, r[k]["n"], r[k]["exc"], r[k]["raw"])   # noqa: E731
    print("events tried", len(R), "| PASS", int(R.word.str.startswith("PASS").sum()), "| LEAN", int(R.word.str.startswith("LEAN").sum()), "| one sign in all three:", int(R.same_sign.sum()))
    for r in R.head(16).to_dict("records") + R[R.same_sign].head(12).to_dict("records"): print("%-32s %-18s t %+5.2f pooled %+5.1fc | %s | %s | %s | %s%s" % (r["measure"][:32], r["state"], r["pooled_t"], r["pooled_mean_c"], f(r, "build"), f(r, "check"), f(r, "early"), r["word"], " *same sign" if r["same_sign"] else ""))
