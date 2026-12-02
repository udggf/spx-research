"""Cycle 32 (design: CYCLE_LOG_0dte_v1.md, "Cycle 32 design"; committed to git BEFORE the first run). Pure market data, train2, no cost.
Cycle 31 found that 1-15 minute indicator leads do not carry over. This asks the same question at the scale where something has already held
(the dip-buy signal): DO END-OF-DAY LEADS PERSIST? SPY daily bars, 29 Jan 1993 - Nov 2026, with the VIX close.
34 end-of-day events, each known at the close of day D (the outcome is the move from D's close to the next session's close, in % of price):
  pairs (low / high version): rsi2 (<10 / >90), rsi2sum (2-day sum <35 / >165), bb (close outside the 20-day, 2-sd band), streak3 (3 closes down / up),
    big (day move beyond 1.5 x the prior 20-day sd), gap (open 0.5% below / above the prior close), clv (close in the bottom / top 20% of the range),
    vixchg (VIX close up / down 10%), ext20 (lowest / highest close of 20 days), ma20x (close crosses below / above its 20-day mean),
    pull (below the 5-day mean while above the 200-day mean / above the 5-day while below the 200-day), range7 (narrowest / widest range of 7 days),
    bar (inside day / outside day)
  singles: dow0..dow4 (weekday of D), eom (last two sessions of the month), tom (the next session is one of the first three of a month),
    opex (the next session is in the week of the third Friday)
Two sets of cells: U = each event alone (34 cells, >= 40 events); C = event x VIX range (under 16 / 16-22 / over 22) x close above / below its
200-day mean (204 cells, >= 20 events).
Walk-forward, month by month: with ONLY the 60 months before month M, a cell is a lead if it has enough events and |t| >= 1.5; its direction is
the sign of that t. Month M is then traded with those leads. Nothing is fitted on M.
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle32_eod_lead_persistence_v1.py        (C32_SMOKE=<seed>: outcomes shuffled across days)"""
import json, os
import numpy as np, pandas as pd

