"""Crisis-Friday options study (PREREG_2026-11-24_crisis-friday-options_v1.md).
Part A (real OPRA prices, 2016-26) and part B (modelled prices, SPY daily moves 1993-2014).
python -I crisis_friday_study_v1.py <plan json> <quote dir> <spy 1m parquet> <E blotter csv> <yahoo spy 1993-2014 csv> <VIX csv> <out dir>"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

PLAN, QD, M1, EBL, YH, VIXF, OUT = sys.argv[1:8]
os.makedirs(OUT, exist_ok=True)
COMM, NBOOT, SEED, ENTRY, EXIT = 0.014, 10000, 7, 15 * 60 + 59, 15 * 60 + 59
plan = json.load(open(PLAN))

# ---- the 12 E_WKND nights already seen (E_base v2.1, prior VIX >= 25, gap >= 3, 2016-23)
E = pd.read_csv(EBL); E = E[E.config == "L1=OFF L2=OFF L3=OFF"]
E["gap"] = (pd.to_datetime(E.exit_date.str[:10]) - pd.to_datetime(E.entry_date)).dt.days
SEEN = set(E[(E.vix_prev >= 25) & (E.gap >= 3) & (E.entry_date <= "2023-12-31")].entry_date)

# ---- spot at 15:59 from the 1-minute file (to 2026-01-14), else the daily close
m = pd.read_parquet(M1, columns=["ts", "close"]); ts = pd.to_datetime(m.ts, utc=True).dt.tz_convert("America/New_York")
m = m.assign(day=ts.dt.strftime("%Y-%m-%d"), mn=ts.dt.hour * 60 + ts.dt.minute)
S1559 = m[m.mn == ENTRY].drop_duplicates("day", keep="last").set_index("day").close.to_dict()
MAXM = m.day.max()


def load_quotes(p):
    f = os.path.join(QD, f"{p['date']}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    t = q.index.tz_convert("America/New_York")
    q = q.assign(day=t.strftime("%Y-%m-%d"), mn=t.hour * 60 + t.minute, sym=q["symbol"].astype(str))
    q = q[q.mn == ENTRY]
    q["right"] = q.sym.str[12]; q["K"] = q.sym.str[13:21].astype(int) / 1000.0
    return q.drop_duplicates(["sym", "day"], keep="last").set_index(["right", "K", "day"]).sort_index()


def quote(q, right, K, day):
    try:
        r = q.loc[(right, K, day)]
        return float(r["bid_px_00"]), float(r["ask_px_00"])
    except KeyError:
        return np.nan, np.nan


def good(b, a, entry=False):
    return bool(np.isfinite(b) and np.isfinite(a) and a > 0 and a >= b >= 0 and (a >= 0.05 or not entry))


def leg(q, p, S, right, x):
    """Buy the strike nearest x out of the money (x = 0: at the money) at the 15:59 ask, sell at the next session's 15:59 bid."""
    s = 1 if right == "C" else -1
    if (right not in q.index.get_level_values(0)):
        return None
    Ks = np.array(sorted(set(q.loc[right].index.get_level_values(0))))
    target = S * (1 + s * x)
    for K in sorted(Ks, key=lambda k: abs(k - target)):
        if abs(K - target) > 1.0:
            break
        eb, ea = quote(q, right, K, p["date"])
        if not good(eb, ea, entry=True):
            continue
        xb, xa = quote(q, right, K, p["next"])
        if not good(xb, xa):
            return dict(K=K, ask=ea, r=np.nan)
        return dict(K=K, ask=ea, bid_x=xb, r=(xb - ea - COMM) / ea, usd=100 * (xb - ea) - 1.40)
    return None


rows = []
for p in plan:
    q = load_quotes(p)
    S = S1559.get(p["date"], p["close"]) if p["date"] <= MAXM else p["close"]
    Sx = S1559.get(p["next"], np.nan) if p["next"] <= MAXM else np.nan
    side = 1 if S - p["open"] < 0 else -1                     # fade the day's open -> 15:59 move
    base = dict(date=p["date"], next=p["next"], yr=p["date"][:4], q=f"{p['date'][:4]}Q{(int(p['date'][5:7]) - 1) // 3 + 1}",
                vix_prev=p["vix_prev"], spot=S, day_move_pct=100 * (S - p["open"]) / p["open"], side=side, seen=p["date"] in SEEN,
                share_ret=side * (Sx - S) / S if np.isfinite(Sx) else np.nan, quotes=q is not None)
    if q is None:
        rows.append(base); continue
    fade, opp = ("C", "P") if side > 0 else ("P", "C")
    legs = {"CF1": leg(q, p, S, fade, 0.01), "placebo": leg(q, p, S, opp, 0.01), "call1": leg(q, p, S, "C", 0.01),
            "put1": leg(q, p, S, "P", 0.01), "CF1_atm": leg(q, p, S, fade, 0.0)}
    for k, v in legs.items():
        base[f"{k}_r"] = v["r"] if v else np.nan; base[f"{k}_ask"] = v["ask"] if v else np.nan; base[f"{k}_K"] = v["K"] if v else np.nan
    c, pu = legs["call1"], legs["put1"]
    if c and pu and np.isfinite(c["r"]) and np.isfinite(pu["r"]):
        base["both_r"] = (c["r"] * c["ask"] + pu["r"] * pu["ask"]) / (c["ask"] + pu["ask"])
    rows.append(base)
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "crisis_friday_nights_v1.csv"), index=False)


