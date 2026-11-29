"""E high-VIX OTM-option study, 2016-23 (PREREG_2026-11-24_E-highVIX-options-study_v1.md + AMENDMENTS 1 and 2).
Per E night (E_base v2.1, prior VIX >= 15): buy one SPY option in E's direction at the ASK stamped 15:59, sell at the BID stamped
09:31 or 15:59 on the next session; first expiry on/after the next session.

Grid: distance 1.0 / 1.5 / 2.0 / 2.5 / 3.0% out of the money x VIX band (15-20, 20-25, 25-30, 30-40, 40+) x exit (09:31, 15:59)
= 50 configurations.
Choice per band: the plateau rule along the distance axis, with the safeguards of the PREREG.
Beside every cell:
- money after costs;
- the total without each year's 2 best nights;
- a direction placebo (the opposite side, same distance / exit);
- the share version (E's own SPY return).
Reference arms (not chosen): at the money and about $2 in the money, in E's direction.
python -I E_options_study_v1.py <E blotter csv> <main quote dir> <extra quote dir> <out dir>"""
import json
import os
import sys

import numpy as np
import pandas as pd

E_CSV, QMAIN, QEXTRA, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
DIST = [0.010, 0.015, 0.020, 0.025, 0.030]
BANDS = [(15, 20, "15-20"), (20, 25, "20-25"), (25, 30, "25-30"), (30, 40, "30-40"), (40, 999, "40+")]
EXITS = {"0931": 9 * 60 + 31, "1559": 15 * 60 + 59}
ENTRY_MIN = 15 * 60 + 59
COMM = 0.014                                   # $0.70 a contract a side, per share
NBOOT, SEED = 10000, 7

E = pd.read_csv(E_CSV); E = E[(E.config == "L1=OFF L2=OFF L3=OFF") & (E.vix_prev >= 15) & (E.entry_date <= "2023-12-31")].copy()
E = E.head(int(os.environ.get("E_LIMIT", len(E))))
E["side_n"] = np.where(E.side.str.startswith("l"), 1, -1)
E["band"] = pd.cut(E.vix_prev, [b[0] for b in BANDS] + [999], right=False, labels=[b[2] for b in BANDS]).astype(str)
E["yr"] = E.entry_date.str[:4]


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
    q = pd.concat(frames)
    ts = q.index.tz_convert("America/New_York")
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
    arms = [(f"otm{int(x * 1000)}", sd, x) for x in DIST]                          # E's side, out of the money
    arms += [(f"plc{int(x * 1000)}", -sd, x) for x in DIST]                       # placebo: opposite side, same distance
    arms += [("ref_atm", sd, 0.0), ("ref_itm2", sd, None)]                         # reference arms
    for name, s_, x in arms:
        right = "C" if s_ > 0 else "P"; Ks = strikes[right]
        if not len(Ks):
            continue
        target = (S + (-2.0 if s_ > 0 else 2.0)) if x is None else S * (1 + s_ * x)
        # nearest listed strike with a usable entry quote, within $1 of the target
        cand = sorted(Ks, key=lambda k: abs(k - target))
        K = next((k for k in cand if abs(k - target) <= 1.0 and ok(*quote(q, right, k, e.entry_date, ENTRY_MIN), entry=True)), None)
        if K is None:
            rows.append(dict(date=e.entry_date, yr=e.yr, band=e.band, side=sd, arm=name, exit=None, usable=0)); continue
        eb, ea = quote(q, right, K, e.entry_date, ENTRY_MIN)
        for xn, xm in EXITS.items():
            xb, xa = quote(q, right, K, e.exit_date[:10], xm)
            if not ok(xb, xa):
                rows.append(dict(date=e.entry_date, yr=e.yr, band=e.band, side=sd, arm=name, exit=xn, usable=0, K=K)); continue
            r = (xb - ea - COMM) / ea
            rows.append(dict(date=e.entry_date, yr=e.yr, band=e.band, side=sd, arm=name, exit=xn, usable=1, K=K, entry_ask=ea,
                             exit_bid=xb, r=r, usd=100 * (xb - ea) - 1.40, spot=S, share_ret=float(e.raw_ret)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "E_options_nights_v1.csv"), index=False)
U = R[R.usable == 1].copy()


def stats(d):
    if not len(d):
        return dict(n=0)
    ex2 = d.sort_values("r", ascending=False).groupby("yr").apply(lambda g: g.iloc[2:], include_groups=False)
    yrs = d.groupby("yr").usd.sum()
    return dict(n=len(d), win=round(float((d.r > 0).mean()), 3), mean_r=round(float(d.r.mean()), 4), median_r=round(float(d.r.median()), 4),
                usd_per=round(float(d.usd.mean()), 2), usd_total=round(float(d.usd.sum()), 2), best_r=round(float(d.r.max()), 3),
                mean_r_ex2best_per_yr=round(float(ex2.r.mean()), 4) if len(ex2) else None,
                usd_total_ex2best_per_yr=round(float(ex2.usd.sum()), 2) if len(ex2) else None,
                years_pos=f"{int((yrs > 0).sum())}/{len(yrs)}", share_2020=round(float(d[d.yr == "2020"].usd.sum() / d.usd.sum()), 2) if d.usd.sum() else None)