H = os.path.expanduser("~"); rng = np.random.default_rng(20261202); SMOKE = os.environ.get("C32_SMOKE"); WIN, THR, ND, PAYS, GOAL = 60, 1.5, int(os.environ.get("C32_ND", 500)), 0.20, 0.35; HERE = os.path.dirname(os.path.abspath(__file__))
a = pd.read_csv(f"{H}/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(f"{H}/fwdD/data/SPY_daily_current.csv")
for x in (a, b): x["date"] = x.date.astype(str).str[:10]
D = pd.concat([a[a.date < "2015-01-01"], b[b.date >= "2015-01-01"]], ignore_index=True).drop_duplicates("date").sort_values("date").reset_index(drop=True)
dv = pd.read_csv(f"{H}/fwdD/data/SPY_div_current.csv"); div = D.date.map(dict(zip(dv.ex_date.astype(str).str[:10], dv.amount))).fillna(0).to_numpy(float)   # dividends exist from 2015 only
vx = pd.read_csv(f"{H}/mm/oos/VIX_yahoo_daily.csv"); vix = D.date.map(dict(zip(vx.date.astype(str).str[:10], vx.close))).to_numpy(float)
o, h, l, c = (D[x].to_numpy(float) for x in ("open", "high", "low", "close")); n = len(D); S = pd.Series
sh = lambda x, m: S(x).shift(m).to_numpy()                                      # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731
ret = (c + div) / sh(c, 1) - 1                                                  # day D's own move, dividend added back on its ex-date
y = sh(ret, -1) * 100; y_on = ((sh(o, -1) + sh(div, -1)) / c - 1) * 100; y_day = (sh(c, -1) / sh(o, -1) - 1) * 100     # next session: close-to-close, overnight, day session (% of price)
dg = np.diff(c, prepend=c[0]); up = S(np.maximum(dg, 0)).ewm(alpha=0.5, adjust=False).mean().to_numpy(); dn = S(np.maximum(-dg, 0)).ewm(alpha=0.5, adjust=False).mean().to_numpy()
rsi2 = 100 * up / (up + dn + 1e-12); ma5, ma20, ma200 = (S(c).rolling(w).mean().to_numpy() for w in (5, 20, 200)); sd20 = S(c).rolling(20).std(ddof=0).to_numpy()
rsd = S(ret).rolling(20).std().shift(1).to_numpy(); rg = h - l; clv = (c - l) / np.maximum(rg, 1e-9); vch = vix / sh(vix, 1) - 1; dt = pd.to_datetime(D.date)
ym = dt.dt.year * 12 + dt.dt.month; rem = D.groupby(ym.to_numpy()).cumcount(ascending=False).to_numpy(); pos = D.groupby(ym.to_numpy()).cumcount().to_numpy()
xd = dt.shift(-1); fri3 = 1 + (4 - (xd - pd.to_timedelta(xd.dt.day - 1, unit="D")).dt.weekday) % 7 + 14       # the third Friday of the NEXT session's month (day of month)
EV = dict(
    rsi2_lo=rsi2 < 10, rsi2_hi=rsi2 > 90, rsi2sum_lo=rsi2 + sh(rsi2, 1) < 35, rsi2sum_hi=rsi2 + sh(rsi2, 1) > 165,
    bb_lo=c < ma20 - 2 * sd20, bb_hi=c > ma20 + 2 * sd20,
    streak3_dn=(ret < 0) & (sh(ret, 1) < 0) & (sh(ret, 2) < 0), streak3_up=(ret > 0) & (sh(ret, 1) > 0) & (sh(ret, 2) > 0),
    big_dn=ret <= -1.5 * rsd, big_up=ret >= 1.5 * rsd, gap_dn=(o + div) / sh(c, 1) - 1 <= -0.005, gap_up=(o + div) / sh(c, 1) - 1 >= 0.005,                 # review fix 3: the dividend is not a gap
    clv_lo=(rg > 0) & (clv <= 0.2), clv_hi=(rg > 0) & (clv >= 0.8), vix_up=vch >= 0.10, vix_dn=vch <= -0.10,
    ext20_lo=c <= S(c).rolling(20).min().to_numpy(), ext20_hi=c >= S(c).rolling(20).max().to_numpy(),
    ma20x_dn=(c < ma20) & (sh(c, 1) >= sh(ma20, 1)), ma20x_up=(c > ma20) & (sh(c, 1) <= sh(ma20, 1)),
    pull_dip=(c < ma5) & (c > ma200), pull_rally=(c > ma5) & (c < ma200),
    range7_nr=rg <= S(rg).rolling(7).min().to_numpy(), range7_wr=rg >= S(rg).rolling(7).max().to_numpy(),
    bar_inside=(h < sh(h, 1)) & (l > sh(l, 1)), bar_outside=(h > sh(h, 1)) & (l < sh(l, 1)),
    eom=rem <= 1, tom=(rem == 0) | (pos <= 1), opex=((xd.dt.day >= fri3 - 4) & (xd.dt.day <= fri3)).to_numpy(),
    **{f"dow{w}": (dt.dt.weekday == w).to_numpy() for w in range(5)})
NAMES = sorted(EV); EV = {k_: BL(v) for k_, v in EV.items()}
last_full = D.date.str[:7] < D.date.iloc[-1][:7]                                # the file's last month is incomplete: month-end flags are unknown there
# review fix 2: before 2015 the file has no dividends; ex-dates were the third Fridays of Mar / Jun / Sep / Dec. Those days and the day before are left out.
ex_old = ((D.date < "2015-01-01") & dt.dt.month.isin([3, 6, 9, 12]) & (dt.dt.weekday == 4) & (dt.dt.day >= 15) & (dt.dt.day <= 21)).to_numpy(); bad_div = ex_old | BL(sh(ex_old, -1))
ok = np.isfinite(y) & np.isfinite(vix) & np.isfinite(ma200) & np.isfinite(rsd) & last_full.to_numpy() & ~bad_div
vb = np.digitize(np.nan_to_num(vix, nan=0), [16, 22]); tr = (c > ma200).astype(int); mi = (dt.dt.year * 12 + dt.dt.month - 1).to_numpy()
if SMOKE:                                                                       # null runs: "<seed>" shuffles outcomes across all days; "yr<seed>" only among days of the same year, VIX range and trend
    sr = np.random.default_rng(int(SMOKE.lstrip("yr"))); ix = np.flatnonzero(ok); pm = ix.copy()
    grp = (dt.dt.year.to_numpy() * 10 + vb * 2 + tr)[ix] if SMOKE.startswith("yr") else np.zeros(len(ix), int)
    for g_ in np.unique(grp):
        w_ = np.flatnonzero(grp == g_); pm[w_] = ix[w_][sr.permutation(len(w_))]
    y[ix], y_on[ix], y_day[ix] = y[pm], y_on[pm], y_day[pm]
MU = float(np.nanmean(y[ok & (mi - mi[ok].min() >= WIN)]))                      # review fix 4: the drift over the traded months only
rows = [pd.DataFrame(dict(di=np.flatnonzero(EV[nm] & ok), ev=ei)) for ei, nm in enumerate(NAMES)]
E = pd.concat(rows, ignore_index=True); E["y"] = y[E.di]; E["yd"] = E.y - MU; E["on"] = y_on[E.di]; E["dy"] = y_day[E.di]
E["cellU"] = E.ev; E["cellC"] = E.ev * 6 + vb[E.di] * 2 + tr[E.di]; E["m"] = mi[E.di] - mi[ok].min(); NM = int(E.m.max()) + 1
print(f"days {n} ({D.date.iloc[0]} .. {D.date.iloc[-1]}), usable {int(ok.sum())}, events {len(E):,}, mean next-day move {MU:+.3f}%, months {NM}", flush=True)
print("events per type:", E.groupby("ev").size().rename(index=dict(enumerate(NAMES))).to_dict(), flush=True)


def ct(sd, nd):
    """mean and day-clustered t from per-day sums and counts"""
    sd, nd = np.asarray(sd, float), np.asarray(nd, float); m = sd.sum() / max(nd.sum(), 1); return float(m), float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12)))


