#!/usr/bin/env python3
"""Diagnosis only (owner, 7 Dec 2026: were the 2024 losses bets against an hourly trend that was already severely one way and did not reverse?).
Frozen follow-through trades of sft_train2_v1 on the ALLOWED rows. Definitions fixed before the run:
  hourly trend over 1 day  = SPY at the decision minute t0 against SPY at the same minute one session earlier (6.5 trading hours of hourly candles);
  over 2 days              = against the same minute two sessions earlier (13 trading hours).
  size z = move / (VIX of the day before / 100 / sqrt(252) * sqrt(days)).  "severe" = |z| >= 1, "mild" = under 1.
  A trade is AGAINST the trend when its side is opposite to the sign of that move (a reversal bet), WITH it otherwise.
Description only: no rule chosen, nothing reserved opened, not independently reviewed.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sft_diag2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sft_diag_train2_v1 as D
COST = D.COST


def add_trend(T, P):
    days = sorted(P["day"]); ix = {d: i for i, d in enumerate(days)}; px = {d: dict(zip(g["m"].to_numpy(), g["close"].to_numpy(float))) for d, g in P["day"].items()}
    for k in (1, 2):
        z = []
        for r in T.itertuples():
            i = ix[r.d]; p0 = px[r.d].get(r.t0); p1 = px[days[i - k]].get(r.t0) if i >= k else None
            z.append(np.nan if (p0 is None or p1 is None or not np.isfinite(r.vix)) else (p0 / p1 - 1.0) / (r.vix / 100.0 / np.sqrt(252.0) * np.sqrt(k)) * r.s)
        T[f"z{k}"] = z                                                          # signed by the trade's side: negative = the trade bets against the trend
    return T


def q(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)] - COST
    return dict(n=int(len(a)), mean=None if len(a) < 5 else round(float(a.mean()), 1), win=None if len(a) < 5 else round(float((a > 0).mean() * 100), 0), total=round(float(a.sum()), 0))


def classes(T, k):
    z = T[f"z{k}"]; return {"against, severe": q(T.rc[z <= -1]), "against, mild": q(T.rc[(z > -1) & (z < 0)]), "with, mild": q(T.rc[(z >= 0) & (z < 1)]), "with, severe": q(T.rc[z >= 1])}


if __name__ == "__main__":
    PB = D.prep(20220110, 20251119, "2022-01", "2025-11", 20220103); PC = D.prep(20190102, 20201222, "2018-11", "2020-12", 20181101)
    GB = add_trend(D.gated(D.make(PB, D.VOTES)).copy(), PB); GC = add_trend(D.gated(D.make(PC, D.VOTES)).copy(), PC); A = pd.concat([GC, GB], ignore_index=True); A["yr"] = A.d // 10000
    out = {"legend": "n, mean cents after 9, winners %, total cents"}
    for k in (1, 2):
        out[f"trend_{k}d"] = {"2024": classes(A[A.yr == 2024], k), "other years": classes(A[A.yr != 2024], k), "by year": {int(y): classes(g, k) for y, g in A.groupby("yr")}}
        Y = A[A.yr == 2024]; L = Y[Y.rc - COST < 0]; out[f"trend_{k}d"]["2024 losing trades"] = classes(L, k)
        out[f"trend_{k}d"]["2024 calls"] = classes(Y[Y.s > 0], k); out[f"trend_{k}d"]["2024 puts"] = classes(Y[Y.s < 0], k)
        out[f"trend_{k}d"]["2024 with the hourly-turn vote"] = classes(Y[Y.v_F1], k); out[f"trend_{k}d"]["2024 without it"] = classes(Y[~Y.v_F1], k)
    Y = A[A.yr == 2024]; W = Y[Y.rc - COST >= 0]; L = Y[Y.rc - COST < 0]
    out["2024_wins_losses"] = dict(winners=dict(n=int(len(W)), mean=round(float((W.rc - COST).mean()), 0), total=round(float((W.rc - COST).sum()), 0)), losers=dict(n=int(len(L)), mean=round(float((L.rc - COST).mean()), 0), total=round(float((L.rc - COST).sum()), 0)))
    big = Y[Y.rc - COST <= -300].sort_values("rc"); out["2024_losses_of_300c_or_more"] = dict(n=int(len(big)), total=round(float((big.rc - COST).sum()), 0), calls=int((big.s > 0).sum()), puts=int((big.s < 0).sum()),
        against_1d_severe=int((big.z1 <= -1).sum()), against_1d_mild=int(((big.z1 > -1) & (big.z1 < 0)).sum()), with_1d=int((big.z1 >= 0).sum()),
        against_2d_severe=int((big.z2 <= -1).sum()), against_2d_any=int((big.z2 < 0).sum()), with_2d=int((big.z2 >= 0).sum()), with_hourly_turn_vote=int(big.v_F1.sum()),
        was_100c_up_first=int((big.mfe >= 100).sum()), median_best_inside=round(float(big.mfe.median()), 0), rows=[[int(r.d), int(r.t0), int(r.s), round(float(r.rc - COST)), round(float(r.z1), 2), round(float(r.z2), 2), round(float(r.mfe))] for r in big.itertuples()])
    for lab, Z in (("other_years_losses_of_300c_or_more", A[(A.yr != 2024) & (A.rc - COST <= -300)]),):
        out[lab] = dict(n=int(len(Z)), per_year=round(len(Z) / 5.0, 1), against_1d_severe=int((Z.z1 <= -1).sum()), against_1d_mild=int(((Z.z1 > -1) & (Z.z1 < 0)).sum()), with_1d=int((Z.z1 >= 0).sum()))
    json.dump(out, open(os.path.join(HERE, "sft_diag2_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, default=float))
