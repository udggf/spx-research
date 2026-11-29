"""Z12 reading: Z6 calls on 4 fear mornings and the Z4b / F4 straddle on 15 Fed days of 2024-25, from the pulled quotes
(PREREG_2026-11-26_zdte-search_v1.md, section Z12). train2:
  ~/mm/venv/bin/python -I zdte_z12_read_v1.py <z12_plan.json> <pull dir>"""
import json, os, sys
import numpy as np, pandas as pd

PLAN, DIR = sys.argv[1:3]; CO = 0.007; TOL = 2; NY = "America/New_York"
LOG = open(os.path.join(DIR, "z12_read.log"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def plus(hm, k):
    h, m = map(int, hm.split(":")); m += k; return f"{h + m // 60:02d}:{m % 60:02d}"


def load(day):
    q = pd.read_parquet(os.path.join(DIR, f"{day}.parquet")); q["hm"] = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert(NY).dt.strftime("%H:%M")
    q["right"] = q.symbol.str[12]; q["K"] = q.symbol.str[13:21].astype(int) / 1000
    ok = q.bid_px_00.notna() & q.ask_px_00.notna() & (q.ask_px_00 > 0) & (q.bid_px_00 >= 0) & (q.bid_px_00 <= q.ask_px_00)
    return q[ok].drop_duplicates(["hm", "right", "K"]).set_index(["hm", "right", "K"])[["bid_px_00", "ask_px_00"]].sort_index()


def quote(Q, hm0, right, K):
    for k in range(TOL + 1):
        try:
            b, a = Q.loc[(plus(hm0, k), right, K)].values
            return float(b), float(a)
        except KeyError:
            continue
    return None


def parity(Q, hm):
    try:
        c = Q.loc[(hm, "C")]; p = Q.loc[(hm, "P")]
    except KeyError:
        return None
    j = c.index.intersection(p.index)
    if not len(j):
        return None
    cm = (c.loc[j].bid_px_00 + c.loc[j].ask_px_00) / 2; pm = (p.loc[j].bid_px_00 + p.loc[j].ask_px_00) / 2
    k0 = (cm - pm).abs().idxmin(); return float(k0 + cm[k0] - pm[k0])


plan = json.load(open(PLAN)); FEAR, FED = [], []
for it in plan:
    day = it["day"]; Q = load(day)
    if it["kind"] == "fear":
        S = parity(Q, "09:35"); K = float(round(S)) if S else None; e = quote(Q, "09:36", "C", K) if S else None
        if e is None:
            P("fear", day, f"no valid entry quote 09:36-09:38 for the {K} call (crossed or missing): no trade, counted as dropped"); continue
        row = dict(day=day, S=round(S, 2), K=K, paid=e[1], spread_pct=round(100 * (e[1] - e[0]) / ((e[0] + e[1]) / 2), 1))
        for nm, t in (("1200", "12:00"), ("1555", "15:55")):
            x = quote(Q, t, "C", K); bid = x[0] if x else 0.0; row[f"bid_{nm}"] = bid; row[f"r_{nm}"] = round(100 * (bid - e[1] - 2 * CO) / e[1], 1); row[f"missing_{nm}"] = x is None
        S1 = parity(Q, "15:55"); row["spy_bp"] = round(1e4 * (S1 / S - 1), 0) if S1 else None; FEAR.append(row); P("fear", row)
    else:
        S = parity(Q, "14:35"); K = float(round(S)); c0, p0 = quote(Q, "14:36", "C", K), quote(Q, "14:36", "P", K)
        if c0 is None or p0 is None:
            P("fed", day, "no entry quote"); continue
        paid = c0[1] + p0[1]; row = dict(day=day, S=round(S, 2), K=K, paid=round(paid, 2))
        for mk in ("15:00", "15:30", "15:55"):
            c1, p1 = quote(Q, mk, "C", K), quote(Q, mk, "P", K); got = (c1[0] if c1 else 0.0) + (p1[0] if p1 else 0.0)
            row[f"r_{mk}"] = round(100 * (got - paid - 4 * CO) / paid, 1); row[f"missing_{mk}"] = (c1 is None) or (p1 is None)
            mid0 = (c0[0] + c0[1] + p0[0] + p0[1]) / 2
            row[f"mid_{mk}"] = round(100 * (((c1[0] + c1[1]) if c1 else 0) / 2 + ((p1[0] + p1[1]) if p1 else 0) / 2 - mid0) / mid0, 1)
        S1 = parity(Q, "15:55"); row["spy_move_bp"] = round(1e4 * abs(S1 / S - 1), 0) if S1 else None; FED.append(row); P("fed", row)
F = pd.DataFrame(FEAR); D = pd.DataFrame(FED)
F.to_csv(os.path.join(DIR, "z12_fear.csv"), index=False); D.to_csv(os.path.join(DIR, "z12_fed.csv"), index=False)
P(f"\nFEAR MORNINGS (Z6 rule): n {len(F)}, mean {F.r_1555.mean():+.1f}% (12:00 exit {F.r_1200.mean():+.1f}%), winners {int((F.r_1555 > 0).sum())}; "
  f"downgrade to OBSERVATION: {bool(F.r_1555.mean() < 0)}")
prior = [-30.7, -100.2, 381.1]                                                    # 2026-11-23 (recorder), 2026-03-30, 2026-03-31 (Z6c)
P(f"all real-quote Z6 trades so far: the 15 of 2016-23 (mean +63.9%) + 2026-03-30/31 + 2026-11-23 + these {len(F)}")
CHAIN8 = [-41.0, -42.5, -0.5, 27.3, 48.2, 6.0, -36.4]                             # Z4b, 15:55 exit (one of the 8 days had no 15:55 quote)
x = np.r_[D["r_15:55"].values, CHAIN8]
P(f"\nFED DAYS 2024-25 (F4 rule): n {len(D)}, mean {D['r_15:55'].mean():+.1f}% (median {D['r_15:55'].median():+.1f}%, mid {D['mid_15:55'].mean():+.1f}%), winners {int((D['r_15:55'] > 0).sum())}; "
  f"15:00 {D['r_15:00'].mean():+.1f}%, 15:30 {D['r_15:30'].mean():+.1f}%; SPY move 14:35->15:55 {D.spy_move_bp.mean():.0f} bp; straddle ${100 * D.paid.mean():.0f}")
lead = bool(x.mean() > 0 and (x > 0).mean() > 0.5)
P(f"23 unread Fed days together (these {len(D)} + 7 of the chain year with a 15:55 quote): mean {x.mean():+.1f}%, winners {int((x > 0).sum())} of {len(x)} -> LEAD: {lead}")
json.dump(dict(fear=FEAR, fed=FED, fear_mean=float(F.r_1555.mean()), fed_mean=float(D["r_15:55"].mean()), fed23_mean=float(x.mean()), fed23_win=int((x > 0).sum()), fed23_n=int(len(x)), fed_lead=lead),
          open(os.path.join(DIR, "z12_result.json"), "w"), indent=1, default=str)
P("done")
