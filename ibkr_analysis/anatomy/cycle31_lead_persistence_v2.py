"""Cycle 31, script v2 = v1 + amendments 1-3 (CYCLE_LOG_0dte_v1.md: "Cycle 31 design" and its three amendments; all committed to git BEFORE the
first real run). Pure market data, train2. The owner's idea (2 Dec 2026): every indicator led somewhere; use each only where it led and switch.
First question: DO LEADS PERSIST?
29 events x 2 sides (call version; the put version is the same code on the mirrored series) x 24 conditions, under two sets of conditions:
  scheme A  4 times of day x 3 VIX ranges (prior close under 16 / 16-22 / over 22) x 2 daily trends (prior close above / below its 20-day mean)
  scheme B  4 times of day x where 15m sits in its band relative to the trade (<= -0.5 / middle / >= +0.5) x the hour on the trade's side or not
Walk-forward, month by month: with ONLY the 24 months before month M, a cell is a lead if it has >= 40 events and a day-clustered |t| >= 1.5;
its direction is the sign of that t (a lead that loses is traded the other way). Month M is then traded with those leads. Nothing is fitted on M.
Events (decision at the close of 1-minute bar t, 09:50-15:30 New York; bars up to t only; 15 bars' rest per event and side; higher frames in
the owner's events use the FORMING candle, current price as its close):
  v1: bb1 bb5 bb15 rsi1 rsi5 macd5 kdj5 mid1 hammer5 engulf5 soldiers5 ema5 orb pdh nhi mom15 vwap                 (see the design)
  amendment 1 (owner's readings): mid_hold  mid_fail2  stretch_no_turn  thesis15_1m  thesisD_15m  thesisD_1m
  amendment 2: mid_rej5  mid_rej15  hammer_band1  hammer15  engulf15          amendment 3: tp_reentry
Trade: enter at the close of bar t+1, exit at the close of bar t+16 (the yardstick; leads and verdicts use it). Signed SPY move in cents at $680.
Exit comparison on the lead events (amendments 2-3): plain 30 minutes; planned stop (a 1m close beyond the 5-bar extreme before the signal,
  sold at the next close); take profit (1m at its band and 5m >= 0.9 of its band on the trade's side, sold at the next close); both.
Read: 2018-12 .. 2026-04 only (trading months 2020-12 .. 2026-04). Nothing after 2026-04-30 is read: May-Nov 2026 stays sealed.
Usage (train2): MOO_1M=~/mm/in/moomoo/1m nice -n 10 ~/mm/venv/bin/python cycle31_lead_persistence_v2.py     (C31_SMOKE=<seed>: outcomes shuffled)"""
import glob, json, os
import numpy as np, pandas as pd

MOO = os.path.expanduser(os.environ.get("MOO_1M", "~/mm/in/moomoo/1m")); END = "2026-04-30"; rng = np.random.default_rng(20261202)
WIN, MIN_N, THR, HOLD, REST, WALL, GOAL, ND = 24, 40, 1.5, 15, 15, 5.7, 12.0, 500
SMOKE = os.environ.get("C31_SMOKE")
M = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in sorted(glob.glob(os.path.join(MOO, "SPY", "*.parquet"))) if os.path.basename(f)[:7] <= END[:7]], ignore_index=True)   # review fix 5: sealed months are not even opened
for x in ("open", "high", "low", "close", "volume"): M[x] = pd.to_numeric(M[x], errors="coerce")
tk = pd.to_datetime(M.time_key) - pd.Timedelta(minutes=1)                       # time_key is the bar END: this is the bar START
M["date"] = tk.dt.strftime("%Y-%m-%d"); M["k"] = tk.dt.hour * 60 + tk.dt.minute
M = M[(M.k >= 570) & (M.k < 960) & (M.date >= "2018-11-20") & (M.date <= END)].dropna().drop_duplicates(["date", "k"]).sort_values(["date", "k"]).reset_index(drop=True)
_va, _vm = M[M.k >= 780].groupby("date").volume.median(), M[M.k < 780].groupby("date").volume.median()      # review fix 1: 13:00 closes keep after-hours bars with almost no volume
HALF = set(_va.index[(_va / _vm.reindex(_va.index)) < 0.05]); M = M[~(M.date.isin(HALF) & (M.k >= 780))].reset_index(drop=True)
days = np.array(M.date.unique(), dtype=object); M["di"] = M.date.map({d: i for i, d in enumerate(days)}).astype(int)
C0, O0, H0, L0, V0 = (M[x].to_numpy(float) for x in ("close", "open", "high", "low", "volume")); di, k = M.di.to_numpy(), M.k.to_numpy(); n = len(M)
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
ema = lambda x, p: S(x).ewm(span=p, adjust=False).mean().to_numpy()             # noqa: E731
BL = lambda a: np.nan_to_num(np.asarray(a, dtype=float), nan=0).astype(bool)    # noqa: E731
G5, G15, G60, G240 = di * 1000 + (k - 570) // 5, di * 1000 + (k - 570) // 15, di * 1000 + (k - 570) // 60, di * 10 + (k >= 810)


