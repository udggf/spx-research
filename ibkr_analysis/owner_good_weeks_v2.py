"""v2 (29 Nov 2026): moomoo deals split into round trips (moomoo_trips.split_trips); otherwise identical to v1.
PREREG_2026-11-27_owner-good-weeks_v1.md. Local only. py -3.14 -I -X utf8 owner_good_weeks_v1.py"""
import os, runpy, io, contextlib, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(7)
with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
    G = runpy.run_path(os.path.join(HERE, "guardrails", "weekly_check.py"), run_name="wc")
P = G["P"]; P = P[~P.open_now].copy(); FL = G["FLAGS"]
P["held"] = (P.close_t - P.open_t).dt.total_seconds() / 60; P["opt"] = P.kind.isin(["OPT", "FOP"])
P["week"] = P.open_t.dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
I = pd.DataFrame(dict(rec="IBKR", week=P.week, pnl=P.pnl, spx=P.tk == "SPX", opt=P.opt, h15=P.opt & (P.held >= 15), multi=P.OVERNIGHT,
                      size=P.notional, flagged=~P.clean))
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv")); D["t"] = pd.to_datetime(D.create_time)
D["opt"] = D.code.str.contains(r"\d{6}[CP]\d+", regex=True); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
import sys as _s; _s.path.insert(0, 'D:/0dte/ibkr_analysis'); from moomoo_trips import split_trips; D = split_trips(D)  # v2: one row per round trip
D["cash"] = -D.sgn * D.qty * D.price * np.where(D.opt, 100, 1); D["cost"] = np.where(D.sgn > 0, D.qty * D.price * np.where(D.opt, 100, 1), 0)
g = D.groupby("code").agg(t0=("t", "min"), t1=("t", "max"), pnl=("cash", "sum"), net=("qty", lambda s: (s * D.loc[s.index, "sgn"]).sum()), opt=("opt", "first"), size=("cost", "sum"))
g["held"] = np.where(g.net.abs() < 1e-9, (g.t1 - g.t0).dt.total_seconds() / 60, 1e9)
g["week"] = g.t0.dt.tz_localize("America/New_York").dt.tz_convert("Australia/Brisbane").dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
Mo = pd.DataFrame(dict(rec="moomoo", week=g.week, pnl=g.pnl, spx=g.index.str.contains("SPX"), opt=g.opt, h15=g.opt & (g.held >= 15),
                       multi=g.held >= 1440, size=g["size"], flagged=np.nan))
A = pd.concat([I, Mo], ignore_index=True)


def runs(s):
    out = []; k = 0; st = None
    for w, v in s.items():
        if v > 0:
            k += 1; st = w if k == 1 else st
        else:
            if k:
                out.append((st, k)); k = 0
    if k:
        out.append((st, k))
    return out


def longest(v):
    best = k = 0
    for x in v:
        k = k + 1 if x > 0 else 0; best = max(best, k)
    return best


for rec, X in list(A.groupby("rec")) + [("both", A)]:
    W = X.groupby("week").pnl.sum(); full = pd.date_range(W.index.min(), W.index.max(), freq="W-MON"); W = W.reindex(full)
    act = W.dropna()                                                          # weeks with trading only
    R = sorted(runs(act), key=lambda z: -z[1]); L = R[0][1] if R else 0
    print(f"\n=== {rec}: {len(act)} trading weeks, {int((act > 0).sum())} profitable ({(act > 0).mean() * 100:.0f}%), total ${act.sum():,.0f}")
    for st, k in R[:5]:
        seg = act.loc[st:].iloc[:k]; print(f"  run of {k} profitable weeks from {st:%Y-%m-%d}: ${seg.sum():,.0f} (then next week ${act.loc[st:].iloc[k] if len(act.loc[st:]) > k else float('nan'):,.0f})")
    sh = np.array([longest(rng.permutation(act.values)) for _ in range(10000)]); print(f"  luck (a) weeks shuffled: P(run >= {L}) = {(sh >= L).mean():.3f}")
    cnt = X.groupby("week").size().reindex(act.index).fillna(0).astype(int).values; pv = X.pnl.values; sims = []
    for _ in range(5000):
        p = rng.permutation(pv); c = np.cumsum(np.r_[0, cnt]); sims.append(longest([p[c[i]:c[i + 1]].sum() for i in range(len(cnt))]))
    print(f"  luck (b) trades re-dealt into weeks: P(run >= {L}) = {(np.array(sims) >= L).mean():.3f}")
    good = set()
    for st, k in R:
        if k >= 3:
            good |= set(act.loc[st:].iloc[:k].index)
    X = X.assign(good=X.week.isin(good))
    def desc(q):
        nw = q.week.nunique(); w = q[q.pnl > 0]; l = q[q.pnl < 0]
        return dict(weeks=nw, pos_per_week=round(len(q) / max(nw, 1), 1), pnl_per_week=round(q.pnl.sum() / max(nw, 1)), spx=round(q.spx.mean() * 100), opt_h15=round(q[q.opt].h15.mean() * 100),
                    past_day=round(q.multi.mean() * 100), median_size=round(q["size"].median()), flagged=round(q.flagged.astype(float).mean() * 100) if q.flagged.notna().any() else None,
                    win=round((q.pnl > 0).mean() * 100), avg_win=round(w.pnl.mean()) if len(w) else 0, avg_loss=round(l.pnl.mean()) if len(l) else 0)
    print("  in runs of >= 3 good weeks:", desc(X[X.good])); print("  all other weeks:          ", desc(X[~X.good]))

# giveback weeks right after the two big moomoo runs
M_ = A[A.rec == "moomoo"]; Wm = M_.groupby("week").pnl.sum()
for st, k in (("2025-06-23", 8), ("2025-09-01", 5)):
    ws = list(Wm.loc[st:].index[:k + 1]); run, nxt = ws[:k], ws[k]
    r = M_[M_.week.isin(run)]; n = M_[M_.week == nxt]
    print(f"\nrun from {st}: {len(r)} positions over {k} weeks (${r.pnl.sum():,.0f}), median size ${r['size'].median():,.0f}, max size ${r['size'].max():,.0f}")
    print(f"  next week {nxt:%Y-%m-%d}: {len(n)} positions, ${n.pnl.sum():,.0f}, median size ${n['size'].median():,.0f}, max ${n['size'].max():,.0f}, "
          f"held >= 15 min {int(n.h15.sum())}, past the day {int(n.multi.sum())}; worst 3 = ${n.pnl.nsmallest(3).sum():,.0f}")
