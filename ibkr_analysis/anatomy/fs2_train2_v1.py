#!/usr/bin/env python3
"""PREREG_2026-12-09_full-free-factor-screen_v1.md. Pre-registered screen of the 46 free factors (47 lines) of
CHECKLIST_2026-12-09_all-factors_v1.md section 5, on 1 / 5 / 15 / 30 / 60-minute bars and two daily reads.
Modes:
  rehearse  made-up data in the same shape (a planted edge that must be selected and PASS, coins that must not);
            dry run of the builder on 2016 + 2018 only (row counts, missing values); power line. Writes fs2_rehearsal_v1.json.
  run       ONE run on 2016-2020, 2022, 2023. Refuses if fs2_result_v1.json exists; the result is made read-only.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fs2_train2_v1.py rehearse|run"""
import glob, json, os, re, sys, time
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv
from scipy import sparse
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
HOME = os.path.expanduser("~"); IN = os.path.join(HOME, "mm", "in"); BD = os.path.join(IN, "lockbox_build")
RES = os.path.join(HERE, "fs2_result_v1.json"); REH = os.path.join(HERE, "fs2_rehearsal_v1.json")
YEARS = ["2016", "2017", "2018", "2019", "2020", "2022", "2023"]
TRAIN, JUDGED = ["2016", "2018", "2020", "2023"], ["2017", "2019", "2022"]
TRAIN_M, JUDGED_M = ["2020", "2023"], ["2019", "2022"]          # factors that need the moomoo bars (from 20 Nov 2018)
BARS = [1, 5, 15, 30, 60]; NSH = 200; SEED = 1209
T_SEL, MIN_SIDE, MIN_DAYS, MIN_YEAR = 3.0, 30, 20, 5          # floors: rows a side pooled, days a side pooled, rows a side for a year to count
CTX = ["UP", "DOWN", "SIDE", "ALL"]; SGN = np.array([1.0, -1.0, 1.0])
# Amendment 1 (coordinator's decision on the power line, 9 Dec, before the run): the form of each cell.
#   ctx = one cell per context, three words; pooled = the three contexts in one cell (R still signed by each row's own context), three
#   words; large = pooled, a large-edge screen with two words only (PASS / NOT RESOLVED).
FORM = {("1m", 1): "ctx", ("1m", 4): "ctx", ("5m", 1): "ctx", ("5m", 4): "pooled", ("15m", 1): "pooled"}
def form(name, h): return FORM.get((name, h), "large")
def clist(name, h): return [0, 1, 2] if form(name, h) == "ctx" else [3]
def inctx(ctx, c): return (ctx == c) if c < 3 else np.ones(len(ctx), bool)
# smallest top-minus-bottom gap worth having, basis points of SPY (rules file, "Smallest edge"): 2 x (0.8 + 0.9 x hours held)
EDGE = {("1m", 1): 1.6, ("1m", 4): 1.7, ("5m", 1): 1.8, ("5m", 4): 2.2, ("15m", 1): 2.1, ("15m", 4): 3.4, ("30m", 1): 2.5, ("30m", 4): 5.2,
        ("60m", 1): 3.4, ("60m", 4): 8.8, ("D0935", 1): 3.4, ("D0935", 4): 13.0, ("D1555", 1): 14.4, ("D1555", 4): 25.0}
MOO = ["QQQ", "IWM", "DIA", "XLE", "XLF", "XLK", "SMH", "TLT", "HYG", "VXX"]
NY = "America/New_York"
LOG = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)


# ----------------------------------------------------------------------------------------------------------- guards
def di_of(s):
    return pd.Series(s).astype(str).str[:10].str.replace("-", "").astype(np.int64).to_numpy()


def allowed(di, years):
    di = np.asarray(di, np.int64)
    return HO.keep(di) & np.isin(di // 10000, [int(y) for y in years])


# ----------------------------------------------------------------------------------------------------------- loaders
def load_spy(years):
    parts = []
    for y in years:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume", "B_half_day", "B_prev_close"])
        v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["minute", "L4_vix_prev"])
        assert len(b) == len(v) and (b.minute.to_numpy() == v.minute.to_numpy()).all()
        b["vix"] = v.L4_vix_prev.to_numpy(); b["date"] = b.date.astype(str).str[:10]; b["di"] = di_of(b.date)
        parts.append(b[allowed(b.di, years)])
    base = pd.concat(parts, ignore_index=True); HO.refuse(base.di.to_numpy(), "fs2 base")
    base = base[(base.minute >= 570) & (base.minute <= 959)]
    days = np.array(sorted(base.date.unique())); N = len(days); pos = pd.Series(np.arange(N), index=days)
    r = pos[base.date.to_numpy()].to_numpy(); c = base.minute.to_numpy() - 570
    S = dict(days=days, N=N, year=np.array([d[:4] for d in days]), dt=pd.to_datetime(days), di=di_of(days), pos=pos)
    for k, col in (("O", "B_open"), ("H", "B_high"), ("L", "B_low"), ("C", "B_close"), ("V", "B_volume")):
        a = np.full((N, 390), np.nan); a[r, c] = base[col].to_numpy(float); S[k] = a
    g = base.groupby("date", sort=True)
    S["half"] = g.B_half_day.max().to_numpy() == 1; S["pc"] = g.B_prev_close.first().to_numpy(float); S["vix"] = g.vix.first().to_numpy(float)
    gap = np.r_[99, np.diff(S["dt"].values).astype("timedelta64[D]").astype(int)]
    S["prevok"] = gap <= 4; S["seg"] = np.cumsum(gap > 4)              # a break of more than 4 calendar days (start, the 2021 gap) starts a new segment
    return S


def load_es(S, years):
    e = pd.read_parquet(os.path.join(IN, "es", "es_futures_1m_pre20251103.parquet"), columns=["ts", "open", "high", "low", "close"])
    t = e.ts.dt.tz_convert(NY); di = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy()
    m = allowed(di, years + [str(int(min(years)) - 1)]) & HO.keep(di)       # the evening before the first day of a year is needed for the overnight range
    m &= di < (int(max(years)) + 1) * 10000
    e = e[m].reset_index(drop=True); t = t[m].reset_index(drop=True); HO.refuse(di[m], "fs2 es")
    ns = t.dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64)    # NY wall-clock minutes since epoch (bar START)
    o = np.argsort(ns, kind="stable"); ns = ns[o]; E = {k: e[k].to_numpy(float)[o] for k in ("open", "high", "low", "close")}
    day0 = S["dt"].values.astype("datetime64[m]").astype(np.int64); N = S["N"]
    Pe = np.full((N, 391), np.nan); eo570 = np.full(N, np.nan); onh = np.full(N, np.nan); onl = np.full(N, np.nan)
    for j in range(N):
        a, b = np.searchsorted(ns, [day0[j] + 569, day0[j] + 960])
        mm = ns[a:b] - day0[j]; Pe[j, mm - 569] = E["close"][a:b]
        k = np.searchsorted(mm, 570)
        if k < len(mm) and mm[k] == 570: eo570[j] = E["open"][a + k]
        if j > 0 and S["prevok"][j]:
            a2, b2 = np.searchsorted(ns, [day0[j - 1] + 18 * 60, day0[j] + 570])
            if b2 > a2: onh[j] = E["high"][a2:b2].max(); onl[j] = E["low"][a2:b2].min()
    Pe = pd.DataFrame(Pe).ffill(axis=1, limit=5).to_numpy(copy=True)

    def close_at(j, clk):                                              # ES close known at NY clock minute clk of day j (bar starting clk-1, up to 10 min stale)
        a = np.searchsorted(ns, day0[j] + clk - 1, side="right") - 1
        return E["close"][a] if a >= 0 and day0[j] + clk - 1 - ns[a] <= 10 else np.nan
    return dict(Pe=Pe, eo570=eo570, onh=onh, onl=onl, close_at=close_at)


def load_moo(S, years, tick):
    fr = []
    for y in years:
        for mth in range(1, 13):
            f = os.path.join(IN, "moomoo", "1m", tick, f"{y}-{mth:02d}.parquet")
            if os.path.exists(f):
                x = pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"])
                if len(x): fr.append(x)
    N = S["N"]; M = {k: np.full((N, 390), np.nan) for k in "OHLCV"}
    if fr:
        x = pd.concat(fr, ignore_index=True); tk = pd.to_datetime(x.time_key); di = (tk.dt.year * 10000 + tk.dt.month * 100 + tk.dt.day).to_numpy()
        m = allowed(di, years); x = x[m]; tk = tk[m]; HO.refuse(di[m], "fs2 moomoo " + tick)
        i = (tk.dt.hour * 60 + tk.dt.minute).to_numpy() - 571           # time_key is the bar END (moomoo README, checked 27 Nov 2026): start index = end - 571
        ds = tk.dt.strftime("%Y-%m-%d").to_numpy(); j = S["pos"].reindex(ds).to_numpy()
        ok = (i >= 0) & (i < 390) & np.isfinite(j); j = j[ok].astype(int); i = i[ok]
        for k, col in zip("OHLCV", ("open", "high", "low", "close", "volume")): M[k][j, i] = x[col].to_numpy(float)[ok]
        M["C"] = pd.DataFrame(M["C"]).ffill(axis=1).to_numpy(copy=True); M["C"][~np.isfinite(S["C"])] = np.nan
    M["P"] = clock(M["C"], M["O"][:, 0]); return M


def load_straddle(S, years, Pc):
    files = sorted(glob.glob(os.path.join(IN, "opra_0dte", "*.parquet"))); ds = [os.path.basename(f)[:10] for f in files]
    m = allowed(di_of(ds), years); HO.refuse(di_of(ds)[m], "fs2 opra")
    N = S["N"]; IV = np.full((N, 391), np.nan); exp = np.zeros(N, bool)
    for f, d in zip(np.array(files)[m], np.array(ds)[m]):
        if d not in S["pos"].index: continue
        j = int(S["pos"][d])
        if S["half"][j]: continue
        o = pd.read_parquet(f, columns=["symbol", "bid_px_00", "ask_px_00"]); t = o.index.tz_convert(NY); e = np.asarray(t.hour * 60 + t.minute)
        sym = o.symbol.astype(str).str.strip(); cp = sym.str[-9].to_numpy(); K = sym.str[-8:].astype(int).to_numpy() / 1000.0
        b, a = o.bid_px_00.to_numpy(float), o.ask_px_00.to_numpy(float); mid = np.where((b > 0) & (a >= b), (a + b) / 2, np.nan)
        q = pd.DataFrame(dict(e=e, cp=cp, K=K, mid=mid))
        pc_ = {s: q[q.cp == s].pivot_table(index="e", columns="K", values="mid", aggfunc="last").reindex(range(571, 960)).ffill() for s in ("C", "P")}
        Ks = np.intersect1d(pc_["C"].columns, pc_["P"].columns)
        if len(Ks) == 0: continue
        Cm, Pm = pc_["C"][Ks].to_numpy(), pc_["P"][Ks].to_numpy(); spot = Pc[j, 1:390]
        dist = np.abs(Ks[None, :] - spot[:, None]); dist[~(np.isfinite(Cm) & np.isfinite(Pm))] = np.inf
        k = np.argmin(dist, 1); r_ = np.arange(389); st = Cm[r_, k] + Pm[r_, k]; st[~np.isfinite(dist[r_, k])] = np.nan
        IV[j, 1:390] = st / (spot * np.sqrt(960 - np.arange(571, 960))); exp[j] = True
    return IV, exp


def load_flow(S, years):
    cols = ["call_premium", "put_premium", "call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium"]
    F = pd.read_parquet(os.path.join(BD, "flow_spy_qqq_iwm_2016_2025.parquet"), columns=["symbol", "date", "mod"] + cols, filters=[("symbol", "==", "SPY")])
    F["date"] = F.date.astype(str).str[:10]; di = di_of(F.date); F = F[allowed(di, years)]; HO.refuse(di_of(F.date), "fs2 flow")
    j = S["pos"].reindex(F.date.to_numpy()).to_numpy(); k = (F["mod"].to_numpy(int) - 570) // 5; ok = np.isfinite(j) & (k >= 0) & (k < 78)
    A = {c: np.full((S["N"], 78), np.nan) for c in cols}
    for c in cols: A[c][j[ok].astype(int), k[ok]] = F[c].to_numpy(float)[ok]
    return A                                                             # bars are START-stamped: bar k covers 570+5k .. 575+5k


