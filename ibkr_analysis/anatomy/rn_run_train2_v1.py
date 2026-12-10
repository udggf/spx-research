#!/usr/bin/env python3
"""PREREG_2026-12-04_round-number-reject_v1.md: SPY $5 levels, touch and reject, against 2,000 shifted grids. One run."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "wm_out"); SEED, NG = 20261204, 2000
px = LC.Px(LC.data("SPY")); C, Hh, L_, U = px.CM, px.HM, px.LM, px.U(15); era = px.era; nd, nm = C.shape
Cp = np.full_like(C, np.nan); Cp[:, 1:] = C[:, :-1]
def roll(x, f):                                                                              # extreme of the previous 15 minutes (t-15 .. t-1); NaN if any is missing
    w = np.stack([np.concatenate([np.full((nd, k), np.nan), x[:, :-k]], 1) for k in range(1, 16)]); return f(w, axis=0)
hi15, lo15 = roll(Hh, np.max), roll(L_, np.min)
mins = np.arange(571, 571 + nm); ok = (mins >= 600) & (mins <= 900)
p0 = np.full_like(C, np.nan); p1 = p0.copy(); p0[:, :-1] = C[:, 1:]; p1[:, :-16] = C[:, 16:]
with np.errstate(all="ignore"): Y = np.clip((p1 - p0) / U, -4, 4)
base = ok[None, :] & np.isfinite(Y) & np.isfinite(Cp) & np.isfinite(hi15) & np.isfinite(lo15)
def stat(dl):
    up = np.ceil((Cp - dl) / 5 + 1e-9) * 5 + dl; dn = np.floor((Cp - dl) / 5 - 1e-9) * 5 + dl
    with np.errstate(all="ignore"):
        u = base & (Hh >= up - 0.02) & (Hh <= up + 0.10) & (C <= up - 0.02) & (hi15 <= up * 0.9995)
        d = base & (L_ <= dn + 0.02) & (L_ >= dn - 0.10) & (C >= dn + 0.02) & (lo15 >= dn * 1.0005)
    d &= ~u; v = np.concatenate([-Y[u], Y[d]]); e = np.concatenate([np.broadcast_to(era[:, None], Y.shape)[u], np.broadcast_to(era[:, None], Y.shape)[d]]); return v, e
v, e = stat(0.0); rng = np.random.default_rng(SEED); sh = np.round(rng.uniform(0.75, 4.25, NG), 2); R = np.array([stat(s)[0].mean() for s in sh])
m = float(v.mean()); p = float((1 + (R >= m).sum()) / (NG + 1)); o = {"events": int(len(v)), "mean_u": m, "E1": float(v[e == 1].mean()), "E2": float(v[e == 2].mean()), "p_vs_shifted": p,
    "shifted_mean": float(R.mean()), "shifted_sd": float(R.std()), "shifted_events_mean": float(np.mean([len(stat(s)[0]) for s in sh[:50]]))}
o["pass"] = bool(m >= 0.15 and p <= 0.01 and o["E1"] > 0 and o["E2"] > 0 and o["events"] >= 200)
json.dump(o, open(os.path.join(OUT, "rn_results_v1.json"), "w"), indent=1); print(json.dumps(o)); print("RN_END")