cells = {}
for _, _, bl in BANDS:
    for xn in EXITS:
        for x in DIST:
            m = U[(U.band == bl) & (U.exit == xn) & (U.arm == f"otm{int(x * 1000)}")]; p = U[(U.band == bl) & (U.exit == xn) & (U.arm == f"plc{int(x * 1000)}")]
            cells[(bl, xn, x)] = dict(main=stats(m), placebo=stats(p))
# choice per band (PREREG section 3 + AMENDMENT 1 item 5)
choice = {}
for _, _, bl in BANDS:
    best = None
    for xn in EXITS:
        mr = [cells[(bl, xn, x)]["main"].get("mean_r", np.nan) for x in DIST]
        for i, x in enumerate(DIST):
            nb = [mr[j] for j in (i - 1, i, i + 1) if 0 <= j < len(DIST) and np.isfinite(mr[j])]
            plat = float(np.mean(nb)) if nb else np.nan
            c = cells[(bl, xn, x)]["main"]
            if c.get("n", 0) >= 8 and c["mean_r"] > 0 and plat > 0 and (best is None or plat > best[0]):
                best = (plat, xn, x)
    choice[bl] = None if best is None else dict(exit=best[1], dist=best[2], plateau=round(best[0], 4))
# the frozen map on 2016-23 (in-sample) + the owner's money gate
sel = []
for _, _, bl in BANDS:
    c = choice[bl]
    if c:
        sel.append(U[(U.band == bl) & (U.exit == c["exit"]) & (U.arm == f"otm{int(c['dist'] * 1000)}")])
MAP = pd.concat(sel) if sel else pd.DataFrame(columns=U.columns)
gate = dict(n=len(MAP))
if len(MAP):
    rng = np.random.default_rng(SEED); r = MAP.r.values
    boot = np.array([rng.choice(r, len(r)).mean() for _ in range(NBOOT)])
    yrs = MAP.groupby("yr").usd.sum()
    gate.update(mean_r=round(float(r.mean()), 4), ci95=[round(float(np.percentile(boot, 2.5)), 4), round(float(np.percentile(boot, 97.5)), 4)],
                years_pos=f"{int((yrs > 0).sum())}/8 (years with trades {len(yrs)})", by_year_usd=yrs.round(2).to_dict(),
                stats=stats(MAP), passes=bool(r.mean() > 0 and np.percentile(boot, 2.5) > 0 and (yrs > 0).sum() >= 6))
ref = {f"{a}_{xn}": stats(U[(U.arm == a) & (U.exit == xn)]) for a in ("ref_atm", "ref_itm2") for xn in EXITS}
shares = {bl: dict(n=int((E.band == bl).sum()), mean_ret_pct=round(float(E[E.band == bl].raw_ret.mean() * 100), 3)) for _, _, bl in BANDS}
cov = dict(nights=int(E.shape[0]), nights_with_quotes=int(R.date.nunique()),
           usable_by_arm=U.groupby(["arm", "exit"]).size().unstack().fillna(0).astype(int).to_dict())
res = dict(coverage=cov, cells={f"{b}|{x}|{d}": v for (b, x, d), v in cells.items()}, choice=choice, frozen_map_2016_23=gate,
           reference=ref, shares_by_band=shares, side_split={s: stats(U[(U.arm.str.startswith("otm")) & (U.side == s)]) for s in (1, -1)})
json.dump(res, open(os.path.join(OUT, "E_options_study_v1.json"), "w"), indent=1, default=str)
L = ["E HIGH-VIX OPTION STUDY 2016-23 (in-sample description; lockbox decides)", json.dumps(cov), "",
     "band  exit  dist | n  win  mean_r  usd/contract  ex2best/yr usd | placebo mean_r"]
for (b, xn, x), v in cells.items():
    m, p = v["main"], v["placebo"]
    if m.get("n"):
        L.append(f"{b:5s} {xn} {x * 100:.1f}% | {m['n']:3d} {m['win']:.2f} {m['mean_r']:+.3f} {m['usd_per']:+8.2f} {m['usd_total_ex2best_per_yr']} | {p.get('mean_r')}")
L += ["", f"CHOICE (frozen map): {json.dumps(choice)}", f"MAP 2016-23: {json.dumps(gate, default=str)}", f"REFERENCE: {json.dumps(ref)}",
      f"SHARES by band: {json.dumps(shares)}"]
open(os.path.join(OUT, "E_options_study_v1_report.txt"), "w").write("\n".join(L)); print("\n".join(L))