def calendars(years):
    ev = {}
    def add(d, mnt, kind):
        ev.setdefault(str(d)[:10], set()).add((mnt, kind))
    cal = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json")))
    for d in cal["fomc"]: add(d, 840, "FOMC")
    for d in cal["jolts"]: add(d, 600, "JOLTS")
    for d in cal["nhs"]: add(d, 600, "NHS")
    src = open(os.path.join(HERE, "ecrk_train2_v1.py")).read()                  # 2016-2020 CPI / jobs dates (MMDDYYYY), as used by ecrk / ev
    for kind in ("NFP", "CPI"):
        for s in re.search(kind + r'\s*=\s*"([0-9,]+)"', src).group(1).split(","): add(f"{s[4:8]}-{s[0:2]}-{s[2:4]}", 510, kind)
    for e in json.load(open(os.path.join(HOME, "mm", "gex", "cal", "macro_2021_2026.json"))):
        if e["kind"] in ("CPI", "NFP"): add(e["date"], 510, e["kind"])
    ks = np.array(sorted(ev)); m = allowed(di_of(ks), years) if len(ks) else np.zeros(0, bool); HO.refuse(di_of(ks[m]), "fs2 calendar")
    return {k: sorted(ev[k]) for k in ks[m]}


def load_divs(years):
    x = pd.read_csv(os.path.join(IN, "spy_dividends_to2023.csv")); di = di_of(x.ex_date); x = x[allowed(di, years)]; HO.refuse(di_of(x.ex_date), "fs2 div")
    return dict(zip(x.ex_date.astype(str).str[:10], x.amount.astype(float)))


