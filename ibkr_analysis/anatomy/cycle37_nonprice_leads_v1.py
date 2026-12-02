"""Cycle 37 (design: CYCLE_LOG_0dte_v1.md, "Cycle 37 design"; committed to git BEFORE the first run). Pure market data, train2, free.
Every lead tested so far was built from the price bars of the thing traded. This asks: do end-of-day leads built from OTHER inputs persist for
SPY's next day, and do they fall on different days from the dip-buy signal?
Inputs (free Yahoo daily, each known by the US close of day D; the VIX family prints at 16:15, stated as a caveat):
  big-move events (the day's move at least 1.5 x its own prior 60-day sd, up / down):  TLT (long bonds), GLD, UUP (dollar), 10-year yield,
     DAX, FTSE, Nikkei (their own day D, closed before the US close), and three moves measured against SPY (the part of the day's move not
     explained by SPY's, rolling 60-day beta from prior days only): HYG (credit), IWM (small caps), RSP (equal weight)
  level events (top / bottom tenth of its own last 250 days):  VIX, VVIX, VIX9D / VIX, VIX / VIX3M
Outcome: SPY's move from D's close to the next close, dividends included, in %; also the overnight and day-session parts.
Cells: each event alone (28 cells, at least 40 events in the 60 months before). Walk-forward and guards exactly as cycle 32 (its reviewed
functions are reused unchanged): 60 months back, |t| >= 1.5, direction = the sign, random-cell control, drift-removed second pass.
Steps (train2, ~/mm/conf_v1/c37):  fetch (free Yahoo download -> data/)   run   (C37_SMOKE=<seed> shuffles outcomes across all days;
  C37_SMOKE=yr<seed> only among days of the same year, VIX range and trend)"""
import json, os, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(HERE, "data"); rng = np.random.default_rng(20261202)
SMOKE = os.environ.get("C37_SMOKE"); WIN, THR, ND, PAYS, GOAL = 60, 1.5, int(os.environ.get("C37_ND", 500)), 0.20, 0.35; START, END = "2000-01-01", "2026-11-25"
sys.path.insert(0, f"{H}/fwdV"); sys.path.insert(0, f"{H}/fwdD")
TK = dict(SPY="SPY", VIX="%5EVIX", VIX9D="%5EVIX9D", VIX3M="%5EVIX3M", VVIX="%5EVVIX", TNX="%5ETNX", DAX="%5EGDAXI", FTSE="%5EFTSE", NIK="%5EN225",
          TLT="TLT", GLD="GLD", UUP="UUP", HYG="HYG", IWM="IWM", RSP="RSP")
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731


def fetch():
    import fwd_dipbuy_tracker_v1 as fd
    os.makedirs(DD, exist_ok=True)
    for nm, sym in TK.items():
        y_, divs = fd.yahoo_daily(sym, START); y_.to_csv(os.path.join(DD, f"{nm}_daily.csv"), index=False)
        pd.DataFrame(divs, columns=["ex_date", "amount"]).to_csv(os.path.join(DD, f"{nm}_div.csv"), index=False); print(nm, len(y_), y_.date.iloc[0], y_.date.iloc[-1], "dividends", len(divs), flush=True)


if len(sys.argv) > 1 and sys.argv[1] == "fetch": fetch(); sys.exit(0)
if len(sys.argv) < 2 or sys.argv[1] != "run": sys.exit(__doc__)
import fwd_v20_tracker_v1 as trk  # noqa: E402


def load(nm):
    x = pd.read_csv(os.path.join(DD, f"{nm}_daily.csv")); x["date"] = x.date.astype(str).str[:10]; return x[x.date <= END].drop_duplicates("date").reset_index(drop=True)