def per(X, col):
    """[trades, mean %, t] of one-row-per-day pnl, overall and by period"""
    f = lambda q: [int(len(q)), round(float(q.mean()), 3), round(float(q.mean() / (q.std(ddof=1) / np.sqrt(len(q)))), 2)] if len(q) > 2 else [int(len(q)), None, None]   # noqa: E731
    yr = D.date.str[:4].to_numpy()[X.di.to_numpy()]
    return dict(all=f(X[col]), y1998_2009=f(X[col][yr <= "2009"]), y2010_2019=f(X[col][(yr >= "2010") & (yr <= "2019")]), y2020_2026=f(X[col][yr >= "2020"]))


def run(col, NC, MIN_N, ycol="y"):
    cell = E[col].to_numpy(); Dy = E.assign(cell=cell).groupby(["cell", "di", "m"], as_index=False).agg(s=(ycol, "sum"), n=(ycol, "size")); Dy["s2"], Dy["sn"], Dy["n2"] = Dy.s ** 2, Dy.s * Dy.n, Dy.n ** 2
    Z = lambda c_: Dy.pivot_table(index="m", columns="cell", values=c_, aggfunc="sum").reindex(index=range(NM), columns=range(NC)).fillna(0).to_numpy()   # noqa: E731
    cs = lambda Y: np.vstack([np.zeros((1, NC)), np.cumsum(Y, axis=0)])                                                                                     # noqa: E731
    A, N = Z("s"), Z("n"); cA, cN, c1, c2, c3 = (cs(Y) for Y in (A, N, Z("s2"), Z("sn"), Z("n2")))
    BUCK = [-np.inf, -2, -1, 1, 2, np.inf]; curve = np.zeros((5, 2)); pairs = []; ctl = np.zeros((ND, 2)); L = []; nlead = []; book = {thr: [] for thr in (1.0, 1.5, 2.0)}
    for i in range(WIN, NM):                                                    # trailing sums cover months i-WIN .. i-1 only
        a_, nn, q1, q2, q3 = (Y[i] - Y[i - WIN] for Y in (cA, cN, c1, c2, c3)); mu = a_ / np.maximum(nn, 1); q = q1 - 2 * mu * q2 + mu * mu * q3
        t = np.where(q > 0, a_ / np.sqrt(np.maximum(q, 1e-12)), 0.0); elig = nn >= MIN_N; sg = np.sign(t); bk = np.digitize(t, BUCK[1:-1])
        for j in range(5):
            w = elig & (bk == j); curve[j] += [A[i][w].sum(), N[i][w].sum()]
        w = elig & (N[i] >= 3); pairs.append(pd.DataFrame(dict(t=t[w], nx=A[i][w] / N[i][w])))
        Dm = Dy[Dy.m == i]
        for thr in book:
            lead = elig & (np.abs(t) >= thr); x = Dm[lead[Dm.cell.to_numpy()]]
            book[thr].append(pd.DataFrame(dict(di=x.di.to_numpy(), s=x.s.to_numpy() * sg[x.cell.to_numpy()], n=x.n.to_numpy())))
        lead = elig & (np.abs(t) >= THR); nlead.append(int(lead.sum())); ids = np.flatnonzero(elig)
        if lead.sum() and len(ids):
            for r in range(ND):                                                 # control: as many eligible cells, picked at random, traded by their own trailing sign
                pick = rng.choice(ids, size=int(lead.sum()), replace=False); ctl[r] += [(A[i][pick] * sg[pick]).sum(), N[i][pick].sum()]
        mk = (E.m.to_numpy() == i) & lead[cell]; x = E[mk]; g = sg[cell[mk]]
        L.append(pd.DataFrame(dict(di=x.di.to_numpy(), ev=x.ev.to_numpy(), d=g.astype(int), pnl=x[ycol].to_numpy() * g, on=x.on.to_numpy() * g, dy=x.dy.to_numpy() * g)))
    res = dict(lead_cells_a_month=[int(np.min(nlead)), int(np.median(nlead)), int(np.max(nlead))])
    for thr, parts in book.items():
        g = pd.concat(parts).groupby("di").sum(); mean, tt = ct(g.s, g.n); yr_ = D.date.str[:4].to_numpy()[g.index.to_numpy()]                # review fix 1: the lead book by period, [mean %, t]
        by = {lab: [round(v_, 3) for v_ in ct(g.s[mk_], g.n[mk_])] for lab, mk_ in (("1998-2009", yr_ <= "2009"), ("2010-2019", (yr_ >= "2010") & (yr_ <= "2019")), ("2020-2026", yr_ >= "2020"))}
        res[f"lead book |t|>={thr}, every event"] = dict(events=int(g.n.sum()), mean_pct=round(mean, 3), day_clustered_t=round(tt, 2), by_period=by, raw=[mean, tt])
    cm = ctl[:, 0] / np.maximum(ctl[:, 1], 1); res["control random eligible cells"] = dict(mean_pct=round(float(cm.mean()), 3), pct95=round(float(np.percentile(cm, 95)), 3), raw95=float(np.percentile(cm, 95)))
    res["persistence curve: next-month % by trailing t"] = {f"t {BUCK[j]} .. {BUCK[j + 1]}": [int(curve[j][1]), round(float(curve[j][0] / max(curve[j][1], 1)), 3)] for j in range(5)}
    P = pd.concat(pairs); res["rank correlation trailing t vs next-month mean"] = [int(len(P)), round(float(P.t.rank().corr(P.nx.rank())), 3)]
    L = pd.concat(L).sort_values("di", kind="stable").reset_index(drop=True); res["long_share_of_lead_events_pct"] = round(float((L.d > 0).mean() * 100), 0)
    res["lead events by type [n, mean %, long share %]"] = {NAMES[e]: [int(len(q)), round(float(q.pnl.mean()), 3), round(float((q.d > 0).mean() * 100), 0)] for e, q in L.groupby("ev")}
    res["lead book split: overnight / day session mean %"] = [round(float(L.on.mean()), 3), round(float(L.dy.mean()), 3)]
    G = L.groupby("di").d.sum().rename("net").reset_index(); G["dir"] = np.sign(G.net); G = G[G.dir != 0].copy(); G["pnl"] = G.dir * (y[G.di] - (MU if ycol == "yd" else 0))
    if ycol == "y" and not SMOKE: G.assign(date=D.date.to_numpy()[G.di.to_numpy()]).to_csv(os.path.join(HERE, f"cycle32_lead_days_{col}.csv"), index=False)      # for stage 2
    res["tradeable: one trade a day in the leads' net direction"] = dict(per_year=round(len(G) / ((NM - WIN) / 12), 1), long_share_pct=round(float((G.dir > 0).mean() * 100), 0), **per(G, "pnl"))
    res["stack: net of at least 3 leads one way"] = per(G[np.abs(G.net) >= 3], "pnl")
    lb = res["lead book |t|>=1.5, every event"]; tr_ = res["tradeable: one trade a day in the leads' net direction"]["all"]
    res["verdict_persist"] = "PERSIST" if lb["raw"][0] > 0 and lb["raw"][1] >= 2.5 and lb["raw"][0] > res["control random eligible cells"]["raw95"] else "NO PERSISTENCE"
    res["verdict_money"] = "n/a" if tr_[1] is None else ("GOAL" if tr_[1] >= GOAL and tr_[2] >= 3 else "PAYS" if tr_[1] >= PAYS and tr_[2] >= 2 else "UNDER THE BAR")
    return res


