"""Stage 5 L5-M v2, Amendment 1: the change-of-mind policy (PREREG_STAGE5_L5M_v2_wider-trade-space.md). Uses v2's saved out-of-sample
EVs; no refit. Every 30 minutes the model re-decides: desired side = side of the highest-EV head if EV > 0, else flat; a different
desired side closes the position (and opens the new side) at the open of bar m + 1. Positions are flat at the flat bar unless the last
decision's best head was a multi-day head with the same side (carried; re-decided next morning; dividends credited / charged).
python -I stage5_L5M_v2_changemind_v1.py <mm dir> <out dir> <oos parquet name> <tag>
Amendment 2: EVs recomputed with the prior-corrected (calibrated) probability; the saved (uncalibrated) EVs are reported too, as invalid.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MM, OUTD, PQ, TAG = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402

COST = 0.029  # a share, round trip ($0.0145 a side)
YEARS = [str(y) for y in range(2016, 2024)]
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
early = set(NYSE_EARLY_CLOSES)
tix = {str(d): i for i, d in enumerate(W.dates)}
D = pd.read_parquet(os.path.join(OUTD, PQ)).sort_values(["date", "minute"]).reset_index(drop=True)
names = [c[3:] for c in D.columns if c.startswith("ev_")]
MULTI = {k for k in names if k.split("_")[1] in ("HN", "H1D", "H3D", "H5D")}
YR = D.date.str[:4].values
side_of = np.array([1 if k.startswith("L_") else -1 for k in names])


def calibrated_ev():
    """Amendment 2: odds_cal = odds(p) x pi / (1 - pi); pi, mean win and mean |loss| from the training years of the row's 7 splits."""
    out = np.full((len(D), len(names)), np.nan)
    for j, k in enumerate(names):
        net = D[f"net_{k}"].values; p = np.clip(D[f"p_{k}"].values, 1e-6, 1 - 1e-6); ok = np.isfinite(net)
        st = {y: (np.sum(ok & (YR == y) & (net > 0)), np.sum(ok & (YR == y)), np.nansum(np.where(ok & (YR == y) & (net > 0), net, 0.0)),
                  np.nansum(np.where(ok & (YR == y) & (net <= 0), -net, 0.0))) for y in YEARS}
        for Y in YEARS:
            pis, gs, ls = [], [], []
            for Z in YEARS:
                if Z == Y:
                    continue
                T = [y for y in YEARS if y not in (Y, Z)]
                w_, n_, g_, l_ = (sum(st[y][q] for y in T) for q in range(4))
                pis.append(w_ / n_); gs.append(g_ / w_); ls.append(l_ / (n_ - w_))
            pi, g, l = np.mean(pis), np.mean(gs), np.mean(ls)
            r = YR == Y
            pc = 1.0 / (1.0 + (1 - p[r]) / p[r] * (1 - pi) / pi)
            out[r, j] = np.where(ok[r], pc * g - (1 - pc) * l, np.nan)
    return out


EV_RAW = D[[f"ev_{k}" for k in names]].values
EV_CAL = calibrated_ev()
NETM = D[[f"net_{k}" for k in names]].values


def decide(EV):
    E = np.where(np.isfinite(EV), EV, -np.inf)
    b = E.argmax(1); bev = E[np.arange(len(D)), b]
    w = np.where(bev > 0, side_of[b], 0)
    return b, bev, w, np.array([names[x] in MULTI for x in b]) & (w != 0)


def flat_k(t):
    return (777 if str(W.dates[t]) in early else 957) + 1 - 570


BY_DAY = D.groupby("date").indices
DAYS = sorted(BY_DAY)


def simulate(want, want_multi):
    trades = []; pos = 0; ent = None; e_day = None; e_min = None; divacc = 0.0
    for d in DAYS:
        t = tix[d]; o = np.asarray(W.m_open[int(W.panel_idx[t])], float)
        if pos != 0:
            divacc += pos * W.div[t]  # carried over the night into day t
        last_multi = False
        for r in BY_DAY[d]:
            m = int(D.minute.values[r]); px = o[m + 1 - 570]; w_ = int(want[r])
            if w_ != pos:
                if pos != 0:
                    trades.append((e_day, e_min, d, m + 1, pos, (pos * (px - ent) + divacc - COST) / ent))
                pos = w_
                if pos != 0:
                    ent, e_day, e_min, divacc = px, d, m + 1, 0.0
            last_multi = bool(want_multi[r])
        nxt_ok = t + 1 < W.n and str(W.dates[t + 1]) in BY_DAY  # carry only into a day the model also decides on
        if pos != 0 and not (last_multi and nxt_ok):
            fk = flat_k(t)
            trades.append((e_day, e_min, d, fk + 570, pos, (pos * (o[fk] - ent) + divacc - COST) / ent))
            pos = 0
    return pd.DataFrame(trades, columns=["entry_date", "entry_min", "exit_date", "exit_min", "side", "net"])