def stats(d, col):
    d = d[np.isfinite(d[col])]
    if not len(d):
        return dict(n=0)
    r = d[col].values; rng = np.random.default_rng(SEED)
    b = np.array([rng.choice(r, len(r)).mean() for _ in range(NBOOT)])
    eq = np.cumprod(1 + 0.01 * r); dd = float((eq / np.maximum.accumulate(eq) - 1).min())
    ex2 = d.sort_values(col, ascending=False).groupby("yr").apply(lambda g: g.iloc[2:], include_groups=False)
    yrs = d.groupby("yr")[col].mean()
    return dict(n=int(len(d)), mean=round(float(r.mean()), 3), median=round(float(np.median(r)), 3),
                ci95=[round(float(np.percentile(b, 2.5)), 3), round(float(np.percentile(b, 97.5)), 3)],
                win=round(float((r > 0).mean()), 3), n_3x=int((r >= 2).sum()), quarters_3x=sorted(d[d[col] >= 2].q.unique().tolist()),
                sum_ex2best_per_yr=round(float(ex2[col].sum()), 2) if len(ex2) else None,
                acct_1pct_total_pct=round(float((eq[-1] - 1) * 100), 1), acct_1pct_maxdd_pct=round(dd * 100, 1),
                years_pos=f"{int((yrs > 0).sum())}/{len(yrs)}", by_year={y: round(float(v), 2) for y, v in yrs.items()})


res = dict(coverage=dict(nights=len(R), with_quotes=int(R.quotes.sum()), unseen=int((~R.seen).sum()), cf1_usable=int(np.isfinite(R.get("CF1_r", pd.Series(dtype=float))).sum())))
for grp, d in (("unseen", R[~R.seen]), ("seen_E_nights", R[R.seen]), ("all", R)):
    res[grp] = {c: stats(d, c) for c in ("CF1_r", "placebo_r", "call1_r", "put1_r", "both_r", "CF1_atm_r", "share_ret") if c in d}
U = R[~R.seen]; c1 = res["unseen"].get("CF1_r", {})
pair = U[np.isfinite(U.get("CF1_r")) & np.isfinite(U.get("placebo_r"))] if "CF1_r" in U else U.iloc[:0]
res["unseen_CF1_minus_placebo"] = round(float((pair.CF1_r - pair.placebo_r).mean()), 3) if len(pair) else None
res["PASS_part_A"] = bool(c1.get("n", 0) and c1["mean"] > 0 and c1["ci95"][0] > 0 and len(c1["quarters_3x"]) >= 3
                          and (c1["sum_ex2best_per_yr"] or 0) > 0 and (res["unseen_CF1_minus_placebo"] or 0) > 0)


# ---- implied-vol ratio k = IV / VIX from the real 1%-out asks (for part B)
def bs(S, K, T, v, right):
    if T <= 0 or v <= 0:
        return max(0.0, (S - K) if right == "C" else (K - S))
    d1 = (math.log(S / K) + 0.5 * v * v * T) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
    N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))  # noqa: E731
    return S * N(d1) - K * N(d2) if right == "C" else K * N(-d2) - S * N(-d1)


def implied(S, K, T, price, right):
    lo, hi = 1e-3, 5.0
    if not (bs(S, K, T, lo, right) <= price <= bs(S, K, T, hi, right)):
        return np.nan
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if bs(S, K, T, mid, right) < price else (lo, mid)
    return 0.5 * (lo + hi)


def T_of(d0, d1):                                             # 15:59 -> next session 16:00, calendar time
    return ((pd.Timestamp(f"{d1} 16:00") - pd.Timestamp(f"{d0} 15:59")).total_seconds()) / (365 * 86400)