def rsi(x, p=6):
    d = np.diff(x, prepend=x[0]); up = S(np.maximum(d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy(); dn = S(np.maximum(-d, 0)).ewm(alpha=1 / p, adjust=False).mean().to_numpy()
    return 100 * up / (up + dn + 1e-12)


def band(x):
    s = S(x); return (x - s.rolling(20).mean().to_numpy()) / (2 * np.maximum(s.rolling(20).std(ddof=0).to_numpy(), 1e-9))


def band_forming(c, bar_id):
    """band position with the forming candle: mean / sd over the last 19 COMPLETED bars' closes plus the current price (as step zero)"""
    b = S(bar_id); last = (b != b.shift(-1)).to_numpy(); cc = S(c[last])
    sm = cc.rolling(19).sum().shift(1).to_numpy(); q = (cc ** 2).rolling(19).sum().shift(1).to_numpy(); j = (b != b.shift()).cumsum().to_numpy() - 1
    mean = (sm[j] + c) / 20; var = (q[j] + c ** 2) / 20 - mean ** 2
    return (c - mean) / (2 * np.sqrt(np.maximum(var, 1e-12)))


def first_of_day(cond):
    cond = BL(cond); return cond & (S(cond.astype(int)).groupby(di).cumsum().to_numpy() == 1)


def frame(o, h, l, c, gid):
    """completed bars: (O, H, L, C, 1-minute index of each bar's last minute)"""
    g = pd.DataFrame(dict(g=gid, o=o, h=h, l=l, c=c, i=np.arange(n))).groupby("g", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), i=("i", "last"))
    return g.o.to_numpy(), g.h.to_numpy(), g.l.to_numpy(), g.c.to_numpy(), g.i.to_numpy()


def detect(o, h, l, c):
    """the call version of every event on the series given (the put version = the same code on the mirrored series)"""
    ev = {}; same = lambda m: sh(di, m) == di                                   # noqa: E731
    yhi = S(h).groupby(di).max().shift(1).to_numpy()[di]; orb_hi = S(np.where(k < 600, h, -np.inf)).groupby(di).max().to_numpy()[di]
    typ = (h + l + c) / 3; vwap = S(typ * V0).groupby(di).cumsum().to_numpy() / np.maximum(S(V0).groupby(di).cumsum().to_numpy(), 1e-9)
    mid = S(c).rolling(20).mean().to_numpy(); sd = np.maximum(S(c).rolling(20).std(ddof=0).to_numpy(), 1e-9); b1 = (c - mid) / (2 * sd); dev = c - mid; r1 = rsi(c)
    b5f, b15f, b60f, b240f, bDf = (band_forming(c, g) for g in (G5, G15, G60, G240, di))
    body = np.abs(c - o); rg = h - l; lw = np.minimum(o, c) - l; uw = h - np.maximum(o, c)
    ev["bb1"] = (sh(b1, 1) <= -1) & (b1 > -1) & same(1)
    ev["rsi1"] = (sh(r1, 1) < 20) & (r1 >= 20) & same(1)
    ev["mid1"] = (dev > 0) & (sh(dev, 1) > 0) & (S(dev).rolling(9).min().shift(2).to_numpy() < 0) & same(10)
    ev["orb"] = first_of_day((k >= 600) & (c > orb_hi))
    ev["pdh"] = first_of_day(c > yhi)
    ev["nhi"] = (k >= 630) & (c > S(h).groupby(di).cummax().groupby(di).shift(1).to_numpy())
    ev["mom15"] = ((c - sh(c, 15)) / np.abs(sh(c, 15)) >= 0.0025) & same(15)
    ev["vwap"] = (k >= 600) & (sh(c, 1) <= sh(vwap, 1)) & (c > vwap) & same(1)
    # amendment 1: the owner's readings on the 1-minute chart
    ev["mid_hold"] = (S(dev).rolling(5).min().shift(1).to_numpy() > 0) & (l <= mid) & (c > mid) & (c > o) & same(6)
    a_, b_ = S(l).rolling(10).min().shift(11).to_numpy(), S(l).rolling(10).min().shift(1).to_numpy()
    ev["mid_fail2"] = (np.abs(a_ - b_) <= 0.0003 * np.abs(c)) & (dev > 0) & (sh(dev, 1) <= 0) & same(20)
    ev["stretch_no_turn"] = (b5f <= -1) & (b15f <= -0.8) & (dev < 0)
    ev["hammer_band1"] = (rg > 0) & (lw >= 2 * body) & (uw <= body) & ((l - mid) / (2 * sd) <= -1)                    # amendment 2
    ev["tp_reentry"] = (S(b5f).rolling(15).max().shift(1).to_numpy() >= 0.9) & same(15) & (b60f > 0) & (l <= mid) & (c > mid) & (c > o)   # amendment 3
    for step, gid in ((5, G5), (15, G15)):
        O, H, L, C, pos = frame(o, h, l, c, gid); B = band(C); f = {}; s_ = str(step)
        bd = np.abs(C - O); rgf = H - L; lwf = np.minimum(O, C) - L; uwf = H - np.maximum(O, C); devf = C - S(C).rolling(20).mean().to_numpy()
        f["bb" + s_] = (sh(B, 1) <= -1) & (B > -1)
        f["hammer" + s_] = (rgf > 0) & (lwf >= 2 * bd) & (uwf <= bd) & (L <= S(L).rolling(6).min().to_numpy())
        f["engulf" + s_] = (sh(C, 1) < sh(O, 1)) & (C > O) & (O <= sh(C, 1)) & (C >= sh(O, 1))
        f["mid_rej" + s_] = (S(devf).rolling(3).min().shift(1).to_numpy() > 0) & (L <= C - devf) & (devf > 0) & (C > O) & (lwf >= bd)
        if step == 5:
            R = rsi(C); f["rsi5"] = (sh(R, 1) < 20) & (R >= 20)
            mac = ema(C, 12) - ema(C, 26); hist = mac - ema(mac, 9); f["macd5"] = (sh(hist, 1) <= 0) & (hist > 0)
            ll = S(L).rolling(9).min().to_numpy(); hh = S(H).rolling(9).max().to_numpy(); rsv = (C - ll) / np.maximum(hh - ll, 1e-9) * 100
            K = S(rsv).ewm(alpha=1 / 3, adjust=False).mean().to_numpy(); D = S(K).ewm(alpha=1 / 3, adjust=False).mean().to_numpy(); J = 3 * K - 2 * D
            f["kdj5"] = (sh(J, 1) < 20) & (J >= 20)
            up = (C > O) & (bd >= 0.5 * rgf); f["soldiers5"] = up & BL(sh(up, 1)) & BL(sh(up, 2))
            e8, e20, e60 = ema(C, 8), ema(C, 20), ema(C, 60); f["ema5"] = (e8 > e20) & (e20 > e60) & (L <= e20) & (C >= e20)
        for nm, a5 in f.items():
            a = np.zeros(n, bool); a[pos[BL(a5)]] = True; ev[nm] = a
    ev = {nm: BL(a) for nm, a in ev.items()}
    ev["thesis15_1m"] = BL(S(b15f).rolling(15).min().to_numpy() <= -0.9) & BL(same(14)) & ev["mid1"] & (c > o) & (body >= 0.5 * rg)
    hi_low = BL(bDf <= -0.7) | BL(b240f <= -0.7)                                # the daily / 4-hour thesis
    ev["thesisD_15m"] = hi_low & (ev["bb15"] | ev["engulf15"]); ev["thesisD_1m"] = hi_low & ev["mid1"]
    return ev, dict(b15f=b15f, b60f=b60f)


# ---- events -> one table
(EVp, AXp), (EVn, AXn) = detect(O0, H0, L0, C0), detect(-O0, -L0, -H0, -C0); EV = {1: EVp, -1: EVn}; AX = {1: AXp, -1: AXn}; NAMES = sorted(EVp)
ok = (k >= 590) & (k <= 930) & (np.roll(di, -16) == di) & (np.roll(k, -16) == k + 16); ok[-16:] = False      # same day, no missing minute
ok30 = (np.roll(di, -31) == di) & (np.roll(k, -31) == k + 31); ok30[-31:] = False
y15 = np.full(n, np.nan); y15[:-16] = (C0[16:] - C0[1:-15]) / C0[1:-15] * 68000                                # entry close t+1 -> exit close t+16
y30 = np.full(n, np.nan); y30[:-31] = (C0[31:] - C0[1:-30]) / C0[1:-30] * 68000
if SMOKE:                                                                       # pipeline check: outcomes shuffled among the decision bars, so every figure must be near zero
    ix = np.flatnonzero(ok); y15[ix] = y15[np.random.default_rng(int(SMOKE)).permutation(ix)]
MU = float(np.nanmean(y15[ok]))                                                 # review fix 2: the plain upward drift of a 15-minute hold over all decision bars
vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_History_ext.csv")); vx["date"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vprev = S([vx.set_index("date").CLOSE.get(d, np.nan) for d in days]).shift(1).to_numpy()                       # the prior session's VIX close
dclose = S(C0).groupby(di).last(); trend = (dclose.shift(1) > dclose.rolling(20).mean().shift(1)).to_numpy(); tr_ok = dclose.rolling(20).mean().shift(1).notna().to_numpy()
B1 = band(C0); B5F = band_forming(C0, G5); LO5 = S(L0).rolling(5).min().to_numpy(); HI5 = S(H0).rolling(5).max().to_numpy(); OFF = np.arange(1, 31)


def exits(t, d):
    """exit rules for direction d from entry at the close of t+1, checked on the closes of bars t+1 .. t+30, sold one bar later; else the close of t+31"""
    idx = np.minimum(t[:, None] + OFF[None, :], n - 1); P = C0[np.minimum(t + 1, n - 1)]; Cw = C0[idx]
    stop = d * (Cw - (LO5 if d > 0 else HI5)[t][:, None]) < 0; tp = (d * B1[idx] >= 1) & (d * B5F[idx] >= 0.9); out = {}
    for nm, cond in (("S", stop), ("T", tp), ("B", stop | tp)):
        hit = cond.any(axis=1); ex = np.where(hit, t + OFF[cond.argmax(axis=1)] + 1, t + 31)
        out[nm] = np.where(ok30[t], d * (C0[np.minimum(ex, n - 1)] - P) / P * 68000, np.nan)
    return out


rows = []
for ei, nm in enumerate(NAMES):
    for side in (1, -1):
        idx = np.flatnonzero(EV[side][nm] & ok); keep = []; last = -10 ** 9
        for t in idx:                                                           # 15 bars' rest per event and side
            if t - last > REST: keep.append(t); last = t
        t = np.array(keep, dtype=int)
        rows.append(pd.DataFrame(dict(t=t, ev=ei, side=side, y=y15[t] * side, yd=(y15[t] - MU) * side, y30=np.where(ok30[t], y30[t], np.nan) * side, x15=AX[side]["b15f"][t], x60=AX[side]["b60f"][t])))
E = pd.concat(rows, ignore_index=True); E["di"] = di[E.t]; E["date"] = days[E.di]; kk = k[E.t]
E["tb"] = np.digitize(kk, [630, 720, 840]); v = vprev[E.di]; E["vb"] = np.where(np.isfinite(v), np.digitize(v, [16, 22]), -1); E["tr"] = trend[E.di].astype(int)
E = E[(E.vb >= 0) & tr_ok[E.di] & np.isfinite(E.y)].reset_index(drop=True); NC = len(NAMES) * 48; base = E.ev * 48 + (E.side > 0) * 24 + E.tb * 6
E["cellA"] = base + E.vb * 2 + E.tr
E["cellB"] = np.where(np.isfinite(E.x15) & np.isfinite(E.x60), base + np.digitize(E.x15.fillna(0), [-0.5, 0.5]) * 2 + (E.x60 > 0), -1)   # x15 / x60 are already relative to the trade's side
E["mi"] = pd.to_datetime(E.date).dt.year * 12 + pd.to_datetime(E.date).dt.month - 1; months = np.arange(E.mi.min(), E.mi.max() + 1); E["m"] = E.mi - months[0]
if True:                                                                   # exit rules for the event's own side (s) and for the other side (o)
    tt = E.t.to_numpy(); xp, xn = exits(tt, 1), exits(tt, -1); sp = (E.side > 0).to_numpy()
    for nm in "STB":
        E[nm + "s"] = np.where(sp, xp[nm], xn[nm]); E[nm + "o"] = np.where(sp, xn[nm], xp[nm])
    E["ds"] = (E.Bs - E.y30).fillna(0); E["do"] = (E.Bo + E.y30).fillna(0)        # stop + take profit minus plain 30 minutes, traded with / against the event's side
print(f"half days cut at 13:00: {len(HALF)}; bars {n:,}, days {len(days)}, events {len(E):,} ({len(E) / len(days):.0f} a day), event types {len(NAMES)}, months {len(months)}", flush=True)
print("events per type:", E.groupby("ev").size().rename(index=dict(enumerate(NAMES))).to_dict(), flush=True)


# second review, fix 1: events built on another event are one family, so they cannot "agree" with their own parent in the stack
_fam = dict(thesis15_1m="mid1", thesisD_1m="mid1", thesisD_15m="bb15", engulf15="bb15", tp_reentry="mid_hold")
FAM = np.array([NAMES.index(_fam.get(nm, nm)) for nm in NAMES])


def ct(sd, nd):
    """mean and day-clustered t from per-day sums and counts"""
    sd, nd = np.asarray(sd, float), np.asarray(nd, float); m = sd.sum() / max(nd.sum(), 1); return float(m), float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12)))