def tot_ret(nm):
    """daily total-return move (%), by the name's own calendar"""
    px = load(nm); dv = pd.read_csv(os.path.join(DD, f"{nm}_div.csv"))
    if nm == "NIK":                                                             # review fix: the download labels each Tokyo session one day early (New York time);
        px["date"] = (pd.to_datetime(px.date) + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")     # without this the event would use the NEXT Tokyo session
    m = dict(zip(dv.ex_date.astype(str).str[:10], dv.amount)); d = px.date.map(m).fillna(0).to_numpy(float)
    c_ = px.close.to_numpy(float); return S(((c_ + d) / sh(c_, 1) - 1) * 100, index=px.date.values)


D = load("SPY"); dvs = pd.read_csv(os.path.join(DD, "SPY_div.csv")); lv = lambda nm: load(nm).set_index("date").close.reindex(D.date.values).to_numpy(float)   # noqa: E731
vix = lv("VIX"); G = trk.signals(D, dvs, vix); ac = G["ac"]; c = D.close.to_numpy(float); o = D.open.to_numpy(float); f_ = ac / c; n = len(D); dt = pd.to_datetime(D.date)
rs = (ac / sh(ac, 1) - 1) * 100; y = sh(rs, -1); y_on = (sh(o * f_, -1) / ac - 1) * 100; y_day = y - y_on; y, y_on, y_day = y.copy(), y_on.copy(), y_day.copy()                    # SPY: next close-to-close, overnight, day session (%)
DIP = BL(G["A"]) | BL(G["B"]) | BL(G["C"]); ma200 = S(ac).rolling(200).mean().to_numpy(); mv = lambda nm: tot_ret(nm).reindex(D.date.values).to_numpy(float)   # noqa: E731


def big(x):
    sd = S(x).rolling(60, min_periods=40).std().shift(1).to_numpy(); return x >= 1.5 * sd, x <= -1.5 * sd


def tenth(x):
    r = S(x).rolling(250, min_periods=200).rank(pct=True).to_numpy(); return r >= 0.9, r <= 0.1


def against_spy(x):
    """the part of the day's move not explained by SPY's: beta from the prior 60 days only"""
    b = (S(x).rolling(60, min_periods=40).cov(S(rs)) / S(rs).rolling(60, min_periods=40).var()).shift(1).to_numpy(); return x - b * rs


EV = {}
for nm in ("TLT", "GLD", "UUP", "DAX", "FTSE", "NIK"): EV[nm + "_up"], EV[nm + "_dn"] = big(mv(nm))
t10 = lv("TNX"); EV["yield_up"], EV["yield_dn"] = big(t10 - sh(t10, 1))
for nm in ("HYG", "IWM", "RSP"): EV[nm + "_vs_spy_up"], EV[nm + "_vs_spy_dn"] = big(against_spy(mv(nm)))
EV["vix_high"], EV["vix_low"] = tenth(vix); EV["vvix_high"], EV["vvix_low"] = tenth(lv("VVIX"))
EV["vix9d_over_vix_high"], EV["vix9d_over_vix_low"] = tenth(lv("VIX9D") / vix); EV["vix_over_vix3m_high"], EV["vix_over_vix3m_low"] = tenth(vix / lv("VIX3M"))
NAMES = sorted(EV); EV = {k_: BL(v) for k_, v in EV.items()}
ok = np.isfinite(y) & np.isfinite(vix) & np.isfinite(ma200) & (D.date.values >= "2003-01-01")
vb = np.digitize(np.nan_to_num(vix, nan=0), [16, 22]); tr = (ac > ma200).astype(int); mi = (dt.dt.year * 12 + dt.dt.month - 1).to_numpy()
if SMOKE:
    sr = np.random.default_rng(int(SMOKE.lstrip("yr"))); ix = np.flatnonzero(ok); pm = ix.copy()
    grp = (dt.dt.year.to_numpy() * 10 + vb * 2 + tr)[ix] if SMOKE.startswith("yr") else np.zeros(len(ix), int)
    for g_ in np.unique(grp):
        w_ = np.flatnonzero(grp == g_); pm[w_] = ix[w_][sr.permutation(len(w_))]
    y[ix], y_on[ix], y_day[ix] = y[pm], y_on[pm], y_day[pm]
MU = float(np.nanmean(y[ok & (mi - mi[ok].min() >= WIN)]))
rows = [pd.DataFrame(dict(di=np.flatnonzero(EV[nm] & ok), ev=ei)) for ei, nm in enumerate(NAMES)]
E = pd.concat(rows, ignore_index=True); E["y"] = y[E.di]; E["yd"] = E.y - MU; E["on"] = y_on[E.di]; E["dy"] = y_day[E.di]; E["cellU"] = E.ev; E["m"] = mi[E.di] - mi[ok].min(); NM = int(E.m.max()) + 1
print(f"days {n} ({D.date.iloc[0]} .. {D.date.iloc[-1]}), usable {int(ok.sum())}, events {len(E):,}, mean next-day move {MU:+.3f}%, months {NM}, dip-buy signal days {int((DIP & ok).sum())}", flush=True)
print("events per type:", E.groupby("ev").size().rename(index=dict(enumerate(NAMES))).to_dict(), flush=True)
print("first event date per type:", {NAMES[e]: D.date.values[q.min()] for e, q in E.groupby("ev").di}, flush=True)


def ct(sd, nd):
    """mean and day-clustered t from per-day sums and counts"""
    sd, nd = np.asarray(sd, float), np.asarray(nd, float); m = sd.sum() / max(nd.sum(), 1); return float(m), float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12)))


