"""Cycle 31 (design: CYCLE_LOG_0dte_v1.md, "Cycle 31 design"; committed to git BEFORE the first run). Pure market data, train2.
The owner's idea (2 Dec 2026): every indicator led somewhere; use each only where it led and switch between them. First question: DO LEADS PERSIST?
17 indicator events x 2 sides (call version; the put version is the exact mirror) x 24 conditions (4 times of day x 3 VIX ranges x 2 daily trends) = 816 cells.
Walk-forward, month by month: with ONLY the 24 months before month M, a cell is a lead if it has >= 40 events and a day-clustered |t| >= 1.5;
its direction is the sign of that t (a lead that loses is traded the other way). Month M is then traded with those leads. Nothing is fitted on M.
Events (decision at the close of 1-minute bar t, 09:50-15:30 New York; indicators use bars up to t only; 15 bars' rest per event and side):
  bb1 / bb5 / bb15  close back inside the lower Bollinger band (20, 2) on 1m / completed 5m / completed 15m bars
  rsi1 / rsi5       RSI(6) crosses up through 20 on 1m / 5m          macd5  MACD(12,26,9) histogram turns positive on 5m
  kdj5              KDJ(9,3,3) J crosses up through 20 on 5m         mid1   two 1m closes above the 20-bar middle line after a close below it
  hammer5           5m hammer at a 6-bar low                         engulf5  5m bullish engulfing        soldiers5  three solid up 5m bars
  ema5              5m EMA 8 > 20 > 60 and the bar dips to EMA 20 and closes above it
  orb               first 1m close above the 09:30-10:00 high        pdh    first 1m close above yesterday's high
  nhi               1m close at a new session high after 10:30       mom15  15-minute rise >= 0.25%       vwap  1m close crosses above session VWAP
Trade: enter at the close of bar t+1 (one minute late), exit at the close of bar t+16. Score: signed SPY move in cents at $680.
Read: block 2018-12 .. 2026-04 only (trading months 2020-12 .. 2026-04). Nothing after 2026-04-30 is read: May-Nov 2026 stays sealed.
Usage (train2): MOO_1M=~/mm/in/moomoo/1m nice -n 10 ~/mm/venv/bin/python cycle31_lead_persistence_v1.py"""
import glob, json, os
import numpy as np, pandas as pd

MOO = os.path.expanduser(os.environ.get("MOO_1M", "~/mm/in/moomoo/1m")); END = "2026-04-30"; rng = np.random.default_rng(20261202)
WIN, MIN_N, THR, HOLD, REST, WALL, GOAL = 24, 40, 1.5, 15, 15, 5.7, 12.0
M = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in sorted(glob.glob(os.path.join(MOO, "SPY", "*.parquet")))], ignore_index=True)
for x in ("open", "high", "low", "close", "volume"): M[x] = pd.to_numeric(M[x], errors="coerce")
tk = pd.to_datetime(M.time_key) - pd.Timedelta(minutes=1)                       # time_key is the bar END: this is the bar START
M["date"] = tk.dt.strftime("%Y-%m-%d"); M["k"] = tk.dt.hour * 60 + tk.dt.minute
M = M[(M.k >= 570) & (M.k < 960) & (M.date >= "2018-11-20") & (M.date <= END)].dropna().drop_duplicates(["date", "k"]).sort_values(["date", "k"]).reset_index(drop=True)
days = np.array(M.date.unique(), dtype=object); M["di"] = M.date.map({d: i for i, d in enumerate(days)}).astype(int)
C0, O0, H0, L0, V0 = (M[x].to_numpy(float) for x in ("close", "open", "high", "low", "volume")); di, k = M.di.to_numpy(), M.k.to_numpy(); n = len(M)
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
ema = lambda x, p: S(x).ewm(span=p, adjust=False).mean().to_numpy()             # noqa: E731