def stats(T):
    if len(T) == 0:
        return dict(trades=0)
    hold = [(tix[b] - tix[a]) * 390 + (bm - am) for a, am, b, bm in zip(T.entry_date, T.entry_min, T.exit_date, T.exit_min)]
    yr = T.exit_date.str[:4]
    return dict(trades=int(len(T)), long_share=round(float((T.side > 0).mean()), 3), mean_hold_min=round(float(np.mean(hold)), 1),
                carried_share=round(float((T.entry_date != T.exit_date).mean()), 3), win_rate=round(float((T.net > 0).mean()), 4),
                mean_net_bp=round(float(T.net.mean() * 1e4), 2), net_bp_per_year={y: round(float(T.net[yr == y].sum() * 1e4), 1) for y in YEARS},
                trades_per_year={y: int((yr == y).sum()) for y in YEARS})


def fixed_policy(b, bev):
    take = bev > 0; net = NETM[np.arange(len(D)), b]
    r = dict(traded=int(take.sum()), share_traded=round(float(take.mean()), 3))
    if take.sum():
        r.update(win_rate=round(float((net[take] > 0).mean()), 4), mean_net_bp=round(float(net[take].mean() * 1e4), 2),
                 picks={names[k]: round(float(v), 3) for k, v in pd.Series(b[take]).value_counts(normalize=True).head(10).items()},
                 mean_net_bp_by_year={y: round(float(net[take & (YR == y)].mean() * 1e4), 2) for y in YEARS})
        allnet = NETM[np.isfinite(NETM)]; rng = np.random.default_rng(11)
        ctrl = [allnet[rng.integers(0, len(allnet), int(take.sum()))].mean() * 1e4 for _ in range(200)]
        r.update(random_mean_bp=round(float(np.mean(ctrl)), 2), random_p95_bp=round(float(np.percentile(ctrl, 95)), 2))
    return r


def cm_policy(b, want, want_multi, label):
    T = simulate(want, want_multi); S = stats(T)
    T.to_csv(os.path.join(OUTD, f"{TAG}_changemind_trades_{label}_v1.csv"), index=False)
    flat_share = float((want == 0).mean()); chosen = b[want != 0]
    ctrl = []
    for sd in range(200):
        rng = np.random.default_rng(sd)
        pick = chosen[rng.integers(0, len(chosen), len(D))] if len(chosen) else np.zeros(len(D), int); fl = rng.random(len(D)) < flat_share
        w_r = np.where(fl, 0, side_of[pick]); m_r = np.array([names[x] in MULTI for x in pick]) & (w_r != 0)
        Tr = simulate(w_r, m_r)
        ctrl.append((Tr.net.mean() * 1e4 if len(Tr) else 0.0, Tr.net.sum() * 1e4 / 8.0))
    ctrl = np.array(ctrl)
    S.update(desired_flat_share=round(flat_share, 3), net_bp_per_year_mean=round(float(T.net.sum() * 1e4 / 8.0), 1) if len(T) else 0.0,
             desired_picks={names[k]: round(float(v), 3) for k, v in pd.Series(chosen).value_counts(normalize=True).head(10).items()},
             random_control=dict(mean_net_bp_per_trade=round(float(ctrl[:, 0].mean()), 2), p95_mean_net_bp_per_trade=round(float(np.percentile(ctrl[:, 0], 95)), 2),
                                 mean_net_bp_per_year=round(float(ctrl[:, 1].mean()), 1), p95_net_bp_per_year=round(float(np.percentile(ctrl[:, 1], 95)), 1)))
    return S


OUT = dict(tag=TAG, decision_points=int(len(D)), heads=len(names))
for label, EV in (("calibrated", EV_CAL), ("uncalibrated_INVALID", EV_RAW)):
    b, bev, want, want_multi = decide(EV)
    OUT[f"fixed_exit_{label}"] = fixed_policy(b, bev)
    OUT[f"change_of_mind_{label}"] = cm_policy(b, want, want_multi, label)
OUT["spy_buy_hold_bp_per_year"] = {y: round(float((np.prod(1 + W.rtr[(W.yr == y) & np.isfinite(W.rtr)]) - 1) * 1e4), 0) for y in YEARS}
print(json.dumps(OUT, indent=1))
json.dump(OUT, open(os.path.join(OUTD, f"{TAG}_policies_summary_v1.json"), "w"), indent=1)