def per(X, col):
    """[trades, mean %, t] of one-row-per-day pnl, overall and by period"""
    f = lambda q: [int(len(q)), round(float(q.mean()), 3), round(float(q.mean() / (q.std(ddof=1) / np.sqrt(len(q)))), 2)] if len(q) > 2 else [int(len(q)), None, None]   # noqa: E731
    yr = D.date.str[:4].to_numpy()[X.di.to_numpy()]
    return dict(all=f(X[col]), y2008_2014=f(X[col][yr <= "2014"]), y2015_2019=f(X[col][(yr >= "2015") & (yr <= "2019")]), y2020_2026=f(X[col][yr >= "2020"]))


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
        by = {lab: [round(v_, 3) for v_ in ct(g.s[mk_], g.n[mk_])] for lab, mk_ in (("2008-2014", yr_ <= "2014"), ("2015-2019", (yr_ >= "2015") & (yr_ <= "2019")), ("2020-2026", yr_ >= "2020"))}
        res[f"lead book |t|>={thr}, every event"] = dict(events=int(g.n.sum()), mean_pct=round(mean, 3), day_clustered_t=round(tt, 2), by_period=by, raw=[mean, tt])
    cm = ctl[:, 0] / np.maximum(ctl[:, 1], 1); res["control random eligible cells"] = dict(mean_pct=round(float(cm.mean()), 3), pct95=round(float(np.percentile(cm, 95)), 3), raw95=float(np.percentile(cm, 95)))
    res["persistence curve: next-month % by trailing t"] = {f"t {BUCK[j]} .. {BUCK[j + 1]}": [int(curve[j][1]), round(float(curve[j][0] / max(curve[j][1], 1)), 3)] for j in range(5)}
    P = pd.concat(pairs); res["rank correlation trailing t vs next-month mean"] = [int(len(P)), round(float(P.t.rank().corr(P.nx.rank())), 3)]
    L = pd.concat(L).sort_values("di", kind="stable").reset_index(drop=True); res["long_share_of_lead_events_pct"] = round(float((L.d > 0).mean() * 100), 0)
    res["lead events by type [n, mean %, long share %]"] = {NAMES[e]: [int(len(q)), round(float(q.pnl.mean()), 3), round(float((q.d > 0).mean() * 100), 0)] for e, q in L.groupby("ev")}
    res["lead book split: overnight / day session mean %"] = [round(float(L.on.mean()), 3), round(float(L.dy.mean()), 3)]
    off = L[~DIP[L.di.to_numpy()]]; g_ = off.groupby("di").pnl.agg(["sum", "size"])                                    # cycle 37: the same lead events on days that are NOT dip-buy signal days
    res["lead events off dip-buy signal days [mean %, day-clustered t]"] = [round(v_, 3) for v_ in ct(g_["sum"], g_["size"])]; res["share of lead events on dip-buy signal days %"] = round(float(DIP[L.di.to_numpy()].mean() * 100), 1)
    G = L.groupby("di").d.sum().rename("net").reset_index(); G["dir"] = np.sign(G.net); G = G[G.dir != 0].copy(); G["pnl"] = G.dir * (y[G.di] - (MU if ycol == "yd" else 0))
    if ycol == "y" and not SMOKE: G.assign(date=D.date.to_numpy()[G.di.to_numpy()]).to_csv(os.path.join(HERE, f"cycle37_lead_days_{col}.csv"), index=False)      # for stage 2
    res["tradeable: one trade a day in the leads' net direction"] = dict(per_year=round(len(G) / ((NM - WIN) / 12), 1), long_share_pct=round(float((G.dir > 0).mean() * 100), 0), **per(G, "pnl"))
    res["stack: net of at least 3 leads one way"] = per(G[np.abs(G.net) >= 3], "pnl")
    lb = res["lead book |t|>=1.5, every event"]; tr_ = res["tradeable: one trade a day in the leads' net direction"]["all"]
    res["verdict_persist"] = "PERSIST" if lb["raw"][0] > 0 and lb["raw"][1] >= 2.5 and lb["raw"][0] > res["control random eligible cells"]["raw95"] else "NO PERSISTENCE"
    res["verdict_money"] = "n/a" if tr_[1] is None else ("GOAL" if tr_[1] >= GOAL and tr_[2] >= 3 else "PAYS" if tr_[1] >= PAYS and tr_[2] >= 2 else "UNDER THE BAR")
    return res



r = run("cellU", len(NAMES), 40); dr = run("cellU", len(NAMES), 40, "yd"); lbd = dr["lead book |t|>=1.5, every event"]
r[f"drift removed (every outcome minus the traded-months mean of {MU:+.3f}%; leads re-chosen on it)"] = {q: dr[q] for q in dr if q.startswith(("lead book", "tradeable", "long_share", "stack", "lead events off", "share of lead"))}
if r["verdict_persist"] == "PERSIST" and not (lbd["raw"][0] > 0 and lbd["raw"][1] >= 2): r["verdict_persist"] = "NO PERSISTENCE (the lead is market drift)"
OUT = dict(setup=dict(window_months=WIN, lead_t=THR, days=int(ok.sum()), events=int(len(E)), event_types=NAMES, mean_next_day_pct=MU), result=r)
for kx, vv in r.items(): print(kx, vv, flush=True)
json.dump(OUT, open(os.path.join(HERE, f"cycle37_smoke_{SMOKE}.json" if SMOKE else "cycle37_results_v1.json"), "w"), indent=1)