def one_at_a_time(X):
    keep = []; last = -10 ** 9
    for j, t in enumerate(X.t.to_numpy()):
        if t - last > HOLD: keep.append(j); last = t
    X = X.iloc[keep]; g = X.groupby("di").pnl.agg(["sum", "size"]); mean, tt_ = ct(g["sum"], g["size"])
    return dict(trades=int(len(X)), a_day=round(len(X) / max(X.di.nunique(), 1), 1), days=int(X.di.nunique()), mean_cents=round(mean, 2), day_clustered_t=round(tt_, 2),
                by_year={str(yy): [int(len(q)), round(float(q.mean()), 2)] for yy, q in X.groupby(S(days[X.di.to_numpy()]).str[:4].to_numpy()).pnl}, raw=[mean, tt_])


def run(col, ycol="y", full=True):
    X = E[E[col] >= 0]; cell = X[col].to_numpy()
    Dy = X.assign(cell=cell).groupby(["cell", "di", "m"], as_index=False).agg(s=(ycol, "sum"), n=(ycol, "size")); Dy["s2"], Dy["sn"], Dy["n2"] = Dy.s ** 2, Dy.s * Dy.n, Dy.n ** 2
    Z = lambda F, c_: F.pivot_table(index="m", columns="cell", values=c_, aggfunc="sum").reindex(index=range(len(months)), columns=range(NC)).fillna(0).to_numpy()   # noqa: E731
    cs = lambda Y: np.vstack([np.zeros((1, NC)), np.cumsum(Y, axis=0)])                                                                                                # noqa: E731
    A, N = Z(Dy, "s"), Z(Dy, "n"); cA, cN, c1, c2, c3 = (cs(Y) for Y in (A, N, Z(Dy, "s2"), Z(Dy, "sn"), Z(Dy, "n2")))
    if full:
        Xc = X.assign(cell=cell); cDS, cDO = cs(Z(Xc, "ds")), cs(Z(Xc, "do"))
    BUCK = [-np.inf, -2, -1, 1, 2, np.inf]; curve = np.zeros((5, 2)); pairs = []; ctl = np.zeros((ND, 2)); L = []; nlead = []; book = {thr: [] for thr in (1.0, 1.5, 2.0)}
    for i in range(WIN, len(months)):                                           # trailing sums cover months i-WIN .. i-1 only
        a, nn, q1, q2, q3 = (Y[i] - Y[i - WIN] for Y in (cA, cN, c1, c2, c3)); mu = a / np.maximum(nn, 1); q = q1 - 2 * mu * q2 + mu * mu * q3
        t = np.where(q > 0, a / np.sqrt(np.maximum(q, 1e-12)), 0.0); elig = nn >= MIN_N; sg = np.sign(t); b = np.digitize(t, BUCK[1:-1])
        for j in range(5):
            w = elig & (b == j); curve[j] += [A[i][w].sum(), N[i][w].sum()]
        w = elig & (N[i] >= 5); pairs.append(pd.DataFrame(dict(t=t[w], nx=A[i][w] / N[i][w])))
        Dm = Dy[Dy.m == i]
        for thr in book:
            lead = elig & (np.abs(t) >= thr); x = Dm[lead[Dm.cell.to_numpy()]]
            book[thr].append(pd.DataFrame(dict(di=x.di.to_numpy(), s=x.s.to_numpy() * sg[x.cell.to_numpy()], n=x.n.to_numpy())))
        lead = elig & (np.abs(t) >= THR); nlead.append(int(lead.sum())); ids = np.flatnonzero(elig)
        if lead.sum() and len(ids):
            for r in range(ND):                                                 # control: as many eligible cells, picked at random, traded by their own trailing sign
                pick = rng.choice(ids, size=int(lead.sum()), replace=False); ctl[r] += [(A[i][pick] * sg[pick]).sum(), N[i][pick].sum()]
        mk = (X.m.to_numpy() == i) & lead[cell]; x = X[mk]; g = sg[cell[mk]]
        Lm = pd.DataFrame(dict(t=x.t.to_numpy(), di=x.di.to_numpy(), ev=x.ev.to_numpy(), d=(x.side.to_numpy() * g).astype(int), pnl=x[ycol].to_numpy() * g))
        if full:
            use = np.where(g > 0, (cDS[i] - cDS[i - WIN])[cell[mk]], (cDO[i] - cDO[i - WIN])[cell[mk]]) > 0     # stop + take profit did better in this cell's own previous 24 months
            Lm["p30"] = x.y30.to_numpy() * g; Lm["use"] = use
            for nm in "STB": Lm["p" + nm] = np.where(g > 0, x[nm + "s"].to_numpy(), x[nm + "o"].to_numpy())
        L.append(Lm)
    res = dict(lead_cells_a_month=[int(np.min(nlead)), int(np.median(nlead)), int(np.max(nlead))], events_in_scheme=int(len(X)))
    for thr, parts in book.items():
        g = pd.concat(parts).groupby("di").sum(); mean, tt_ = ct(g.s, g.n)
        res[f"lead book |t|>={thr}, every event"] = dict(events=int(g.n.sum()), mean_cents=round(mean, 2), day_clustered_t=round(tt_, 2), raw=[mean, tt_])
    cm = ctl[:, 0] / np.maximum(ctl[:, 1], 1); res["control random eligible cells"] = dict(mean_cents=round(float(cm.mean()), 2), pct95=round(float(np.percentile(cm, 95)), 2), raw95=float(np.percentile(cm, 95)))
    res["persistence curve: next-month cents by trailing t"] = {f"t {BUCK[j]} .. {BUCK[j + 1]}": [int(curve[j][1]), round(float(curve[j][0] / max(curve[j][1], 1)), 2)] for j in range(5)}
    P = pd.concat(pairs); res["rank correlation trailing t vs next-month mean"] = [int(len(P)), round(float(P.t.rank().corr(P.nx.rank())), 3)]
    L = pd.concat(L).sort_values("t", kind="stable").reset_index(drop=True); res["long_share_of_lead_events_pct"] = round(float((L.d > 0).mean() * 100), 0)   # review fix 4: stable order
    res["lead events by type"] = {NAMES[e]: [int(len(q)), round(float(q.mean()), 2)] for e, q in L.groupby("ev").pnl}
    res["tradeable: one position at a time, leads |t|>=1.5"] = one_at_a_time(L)
    tt_, ev_, d_ = L.t.to_numpy(), L.ev.to_numpy(), L.d.to_numpy(); stk = np.zeros(len(L), bool)
    for j in range(len(L)):                                                     # stack: another lead of a DIFFERENT event, same direction, in the last 5 bars
        a = j - 1
        while a >= 0 and tt_[j] - tt_[a] <= 5:
            if FAM[ev_[a]] != FAM[ev_[j]] and d_[a] == d_[j]: stk[j] = True; break
            a -= 1
    res["31b stack: two different leads agree within 5 bars, one position at a time"] = one_at_a_time(L[stk])
    if full:                                                               # exits on the lead events that have a full 30-minute path
        V = L[np.isfinite(L.p30) & np.isfinite(L.pB)].copy(); V["plan"] = np.where(V.use, V.pB, V.p30); ex = dict(events=int(len(V)), cells_using_stop_and_take_profit_pct=round(float(V.use.mean() * 100), 0))
        for nm, lab in (("pnl", "15 minutes"), ("p30", "30 minutes"), ("pS", "planned stop"), ("pT", "take profit"), ("pB", "stop + take profit"), ("plan", "each cell's own choice")):
            g = V.groupby("di")[nm].agg(["sum", "size"]); mean, t1 = ct(g["sum"], g["size"]); row = [round(mean, 2), round(t1, 2)]
            if nm not in ("pnl", "p30"):
                g = (V[nm] - V.p30).groupby(V.di).agg(["sum", "size"]); dm, dt_ = ct(g["sum"], g["size"]); row += [round(dm, 2), round(dt_, 2)]
            ex[lab + (" [mean, t]" if len(row) == 2 else " [mean, t, minus plain 30 min, its t]")] = row
        res["exits on lead events"] = ex
    lb = res["lead book |t|>=1.5, every event"]; tr = res["tradeable: one position at a time, leads |t|>=1.5"]; st = res["31b stack: two different leads agree within 5 bars, one position at a time"]
    res["verdict_persist"] = "PERSIST" if lb["raw"][0] > 0 and lb["raw"][1] >= 2.5 and lb["raw"][0] > res["control random eligible cells"]["raw95"] else "NO PERSISTENCE"
    res["verdict_money"] = ("GOAL" if tr["raw"][0] >= GOAL and tr["raw"][1] >= 3 else "PAYS" if tr["raw"][0] >= WALL and tr["raw"][1] >= 2 else "UNDER THE COST WALL")
    res["verdict_31b"] = "PAYS" if st["raw"][0] >= WALL and st["raw"][1] >= 2 else "UNDER THE COST WALL"
    return res