OUT = dict(setup=dict(window_months=WIN, lead_t=THR, days=int(ok.sum()), events=int(len(E)), event_types=NAMES, mean_next_day_pct=MU, bars=dict(pays_pct=PAYS, goal_pct=GOAL)))
for col, NC, mn, lab in (("cellU", len(NAMES), 40, "U: each event alone"), ("cellC", len(NAMES) * 6, 20, "C: event x VIX range x 200-day trend")):
    r = run(col, NC, mn); dr = run(col, NC, mn, "yd"); lbd = dr["lead book |t|>=1.5, every event"]
    r[f"drift removed (every outcome minus the all-day mean of {MU:+.3f}%; leads re-chosen on it)"] = {q: dr[q] for q in dr if q.startswith(("lead book", "tradeable", "long_share", "stack"))}
    if r["verdict_persist"] == "PERSIST" and not (lbd["raw"][0] > 0 and lbd["raw"][1] >= 2): r["verdict_persist"] = "NO PERSISTENCE (the lead is market drift)"
    OUT[lab] = r; print("\n== " + lab, flush=True)
    for kx, vv in r.items(): print(kx, vv, flush=True)
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"cycle32_smoke_{SMOKE}.json" if SMOKE else "cycle32_results_v1.json"), "w"), indent=1)