def rsi(x, p=6):
    d = np.diff(x, prepend=x[0]); up = S(np.maximum(d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy(); dn = S(np.maximum(-d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy()
    return 100 * up / (up + dn + 1e-12)


def band(x):
    s = S(x); return (x - s.rolling(20).mean().to_numpy()) / (2 * np.maximum(s.rolling(20).std(ddof=0).to_numpy(), 1e-9))


def first_of_day(cond):
    cond = np.nan_to_num(cond, nan=0).astype(bool); return cond & (S(cond.astype(int)).groupby(di).cumsum().to_numpy() == 1)


def frame(o, h, l, c, step):
    """completed bars of `step` minutes: (O, H, L, C, 1-minute index of each bar's last minute)"""
    g = pd.DataFrame(dict(g=di * 1000 + (k - 570) // step, o=o, h=h, l=l, c=c, i=np.arange(n))).groupby("g", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), i=("i", "last"))
    return g.o.to_numpy(), g.h.to_numpy(), g.l.to_numpy(), g.c.to_numpy(), g.i.to_numpy()


def detect(o, h, l, c):
    """the call version of every event on the series given (the put version = the same code on the mirrored series)"""
    ev = {}; same = lambda m: sh(di, m) == di                                   # noqa: E731
    yhi = S(h).groupby(di).max().shift(1).to_numpy()[di]; orb_hi = S(np.where(k < 600, h, -np.inf)).groupby(di).max().to_numpy()[di]
    typ = (h + l + c) / 3; vwap = S(typ * V0).groupby(di).cumsum().to_numpy() / np.maximum(S(V0).groupby(di).cumsum().to_numpy(), 1e-9)
    b1 = band(c); dev = c - S(c).rolling(20).mean().to_numpy(); r1 = rsi(c)
    ev["bb1"] = (sh(b1, 1) <= -1) & (b1 > -1) & same(1)
    ev["rsi1"] = (sh(r1, 1) < 20) & (r1 >= 20) & same(1)
    ev["mid1"] = (dev > 0) & (sh(dev, 1) > 0) & (S(dev).rolling(9).min().shift(2).to_numpy() < 0) & same(10)
    ev["orb"] = first_of_day((k >= 600) & (c > orb_hi))
    ev["pdh"] = first_of_day(c > yhi)
    ev["nhi"] = (k >= 630) & (c > S(h).groupby(di).cummax().groupby(di).shift(1).to_numpy())
    ev["mom15"] = ((c - sh(c, 15)) / np.abs(sh(c, 15)) >= 0.0025) & same(15)
    ev["vwap"] = (k >= 600) & (sh(c, 1) <= sh(vwap, 1)) & (c > vwap) & same(1)
    for step, names in ((5, ("bb5", "rsi5", "macd5", "kdj5", "hammer5", "engulf5", "soldiers5", "ema5")), (15, ("bb15",))):
        O, H, L, C, pos = frame(o, h, l, c, step); B = band(C); f = {}
        f["bb" + str(step)] = (sh(B, 1) <= -1) & (B > -1)
        if step == 5:
            R = rsi(C); f["rsi5"] = (sh(R, 1) < 20) & (R >= 20)
            mac = ema(C, 12) - ema(C, 26); hist = mac - ema(mac, 9); f["macd5"] = (sh(hist, 1) <= 0) & (hist > 0)
            ll = S(L).rolling(9).min().to_numpy(); hh = S(H).rolling(9).max().to_numpy(); rsv = (C - ll) / np.maximum(hh - ll, 1e-9) * 100
            K = S(rsv).ewm(alpha=1 / 3, adjust=False).mean().to_numpy(); D = S(K).ewm(alpha=1 / 3, adjust=False).mean().to_numpy(); J = 3 * K - 2 * D
            f["kdj5"] = (sh(J, 1) < 20) & (J >= 20)
            body = np.abs(C - O); rg = H - L; lw = np.minimum(O, C) - L; uw = H - np.maximum(O, C)
            f["hammer5"] = (rg > 0) & (lw >= 2 * body) & (uw <= body) & (L <= S(L).rolling(6).min().to_numpy())
            f["engulf5"] = (sh(C, 1) < sh(O, 1)) & (C > O) & (O <= sh(C, 1)) & (C >= sh(O, 1))
            up = (C > O) & (body >= 0.5 * rg); f["soldiers5"] = up & np.nan_to_num(sh(up, 1), nan=0).astype(bool) & np.nan_to_num(sh(up, 2), nan=0).astype(bool)
            e8, e20, e60 = ema(C, 8), ema(C, 20), ema(C, 60); f["ema5"] = (e8 > e20) & (e20 > e60) & (L <= e20) & (C >= e20)
        for nm in names:
            a = np.zeros(n, bool); a[pos[np.nan_to_num(f[nm], nan=0).astype(bool)]] = True; ev[nm] = a
    return {nm: np.nan_to_num(a, nan=0).astype(bool) for nm, a in ev.items()}


# ---- events -> one table
EV = {+1: detect(O0, H0, L0, C0), -1: detect(-O0, -L0, -H0, -C0)}; NAMES = sorted(EV[1])
ok = (k >= 590) & (k <= 930) & (np.roll(di, -16) == di) & (np.roll(k, -16) == k + 16); ok[-16:] = False      # same day, no missing minute
y15 = np.full(n, np.nan); y15[:-16] = (C0[16:] - C0[1:-15]) / C0[1:-15] * 68000                                # entry close t+1 -> exit close t+16
SMOKE = bool(os.environ.get("C31_SMOKE"))                                         # pipeline check: outcomes shuffled across all bars, so every figure must be near zero
if SMOKE: y15 = rng.permutation(y15)
vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_History_ext.csv")); vx["date"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vprev = S([vx.set_index("date").CLOSE.get(d, np.nan) for d in days]).shift(1).to_numpy()                       # the prior session's VIX close
dclose = S(C0).groupby(di).last(); trend = (dclose.shift(1) > dclose.rolling(20).mean().shift(1)).to_numpy(); tr_ok = dclose.rolling(20).mean().shift(1).notna().to_numpy()
rows = []
for ei, nm in enumerate(NAMES):
    for side in (1, -1):
        idx = np.flatnonzero(EV[side][nm] & ok); keep = []; last = -10 ** 9
        for t in idx:                                                           # 15 bars' rest per event and side
            if t - last > REST: keep.append(t); last = t
        t = np.array(keep, dtype=int)
        rows.append(pd.DataFrame(dict(t=t, ev=ei, side=side, y=y15[t] * side)))
E = pd.concat(rows, ignore_index=True); E["di"] = di[E.t]; E["date"] = days[E.di]; kk = k[E.t]
E["tb"] = np.digitize(kk, [630, 720, 840]); v = vprev[E.di]; E["vb"] = np.where(np.isfinite(v), np.digitize(v, [16, 22]), -1); E["tr"] = trend[E.di].astype(int)
E = E[(E.vb >= 0) & tr_ok[E.di] & np.isfinite(E.y)].copy()
E["cell"] = E.ev * 48 + (E.side > 0) * 24 + E.tb * 6 + E.vb * 2 + E.tr; NC = len(NAMES) * 48
E["mi"] = pd.to_datetime(E.date).dt.year * 12 + pd.to_datetime(E.date).dt.month - 1; months = np.arange(E.mi.min(), E.mi.max() + 1); E["m"] = E.mi - months[0]
print(f"bars {n:,}, days {len(days)}, events {len(E):,} ({len(E) / len(days):.0f} a day), cells with any event {E.cell.nunique()} of {NC}, months {len(months)}", flush=True)

# ---- monthly sums per cell, with the pieces a day-clustered t needs
Dy = E.groupby(["cell", "di", "m"], as_index=False).agg(s=("y", "sum"), n=("y", "size"))
Dy["s2"], Dy["sn"], Dy["n2"] = Dy.s ** 2, Dy.s * Dy.n, Dy.n ** 2
Z = lambda col: Dy.pivot_table(index="m", columns="cell", values=col, aggfunc="sum").reindex(index=range(len(months)), columns=range(NC)).fillna(0).to_numpy()   # noqa: E731
A, N, Q1, Q2, Q3 = (Z(x) for x in ("s", "n", "s2", "sn", "n2")); cs = lambda X: np.vstack([np.zeros((1, NC)), np.cumsum(X, axis=0)])                          # noqa: E731
cA, cN, c1, c2, c3 = (cs(X) for X in (A, N, Q1, Q2, Q3))


def trailing(i):
    """sums over months i-WIN .. i-1 -> (n, mean, day-clustered t) per cell"""
    a, nn, q1, q2, q3 = (X[i] - X[i - WIN] for X in (cA, cN, c1, c2, c3)); m = a / np.maximum(nn, 1); q = q1 - 2 * m * q2 + m * m * q3
    return nn, m, np.where(q > 0, a / np.sqrt(np.maximum(q, 1e-12)), 0.0)


def ct(sd, nd):
    """mean and day-clustered t from per-day sums and counts"""
    sd, nd = np.asarray(sd, float), np.asarray(nd, float); m = sd.sum() / max(nd.sum(), 1); return float(m), float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12)))


BUCK = [-np.inf, -2, -1, 1, 2, np.inf]; curve = np.zeros((5, 2)); pairs = []; ND = 500; ctl = np.zeros((ND, 2)); L = []; nlead = []
book = {thr: [] for thr in (1.0, 1.5, 2.0)}
for i in range(WIN, len(months)):
    nn, m, t = trailing(i); elig = nn >= MIN_N; sg = np.sign(t)
    b = np.digitize(t, BUCK[1:-1]);
    for j in range(5):
        w = elig & (b == j); curve[j] += [A[i][w].sum(), N[i][w].sum()]
    w = elig & (N[i] >= 5); pairs.append(pd.DataFrame(dict(t=t[w], nx=A[i][w] / N[i][w])))
    Dm = Dy[Dy.m == i]
    for thr in book:
        lead = elig & (np.abs(t) >= thr); x = Dm[lead[Dm.cell.to_numpy()]]
        book[thr].append(pd.DataFrame(dict(di=x.di.to_numpy(), s=x.s.to_numpy() * sg[x.cell.to_numpy()], n=x.n.to_numpy())))
    lead = elig & (np.abs(t) >= THR); nlead.append(int(lead.sum())); ids = np.flatnonzero(elig)
    if lead.sum() and len(ids):
        for r in range(ND):                                                     # control: as many eligible cells, picked at random, traded by their own trailing sign
            pick = rng.choice(ids, size=int(lead.sum()), replace=False); ctl[r] += [(A[i][pick] * sg[pick]).sum(), N[i][pick].sum()]
    x = E[(E.m == i) & lead[E.cell.to_numpy()]]
    L.append(pd.DataFrame(dict(t=x.t.to_numpy(), di=x.di.to_numpy(), ev=x.ev.to_numpy(), d=(x.side.to_numpy() * sg[x.cell.to_numpy()]).astype(int), pnl=x.y.to_numpy() * sg[x.cell.to_numpy()])))

res = dict(setup=dict(window_months=WIN, min_events=MIN_N, lead_t=THR, trading_months=f"{(months[WIN]) // 12}-{months[WIN] % 12 + 1:02d} .. {END[:7]}", events=int(len(E)), cells=int(NC),
                      lead_cells_a_month=[int(np.min(nlead)), int(np.median(nlead)), int(np.max(nlead))]))
for thr, parts in book.items():
    g = pd.concat(parts).groupby("di").sum(); mean, tt = ct(g.s, g.n)
    res[f"lead book |t|>={thr}, every event"] = dict(events=int(g.n.sum()), mean_cents=round(mean, 2), day_clustered_t=round(tt, 2), raw=[mean, tt])
cm = ctl[:, 0] / np.maximum(ctl[:, 1], 1); res["control random eligible cells"] = dict(mean_cents=round(float(cm.mean()), 2), pct95=round(float(np.percentile(cm, 95)), 2), raw95=float(np.percentile(cm, 95)))
res["persistence curve: next-month cents by trailing t (call / put as named)"] = {f"t {BUCK[j]} .. {BUCK[j + 1]}": [int(curve[j][1]), round(float(curve[j][0] / max(curve[j][1], 1)), 2)] for j in range(5)}
P = pd.concat(pairs); res["rank correlation trailing t vs next-month mean"] = [int(len(P)), round(float(P.t.rank().corr(P.nx.rank())), 3)]
L = pd.concat(L).sort_values("t").reset_index(drop=True)


def one_at_a_time(X):
    keep = []; last = -10 ** 9
    for j, t in enumerate(X.t.to_numpy()):
        if t - last > HOLD: keep.append(j); last = t
    X = X.iloc[keep]; g = X.groupby("di").pnl.agg(["sum", "size"]); mean, tt = ct(g["sum"], g["size"])
    return dict(trades=int(len(X)), a_day=round(len(X) / max(X.di.nunique(), 1), 1), days=int(X.di.nunique()), mean_cents=round(mean, 2), day_clustered_t=round(tt, 2),
                by_year={str(yy): [int(len(q)), round(float(q.mean()), 2)] for yy, q in X.groupby(S(days[X.di.to_numpy()]).str[:4].to_numpy()).pnl}, raw=[mean, tt])


res["tradeable: one position at a time, leads |t|>=1.5"] = one_at_a_time(L)
tt_, ev_, d_ = L.t.to_numpy(), L.ev.to_numpy(), L.d.to_numpy(); stk = np.zeros(len(L), bool)
for j in range(len(L)):                                                         # stack: another lead of a DIFFERENT event, same direction, in the last 5 bars
    a = j - 1
    while a >= 0 and tt_[j] - tt_[a] <= 5:
        if ev_[a] != ev_[j] and d_[a] == d_[j]: stk[j] = True; break
        a -= 1
res["31b stack: two different leads agree within 5 bars, one position at a time"] = one_at_a_time(L[stk])
lb = res["lead book |t|>=1.5, every event"]; tr = res["tradeable: one position at a time, leads |t|>=1.5"]; st = res["31b stack: two different leads agree within 5 bars, one position at a time"]
res["verdict_persist"] = "PERSIST" if lb["raw"][0] > 0 and lb["raw"][1] >= 2.5 and lb["raw"][0] > res["control random eligible cells"]["raw95"] else "NO PERSISTENCE"
res["verdict_money"] = ("GOAL" if tr["raw"][0] >= GOAL and tr["raw"][1] >= 3 else "PAYS" if tr["raw"][0] >= WALL and tr["raw"][1] >= 2 else "UNDER THE COST WALL")
res["verdict_31b"] = "PAYS" if st["raw"][0] >= WALL and st["raw"][1] >= 2 else "UNDER THE COST WALL"
for kx, vx_ in res.items(): print(kx, vx_, flush=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ("cycle31_smoke_v1.json" if SMOKE else "cycle31_results_v1.json")), "w"), indent=1)