OUT = dict(setup=dict(window_months=WIN, min_events=MIN_N, lead_t=THR, trading_months=f"{months[WIN] // 12}-{months[WIN] % 12 + 1:02d} .. {END[:7]}", events=int(len(E)), event_types=NAMES, cells_per_scheme=int(NC)))
for col, lab in (("cellA", "scheme A: time of day x VIX x daily trend"), ("cellB", "scheme B: time of day x 15m position x hour side (cross-timeframe)")):
    r = run(col); dr = run(col, "yd", False); lbd = dr["lead book |t|>=1.5, every event"]
    r[f"drift removed (every outcome minus the all-bar mean of {MU:+.2f} cents; leads re-chosen on it)"] = {q: dr[q] for q in dr if q.startswith(("lead book", "tradeable", "long_share", "31b"))}
    if r["verdict_persist"] == "PERSIST" and not (lbd["raw"][0] > 0 and lbd["raw"][1] >= 2): r["verdict_persist"] = "NO PERSISTENCE (the lead is market drift)"   # amendment 4
    OUT[lab] = r; print("\n== " + lab, flush=True)
    for kx, vv in OUT[lab].items(): print(kx, vv, flush=True)
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cycle31_smoke_v2.json" if SMOKE else "cycle31_results_v2.json"), "w"), indent=1)