kk = {"C": [], "P": []}
for r in R.itertuples():
    for right, col in (("C", "call1"), ("P", "put1")):
        a, K = getattr(r, f"{col}_ask", np.nan), getattr(r, f"{col}_K", np.nan)
        if np.isfinite(a) and np.isfinite(K):
            iv = implied(r.spot, K, T_of(r.date, r.next), a, right)
            if np.isfinite(iv):
                kk[right].append(iv / (r.vix_prev / 100))
k_fit = {s: round(float(np.median(v)), 3) if v else None for s, v in kk.items()}
res["k_iv_over_vix_from_asks"] = dict(k_fit, n_call=len(kk["C"]), n_put=len(kk["P"]),
                                      q25_q75={s: [round(float(np.percentile(v, 25)), 3), round(float(np.percentile(v, 75)), 3)] for s, v in kk.items() if v})

# ---- part B: SPY daily 1993-2014, modelled option prices
H = pd.read_csv(YH).sort_values("date").reset_index(drop=True)
V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.sort_values("d")
vd, vc = V.d.values, V.CLOSE.values
H["next"] = H.date.shift(-1); H["close_next"] = H.close.shift(-1)
H["gap"] = (pd.to_datetime(H.next) - pd.to_datetime(H.date)).dt.days
H["vix_prev"] = [vc[np.searchsorted(vd, d) - 1] if np.searchsorted(vd, d) > 0 else np.nan for d in H.date]
B = H[(H.gap >= 3) & (H.vix_prev >= 25) & (H.date >= "1993-02-01") & (H.date <= "2014-12-31")].copy()
brow = []
if all(k_fit.values()):
    for r in B.itertuples():
        side = 1 if r.close - r.open < 0 else -1
        T = T_of(r.date, r.next)
        out = dict(date=r.date, yr=r.date[:4], q=f"{r.date[:4]}Q{(int(r.date[5:7]) - 1) // 3 + 1}", vix_prev=r.vix_prev, side=side,
                   share_ret=side * (r.close_next - r.close) / r.close)
        for name, s_, x in (("CF1", side, 0.01), ("placebo", -side, 0.01), ("call1", 1, 0.01), ("put1", -1, 0.01), ("CF1_atm", side, 0.0)):
            right = "C" if s_ > 0 else "P"; K = round(r.close * (1 + s_ * x))
            ask = bs(r.close, K, T, k_fit[right] * r.vix_prev / 100, right)
            if ask < 0.05:
                out[f"{name}_r"] = np.nan; continue
            pay = max(0.0, s_ * (r.close_next - K))
            out[f"{name}_r"] = (pay - ask - COMM) / ask
        brow.append(out)
BB = pd.DataFrame(brow); BB.to_csv(os.path.join(OUT, "crisis_friday_history_1993_2014_v1.csv"), index=False)
if len(BB):
    res["part_B_1993_2014_modelled"] = {c: stats(BB, c) for c in ("CF1_r", "placebo_r", "call1_r", "put1_r", "CF1_atm_r", "share_ret")}
    ep = {"1997-98": ("1997", "1998"), "1999-2003": ("1999", "2003"), "2007-09": ("2007", "2009"), "2010-14": ("2010", "2014")}
    res["part_B_by_crisis_CF1"] = {k: stats(BB[(BB.yr >= a) & (BB.yr <= b)], "CF1_r") for k, (a, b) in ep.items()}
json.dump(res, open(os.path.join(OUT, "crisis_friday_study_v1.json"), "w"), indent=1, default=str)


def line(k, s):
    return f"  {k:12s} n {s.get('n', 0):3d} mean {s.get('mean', float('nan')):+.2f} med {s.get('median', float('nan')):+.2f} ci {s.get('ci95')} 3x {s.get('n_3x')} q3x {len(s.get('quarters_3x', []))} ex2best {s.get('sum_ex2best_per_yr')} 1%acct {s.get('acct_1pct_total_pct')}% dd {s.get('acct_1pct_maxdd_pct')}% yrs+ {s.get('years_pos')}"


print(json.dumps(res["coverage"]))
for grp in ("unseen", "seen_E_nights", "part_B_1993_2014_modelled"):
    if grp in res:
        print(grp); [print(line(k, s)) for k, s in res[grp].items()]
print("CF1 - placebo (unseen):", res["unseen_CF1_minus_placebo"], "| PASS part A:", res["PASS_part_A"], "| k:", res["k_iv_over_vix_from_asks"])
for k, s in res.get("part_B_by_crisis_CF1", {}).items():
    print(line(k, s))