def gamma_low(S, years):
    """as rb3_train2_v1.daystate: LOW if yesterday's GEX / 20-day dollar volume <= its 126-day median (1 LOW, 0 HIGH, -1 unknown)."""
    G = pd.read_csv(os.path.join(IN, "squeezemetrics_dix_gex.csv"), usecols=["date", "gex"]); di = di_of(G.date)
    G = G[HO.keep(di) & (di // 10000 <= int(max(years)))].sort_values("date").reset_index(drop=True); HO.refuse(di_of(G.date), "fs2 gex")
    gd, gv = G.date.to_numpy(), G.gex.to_numpy(float); dv = np.nansum(S["C"] * S["V"], 1); out = np.full(S["N"], -1, np.int8); gh = []
    for j in range(S["N"]):
        prev = list(range(max(0, j - 20), j)); adv = float(np.mean(dv[prev])) if len(prev) == 20 else np.nan
        k = np.searchsorted(gd, S["days"][j]) - 1; gn = gv[k] / adv if k >= 0 and np.isfinite(adv) and adv > 0 else np.nan
        med = float(np.median(gh[-126:])) if len(gh) >= 126 else np.nan
        if np.isfinite(gn) and np.isfinite(med): out[j] = 1 if gn <= med else 0
        if np.isfinite(gn): gh.append(gn)
    return out


# ----------------------------------------------------------------------------------------------------------- array helpers
def clock(minute_end_values, first=None):
    """(N,390) value at the END of each minute -> (N,391) indexed by clock minute T-570 (column 0 = 09:30)."""
    out = np.full((minute_end_values.shape[0], 391), np.nan); out[:, 1:] = minute_end_values
    if first is not None: out[:, 0] = first
    return out


def usual(X, stat, n=20, need=15):
    """value of `stat` over the n earlier days (rows) at the same column; NaN unless `need` are finite."""
    out = np.full(X.shape, np.nan)
    if X.shape[0] <= n: return out
    W = swv(X[:-1], n, axis=0)                                             # windows ending at rows n-1 .. N-2 -> days n .. N-1
    cnt = np.isfinite(W).sum(-1)
    r = dict(median=np.nanmedian, mean=np.nanmean, sd=lambda a, axis: np.nanstd(a, axis=axis, ddof=1), sum=np.nansum)[stat](W, axis=-1)
    r[cnt < need] = np.nan; out[n:] = r; return out


def shift(x, k):
    out = np.full(x.shape, np.nan); out[k:] = x[:-k] if k else x; return out


def roll(x, w, fn, seg):
    out = np.full(len(x), np.nan)
    if len(x) < w: return out
    out[w - 1:] = fn(swv(x, w), axis=1); out[seg != shift(seg.astype(float), w - 1)] = np.nan; return out


def bars_of(S, b):
    N = S["N"]; nb = -(-390 // b); pad = nb * b - 390
    def agg(a, f):
        x = np.concatenate([a, np.full((N, pad), np.nan)], 1) if pad else a
        return f(x.reshape(N, nb, b), axis=2)
    end = np.minimum((np.arange(nb) + 1) * b, 390) - 1
    B = dict(O=S["O"][:, ::b][:, :nb], H=agg(S["H"], np.nanmax), L=agg(S["L"], np.nanmin), C=S["C"][:, end], V=agg(S["V"], np.nansum), T=570 + end + 1, nb=nb)
    B["V"][~np.isfinite(B["C"])] = np.nan; return B


class Ser:
    """compressed bar series across days (valid bars only, time order) for rolling windows."""
    def __init__(s, B, seg):
        s.nb = B["nb"]; s.shape = B["C"].shape
        s.valid = np.isfinite(B["C"]) & np.isfinite(B["H"]) & np.isfinite(B["L"]); s.idx = np.flatnonzero(s.valid.ravel())
        s.seg = seg[s.idx // s.nb]; s.first = (s.idx % s.nb) == 0
    def c(s, A): return A.ravel()[s.idx]
    def back(s, x):
        out = np.full(s.shape[0] * s.shape[1], np.nan); out[s.idx] = x; return out.reshape(s.shape)


def ctx_raw(Hc, Lc, Cc, seg):
    Cp = shift(Cc, 1); Cp[seg != shift(seg.astype(float), 1)] = np.nan
    TR = np.fmax(Hc, Cp) - np.fmin(Lc, Cp); TR[~np.isfinite(Cp)] = np.nan
    atr = roll(TR, 20, np.mean, seg); net = Cc - shift(Cc, 20); net[seg != shift(seg.astype(float), 20)] = np.nan
    mv = roll(np.abs(Cc - Cp), 20, np.mean, seg) * 20
    return net / atr, np.abs(net) / mv, atr, np.where(net >= 0, 1.0, -1.0)


def cm(A, ref):                                                            # blank derived clock values where the price is missing (half-day afternoons)
    A = A.copy(); A[~np.isfinite(ref)] = np.nan; return A


# ----------------------------------------------------------------------------------------------------------- swing machinery (20-bar window, mirrored by direction d)
def swing(Hc, Lc, Cc, Vn, d, atr, ok):
    n = len(Hc); W = 20; out = {k: np.full(n, np.nan) for k in ("P01a", "P01b", "P02a", "P02b", "P03", "N01a", "N01b", "N02", "P14a", "P14b", "N03a", "N03b")}
    if n < W: return out
    dd = d[W - 1:][:, None]; Hw, Lw, Cw, Vw = swv(Hc, W), swv(Lc, W), swv(Cc, W), swv(Vn, W)
    Hd = np.where(dd > 0, Hw, -Lw); Ld = np.where(dd > 0, Lw, -Hw); Cd = dd * Cw; A = atr[W - 1:]
    m = len(Hd); r = np.arange(m); pos = np.arange(W)[None, :]
    hi = W - 1 - np.argmax(Hd[:, ::-1], 1); Hhi = Hd[r, hi]
    lo = np.argmin(np.where(pos <= hi[:, None], Ld, np.inf), 1); Llo = Ld[r, lo]
    after = pos > hi[:, None]; npb = (W - 1 - hi).astype(float); nleg = (hi - lo).astype(float)
    pbl = np.where(after, Ld, np.inf).min(1); pbl[npb == 0] = np.nan; leg = Hhi - Llo
    depth = np.where(npb > 0, Hhi - pbl, 0.0)
    out["P01a"][W - 1:] = depth / A
    out["P01b"][W - 1:] = np.where(leg > 0, depth / np.where(leg > 0, leg, np.nan), np.nan)
    dC = np.diff(Cd, axis=1); mpb = after[:, 1:]; mlg = (pos[:, 1:] > lo[:, None]) & (pos[:, 1:] <= hi[:, None])
    with np.errstate(all="ignore"):
        apb = np.where(mpb, dC, 0).sum(1) / mpb.sum(1); alg = np.where(mlg, dC, 0).sum(1) / mlg.sum(1)
        out["P02a"][W - 1:] = np.where((npb > 0) & (nleg > 0), np.abs(apb) / np.abs(alg), np.nan)
        out["P02b"][W - 1:] = np.where(nleg > 0, npb / nleg, np.nan)
        vl = (pos > lo[:, None]) & (pos <= hi[:, None]); Vf = np.isfinite(Vw)
        vpb = np.where(after & Vf, Vw, 0).sum(1) / (after & Vf).sum(1); vlg = np.where(vl & Vf, Vw, 0).sum(1) / (vl & Vf).sum(1)
        out["P03"][W - 1:] = np.where((npb > 0) & (nleg > 0), vpb / vlg, np.nan)
    brk = (Hd[:, 1:] > Hd[:, :-1]) & after[:, 1:]; cnt = np.cumsum(brk, 1); tot = cnt[:, -1]; hold = ~(pbl <= Llo)
    out["N01a"][W - 1:] = (brk[:, -1] & (tot == 2) & hold).astype(float)
    p2 = np.argmax(cnt >= 2, 1) + 1; out["N01b"][W - 1:] = np.where((tot >= 2) & hold, W - 1 - p2, np.nan)
    hm = np.where(pos < lo[:, None], Hd, -np.inf); hi0 = W - 1 - np.argmax(hm[:, ::-1], 1)
    lo0 = np.argmin(np.where(pos <= hi0[:, None], Ld, np.inf), 1); leg1 = Hd[r, hi0] - Ld[r, lo0]
    with np.errstate(all="ignore"):
        out["N02"][W - 1:] = np.where((lo > 0) & (hi0 < lo) & (leg1 > 0) & (leg > 0), np.abs(leg - leg1) / leg1, np.nan)
    fr = np.stack([(Hd[:, p] >= Hd[:, p - 2:p + 3].max(1)) for p in range(2, W - 2)], 1)   # confirmed swing highs at positions 2..17
    has = fr.any(1); sp = (W - 3) - np.argmax(fr[:, ::-1], 1); lvl = Hd[r, sp]
    brkd = has & (np.where(pos > sp[:, None], Cd, -np.inf).max(1) > lvl + 0.5 * A)
    out["P14a"][W - 1:] = np.where(brkd, (Ld[:, -1] - lvl) / A, np.nan); out["P14b"][W - 1:] = np.where(brkd, (Cd[:, -1] > lvl).astype(float), np.nan)
    gp = np.full(m, -1); top = np.full(m, np.nan); touched = np.zeros(m)
    for p in range(2, W):                                                   # the latest unfilled fair-value gap (later p overwrites)
        later = Ld[:, p + 1:].min(1) if p < W - 1 else np.full(m, np.inf)
        g = (Ld[:, p] > Hd[:, p - 2]) & (later > Hd[:, p - 2])
        gp = np.where(g, p, gp); top = np.where(g, Ld[:, p], top); touched = np.where(g, (later <= Ld[:, p]).astype(float), touched)
    out["N03a"][W - 1:] = np.where(gp >= 0, (Cd[:, -1] - top) / A, np.nan); out["N03b"][W - 1:] = np.where(gp >= 0, touched, np.nan)
    bad = ~ok
    for k in out: out[k][bad] = np.nan
    return out


# ----------------------------------------------------------------------------------------------------------- builder
FACTORS = {   # line in CHECKLIST section 5 -> (bar lengths, needs moomoo)
    "P17a": ([1, 5, 15, 30, 60], 0), "P17b": ([1, 5, 15, 30, 60], 0), "P11": ([1, 5, 15, 30, 60], 0),
    "P04a": ([1, 5], 0), "P04b": ([1, 5], 0), "P03": ([1, 5, 15, 60], 0), "P10": ([1, 5], 0), "P12": ([1, 5], 0),
    "P15a": ([1, 5], 0), "P15b": ([1, 5], 0), "P15c": ([1, 5], 0), "P22a": ([1, 5], 0), "P22b": ([1, 5], 0), "P26a": ([1, 5], 1), "P26b": ([1, 5], 1),
    "S04": ([1, 5], 0), "N05": ([1, 5], 0), "N08a": ([1, 5], 0), "N08b": ([1, 5], 0), "N10": ([1, 5], 0), "N01a": ([1, 5, 15], 0), "N01b": ([1, 5, 15], 0),
    "P01a": ([5, 15, 60], 0), "P01b": ([5, 15, 60], 0), "P02a": ([5, 15, 60], 0), "P02b": ([5, 15, 60], 0), "P05": ([1, 5, 15, 60], 0),
    "P06a": ([5, 15], 0), "P06b": ([5, 15], 0), "P09": ([5, 15], 0), "P13": ([5, 15, 30, 60], 0), "P14a": ([5, 15, 60], 0), "P14b": ([5, 15, 60], 0),
    "P25": ([5, 15], 1), "S01": ([5, 15, 30], 0), "N03a": ([5, 15], 0), "N03b": ([5, 15], 0), "N04a": ([5, 15, 60], 0), "N04b": ([5, 15, 60], 0), "N04c": ([5, 15, 60], 0),
    "P07": ([15, 30], 0), "P16a": ([15, 30], 0), "P16b": ([15, 30], 0), "P18a": ([15, 30], 0), "P18b": ([15, 30], 0), "P24a": ([15, 30], 0), "P24b": ([15, 30], 0),
    "P29a": ([15, 30], 1), "P29b": ([15, 30], 1), "P30": ([15, 30], 1), "S02a": ([15, 30, 60], 0), "S02b": ([15, 30, 60], 0), "N06": ([15, 30], 0),
    "P08a": ([30, 60], 0), "P08b": ([30, 60], 0), "P08c": ([30, 60], 0), "P19": ([30, 60], 0), "P27a": ([30, 60], 1), "P27b": ([30, 60], 1), "P28": ([30, 60], 1),
    "P31": ([30, 60], 1), "S03": ([30, 60], 0), "N02": ([30, 60], 0), "N07a": ([30, 60], 0), "N07b": ([30, 60], 0), "N07c": ([30, 60], 0),
    "N09a": ([30, 60], 0), "N09b": ([30, 60], 0), "N09c": ([30, 60], 0)}
DAILY = {"D0935": ["P19d", "P20", "P21a", "P21b", "P21c", "P21d", "N11", "P08d"], "D1555": ["P23"]}


def easter(y):
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4); l_ = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l_) // 451; mo = (h + l_ - 7 * m + 114) // 31; dy = (h + l_ - 7 * m + 114) % 31 + 1
    return pd.Timestamp(y, mo, dy)


def build(years, ctx_years, log=LOG):
    t0 = time.time(); S = load_spy(years); N = S["N"]; log("spy days", N, "half", int(S["half"].sum()))
    O, H, L, C, V = S["O"], S["H"], S["L"], S["C"], S["V"]
    Pc = clock(C, O[:, 0]); tp = (H + L + C) / 3
    cumV = np.nancumsum(V, 1); cumPV = np.nancumsum(np.nan_to_num(tp * V), 1)
    cumVc = cm(clock(cumV, 0.0), Pc); vwapc = cm(clock(cumPV / np.where(cumV > 0, cumV, np.nan)), Pc)
    sHc = cm(clock(np.fmax.accumulate(H, 1)), Pc); sLc = cm(clock(np.fmin.accumulate(L, 1)), Pc)
    prevC = np.concatenate([O[:, :1], C[:, :-1]], 1); lm = np.log(C / prevC)
    cRVc = cm(clock(np.nancumsum(lm ** 2, 1), 0.0), Pc)
    dH, dL = np.nanmax(H, 1), np.nanmin(L, 1); dC = np.array([r[np.isfinite(r)][-1] for r in C]); dO = O[:, 0]
    pv = S["prevok"]; yH, yL, yC = shift(dH, 1), shift(dL, 1), shift(dC, 1); yH[~pv] = yL[~pv] = yC[~pv] = np.nan
    ES = load_es(S, years); log("es")
    MO = {t: load_moo(S, years, t) for t in MOO}; log("moomoo")
    IV, EXP = load_straddle(S, years, Pc); log("opra expiry days", int(EXP.sum()))
    FL = load_flow(S, years); CAL = calendars(years); DIV = load_divs(years); GAM = gamma_low(S, years); log("flow, calendars, gamma")
    U = {}                                                                  # cached "usual" clock arrays
    def usu(key, X, stat):
        if (key, stat) not in U: U[(key, stat)] = usual(X, stat)
        return U[(key, stat)]
    # minute-level clock quantities used by several factors
    r15 = cm(np.full((N, 391), np.nan), Pc); r15[:, 15:] = np.log(Pc[:, 15:] / Pc[:, :-15])
    rng3 = np.full((N, 391), np.nan); rng3[:, 3:] = np.nanmax(swv(H, 3, axis=1), -1) - np.nanmin(swv(L, 3, axis=1), -1)
    gapbp = (Pc / vwapc - 1) * 1e4
    dev = (ES["Pe"] / (Pc * (ES["Pe"][:, :1] / Pc[:, :1])) - 1) * 1e4
    ami = np.abs(lm) / (C * np.where(V > 0, V, np.nan)); ca = clock(np.nancumsum(np.nan_to_num(ami), 1), 0.0); cn = clock(np.cumsum(np.isfinite(ami), 1), 0.0)
    S03x = np.full((N, 391), np.nan); S03x[:, 30:] = (ca[:, 30:] - ca[:, :-30]) / np.where(cn[:, 30:] - cn[:, :-30] > 0, cn[:, 30:] - cn[:, :-30], np.nan); S03x = cm(S03x, Pc)
    rv30 = np.full((N, 391), np.nan); rv30[:, 30:] = cRVc[:, 30:] - cRVc[:, :-30]
    anchor = {}
    for nm, X, f in (("low", L, np.fmin), ("high", H, np.fmax)):            # anchored VWAP from the session low / high so far
        run = f.accumulate(np.where(np.isfinite(X), X, np.inf if nm == "low" else -np.inf), 1)
        a = np.maximum.accumulate(np.where(X == run, np.arange(390)[None, :], 0), 1)
        pvb = np.take_along_axis(np.concatenate([np.zeros((N, 1)), cumPV], 1), a, 1); vb = np.take_along_axis(np.concatenate([np.zeros((N, 1)), cumV], 1), a, 1)
        anchor[nm] = cm(clock((cumPV - pvb) / np.where(cumV - vb > 0, cumV - vb, np.nan)), Pc)
    # event days
    evday = {}
    for d, lst in CAL.items():
        if d in S["pos"].index: evday[int(S["pos"][d])] = lst
    rng10 = np.array([np.nanmean((dH - dL)[max(0, j - 10):j]) if j >= 10 else np.nan for j in range(N)])
    poc = np.full(N, np.nan); S02a_c = np.full((N, 391), np.nan)
    for j in range(N):                                                      # volume at price, 10-cent bins of minute closes
        ok = np.isfinite(C[j]) & np.isfinite(V[j])
        if ok.sum() < 30: continue
        bn = np.floor(C[j] * 10 + 1e-9).astype(np.int64); b0 = bn[ok].min(); bi = np.where(ok, bn - b0, 0); hv = np.zeros(bi.max() + 1); done = 0
        for T in range(585, 960, 15):
            i = T - 570
            np.add.at(hv, bi[done:i][ok[done:i]], V[j, done:i][ok[done:i]]); done = i
            if ok[i - 1]: nz = hv[hv > 0]; S02a_c[j, i] = np.mean(nz <= hv[bi[i - 1]]) if len(nz) else np.nan
        np.add.at(hv, bi[done:][ok[done:]], V[j, done:][ok[done:]]); poc[j] = (np.argmax(hv) + b0 + 0.5) / 10
    ypoc = shift(poc, 1); ypoc[~pv] = np.nan
    wk = np.array([f"{x.isocalendar()[0]}-{x.isocalendar()[1]:02d}" for x in S["dt"]]); wkp = np.array([f"{x.isocalendar()[0]}-{x.isocalendar()[1]:02d}" for x in S["dt"] - pd.Timedelta(days=7)])
    wH = pd.Series(dH).groupby(wk).max(); wL = pd.Series(dL).groupby(wk).min(); lwH = wH.reindex(wkp).to_numpy(); lwL = wL.reindex(wkp).to_numpy()
    log("minute-level done", round(time.time() - t0))
    # moomoo derived
    Pv = MO["VXX"]["P"]; SP = Pc
    def mret(P, T, k):
        return np.log(P[:, T - 570] / P[:, T - 570 - k]) if T - 570 - k >= 0 else np.full(N, np.nan)
    tabs = {}
    for b in BARS:
        B = bars_of(S, b); nb = B["nb"]; Tk = B["T"]; sr = Ser(B, S["seg"])
        Hc, Lc, Cc, Vc = sr.c(B["H"]), sr.c(B["L"]), sr.c(B["C"]), sr.c(B["V"])
        netA, eff, atr, dsg = ctx_raw(Hc, Lc, Cc, sr.seg); ATR = sr.back(atr); D = sr.back(dsg)
        Vn = Vc / sr.c(usual(B["V"], "median")); ok20 = np.isfinite(netA)
        F = {}
        X = lambda arr: arr[:, Tk - 570]                                    # clock array at the bar closes
        tclose = np.broadcast_to(Tk, (N, nb)).astype(float)
        if b in FACTORS["P17a"][0]:
            F["P17a"] = tclose - 570; F["P17b"] = np.select([tclose <= 660, tclose <= 810, tclose <= 900], [0.0, 1.0, 2.0], 3.0)
            F["P11"] = X(cumVc) / X(usu("cumV", cumVc, "median"))
        if b in (1, 5):
            F["P04a"] = (X(Pc) - X(anchor["low"])) / ATR; F["P04b"] = (X(Pc) - X(anchor["high"])) / ATR
            Vm20 = sr.back(roll(shift(Vc, 1), 20, np.mean, sr.seg)); Vmd20 = sr.back(roll(shift(Vc, 1), 20, np.median, sr.seg))
            pH = np.concatenate([np.full((N, 1), np.nan), np.fmax.accumulate(B["H"], 1)[:, :-1]], 1); pL = np.concatenate([np.full((N, 1), np.nan), np.fmin.accumulate(B["L"], 1)[:, :-1]], 1)
            newH, newL = B["H"] > pH, B["L"] < pL; rngb = B["H"] - B["L"]; clv = np.where(rngb > 0, (B["C"] - B["L"]) / np.where(rngb > 0, rngb, 1), 0.5)
            F["P10"] = np.where(newH & ~newL, B["V"] / Vm20 * (1 - clv), np.where(newL & ~newH, B["V"] / Vm20 * clv, np.nan))
            Cp_b = np.concatenate([yC[:, None], B["C"][:, :-1]], 1); dist = np.stack([np.abs(B["C"] - lv) for lv in (yH[:, None], yL[:, None], pH, pL, X(vwapc))], 0)
            near = np.nanmin(dist, 0) <= 0.25 * ATR
            F["P12"] = np.where(near, (B["V"] / Vmd20) / np.fmax(np.abs(B["C"] - Cp_b) / ATR, 0.05), np.nan)
            r_ = Pc[:, 0] / ES["eo570"]; ONH, ONL = (ES["onh"] * r_)[:, None], (ES["onl"] * r_)[:, None]; early = tclose <= 660
            F["P15a"] = np.where(early, (B["C"] - ONH) / ATR, np.nan); F["P15b"] = np.where(early, (B["C"] - ONL) / ATR, np.nan)
            cntb = np.cumsum((B["C"] > ONH).astype(float), 1) - np.cumsum((B["C"] < ONL).astype(float), 1)
            F["P15c"] = np.where(early & np.isfinite(ONH) & np.isfinite(ONL), cntb, np.nan)
            F["P22a"] = X(r15) / X(usu("r15", r15, "sd")); F["P22b"] = X(rng3) / X(usu("rng3", rng3, "median"))
            r5v = np.full((N, 391), np.nan); r1v = np.full((N, 391), np.nan); r5v[:, 5 * b:] = np.log(Pv[:, 5 * b:] / Pv[:, :-5 * b]); r1v[:, b:] = np.log(Pv[:, b:] / Pv[:, :-b])
            F["P26a"] = X(r5v) / X(usual(r5v, "sd")); F["P26b"] = X(r1v) / X(usual(r1v, "sd"))
            H1, L1 = shift(Hc, 1), shift(Lc, 1); be = np.log(Hc / Lc) ** 2 + np.log(H1 / L1) ** 2; ga = np.log(np.fmax(Hc, H1) / np.fmin(Lc, L1)) ** 2
            al = (np.sqrt(2 * be) - np.sqrt(be)) / (3 - 2 * np.sqrt(2)) - np.sqrt(ga / (3 - 2 * np.sqrt(2))); cs = np.maximum(0, 2 * (np.exp(al) - 1) / (1 + np.exp(al)))
            cs[sr.first] = np.nan; csb = sr.back(cs); F["S04"] = csb / usual(csb, "mean")
            Op_c = sr.c(B["O"]); rr = np.where(sr.first, np.log(Cc / Op_c), np.log(Cc / shift(Cc, 1))) * 1e4
            sdw = roll(rr, 30, lambda a, axis: np.std(a, axis=axis, ddof=1), sr.seg); sv = Vc * (2 * norm.cdf(rr / sdw) - 1)
            mx, my = roll(sv, 30, np.mean, sr.seg), roll(rr, 30, np.mean, sr.seg)
            lam = (roll(sv * rr, 30, np.mean, sr.seg) - mx * my) / (roll(sv * sv, 30, np.mean, sr.seg) - mx * mx); lb = sr.back(lam)
            F["N05"] = (lb - usual(lb, "mean")) / usual(lb, "sd")
            Pe = ES["Pe"]; re_ = np.full((N, 391), np.nan); rs_ = np.full((N, 391), np.nan); re_[:, b:] = np.log(Pe[:, b:] / Pe[:, :-b]); rs_[:, b:] = np.log(Pc[:, b:] / Pc[:, :-b])
            F["N08a"] = X((re_ - rs_) * 1e4); F["N08b"] = (X(dev) - X(usu("dev", dev, "mean"))) / X(usu("dev", dev, "sd"))
            n10 = np.full((N, nb), np.nan)
            for j, lst in evday.items():
                for k in range(nb):
                    T = Tk[k]; best = None
                    for mnt, kind in lst:
                        if mnt < T <= max(mnt, 570) + 60 and (best is None or mnt > best): best = mnt
                    if best is not None:
                        a1, a0 = ES["close_at"](j, best - 1), ES["close_at"](j, best - 30); n10[j, k] = np.log(a1 / a0) * 1e4
            F["N10"] = n10
        sw = swing(Hc, Lc, Cc, Vn, dsg, atr, ok20); sw = {k: sr.back(v) for k, v in sw.items()}
        for k in ("P03", "N01a", "N01b", "P01a", "P01b", "P02a", "P02b", "P14a", "P14b", "N03a", "N03b", "N02"):
            if b in FACTORS[k][0]: F[k] = sw[k]
        if b in FACTORS["P05"][0]:
            H1, L1 = shift(Hc, 1), shift(Lc, 1); ov = np.maximum(0, np.fmin(Hc, H1) - np.fmax(Lc, L1)); F["P05"] = sr.back(roll(ov, 6, np.mean, sr.seg) / atr)
        if b in (5, 15):                                                    # new session extremes, bar by bar
            vx = X(Pv); vB = dict(H=np.full((N, nb), np.nan), L=np.full((N, nb), np.nan), C=vx)
            mv_ = MO["VXX"]
            for k in range(nb):
                lo_, hi_ = k * b, min((k + 1) * b, 390); vB["H"][:, k] = np.nanmax(mv_["H"][:, lo_:hi_], 1); vB["L"][:, k] = np.nanmin(mv_["L"][:, lo_:hi_], 1)
            vB["nb"] = nb; vB["V"] = vx; vsr = Ser(vB, S["seg"]); _, _, vatr_c, _ = ctx_raw(vsr.c(vB["H"]), vsr.c(vB["L"]), vsr.c(vB["C"]), vsr.seg); vatr = vsr.back(vatr_c)
            VnB = sr.back(Vn); res = {}
            for sgn, A_ in ((1, B["H"]), (-1, -B["L"])):
                run = A_[:, 0].copy(); e2 = np.full(N, np.nan); e3 = np.zeros(N); v1 = np.full(N, np.nan); v2 = np.full(N, np.nan); v3 = VnB[:, 0].copy()
                pvx = vx[:, 0].copy(); p06 = np.full((N, nb), np.nan); p09 = np.full((N, nb), np.nan); p25 = np.full((N, nb), np.nan); new_ = np.zeros((N, nb), bool)
                for k in range(1, nb):
                    nw = A_[:, k] > run; run = np.fmax(run, A_[:, k]); new_[:, k] = nw
                    e2 = np.where(nw, e3, e2); e3 = np.where(nw, k, e3); v1 = np.where(nw, v2, v1); v2 = np.where(nw, v3, v2); v3 = np.where(nw, VnB[:, k], v3)
                    with np.errstate(all="ignore"): p06[:, k] = np.where(e3 > e2, (k - e3) / (e3 - e2), np.nan)
                    p09[:, k] = (v3 - v1) / 2
                    p25[:, k] = np.where(nw, (vx[:, k] - pvx) / vatr[:, k], np.nan); pvx = np.where(nw, vx[:, k], pvx)
                res[sgn] = (p06, p09, p25, new_)
            up = D > 0
            F["P06a"] = np.where(up, res[1][0], res[-1][0]); F["P09"] = np.where(up, res[1][1], res[-1][1])
            nh, nl = res[1][3], res[-1][3]; F["P25"] = np.where(nh & ~nl, res[1][2], np.where(nl & ~nh, res[-1][2], np.nan))
            roc = (Cc / shift(Cc, 5) - 1) * 1e4; acc = roc - shift(roc, 5); acc[sr.seg != shift(sr.seg.astype(float), 10)] = np.nan; F["P06b"] = sr.back(acc)
        if b in FACTORS["P13"][0]: F["P13"] = X(gapbp) / X(usu("gapbp", gapbp, "sd"))
        if b in FACTORS["S01"][0]:
            s01 = np.full((N, nb), np.nan)
            for k in range(nb):
                ii = np.arange(Tk[k] - 570, -1, -5)[:13][::-1]
                if len(ii) >= 5:
                    r5 = np.diff(np.log(Pc[:, ii]), axis=1); rp = np.nansum(np.where(r5 > 0, r5 ** 2, 0), 1); rn = np.nansum(np.where(r5 < 0, r5 ** 2, 0), 1)
                    with np.errstate(all="ignore"): s01[:, k] = (rp - rn) / (rp + rn) * np.sign(Pc[:, Tk[k] - 570] / S["pc"] - 1)
            F["S01"] = s01
        if b in FACTORS["N04a"][0]:
            Pp = (yH + yL + yC) / 3; R1_ = 2 * Pp - yL; S1_ = 2 * Pp - yH
            F["N04a"] = (B["C"] - Pp[:, None]) / ATR; F["N04b"] = (B["C"] - R1_[:, None]) / ATR; F["N04c"] = (B["C"] - S1_[:, None]) / ATR
        if b in (15, 30):
            H30 = np.nanmax(H.reshape(N, 13, 30), 2); L30 = np.nanmin(L.reshape(N, 13, 30), 2); upr = np.zeros((N, 13)); dnr = np.zeros((N, 13))
            for m_ in range(1, 13): upr[:, m_] = np.where(L30[:, m_] > L30[:, m_ - 1], upr[:, m_ - 1] + 1, 0); dnr[:, m_] = np.where(H30[:, m_] < H30[:, m_ - 1], dnr[:, m_ - 1] + 1, 0)
            mi = (Tk - 570) // 30 - 1; p07 = np.where(upr >= dnr, upr, -dnr)
            F["P07"] = np.where(mi[None, :] >= 0, p07[:, np.clip(mi, 0, 12)], np.nan)
            F["P16a"] = (X(sHc) - X(sLc)) / rng10[:, None]; F["P16b"] = (X(Pc) - dO[:, None]) / rng10[:, None]
            late = tclose > 900; hs = np.full((N, 391), np.nan); hs[:, 331:] = np.fmax.accumulate(H[:, 330:], 1)     # high since 15:00
            F["P18a"] = np.where(late, (X(Pc) - X(sLc)) / (X(sHc) - X(sLc)), np.nan); F["P18b"] = np.where(late, (X(hs) - X(Pc)) / ATR, np.nan)
            x30 = np.full((N, 391), np.nan); x30[:, 30:] = IV[:, 30:] / IV[:, :-30] - 1; xe = x30[EXP]; ue = np.full((N, 391), np.nan); se = np.full((N, 391), np.nan)
            ue[EXP] = usual(xe, "mean"); se[EXP] = usual(xe, "sd"); F["P24a"] = X((x30 - ue) / se)
            nf = np.full((N, nb), np.nan)
            for k in range(nb):
                s0, s1 = (Tk[k] - 30 - 570) // 5, (Tk[k] - 5 - 570) // 5
                if s0 >= 0:
                    sm = {c: np.nansum(FL[c][:, s0:s1 + 1], 1) for c in FL}; tot = sm["call_premium"] + sm["put_premium"]
                    with np.errstate(all="ignore"): nf[:, k] = (sm["call_ask_premium"] + sm["put_ask_premium"] - sm["call_bid_premium"] - sm["put_bid_premium"]) / np.where(tot > 0, tot, np.nan)
            nf[~EXP] = np.nan; F["P24b"] = nf
            r30s = np.full((N, 391), np.nan); r30s[:, 30:] = np.log(SP[:, 30:] / SP[:, :-30]); sg = np.sign(X(r30s)); sg[sg == 0] = np.nan
            ag, ab, cnt_ = np.zeros((N, nb)), np.zeros((N, nb)), np.zeros((N, nb))
            for t in ("XLE", "XLF", "XLK", "SMH", "QQQ", "IWM", "DIA"):
                M_ = MO[t]; rr_ = np.full((N, 391), np.nan); rr_[:, 30:] = np.log(M_["P"][:, 30:] / M_["P"][:, :-30]); x_ = X(rr_)
                cvw = clock(np.nancumsum(np.nan_to_num((M_["H"] + M_["L"] + M_["C"]) / 3 * M_["V"]), 1) / np.where(np.nancumsum(M_["V"], 1) > 0, np.nancumsum(M_["V"], 1), np.nan))
                f_ = np.isfinite(x_) & np.isfinite(X(M_["P"])); ag += np.where(f_, np.sign(x_) == sg, 0); ab += np.where(f_, X(M_["P"]) > X(cvw), 0); cnt_ += f_
            F["P29a"] = np.where((cnt_ >= 5) & np.isfinite(sg), ag / np.where(cnt_ > 0, cnt_, 1), np.nan); F["P29b"] = np.where(cnt_ >= 5, ab / np.where(cnt_ > 0, cnt_, 1), np.nan)
            T15 = np.arange(585, 961, 15); rs15 = np.log(SP[:, T15 - 570] / SP[:, T15 - 585]); num = np.zeros((N, nb)); den = np.zeros((N, nb)); nn = np.zeros((N, nb))
            for t in ("XLE", "XLF", "XLK", "SMH"):
                P_ = MO[t]["P"]; ri = np.log(P_[:, T15 - 570] / P_[:, T15 - 585]); f_ = np.isfinite(ri) & np.isfinite(rs15)
                sxy = np.where(f_, ri * rs15, 0).sum(1); sxx = np.where(f_, rs15 ** 2, 0).sum(1); okd = np.where(f_.sum(1) >= 20, 1.0, np.nan)
                beta = usual((sxy * okd)[:, None], "sum")[:, 0] / usual((sxx * okd)[:, None], "sum")[:, 0]
                r_i = np.full((N, 391), np.nan); r_i[:, 15:] = np.log(P_[:, 15:] / P_[:, :-15]); r_s = np.full((N, 391), np.nan); r_s[:, 15:] = np.log(SP[:, 15:] / SP[:, :-15])
                res_ = X(r_i) - beta[:, None] * X(r_s); f2 = np.isfinite(res_) & np.isfinite(beta)[:, None]
                num += np.where(f2, beta[:, None] * res_, 0); den += np.where(f2, np.abs(beta)[:, None], 0); nn += f2
            F["P30"] = np.where(nn >= 3, num / np.where(den > 0, den, np.nan), np.nan) * 1e4
            sd_ = np.full((N, nb), np.nan); mid = (X(sHc) + X(sLc)) / 2; run = np.zeros(N); prv = np.zeros(N)
            for k in range(nb):                                             # consecutive closes on one side of the session range midpoint, signed
                side = np.sign(B["C"][:, k] - mid[:, k])
                run = np.where((side == prv) & (side != 0), run + 1, np.where(side != 0, 1.0, 0.0)); prv = side; sd_[:, k] = side * run
            F["N06"] = sd_
        if b in FACTORS["S02a"][0]:
            F["S02a"] = X(S02a_c); F["S02b"] = (B["C"] - ypoc[:, None]) / ATR
        if b in (30, 60):
            Rb = B["H"] - B["L"]; F["P08a"] = Rb / usual(Rb, "median"); rc = sr.c(Rb)
            F["P08b"] = sr.back((rc <= roll(rc, 4, np.min, sr.seg)).astype(float) * np.where(np.isfinite(roll(rc, 4, np.min, sr.seg)), 1, np.nan))
            F["P08c"] = sr.back((rc <= roll(rc, 7, np.min, sr.seg)).astype(float) * np.where(np.isfinite(roll(rc, 7, np.min, sr.seg)), 1, np.nan))
            r30p = np.full((N, 391), np.nan); r30p[:, 60:] = rv30[:, 60:] / rv30[:, 30:-30]; F["P19"] = X(r30p)
            T5 = np.arange(575, 961, 5); rS = np.log(SP[:, T5 - 570] / SP[:, T5 - 575]); rT = np.log(MO["TLT"]["P"][:, T5 - 570] / MO["TLT"]["P"][:, T5 - 575])
            fS, fT = rS.ravel(), rT.ravel(); sg5 = np.repeat(S["seg"], 78); okp = np.isfinite(fS) & np.isfinite(fT)
            def rm(x): return roll(np.where(okp, x, np.nan), 24, np.mean, sg5)
            mS, mT = rm(fS), rm(fT); cov = rm(fS * fT) - mS * mT; vS = rm(fS * fS) - mS ** 2; vT = rm(fT * fT) - mT ** 2
            with np.errstate(all="ignore"): cor = (cov / np.sqrt(vS * vT)).reshape(N, 78)
            F["P27a"] = cor[:, (Tk - 575) // 5]
            rT30 = np.full((N, 391), np.nan); rT30[:, 30:] = np.log(MO["TLT"]["P"][:, 30:] / MO["TLT"]["P"][:, :-30]); F["P27b"] = X(rT30) / X(usual(rT30, "sd"))
            hy = np.full((N, 391), np.nan); hy[:, 60:] = np.log(MO["HYG"]["P"][:, 60:] / MO["HYG"]["P"][:, :-60]) - np.log(SP[:, 60:] / SP[:, :-60])
            F["P28"] = (X(hy) - X(usual(hy, "mean"))) / X(usual(hy, "sd"))
            rs60 = np.full((N, 391), np.nan); rs60[:, 60:] = np.log(SP[:, 60:] / SP[:, :-60]); s60 = np.sign(X(rs60)); cnt4 = np.zeros((N, nb)); fin = np.ones((N, nb), bool)
            for t, sgn in (("QQQ", 1), ("DIA", 1), ("IWM", 1), ("TLT", -1)):
                rr_ = np.full((N, 391), np.nan); rr_[:, 60:] = np.log(MO[t]["P"][:, 60:] / MO[t]["P"][:, :-60]); z = sgn * X(rr_) / X(usual(rr_, "sd"))
                fin &= np.isfinite(z); cnt4 += np.where(np.isfinite(z), (np.sign(z) == s60) & (np.abs(z) > 1), 0)
            F["P31"] = np.where(fin & (s60 != 0), cnt4, np.nan)
            F["S03"] = (X(S03x) - X(usu("S03", S03x, "mean"))) / X(usu("S03", S03x, "sd"))
            b15 = bars_of(S, 15)["C"]; ab_ = np.cumsum((b15 > lwH[:, None]).astype(float), 1) - np.cumsum((b15 < lwL[:, None]).astype(float), 1)
            F["N07a"] = (B["C"] - lwH[:, None]) / ATR; F["N07b"] = (B["C"] - lwL[:, None]) / ATR
            F["N07c"] = np.where(np.isfinite(lwH)[:, None], ab_[:, np.clip((Tk - 570) // 15 - 1, 0, 25)], np.nan)
            n9 = [np.full((N, nb), np.nan) for _ in range(3)]; cr_u = usu("cRV", cRVc, "median"); cv_u = usu("cumV", cumVc, "median")
            for j, lst in evday.items():
                big = [m_ for m_, kd in lst if kd in ("FOMC", "CPI", "NFP")]
                if not big: continue
                rel = 840 if 840 in big else max(big); n9[0][j] = rel - Tk; n9[1][j] = cRVc[j, Tk - 570] / cr_u[j, Tk - 570]; n9[2][j] = cumVc[j, Tk - 570] / cv_u[j, Tk - 570]
            F["N09a"], F["N09b"], F["N09c"] = n9
        for k_ in F: assert k_ in FACTORS and b in FACTORS[k_][0], (k_, b)
        miss = [k_ for k_, (bl, _) in FACTORS.items() if b in bl and k_ not in F]; assert not miss, (b, miss)
        tabs[f"{b}m"] = dict(B=B, F=F, ATR=ATR, netA=sr.back(netA), eff=sr.back(eff), dec=np.flatnonzero(Tk < 955))
        log(f"{b}m factors", len(F), round(time.time() - t0))
    # daily reads
    dTR = np.fmax(dH, shift(dC, 1)) - np.fmin(dL, shift(dC, 1)); dTR[~pv] = np.nan
    RVd = np.nansum(lm ** 2, 1); RVd[S["half"]] = np.nan
    har = np.full(N, np.nan); XtX = np.zeros((4, 4)); Xty = np.zeros(4); nobs = 0
    for j in range(N):
        if nobs >= 250:
            x = np.array([1, RVd[j - 1], np.nanmean(RVd[j - 5:j]), np.nanmean(RVd[j - 22:j])])
            if np.isfinite(x).all(): har[j] = x @ np.linalg.solve(XtX, Xty)
        if j >= 22 and np.isfinite(RVd[j]):
            x = np.array([1, RVd[j - 1], np.nanmean(RVd[j - 5:j]), np.nanmean(RVd[j - 22:j])])
            if np.isfinite(x).all(): XtX += np.outer(x, x); Xty += x * RVd[j]; nobs += 1
    vrp = (S["vix"] / 100) ** 2 / 252 - np.array([np.nanmean(RVd[max(0, j - 5):j]) if j >= 5 else np.nan for j in range(N)])
    dts = S["dt"]; dset = set(S["days"]); opex = np.zeros(N); owk = np.zeros(N); mon = np.zeros(N); qop = np.zeros(N); coll = np.zeros(N)
    gfri = {easter(y) - pd.Timedelta(days=2) for y in range(2015, 2025)}
    for y in sorted({d.year for d in dts}):
        for mth in range(1, 13):
            f3 = pd.Timestamp(y, mth, 1) + pd.Timedelta(days=(4 - pd.Timestamp(y, mth, 1).weekday()) % 7 + 14)
            od = f3 - pd.Timedelta(days=1) if f3 in gfri else f3
            for j in np.flatnonzero((dts.year == y) & (dts.month == mth)):
                dd_ = dts[j]
                if dd_ == od: opex[j] = 1; qop[j] = float(mth in (3, 6, 9, 12))
                if dd_.isocalendar()[1] == od.isocalendar()[1] and 2 <= dd_.weekday() and dd_ <= od: owk[j] = 1
            nx = np.flatnonzero(dts > od)
            if len(nx) and (dts[nx[0]] - od).days <= 4: mon[nx[0]] = 1
        for q in (3, 6, 9, 12):
            last = pd.Timestamp(y, q, 1) + pd.offsets.MonthEnd(0)
            while last.weekday() >= 5 or last in gfri: last -= pd.Timedelta(days=1)
            if last.strftime("%Y-%m-%d") in dset:
                j = int(S["pos"][last.strftime("%Y-%m-%d")]); coll[j:j + 3] = 1
                for jj in (j + 1, j + 2):
                    if jj < N and (dts[jj] - last).days > 6: coll[jj] = 0
    drng = dH - dL; p08d = shift(drng, 1) / np.array([np.nanmean(drng[max(0, j - 20):j]) if j >= 20 else np.nan for j in range(N)]); p08d[~pv] = np.nan
    v25 = np.nansum(V[:, 360:385], 1); v25[S["half"]] = np.nan
    p23 = np.log(Pc[:, 385] / Pc[:, 360]) * 1e4 * v25 / usual(v25[:, None], "median")[:, 0]
    DF = {"D0935": dict(P19d=har, P20=vrp, P21a=opex, P21b=owk, P21c=mon, P21d=qop, N11=coll, P08d=p08d), "D1555": dict(P23=p23)}
    log("daily factors", round(time.time() - t0))
    # ------------------------------------------------------------------ rows, contexts, outcomes
    out = {}; full = ~S["half"]
    for name, tb in tabs.items():
        B = tb["B"]; dec = tb["dec"]; Tk = B["T"][dec]; b = int(name[:-1])
        netA, eff = tb["netA"][:, dec], tb["eff"][:, dec]
        tr = np.isin(S["year"], ctx_years)[:, None] & full[:, None] & np.isfinite(netA)
        q1, q2 = np.quantile(netA[tr], [1 / 3, 2 / 3]); em = np.median(eff[tr])
        ctx = np.where((netA >= q2) & (eff >= em), 0, np.where((netA <= q1) & (eff >= em), 1, 2)); ctx[~np.isfinite(netA) | ~np.isfinite(eff)] = -1
        R = {}; TY = {}
        for h in (1, 4):
            Te = np.minimum(Tk + h * b, 955); R[h] = (Pc[:, Te - 570] / Pc[:, Tk - 570] - 1) * 1e4
            mx = np.full((N, len(Tk)), np.nan); mn = np.full((N, len(Tk)), np.nan)
            for k in range(len(Tk)): mx[:, k] = np.nanmax(H[:, Tk[k] - 570:Te[k] - 570], 1); mn[:, k] = np.nanmin(L[:, Tk[k] - 570:Te[k] - 570], 1)
            TY[h] = types(ctx, (Pc[:, Te - 570] - Pc[:, Tk - 570]) / tb["ATR"][:, dec], (Pc[:, Tk - 570] - mn) / tb["ATR"][:, dec], (mx - Pc[:, Tk - 570]) / tb["ATR"][:, dec])
        out[name] = finish(S, name, tb["F"], dec, ctx, R, TY, full, GAM, dict(q1=q1, q2=q2, eff_median=em))
    dOpen, dClose = Pc[:, 0], Pc[:, 385]
    for name in ("D0935", "D1555"):
        Hs, Ls, Cs = dH.copy(), dL.copy(), dC.copy()
        if name == "D1555": Hs = np.nanmax(H[:, :385], 1); Ls = np.nanmin(L[:, :385], 1); Cs = Pc[:, 385]
        # context from 20 daily bars: D0935 uses bars j-20..j-1, D1555 bars j-19..j (today to 15:55)
        Cp = shift(dC, 1); Cp[~pv] = np.nan; TRd = np.fmax(Hs, Cp) - np.fmin(Ls, Cp); mvd = np.abs(Cs - Cp)
        nA = np.full(N, np.nan); ef = np.full(N, np.nan); Ad = np.full(N, np.nan)
        for j in range(N):
            if name == "D0935":                                             # bars j-20 .. j-1 (known before the open)
                lo_ = j - 20
                if lo_ < 1 or S["seg"][lo_ - 1] != S["seg"][j]: continue
                trs = dTR[lo_:j]; mvs = np.abs(np.diff(dC[lo_ - 1:j])); net = dC[j - 1] - dC[lo_ - 1]
            else:                                                           # bars j-19 .. j-1 and today to 15:55
                lo_ = j - 19
                if lo_ < 1 or S["seg"][lo_ - 1] != S["seg"][j]: continue
                trs = np.r_[dTR[lo_:j], TRd[j]]; mvs = np.r_[np.abs(np.diff(dC[lo_ - 1:j])), mvd[j]]; net = Cs[j] - dC[lo_ - 1]
            Ad[j] = np.mean(trs); nA[j] = net / Ad[j]; ef[j] = abs(net) / np.sum(mvs)
        R = {}; TY = {}
        nxt = np.r_[np.arange(1, N), -1]; okn = (nxt >= 0) & np.r_[pv[1:], False] & np.r_[full[1:], False]
        if name == "D0935":
            R[1] = (Pc[:, 65] / Pc[:, 5] - 1) * 1e4; R[4] = (Pc[:, 385] / Pc[:, 5] - 1) * 1e4; base_ = Pc[:, 5]
            path = {1: (5, 65), 4: (5, 385)}; endp = {1: Pc[:, 65], 4: Pc[:, 385]}; PH = {h: np.nanmax(H[:, a:b_], 1) for h, (a, b_) in path.items()}; PL = {h: np.nanmin(L[:, a:b_], 1) for h, (a, b_) in path.items()}
            okr = full.copy()
        else:
            div = np.array([DIV.get(S["days"][nxt[j]], 0.0) if okn[j] else 0.0 for j in range(N)]); nj = np.where(okn, nxt, 0)
            R[1] = np.where(okn, ((Pc[nj, 30] + div) / dClose - 1) * 1e4, np.nan); R[4] = np.where(okn, ((Pc[nj, 385] + div) / dClose - 1) * 1e4, np.nan); base_ = dClose
            endp = {1: Pc[nj, 30] + div, 4: Pc[nj, 385] + div}; PH = {1: np.nanmax(H[nj, :30], 1) + div, 4: np.nanmax(H[nj, :385], 1) + div}; PL = {1: np.nanmin(L[nj, :30], 1) + div, 4: np.nanmin(L[nj, :385], 1) + div}
            okr = full & okn
        tr = np.isin(S["year"], ctx_years) & okr & np.isfinite(nA) & np.isfinite(ef)
        q1, q2 = np.quantile(nA[tr], [1 / 3, 2 / 3]); em = np.median(ef[tr])
        ctx = np.where((nA >= q2) & (ef >= em), 0, np.where((nA <= q1) & (ef >= em), 1, 2)); ctx[~np.isfinite(nA) | ~np.isfinite(ef)] = -1
        for h in (1, 4): TY[h] = types(ctx[:, None], ((endp[h] - base_) / Ad)[:, None], ((base_ - PL[h]) / Ad)[:, None], ((PH[h] - base_) / Ad)[:, None])
        Rr = {h: R[h][:, None] for h in R}
        out[name] = finish(S, name, {k: v[:, None] for k, v in DF[name].items()}, np.array([0]), ctx[:, None], Rr, TY, okr, GAM, dict(q1=q1, q2=q2, eff_median=em))
    log("tables built", {k: len(v["day"]) for k, v in out.items()}, round(time.time() - t0))
    return out, S


def types(ctx, e, au, ad):
    """the 11 outcome types of the v2 prompt (0.5 A thresholds) for the row's context."""
    t = np.zeros(np.shape(e), np.int8)
    up, dn, sd = ctx == 0, ctx == 1, ctx == 2
    t = np.where(up, np.where(e >= 0.5, np.where(au <= 0.5, 1, 2), np.where(e > -0.5, 3, 4)), t)
    t = np.where(dn, np.where(e <= -0.5, np.where(ad <= 0.5, 5, 6), np.where(e < 0.5, 7, 8)), t)
    t = np.where(sd, np.where(np.abs(e) < 0.5, 9, np.where(e >= 0.5, 10, 11)), t)
    t[~np.isfinite(e)] = 0; return t.astype(np.int8)


def finish(S, name, F, dec, ctx, R, TY, dayok, GAM, cuts):
    """rows = (allowed day, decision slot) with a context and both outcomes. Grids keep every day of the table for the shuffle."""
    N = S["N"]; ns = len(dec); fn = sorted(F); dd = np.flatnonzero(dayok)
    good = dayok[:, None] & (ctx >= 0) & np.isfinite(R[1]) & np.isfinite(R[4])
    jj, kk = np.nonzero(good); loc = np.full(N, -1); loc[dd] = np.arange(len(dd))
    Xm = np.stack([F[f][:, dec][jj, kk] for f in fn], 1).astype(np.float32)
    return dict(name=name, fn=fn, moo=np.array([FACTORS.get(f, ([], 0))[1] for f in fn], bool), day=loc[jj], slot=kk, year=S["year"][jj], ctx=ctx[jj, kk].astype(np.int8),
                R1=R[1][jj, kk], R4=R[4][jj, kk], ty1=TY[1][jj, kk], ty4=TY[4][jj, kk], gam=GAM[jj], X=Xm,
                grid1=R[1][dd], grid4=R[4][dd], gyear=S["year"][dd], gdate=S["days"][dd], cuts=cuts, nslot=ns)


# ----------------------------------------------------------------------------------------------------------- engine
def perms(gyear, nsh, seed):
    rng = np.random.default_rng(seed); P = np.empty((nsh + 1, len(gyear)), np.int64); P[0] = np.arange(len(gyear))
    yrs = np.unique(gyear)
    for s in range(1, nsh + 1):
        p = np.arange(len(gyear))
        for y in yrs:
            ii = np.flatnonzero(gyear == y); p[ii] = rng.permutation(ii)
        P[s] = p
    return P


def cutmask(v, tr):
    """top / bottom fifth with cut points from the train rows; a factor with 5 or fewer values: highest vs lowest value."""
    vt = v[tr & np.isfinite(v)]
    if len(vt) < 2 * MIN_SIDE: return None
    u = np.unique(vt)
    if len(u) < 2: return None
    if len(u) <= 5: return ("values", float(u.max()), float(u.min()))
    q20, q80 = np.quantile(vt, [0.2, 0.8])
    if q80 <= q20: return ("values", float(u.max()), float(u.min()))
    return ("fifths", float(q80), float(q20))


def apply_cut(v, c):
    if c[0] == "values": return v == c[1], v == c[2]
    return v >= c[1], v <= c[2]


def gapstats(St, nt, Sb, nb_, Yr):
    """day sums (days x S) for top and bottom -> gap, clustered se, t, per-year gaps, n per year; vectorised over S."""
    Nt, Nb = nt.sum(), nb_.sum()
    with np.errstate(all="ignore"):
        mt, mb = St.sum(0) / Nt, Sb.sum(0) / Nb; gap = mt - mb
        u = (St - nt[:, None] * mt) / Nt - (Sb - nb_[:, None] * mb) / Nb; Dn = int(((nt + nb_) > 0).sum())
        se = np.sqrt(Dn / max(Dn - 1, 1) * (u ** 2).sum(0)); t = gap / se
        nty, nby = Yr @ nt, Yr @ nb_; gy = (Yr @ St) / nty[:, None] - (Yr @ Sb) / nby[:, None]
    return gap, se, t, gy, nty, nby, Nt, Nb, int((nt > 0).sum()), int((nb_ > 0).sum())


def screen_table(T, nsh, seed, edges, log=LOG):
    """train screen with shuffles for every factor x context x horizon of one table; returns cells and the cut points."""
    P = perms(T["gyear"], nsh, seed); S = nsh + 1; out = {}; cuts = {}
    for h in (1, 4):
        grid = T[f"grid{h}"]; nanc = int(np.isnan(grid).sum()); cache = {}
        for fi, f in enumerate(T["fn"]):
            trY = TRAIN_M if T["moo"][fi] else TRAIN; need = 2 if T["moo"][fi] else 3
            if tuple(trY) not in cache:
                rows = np.flatnonzero(np.isin(T["year"], trY))
                days_u, dloc = np.unique(T["day"][rows], return_inverse=True)
                Yr = np.stack([(T["gyear"][days_u] == y).astype(float) for y in trY])
                Ysh = np.empty((len(rows), S), np.float32); sl = T["slot"][rows]; sg = SGN[T["ctx"][rows]]; dr = T["day"][rows]
                for s in range(S): Ysh[:, s] = grid[P[s][dr], sl] * sg
                Ysh[np.isnan(Ysh)] = 0.0; cache[tuple(trY)] = (rows, days_u, dloc, Yr, Ysh)
            rows, days_u, dloc, Yr, Ysh = cache[tuple(trY)]; ND = len(days_u); v = T["X"][rows, fi].astype(float)
            for c in clist(T["name"], h):
                key = (h, f, c); inc = inctx(T["ctx"][rows], c)
                cu = cuts.get((f, c)) or cutmask(v, inc)
                if (f, c) not in cuts: cuts[(f, c)] = cu
                if cu is None: out[key] = None; continue
                top, bot = apply_cut(v, cu); top &= inc; bot &= inc
                ii = np.r_[np.flatnonzero(top), np.flatnonzero(bot)]; gid = np.r_[dloc[top], ND + dloc[bot]]
                A = sparse.csr_matrix((np.ones(len(ii), np.float32), (gid, ii)), shape=(2 * ND, len(rows)))
                SM = np.asarray(A @ Ysh, np.float64); CN = np.asarray(A.sum(1)).ravel()
                gap, se, t, gy, nty, nby, Nt, Nb, Dt, Db = gapstats(SM[:ND], CN[:ND], SM[ND:], CN[ND:], Yr)
                agree = ((nty[:, None] >= MIN_YEAR) & (nby[:, None] >= MIN_YEAR) & (np.sign(gy) == np.sign(gap)[None, :])).sum(0)
                sel = (np.abs(t) >= T_SEL) & (Nt >= MIN_SIDE) & (Nb >= MIN_SIDE) & (Dt >= MIN_DAYS) & (Db >= MIN_DAYS) & (agree >= need)
                out[key] = dict(sel=sel, gap=float(gap[0]), se=float(se[0]), t=float(t[0]), agree=int(agree[0]), Nt=int(Nt), Nb=int(Nb), Dt=Dt, Db=Db,
                                years={y: [None if not np.isfinite(gy[i, 0]) else round(float(gy[i, 0]), 3), int(nty[i]), int(nby[i])] for i, y in enumerate(trY)})
        log(T["name"], "H", h, "screened", "nan grid cells", nanc)
    return out, cuts, P


def gapread(y, day, top, bot):
    """gap, clustered se on rows (y signed outcome)."""
    d_, inv = np.unique(day[top | bot], return_inverse=True); ND = len(d_)
    if top.sum() < 2 or bot.sum() < 2: return None
    dl = np.searchsorted(d_, day)
    St = np.bincount(dl[top], y[top], ND)[:, None]; nt = np.bincount(dl[top], minlength=ND).astype(float)
    Sb = np.bincount(dl[bot], y[bot], ND)[:, None]; nb_ = np.bincount(dl[bot], minlength=ND).astype(float)
    g, se, t, *_ = gapstats(St, nt, Sb, nb_, np.ones((1, ND)))
    return float(g[0]), float(se[0]), int(nt.sum()), int(nb_.sum())


def word(gs, se, edge, alpha, large=False):
    """gs = gap in the train direction. PASS: one-sided p <= alpha and the 95% range reaches the edge; FAIL: whole range below the edge.
    Large-edge cells (Amendment 1): two words only; what is not PASS is NOT RESOLVED."""
    p = float(1 - norm.cdf(gs / se)) if se > 0 else 1.0; hi = gs + 1.96 * se
    w = "FAIL" if hi < edge else "PASS" if p <= alpha else "NOT RESOLVED"
    if large and w == "FAIL": w = "NOT RESOLVED"
    return w, p, [round(gs - 1.96 * se, 3), round(hi, 3)]


def describe(T, rows, top, bot, ysg, h):
    ty = T[f"ty{h}"][rows]
    def grp(g):
        if g.sum() == 0: return None
        vals, cnt = np.unique(ty[g], return_counts=True)
        return dict(n=int(g.sum()), mean_bp=round(float(ysg[g].mean()), 3), hit=round(float((ysg[g] > 0).mean()), 4), types={int(a): round(float(b_) / g.sum(), 4) for a, b_ in zip(vals, cnt)})
    return dict(top=grp(top), bottom=grp(bot))


def judged_read(T, fi, cut, c, h, sign, edge, alpha):
    yrs = JUDGED_M if T["moo"][fi] else JUDGED
    m = np.isin(T["year"], yrs) & inctx(T["ctx"], c); rows = np.flatnonzero(m)
    v = T["X"][rows, fi].astype(float); top, bot = apply_cut(v, cut); top &= np.isfinite(v); bot &= np.isfinite(v)
    y = T[f"R{h}"][rows] * SGN[T["ctx"][rows]]; day = T["day"][rows]
    r = gapread(y, day, top, bot)
    if r is None: return dict(WORD="NOT RESOLVED", note="too few judged rows")
    g, se, nt, nb_ = r; w, p, rng = word(g * sign, se, edge, alpha, form(T["name"], h) == "large")
    res = dict(WORD=w, FORM=form(T["name"], h), gap_bp=round(g, 3), gap_train_dir=round(g * sign, 3), se=round(se, 3), p_one_sided=p, range95=rng, n_top=nt, n_bottom=nb_,
               years={}, gamma={}, contexts={})
    if c == 3:                                                              # pooled cells: the contexts shown as a breakdown only
        for ci in range(3):
            mm = T["ctx"][rows] == ci; q = gapread(y[mm], day[mm], top[mm], bot[mm]); res["contexts"][CTX[ci]] = None if q is None else [round(q[0], 3), round(q[1], 3), q[2], q[3]]
    for yv in yrs:
        mm = T["year"][rows] == yv; q = gapread(y[mm], day[mm], top[mm], bot[mm]); res["years"][yv] = None if q is None else [round(q[0], 3), round(q[1], 3), q[2], q[3]]
    for gname, gv in (("LOW", 1), ("HIGH", 0)):
        mm = T["gam"][rows] == gv; q = gapread(y[mm], day[mm], top[mm], bot[mm]); res["gamma"][gname] = None if q is None else [round(q[0], 3), round(q[1], 3), q[2], q[3]]
    res["shown"] = describe(T, rows, top, bot, y, h)
    return res


def run_engine(tabs, nsh=NSH, seed=SEED, log=LOG):
    out = dict(cells={}, judged={}, scorecards={}, factors={})
    selected = []; screens = {}
    for name, T in tabs.items():
        scr, cuts, P = screen_table(T, nsh, seed, EDGE, log); screens[name] = (scr, cuts)
        for h in (1, 4):
            for c in clist(name, h):
                keys = [(h, f, c) for f in T["fn"] if scr.get((h, f, c)) is not None]
                cnt = np.sum([scr[k]["sel"] for k in keys], 0) if keys else np.zeros(nsh + 1)
                sh = cnt[1:]; cell = f"{name}|{CTX[c]}|H{h}"
                rr = inctx(T["ctx"], c); trn = np.isin(T["year"], TRAIN) & rr; jdg = np.isin(T["year"], JUDGED) & rr; yv = T[f"R{h}"] * SGN[T["ctx"]]
                out["cells"][cell] = dict(FORM=form(name, h), factors_tested=len(keys), n_selected=int(cnt[0]), shuffle_median=float(np.median(sh)), shuffle_p95=float(np.percentile(sh, 95)),
                                          shuffle_max=int(sh.max()), above_shuffle_p95=bool(cnt[0] > np.percentile(sh, 95)), edge_bp=EDGE[(name, h)],
                                          rows_train=int(trn.sum()), rows_judged=int(jdg.sum()),
                                          base_train=dict(mean_bp=round(float(yv[trn].mean()), 3), hit=round(float((yv[trn] > 0).mean()), 4)) if trn.any() else None)
                for k in keys:
                    s_ = scr[k]; out["factors"][f"{cell}|{k[1]}"] = [round(s_["gap"], 3), round(s_["t"], 2), s_["agree"], s_["Nt"], s_["Nb"], bool(s_["sel"][0])]
                    if s_["sel"][0]: selected.append((name, h, c, k[1]))
    K = len(selected); out["n_selected_total"] = K; alpha = 0.05 / K if K else None; out["alpha_per_factor"] = alpha
    out["bonferroni"] = "K = number of factors selected across the whole run, all tables, forms, contexts and horizons (Amendment 1, point 4)"
    for name, h, c, f in selected:
        T = tabs[name]; fi = T["fn"].index(f); s_ = screens[name][0][(h, f, c)]; cut = screens[name][1][(f, c)]; sign = 1.0 if s_["gap"] > 0 else -1.0
        r = judged_read(T, fi, cut, c, h, sign, EDGE[(name, h)], alpha)
        r["train"] = dict(gap_bp=round(s_["gap"], 3), t=round(s_["t"], 2), agree=s_["agree"], years=s_["years"], n_top=s_["Nt"], n_bottom=s_["Nb"]); r["cut"] = cut
        out["judged"][f"{name}|{CTX[c]}|H{h}|{f}"] = r
    # scorecards: cells with 2+ selected factors
    cells = {}
    for name, h, c, f in selected: cells.setdefault((name, h, c), []).append(f)
    cells = {k: v for k, v in cells.items() if len(v) >= 2}; KS = len(cells); out["n_scorecards"] = KS
    for (name, h, c), fs in cells.items():
        T = tabs[name]; rows = np.flatnonzero(inctx(T["ctx"], c)); sc = np.zeros(len(rows))
        for f in fs:
            fi = T["fn"].index(f); s_ = screens[name][0][(h, f, c)]; v = T["X"][rows, fi].astype(float); top, bot = apply_cut(v, screens[name][1][(f, c)])
            sc += np.sign(s_["gap"]) * (top & np.isfinite(v)) - np.sign(s_["gap"]) * (bot & np.isfinite(v))
        allm = all(T["moo"][T["fn"].index(f)] for f in fs); tY, jY = (TRAIN_M, JUDGED_M) if allm else (TRAIN, JUDGED)
        yr = T["year"][rows]; trn = np.isin(yr, tY); hi, lo = np.quantile(sc[trn], [0.8, 0.2])
        onp, onn = (sc >= hi) & (sc > 0), (sc <= lo) & (sc < 0); y = T[f"R{h}"][rows] * SGN[T["ctx"][rows]]; day = T["day"][rows]
        rt = gapread(y[trn], day[trn], onp[trn], onn[trn]); jd = np.isin(yr, jY); rj = gapread(y[jd], day[jd], onp[jd], onn[jd])
        res = dict(factors=fs, thr_hi=float(hi), thr_lo=float(lo), train=None if rt is None else [round(rt[0], 3), round(rt[1], 3), rt[2], rt[3]])
        if rj is None: res["WORD"] = "NOT RESOLVED"; res["note"] = "too few judged rows"
        else:
            w, p, rng = word(rj[0], rj[1], EDGE[(name, h)], 0.05 / KS, form(name, h) == "large"); res.update(FORM=form(name, h),WORD=w, gap_bp=round(rj[0], 3), se=round(rj[1], 3), p_one_sided=p, range95=rng, n_on=rj[2], n_against=rj[3], years={})
            for yv in jY:
                mm = yr == yv; q = gapread(y[mm], day[mm], onp[mm], onn[mm]); res["years"][yv] = None if q is None else [round(q[0], 3), round(q[1], 3), q[2], q[3]]
            res["shown"] = describe(T, rows[jd], onp[jd], onn[jd], y[jd], h)
        out["scorecards"][f"{name}|{CTX[c]}|H{h}"] = res
    words = [v["WORD"] for v in out["judged"].values()]; out["summary"] = {w: words.count(w) for w in ("PASS", "FAIL", "NOT RESOLVED")}
    words = [v["WORD"] for v in out["scorecards"].values()]; out["summary_scorecards"] = {w: words.count(w) for w in ("PASS", "FAIL", "NOT RESOLVED")}
    return out


# ----------------------------------------------------------------------------------------------------------- rehearsal
def year_info():
    """trading-day counts and mean prior-day VIX per year (date and VIX columns only, no prices), for the power line."""
    info = {}
    for y in YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_half_day"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["vix"] = v.L4_vix_prev.to_numpy(); b["di"] = di_of(b.date); b = b[allowed(b.di, [y])]; HO.refuse(b.di.to_numpy(), "fs2 year_info")
        g = b.groupby("di"); info[y] = dict(days=int((g.B_half_day.max() != 1).sum()), vix=float(g.vix.first().mean()))
    return info


def madeup_tables(shape, info, seed=7):
    """made-up tables in the shape of the real ones: same slots, days per year, context shares; noise outcomes; noise factors
    (row-level, persistent within the day, day-constant, 0/1 calendar-like, two needing the 2018-11 data) plus two planted factors."""
    rng = np.random.default_rng(seed); tabs = {}; plant = {}
    for name, sh in shape.items():
        ns = sh["nslot"]; b = {"D0935": 60, "D1555": 390}.get(name, int(name[:-1]) if name.endswith("m") else 1)
        days = [(y, i) for y in YEARS for i in range(info[y]["days"])]; nd = len(days); gyear = np.array([d[0] for d in days])
        sig = 4.0 * np.sqrt(b); vol = np.exp(rng.normal(0, 0.35, nd))[:, None]
        r = rng.normal(0, 1, (nd, ns + 4)) * sig * vol; g1 = r[:, 1:ns + 1].copy(); g4 = np.stack([r[:, k + 1:k + 5].sum(1) for k in range(ns)], 1)
        p = np.array(sh["ctx_share"]); ctx = np.empty((nd, ns), np.int8); ctx[:, 0] = rng.choice(3, nd, p=p)
        for k in range(1, ns):
            stay = rng.random(nd) < 0.9; ctx[:, k] = np.where(stay, ctx[:, k - 1], rng.choice(3, nd, p=p))
        fac = {}
        for i in range(8): fac[f"iid{i}"] = rng.normal(0, 1, (nd, ns))
        for i in range(6):
            x = np.cumsum(rng.normal(0, 1, (nd, ns)) * 0.3, 1) + rng.normal(0, 1, (nd, 1)); fac[f"walk{i}"] = x
        for i in range(4): fac[f"dayc{i}"] = np.repeat(rng.normal(0, 1, (nd, 1)), ns, 1)
        for i in range(2): fac[f"cal{i}"] = np.repeat((rng.random((nd, 1)) < 0.2).astype(float), ns, 1)
        for i in range(2):
            x = rng.normal(0, 1, (nd, ns)); early = np.array([d[0] < "2019" for d in days]); x[early] = np.nan; fac[f"moo{i}"] = x
        fac["PLANT_S"] = rng.normal(0, 1, (nd, ns)); fac["PLANT_W"] = rng.normal(0, 1, (nd, ns))
        z80 = norm.ppf(0.8)
        sd1, sd4 = float(np.std(g1)), float(np.std(g4)); ntr = sum(info[y]["days"] for y in TRAIN) * ns * p.min() * 0.2
        # Amendment 1: both planted factors act in every context (signed by the row's context), so they exist in every cell form.
        # Strong: t about 8+ per context even at H4, and a gap of at least 2 x the larger edge of the two horizons. Weak: gap = the H1 edge.
        dS = max(4.0 * sd4 * np.sqrt(2 / ntr), EDGE[(name, 1)], EDGE[(name, 4)])
        dW = EDGE[(name, 1)] / 2
        for f, dlt in (("PLANT_S", dS), ("PLANT_W", dW)):
            x = fac[f]; eff = np.where(x >= z80, dlt, np.where(x <= -z80, -dlt, 0.0)) * SGN[ctx]
            g1 += eff; g4 += eff
        plant[name] = dict(strong_gap_bp=round(2 * dS, 3), weak_gap_bp=round(2 * dW, 3), contexts="all", noise_sd_bp_H1=round(sd1, 3), noise_sd_bp_H4=round(sd4, 3))
        fn = sorted(fac); X = np.stack([fac[f].ravel() for f in fn], 1).astype(np.float32)
        jj, kk = np.divmod(np.arange(nd * ns), ns)
        tabs[name] = dict(name=name, fn=fn, moo=np.array([f.startswith("moo") for f in fn]), day=jj, slot=kk, year=gyear[jj], ctx=ctx.ravel(), R1=g1.ravel(), R4=g4.ravel(),
                          ty1=np.zeros(nd * ns, np.int8), ty4=np.zeros(nd * ns, np.int8), gam=rng.choice([0, 1], nd)[jj].astype(np.int8), X=X,
                          grid1=g1, grid4=g4, gyear=gyear, gdate=np.array([f"{d[0]}-{d[1]:03d}" for d in days]), nslot=ns)
    return tabs, plant


def power_line(tabs, info, K=50, ndraw=20000, seed=11):
    """chance that a factor with a true gap equal to the smallest edge is selected on train AND passes on judged.
    Day-clustered standard errors are measured on the 2016 + 2018 dry-run rows with outcomes shuffled by whole days (no real link left),
    scaled to each year by its trading days and mean prior-day VIX; then year gaps are drawn as normals."""
    rng = np.random.default_rng(seed); vref = np.mean([info[y]["vix"] for y in ("2016", "2018")]); res = {}; za = norm.ppf(1 - 0.05 / K)
    MULT = np.r_[np.arange(1, 4, 0.25), np.arange(4, 8, 0.5), np.arange(8, 16.01, 1)]   # true gap as a multiple of the edge, to find the gap for 50% / 80%
    for name, T in tabs.items():
        P = perms(T["gyear"], 1, 99)[1]
        for h in (1, 4):
            G = EDGE[(name, h)]
            for variant, cl in (("as_designed", [0, 1, 2]), ("amendment1_" + form(name, h), clist(name, h))):
                cellp = []; meas = {}; gap50 = []; gap80 = []
                for fi, f in enumerate(T["fn"]):                            # measured standard errors (2016 + 2018, outcomes shuffled by whole days)
                    for c in cl:
                        rows = np.flatnonzero(T["ctx"] == c) if c < 3 else np.arange(len(T["day"])); v = T["X"][rows, fi].astype(float); cu = cutmask(v, np.ones(len(rows), bool))
                        if cu is None: continue
                        top, bot = apply_cut(v, cu); top &= np.isfinite(v); bot &= np.isfinite(v)
                        y = np.nan_to_num(T[f"grid{h}"][P[T["day"][rows]], T["slot"][rows]] * SGN[T["ctx"][rows]]); u, rt, rb = [], [], []
                        for yv in ("2016", "2018"):
                            mm = T["year"][rows] == yv; q = gapread(y[mm], T["day"][rows][mm], top[mm], bot[mm]); nd_ = info[yv]["days"] * (info[yv]["vix"] / vref) ** -2
                            if q is not None and q[1] > 0 and min(q[2], q[3]) >= MIN_YEAR: u.append(q[1] ** 2 * nd_); rt.append(q[2] / info[yv]["days"]); rb.append(q[3] / info[yv]["days"])
                        if u and not T["moo"][fi]: meas[(f, c)] = (np.mean(u), np.mean(rt), np.mean(rb))
                for fi, f in enumerate(T["fn"]):
                    moo = T["moo"][fi]; trY = TRAIN_M if moo else TRAIN; jY = JUDGED_M if moo else JUDGED; need = 2 if moo else 3
                    for c in cl:
                        key = f"{variant}|{name}|{CTX[c]}|H{h}|{f}"
                        if (f, c) in meas: (u, rt, rb), approx = meas[(f, c)], False
                        else:                                               # 2018-11 factors (about 8 usable days in the dry run): median of the measured factors of the cell
                            mc = [meas[k] for k in meas if k[1] == c]
                            if not mc or not moo: res[key] = None; continue
                            (u, rt, rb), approx = tuple(np.median(np.array(mc), 0)), True
                        def yse(yy): return np.sqrt(u / info[yy]["days"]) * info[yy]["vix"] / vref
                        st = np.array([yse(yy) for yy in trY]); sj = np.array([yse(yy) for yy in jY]); wt = np.array([info[yy]["days"] for yy in trY], float); wj = np.array([info[yy]["days"] for yy in jY], float)
                        wt /= wt.sum(); wj /= wj.sum(); nty = np.array([rt * info[yy]["days"] for yy in trY]); nby = np.array([rb * info[yy]["days"] for yy in trY])
                        sp = np.sqrt((wt ** 2 * st ** 2).sum()); sjp = np.sqrt((wj ** 2 * sj ** 2).sum()); zt = rng.normal(0, 1, (ndraw, len(trY))); zj = rng.normal(0, 1, ndraw)
                        pws = []
                        for g_ in MULT * G:
                            gy = g_ + zt * st; gp = gy @ wt
                            agree = ((np.sign(gy) == np.sign(gp)[:, None]) & (nty >= MIN_YEAR) & (nby >= MIN_YEAR)).sum(1)
                            sel = (np.abs(gp / sp) >= T_SEL) & (agree >= need) & (nty.sum() >= MIN_SIDE) & (nby.sum() >= MIN_SIDE)
                            gj = g_ + zj * sjp; pas = (gp > 0) & (gj / sjp >= za) & (gj + 1.96 * sjp >= G)    # same PASS for all forms (large: no FAIL word, same PASS)
                            pws.append(float((sel & pas).mean()))
                        pw = pws[0]; cellp.append(pw)
                        g50 = next((float(m * G) for m, p_ in zip(MULT, pws) if p_ >= 0.5), None); g80 = next((float(m * G) for m, p_ in zip(MULT, pws) if p_ >= 0.8), None)
                        gap50.append(g50 if g50 is not None else np.inf); gap80.append(g80 if g80 is not None else np.inf)
                        res[key] = dict(power=round(pw, 3), se_train_pooled=round(sp, 3), se_judged_pooled=round(sjp, 3), se_borrowed=approx, rows_top_train=int(nty.sum()),
                                        edge=G, gap_for_50pct=g50, gap_for_80pct=g80)
                res[f"{name}|H{h}|{variant}|SUMMARY"] = dict(edge_bp=G, cells=len(cellp), median_power=round(float(np.median(cellp)), 3) if cellp else None,
                                                             share_cells_ge_50=round(float(np.mean(np.array(cellp) >= 0.5)), 3) if cellp else None,
                                                             median_gap_for_50pct=float(np.median(gap50)) if gap50 else None, median_gap_for_80pct=float(np.median(gap80)) if gap80 else None)
    return res


def rehearse():
    rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"))
    info = year_info(); rep["year_info"] = info; LOG("year info", info)
    # 1. dry run of the builder on train years 2016 + 2018 only
    tabs, S = build(["2016", "2018"], ["2016", "2018"])
    dry = {}
    for name, T in tabs.items():
        n = len(T["day"]); cs = [float(np.mean(T["ctx"] == c)) for c in range(3)]
        dry[name] = dict(rows=n, days=int(len(T["gyear"])), rows_per_year={y: int((T["year"] == y).sum()) for y in ("2016", "2018")}, ctx_share=[round(x, 4) for x in cs], cuts=T["cuts"],
                         missing={f: round(float(np.mean(~np.isfinite(T["X"][:, i]))), 4) for i, f in enumerate(T["fn"])},
                         missing_2018_from_dec={f: round(float(np.mean(~np.isfinite(T["X"][(T["year"] == "2018") & (np.array(T["gdate"])[T["day"]] >= "2018-12-20"), i]))), 4)
                                                for i, f in enumerate(T["fn"]) if T["moo"][i]})
    rep["dry_run"] = dry; LOG("dry run", {k: (v["rows"], v["ctx_share"]) for k, v in dry.items()})
    # 2. power line (outcomes shuffled by whole days before any use; no real gap is computed or printed)
    rep["power"] = power_line(tabs, info); LOG("power", {k: v for k, v in rep["power"].items() if k.endswith("SUMMARY")})
    rep["power_dead"] = sorted(k for k, v in rep["power"].items() if not k.endswith("SUMMARY") and (v is None or v["gap_for_50pct"] is None))
    # 3. engine on made-up data, same shape
    shape = {k: dict(nslot=tabs[k]["nslot"], ctx_share=[max(0.05, x) for x in dry[k]["ctx_share"]]) for k in tabs}
    for k in shape: s_ = np.array(shape[k]["ctx_share"]); shape[k]["ctx_share"] = list(s_ / s_.sum())
    del tabs
    mt, plant = madeup_tables(shape, info); rep["madeup_plant"] = plant; t0 = time.time()
    eng = run_engine(mt, log=LOG); rep["madeup_engine_seconds"] = round(time.time() - t0)
    chk = {}
    for name in mt:
        strong, weak = {}, {}
        for h in (1, 4):
            for c in clist(name, h):
                k = f"{name}|{CTX[c]}|H{h}"; jS = eng["judged"].get(k + "|PLANT_S"); jW = eng["judged"].get(k + "|PLANT_W")
                strong[k] = [form(name, h), None if jS is None else jS["WORD"], None if jS is None else jS["gap_bp"]]; weak[k] = None if jW is None else jW["WORD"]
        noise_sel = {cell: sum(1 for k, v in eng["factors"].items() if k.startswith(cell + "|") and v[5] and "PLANT" not in k) for cell in eng["cells"] if cell.startswith(name + "|")}
        chk[name] = dict(strong=strong, weak_selected_word=weak,
                         noise_selected=noise_sel, cells={cell: [v["n_selected"], v["shuffle_median"], v["shuffle_p95"], v["shuffle_max"]] for cell, v in eng["cells"].items() if cell.startswith(name + "|")},
                         noise_pass=[k for k, v in eng["judged"].items() if k.startswith(name + "|") and "PLANT" not in k and v["WORD"] == "PASS"],
                         words_used={k: v["WORD"] for k, v in eng["judged"].items() if k.startswith(name + "|")})
    rep["madeup_checks"] = chk; rep["madeup_summary"] = dict(n_selected_total=eng["n_selected_total"], alpha=eng["alpha_per_factor"], judged=eng["summary"], scorecards=eng["summary_scorecards"])
    ok_a = all(s[1] == "PASS" for v in chk.values() for s in v["strong"].values())
    rep["large_cells_never_FAIL"] = all(v["WORD"] != "FAIL" for k, v in list(eng["judged"].items()) + list(eng["scorecards"].items()) if v.get("FORM") == "large")
    ok_b = all(not v["noise_pass"] for v in chk.values()) and all(v["noise_selected"][cell] <= chk[n]["cells"][cell][3] for n, v in chk.items() for cell in v["noise_selected"])
    rep["REHEARSAL"] = dict(planted_selected_and_PASS_every_cell=ok_a, coins_inside_shuffle_range_and_no_PASS=ok_b, large_cells_never_FAIL=rep["large_cells_never_FAIL"])
    json.dump(rep, open(REH, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


def run():
    assert not os.path.exists(RES), "run already"
    t0 = time.time(); tabs, S = build(YEARS, TRAIN)
    for T in tabs.values(): HO.refuse(di_of(T["gdate"]), "fs2 rows")
    out = run_engine(tabs); out["rows"] = {k: len(v["day"]) for k, v in tabs.items()}; out["context_cuts"] = {k: v["cuts"] for k, v in tabs.items()}
    out["seconds"] = round(time.time() - t0)
    json.dump(out, open(RES, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(RES, 0o444)
    LOG("selected", out["n_selected_total"], "judged", out["summary"], "scorecards", out["summary_scorecards"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "rehearse": rehearse()
    elif mode == "run": run()
    else: raise SystemExit("mode: rehearse | run")
