"""Score ONCE on 2024-26 (unseen option quotes): the frozen E option map (PREREG_2026-11-24_E-highVIX-options-study_v1.md RESULT),
E_WKND and E_WKND2 (PREREG_2026-11-24_E-weekend-tail-options_v1.md). Quote logic copied unchanged from E_options_study_v1.py.
Frozen map: VIX 25-30 -> 3% out (otm30), sold at the 09:31 bid; VIX 30-40 and 40+ -> 1% out (otm10), sold at the 15:59 bid.
E_WKND = the map on nights whose next session is >= 3 calendar days away; E_WKND2 = otm10 sold 15:59 on those nights.
python -I E_options_holdout_score_v1.py <holdout nights csv> <main quote dir> <extra quote dir> <out dir>"""
import json
import os
import sys

import numpy as np
import pandas as pd

E_CSV, QMAIN, QEXTRA, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
EXITS = {"0931": 9 * 60 + 31, "1559": 15 * 60 + 59}
ENTRY_MIN, COMM = 15 * 60 + 59, 0.014
MAP = {"25-30": ("otm30", "0931"), "30-40": ("otm10", "1559"), "40+": ("otm10", "1559")}
E = pd.read_csv(E_CSV); E = E[(E.config == "L1=OFF L2=OFF L3=OFF") & (E.vix_prev >= 25)].copy()
E["side_n"] = np.where(E.side.str.startswith("l"), 1, -1)
E["band"] = pd.cut(E.vix_prev, [25, 30, 40, 999], right=False, labels=["25-30", "30-40", "40+"]).astype(str)
E["gap"] = (pd.to_datetime(E.exit_date.str[:10]) - pd.to_datetime(E.entry_date)).dt.days


def load_quotes(date, nxt):
    frames = []
    for d in (QMAIN, QEXTRA):
        f = os.path.join(d, f"{date}.parquet")
        if os.path.exists(f):
            q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
            if len(q):
                frames.append(q)
    if not frames:
        return None
    q = pd.concat(frames); ts = q.index.tz_convert("America/New_York")
    q = q.assign(day=ts.strftime("%Y-%m-%d"), mn=ts.hour * 60 + ts.minute, sym=q["symbol"].astype(str))
    q["right"] = q.sym.str[12]; q["K"] = q.sym.str[13:21].astype(int) / 1000.0
    q = q[q.day.isin([date, nxt])]
    return q.drop_duplicates(["sym", "day", "mn"], keep="last").set_index(["right", "K", "day", "mn"]).sort_index()


def quote(q, right, K, day, mn):
    try:
        r = q.loc[(right, K, day, mn)]
    except KeyError:
        return np.nan, np.nan
    return float(r["bid_px_00"]), float(r["ask_px_00"])


def ok(b, a, entry=False):
    if not (np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b and b >= 0):
        return False
    return a >= 0.05 if entry else True


rows = []
for e in E.itertuples():
    q = load_quotes(e.entry_date, e.exit_date[:10])
    if q is None:
        continue
    S = float(e.price_1559); sd = int(e.side_n)
    strikes = {r_: np.array(sorted(set(q.loc[r_].index.get_level_values(0)))) if r_ in q.index.get_level_values(0) else np.array([]) for r_ in ("C", "P")}
    arms = [("otm10", sd, 0.010), ("otm30", sd, 0.030), ("plc10", -sd, 0.010), ("plc30", -sd, 0.030), ("ref_atm", sd, 0.0)]
    for name, s_, x in arms:
        right = "C" if s_ > 0 else "P"; Ks = strikes[right]
        if not len(Ks):
            continue
        target = S * (1 + s_ * x)
        cand = sorted(Ks, key=lambda k: abs(k - target))
        K = next((k for k in cand if abs(k - target) <= 1.0 and ok(*quote(q, right, k, e.entry_date, ENTRY_MIN), entry=True)), None)
        if K is None:
            continue
        eb, ea = quote(q, right, K, e.entry_date, ENTRY_MIN)
        for xn, xm in EXITS.items():
            xb, xa = quote(q, right, K, e.exit_date[:10], xm)
            if not ok(xb, xa):
                continue
            rows.append(dict(date=e.entry_date, band=e.band, gap=int(e.gap), side=sd, arm=name, exit=xn, K=K, entry_ask=ea, exit_bid=xb,
                             r=(xb - ea - COMM) / ea, usd=100 * (xb - ea) - 1.40, spot=S, share_ret=float(e.raw_ret)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "E_options_holdout_nights_v1.csv"), index=False)


def pick(d, which):
    out = []
    for e in E.itertuples():
        arm, ex = MAP[e.band] if which == "map" else ("otm10", "1559")
        if which.startswith("placebo"):
            arm = arm.replace("otm", "plc")
        r = d[(d.date == e.entry_date) & (d.arm == arm) & (d.exit == ex)]
        if len(r):
            out.append(r.iloc[0])
    return pd.DataFrame(out)


def st(d):
    if not len(d):
        return dict(n=0)
    r = d.r.values
    return dict(n=int(len(r)), mean=round(float(r.mean()), 3), median=round(float(np.median(r)), 3), n_3x=int((r >= 2).sum()),
                acct_1pct_total_pct=round(float((np.prod(1 + 0.01 * r) - 1) * 100), 2),
                nights=[(a, b, int(s), round(float(x), 2)) for a, b, s, x in zip(d.date, d.band, d.side, d.r)])


M = pick(R, "map"); W2 = pick(R, "wk2")
res = dict(nights=int(len(E)), with_quotes=int(R.date.nunique()) if len(R) else 0,
           frozen_map=st(M), frozen_map_placebo=st(pick(R, "placebo_map")),
           E_WKND=st(M[M.gap >= 3]) if len(M) else dict(n=0), E_WKND2=st(W2[W2.gap >= 3]) if len(W2) else dict(n=0),
           otm10_1559_all_nights=st(W2), shares_E=dict(n=int(len(E)), mean_pct=round(float(E.raw_ret.mean() * 100), 3)))
json.dump(res, open(os.path.join(OUT, "E_options_holdout_v1.json"), "w"), indent=1, default=str)
for k, v in res.items():
    print(k, v)
