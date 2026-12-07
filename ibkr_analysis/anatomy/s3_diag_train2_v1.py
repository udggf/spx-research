#!/usr/bin/env python3
"""Diagnosis only (owner, 7 Dec 2026: "why did it not work"): where the frozen S3 scorecard (5 votes, act on 2+) won and lost on the ALLOWED rows
10 Jan 2022 - 19 Nov 2025. Descriptive; no rule is chosen here; the reserved year is not opened. The votes come from s3_scorecard_train2_v1.py unchanged
(its functions are executed as written). train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I s3_diag_train2_v1.py"""
import os, sys, json, itertools
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "s3_scorecard_train2_v1.py")).read().split('\nif MODE == "build":')[0]
sys.argv = [os.path.join(HERE, "s3_scorecard_train2_v1.py"), "diag"]; G = {"__file__": os.path.join(HERE, "s3_scorecard_train2_v1.py"), "__name__": "s3"}; exec(compile(src, "s3", "exec"), G)
cmean, NAMES = G["cmean"], G["NAMES"]; kept = json.load(open(os.path.join(HERE, "s3_frozen.json")))["kept"]
dt, tm, X, X1 = G["rows_of"](G["OLD"], 20220110, 20251119, True); bars = G["load_bars"]("2022-01", "2025-11", 20220103, 20251119)
V, F = G["compute"](dt, tm, X, X1, bars); side, size = G["score_of"](V, kept); yr = dt // 10000; m2 = size >= 2; y = side * F[60]
out = {"rows": int(len(dt)), "two_plus": cmean(y[m2], dt[m2])}
out["by_year_two_plus"] = {int(a): cmean(y[m2 & (yr == a)], dt[m2 & (yr == a)]) for a in np.unique(yr)}
out["by_year_each_vote"] = {nm: {int(a): cmean((V[nm] * F[60])[(V[nm] != 0) & (yr == a)], dt[(V[nm] != 0) & (yr == a)]).get("mean_c") for a in np.unique(yr)} for nm in kept}
out["by_hold_two_plus"] = {h: cmean((side * F[h])[m2], dt[m2]) for h in (15, 30, 60)}
out["by_time_two_plus"] = {lab: cmean(y[m2 & (tm >= a) & (tm < b)], dt[m2 & (tm >= a) & (tm < b)]) for lab, a, b in (("09:35-10:30", 0, 630), ("10:30-12:00", 630, 720), ("12:00-14:00", 720, 840), ("14:00-15:00", 840, 2000))}
# the day's own shape, known only afterwards (description, not a rule)
dd = bars.groupby("di").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")); eff = ((dd.c - dd.o).abs() / (dd.h - dd.l).clip(lower=1e-9)); effm = eff.reindex(dt).to_numpy()
out["by_day_type_two_plus"] = {lab: cmean(y[m2 & mk], dt[m2 & mk]) for lab, mk in (("trend day (close-open >= 0.6 of range)", effm >= 0.6), ("middle", (effm > 0.3) & (effm < 0.6)), ("range day (<= 0.3)", effm <= 0.3))}
out["day_type_share_by_year_pct"] = {int(a): [round(float((eff[(eff.index // 10000) == a] >= 0.6).mean() * 100), 1), round(float((eff[(eff.index // 10000) == a] <= 0.3).mean() * 100), 1)] for a in np.unique(yr)}
# with or against the day's move so far (known at the decision)
px = bars.set_index(["di", "m"])["close"]; now = px.reindex(pd.MultiIndex.from_arrays([dt, tm])).to_numpy(); op = dd.o.reindex(dt).to_numpy(); sofar = np.sign(now - op)
out["with_days_move_so_far"] = {"share_pct": round(float((side[m2] == sofar[m2]).mean() * 100), 1), "with": cmean(y[m2 & (side == sofar)], dt[m2 & (side == sofar)]), "against": cmean(y[m2 & (side == -sofar)], dt[m2 & (side == -sofar)])}
# concentration by day
ok = m2 & np.isfinite(y); ds = pd.Series(y[ok]).groupby(dt[ok]).sum().sort_values(ascending=False); tot = float(ds.sum())
out["days"] = {"n": int(len(ds)), "positive_pct": round(float((ds > 0).mean() * 100), 1), "total_c": round(tot, 0), "top10_days_share_of_total_pct": round(float(ds.iloc[:10].sum() / tot * 100), 1), "worst10_days_c": round(float(ds.iloc[-10:].sum()), 0),
               "moments_per_active_day_median": float(pd.Series(dt[ok]).value_counts().median()), "mean_of_day_means_c": round(float(pd.Series(y[ok]).groupby(dt[ok]).mean().mean()), 2)}
# which pairs of votes make the 2+ moments
pc = {}
for a, b in itertools.combinations(kept, 2):
    mk = m2 & (V[a] * side > 0) & (V[b] * side > 0); pc[a.split()[0] + "+" + b.split()[0]] = [int(mk.sum()), cmean(y[mk], dt[mk]).get("mean_c"), int(len(np.unique(dt[mk])))]
out["pairs_n_mean_days"] = pc
# one position at a time, and what happened inside the hour (first touch of +-15 cents)
ent = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy(); path = {}
bi = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(bars["di"].to_numpy(), bars["m"].to_numpy()))}; hi_, lo_ = bars["high"].to_numpy(), bars["low"].to_numpy(); bd = bars["di"].to_numpy()
tr = []
for d in np.unique(dt):
    idx = np.where((dt == d) & m2)[0]; idx = idx[np.argsort(tm[idx])]; last = -10 ** 9
    for i in idx:
        if tm[i] >= last + 60 and np.isfinite(F[60][i]) and (int(d), int(tm[i]) + 2) in bi:
            last = tm[i]; j0 = bi[(int(d), int(tm[i]) + 2)]; j1 = j0 + 59; s = side[i]; e = ent[i]; first = 0; mfe = 0.0; mae = 0.0
            for j in range(j0, min(j1, len(bd) - 1) + 1):
                if bd[j] != d: break
                up = ((hi_[j] if s > 0 else -lo_[j]) - s * e) / e * 68000 * 1.0; dn = ((lo_[j] if s > 0 else -hi_[j]) - s * e) / e * 68000
                mfe = max(mfe, up); mae = min(mae, dn)
                if first == 0 and dn <= -15: first = -1
                if first == 0 and up >= 15: first = 1
            tr.append((int(d), float(s * F[60][i]), first, mfe, mae))
T = pd.DataFrame(tr, columns=["d", "pnl", "first", "mfe", "mae"])
out["one_at_a_time"] = {"all": cmean(T.pnl.to_numpy(), T.d.to_numpy()), "by_year": {int(a): cmean(T.pnl[T.d // 10000 == a].to_numpy(), T.d[T.d // 10000 == a].to_numpy()) for a in np.unique(yr)},
                        "first_touch_15c_pct": {"plus15_first": round(float((T["first"] == 1).mean() * 100), 1), "minus15_first": round(float((T["first"] == -1).mean() * 100), 1), "neither": round(float((T["first"] == 0).mean() * 100), 1)},
                        "exit_at_first_touch_15c_mean_c": round(float(np.where(T["first"] == 1, 15, np.where(T["first"] == -1, -15, T.pnl)).mean()), 2),
                        "median_best_c_inside_hour": round(float(T.mfe.median()), 1), "median_worst_c_inside_hour": round(float(T.mae.median()), 1),
                        "ended_negative_after_being_15c_up_pct": round(float(((T.pnl < 0) & (T.mfe >= 15)).mean() * 100), 1), "winners_pct": round(float((T.pnl > 0).mean() * 100), 1)}
# does picking votes on one year hold on the next (the build rule, inside the allowed years)
wf = {}
for a in (2022, 2023, 2024):
    kp = [nm for nm in NAMES if cmean((V[nm] * F[60])[(V[nm] != 0) & (yr == a)], dt[(V[nm] != 0) & (yr == a)]).get("mean_c", -1) > 0]
    s_, z_ = G["score_of"](V, kp) if kp else (np.zeros(len(dt)), np.zeros(len(dt))); mk = (z_ >= 2) & (yr == a + 1); mk0 = (z_ >= 2) & (yr == a)
    wf[f"picked_{a}_read_{a + 1}"] = {"kept": [k.split()[0] for k in kp], "same_year": cmean((s_ * F[60])[mk0], dt[mk0]).get("mean_c"), "next_year": cmean((s_ * F[60])[mk], dt[mk])}
out["pick_one_year_read_the_next"] = wf
json.dump(out, open(os.path.join(HERE, "s3_diag_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
