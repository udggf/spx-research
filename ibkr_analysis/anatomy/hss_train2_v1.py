#!/usr/bin/env python3
"""PREREG_2026-12-06_hourly-4h-scoreboard_v1.md: combinations (1-3) of 48 conditions on 1h / 4h / daily bars at the close of each 1h bar; outcome = +-0.5 daily
ATR20 first touch within 390 session minutes; one case a day per combination (its first firing). Discovery SPY 2016-2020; confirmation 2022-2025 on eight funds;
luck check by 20 runs with outcomes shifted by whole days (shared offset across funds). Writes hss/hss_result_v1.json, hss/hss_detail_v1.csv."""
import os, sys, json, glob, itertools, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); OUT = os.path.join(HERE, "hss"); os.makedirs(OUT, exist_ok=True); T00 = time.time()
P = lambda *a: print(*a, f"[{time.time() - T00:.0f}s]", flush=True)  # noqa: E731
FUNDS = ["SPY", "QQQ", "DIA", "IWM", "XLE", "XLF", "XLK", "SMH"]
D_LO, D_HI, D_MID, C_LO, C_HI, NPLAC, X_ATR, HZ = 20160101, 20201222, 20181231, 20220110, 20251119, 20, 0.5, 390
HB = [(0, 60), (60, 120), (120, 180), (180, 240), (240, 300), (300, 360), (360, 390)]          # 1h bars as minute slices of 09:31..16:00 (index 0 = the 09:31 bar)
FB = [(0, 240), (240, 390)]                                                                     # 4h bars
TF = ["T1", "T2", "T3", "T4", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "C1", "C2", "C3", "C4", "C5", "C6"]
NAMES = ["H" + k for k in TF] + ["F" + k for k in TF] + ["D1", "D2", "D3", "D4", "K1", "K2", "K3", "K4"]
PAIRS = [("T1", "T2"), ("T3", "T4"), ("S1", "S2"), ("S3", "S4"), ("S5", "S6"), ("S7", "S8"), ("S9", "S10"), ("C1", "C2"), ("C3", "C4"), ("C5", "C6")]
CONTRA = [(p + a, p + b) for p in "HF" for a, b in PAIRS] + [("D1", "D2"), ("D3", "D4")] + list(itertools.combinations(["K1", "K2", "K3", "K4"], 2))


EARLY = {20161125, 20170703, 20171124, 20180703, 20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20211126, 20221125, 20230703, 20231124,
         20240703, 20241129, 20241224, 20250703}                                                       # review 2: NYSE 13:00 closes (moomoo keeps after-hours prints)
import spy_clean_wicks_v1 as WK                                                                         # review 4: bad-print wick clamp (rule built on SPY; applied to every fund)
WICKS = {}


def load_min(f):
    """Regular-session 1-minute bars as (days, O, H, L, C) with shape (n, 390); early closes and days missing the 09:31 or 16:00 bar are dropped."""
    fs = sorted(glob.glob(os.path.join(H, "mm", "in", "moomoo", "1m", f, "*.parquet")))
    m = pd.concat([pd.read_parquet(x, columns=["time_key", "open", "high", "low", "close"]) for x in fs], ignore_index=True)
    if f == "SPY":
        tm = pd.to_datetime(m["time_key"]); m = m[(tm.dt.year * 10000 + tm.dt.month * 100 + tm.dt.day) >= 20181120]   # review 3: one source per day
        old = pd.concat([pd.read_parquet(x) for x in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
        t0 = pd.to_datetime(old["time_key"]); old = old[(t0.dt.year * 10000 + t0.dt.month * 100 + t0.dt.day) < 20181120]
        m = pd.concat([old[["time_key", "open", "high", "low", "close"]], m], ignore_index=True)
    t = pd.to_datetime(m["time_key"]); m["di"] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(np.int64); m["mm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    m = m[(m["mm"] >= 571) & (m["mm"] <= 960) & HO.keep(m["di"].to_numpy()) & ~m["di"].isin(EARLY)].drop_duplicates(["di", "mm"], keep="last")
    X = WK.clean(m.rename(columns={"di": "date", "mm": "m", "open": "o", "high": "h", "low": "l", "close": "c"})[["date", "m", "o", "h", "l", "c"]])
    WICKS[f] = X.attrs["n_clamped"]; m = X.rename(columns={"date": "di", "m": "mm", "o": "open", "h": "high", "l": "low", "c": "close"})
    piv = {k: m.pivot(index="di", columns="mm", values=k).reindex(columns=range(571, 961)) for k in ("open", "high", "low", "close")}
    ok = piv["close"][571].notna() & piv["close"][960].notna(); days = piv["close"].index[ok].to_numpy()
    C = piv["close"].loc[ok].ffill(axis=1).to_numpy(float)                                                   # a minute with no trade carries the last close
    O, Hh, L = (np.where(np.isnan(piv[k].loc[ok].to_numpy(float)), C, piv[k].loc[ok].to_numpy(float)) for k in ("open", "high", "low"))
    return days, O, Hh, L, C


def ewm(x, span=None, alpha=None): return pd.Series(x).ewm(span=span, alpha=alpha, adjust=False).mean().to_numpy()


def feats(o, h, l, c):
    """The 20 per-frame conditions on a bar series (completed bars), and a warm-up mask."""
    n = len(c); S = pd.Series(c); e8, e20, e60 = ewm(c, 8), ewm(c, 20), ewm(c, 60)
    d = np.diff(c, prepend=np.nan); ag, al = ewm(np.where(d > 0, d, 0.0), alpha=1 / 6), ewm(np.where(d < 0, -d, 0.0), alpha=1 / 6)
    rsi6 = np.where(al > 0, 100 - 100 / (1 + ag / np.where(al > 0, al, 1)), 100.0)
    mid, sd = S.rolling(20).mean().to_numpy(), S.rolling(20).std(ddof=0).to_numpy()
    def rsv(k):
        hh, ll = pd.Series(h).rolling(k).max().to_numpy(), pd.Series(l).rolling(k).min().to_numpy()
        return np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    r9 = rsv(9); K = np.full(n, 50.0); Dd = np.full(n, 50.0)
    for i in range(1, n): K[i] = (2 * K[i - 1] + r9[i]) / 3; Dd[i] = (2 * Dd[i - 1] + K[i]) / 3
    J = 3 * K - 2 * Dd; n8, n21, n55 = ewm(ewm(rsv(8), alpha=1 / 3), alpha=1 / 3), ewm(rsv(21), alpha=1 / 5), ewm(rsv(55), alpha=1 / 5)
    cp, op = np.r_[np.nan, c[:-1]], np.r_[np.nan, o[:-1]]; c2, c3 = np.r_[np.nan, np.nan, c[:-2]], np.r_[np.nan, np.nan, np.nan, c[:-3]]
    ret = c / cp - 1; sdr = pd.Series(ret).shift(1).rolling(20).std(ddof=1).to_numpy()
    body, rng = np.abs(c - o), h - l; lw, uw = np.minimum(o, c) - l, h - np.maximum(o, c); pos = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)
    F = {"T1": c > e20, "T2": c < e20, "T3": (e8 > e20) & (e20 > e60), "T4": (e8 < e20) & (e20 < e60), "S1": rsi6 < 20, "S2": rsi6 > 80,
         "S3": c < mid - 2 * sd, "S4": c > mid + 2 * sd, "S5": J < 0, "S6": J > 100, "S7": (n8 < 15) & (n21 < 15) & (n55 < 15), "S8": (n8 > 85) & (n21 > 85) & (n55 > 85),
         "S9": (c < cp) & (cp < c2) & (c2 < c3), "S10": (c > cp) & (cp > c2) & (c2 > c3),
         "C1": (lw >= 2 * body) & (pos >= 0.5) & (rng > 0), "C2": (uw >= 2 * body) & (pos <= 0.5) & (rng > 0),
         "C3": (c > o) & (cp < op) & (c >= op) & (o <= cp), "C4": (c < o) & (cp > op) & (o >= cp) & (c <= op), "C5": ret <= -1.5 * sdr, "C6": ret >= 1.5 * sdr}
    warm = (np.arange(n) >= 80) & np.isfinite(sdr) & np.isfinite(mid)
    return np.column_stack([np.nan_to_num(np.asarray(F[k], float)) > 0 for k in TF]), warm


def bars(O, Hh, L, C, B):
    n = len(C); idx = [(d, s, e) for d in range(n) for s, e in B]
    o = np.array([O[d, s] for d, s, e in idx]); h = np.array([Hh[d, s:e].max() for d, s, e in idx]); l = np.array([L[d, s:e].min() for d, s, e in idx]); c = np.array([C[d, e - 1] for d, s, e in idx])
    return o, h, l, c


def segment(days, O, Hh, L, C):
    """Decisions of one contiguous segment: features (n, 7, 48), feature mask, outcomes up / dn and outcome mask (n, 7)."""
    n = len(days); Mh, wh = feats(*bars(O, Hh, L, C, HB)); Mf, wf = feats(*bars(O, Hh, L, C, FB))
    nxt_ok = np.array([d + 1 < n and NEXT_SES.get(int(days[d])) == int(days[d + 1]) for d in range(n)])          # review 5
    dO, dH, dL, dC = O[:, 0], Hh.max(1), L.min(1), C[:, -1]; dCp = np.r_[np.nan, dC[:-1]]
    tr = np.nanmax(np.c_[dH - dL, np.abs(dH - dCp), np.abs(dL - dCp)], 1); atr = pd.Series(tr).rolling(20).mean().to_numpy()
    sma200 = pd.Series(dC).rolling(200).mean().to_numpy(); dd = np.diff(dC, prepend=np.nan)
    ag, al = ewm(np.where(dd > 0, dd, 0.0), alpha=1 / 14), ewm(np.where(dd < 0, -dd, 0.0), alpha=1 / 14); rsi14 = np.where(al > 0, 100 - 100 / (1 + ag / np.where(al > 0, al, 1)), 100.0); rsi14[:28] = np.nan
    M = np.zeros((n, 7, len(NAMES)), bool); fe = np.zeros((n, 7), bool); up = np.zeros((n, 7), bool); dn = np.zeros((n, 7), bool); ok = np.zeros((n, 7), bool); amb = 0
    Hf, Lf = Hh.reshape(-1), L.reshape(-1)
    for d in range(1, n):
        q = d - 1                                                                                        # daily conditions: days before
        dl = [dC[q] > sma200[q], dC[q] < sma200[q], rsi14[q] < 30, rsi14[q] > 70]
        dok = np.isfinite(sma200[q]) and np.isfinite(rsi14[q]) and np.isfinite(atr[q])
        for k in range(7):
            ih = d * 7 + k; jf = d * 2 - 1 if k <= 2 else (d * 2 if k <= 5 else d * 2 + 1)            # last COMPLETED 4h bar at the close of 1h bar k
            M[d, k, :20] = Mh[ih]; M[d, k, 20:40] = Mf[jf]; M[d, k, 40:44] = dl; M[d, k, 44 + (0 if k <= 1 else 1 if k <= 3 else 2 if k <= 5 else 3)] = True
            fe[d, k] = bool(dok and wh[ih] and wf[jf])
            e = HB[k][1] - 1; g0 = d * 390 + e + 1
            if g0 + HZ > n * 390 or not np.isfinite(atr[q]) or not nxt_ok[d]: continue       # review 1: outcome needs only ATR; review 5: next array day = next session
            P0 = C[d, e]; X = X_ATR * atr[q]; ub, lb = P0 + X, P0 - X; hu = Hf[g0:g0 + HZ] >= ub; hd = Lf[g0:g0 + HZ] <= lb
            fu = int(np.argmax(hu)) if hu.any() else 10 ** 6; fd = int(np.argmax(hd)) if hd.any() else 10 ** 6
            ok[d, k] = True
            if fu == fd and fu < 10 ** 6: amb += 1; continue
            up[d, k] = fu < fd; dn[d, k] = fd < fu
    M &= fe[:, :, None]
    return dict(days=days, M=M, up=up, dn=dn, ok=ok, fe=fe, amb=amb, next_missing=int((~nxt_ok[:-1]).sum()))


SD = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", "SPY_none.parquet"), columns=["time_key"]); _t = pd.to_datetime(SD["time_key"])
SES = sorted(set((_t.dt.year * 10000 + _t.dt.month * 100 + _t.dt.day).astype(int)))                     # exchange sessions (half days included)
NEXT_SES = {a: b for a, b in zip(SES[:-1], SES[1:])}


def build(f, lo, hi):
    days, O, Hh, L, C = load_min(f); w = (days >= lo) & (days <= hi); days, O, Hh, L, C = days[w], O[w], Hh[w], L[w], C[w]
    gaps = np.where(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)[0]; out, s = [], 0
    for e in list(gaps + 1) + [len(days)]:
        if e - s > 300: out.append(segment(days[s:e], O[s:e], Hh[s:e], L[s:e], C[s:e]))
        s = e
    return out


def combos():
    ix = {k: i for i, k in enumerate(NAMES)}; bad = {frozenset((ix[a], ix[b])) for a, b in CONTRA}; out = []
    for r in (1, 2, 3):
        for c in itertools.combinations(range(len(NAMES)), r):
            if not any(frozenset(p) in bad for p in itertools.combinations(c, 2)): out.append(c)
    return out


def first_cases(seg, cs, y):
    """For each combination: (case-day mask (n, k), outcome of its first firing that day (n, k))."""
    M, ok = seg["M"], seg["ok"]; A = np.ones(M.shape[:2] + (len(cs),), bool)
    for j, c in enumerate(cs):
        a = M[:, :, c[0]] & ok
        for t in c[1:]: a = a & M[:, :, t]
        A[:, :, j] = a
    first = A & (np.cumsum(A, axis=1) == 1); return first.any(1), (first & y[:, :, None]).any(1)


def disc_stats(segs, cs, CH=1500):
    out = {"UP": [], "DOWN": []}; days = np.concatenate([s["days"] for s in segs]); h1 = days <= D_MID
    for i in range(0, len(cs), CH):
        ch = cs[i:i + CH]
        for dirn, key in (("UP", "up"), ("DOWN", "dn")):
            F_ = [first_cases(s, ch, s[key]) for s in segs]; f = np.concatenate([a for a, _ in F_]); y = np.concatenate([b for _, b in F_])
            out[dirn].append(np.stack([f.sum(0), y.sum(0), f[h1].sum(0), y[h1].sum(0), f[~h1].sum(0), y[~h1].sum(0)], 1))
    base = {d: float(np.concatenate([s[k][s["ok"] & s["fe"]] for s in segs]).mean()) for d, k in (("UP", "up"), ("DOWN", "dn"))}   # review 1
    return {d: np.concatenate(v, 0) for d, v in out.items()}, base


def passes(st):
    n, h, n1, h1, n2, h2 = st.T
    with np.errstate(invalid="ignore", divide="ignore"):
        return (n >= 40) & (h / np.maximum(n, 1) >= 0.70) & (n1 >= 10) & (n2 >= 10) & (h1 / np.maximum(n1, 1) >= 0.60) & (h2 / np.maximum(n2, 1) >= 0.60)


def confirm(conf, cs, sel, keep_detail, disc_info):
    surv, detail = [], []
    if not sel: return surv, detail
    base = {f: {"UP": float(np.concatenate([s["up"][s["ok"] & s["fe"]] for s in v]).mean()), "DOWN": float(np.concatenate([s["dn"][s["ok"] & s["fe"]] for s in v]).mean())} for f, v in conf.items()}   # review 1
    for dirn, j in sel:
        rows = []
        for f, v in conf.items():
            for s in v:
                fm, y = first_cases(s, [cs[j]], s["up" if dirn == "UP" else "dn"]); w = (s["days"] >= C_LO) & (s["days"] <= C_HI) & fm[:, 0]
                rows.append(pd.DataFrame({"d": s["days"][w], "f": f, "y": y[w, 0].astype(float), "b": base[f][dirn]}))
        R = pd.concat(rows, ignore_index=True)
        if not len(R): continue
        g = R.groupby("d").agg(y=("y", "mean"), b=("b", "mean")); yy = g["y"].to_numpy()
        bi = np.random.default_rng(j * 2 + (dirn == "UP")).integers(0, len(yy), (2000, len(yy))); lo = float(np.percentile(yy[bi].mean(1), 2.5))
        rate, bse = float(yy.mean()), float(g["b"].mean()); per = R.groupby("f").agg(n=("y", "size"), r=("y", "mean"), b=("b", "first"))
        spy = per.loc["SPY"] if "SPY" in per.index else None; above = int(((per["n"] >= 5) & (per["r"] > per["b"])).sum())
        ok = rate >= 0.60 and lo >= bse + 0.05 and spy is not None and spy["n"] >= 15 and spy["r"] >= 0.55 and above >= 5
        if ok: surv.append((dirn, j))
        if keep_detail: detail.append(dict(dir=dirn, combo="+".join(NAMES[k] for k in cs[j]), **disc_info[(dirn, j)], conf_dates=int(len(yy)), conf_rate=rate, conf_lo95=lo,
                                           conf_base=bse, spy_n=int(spy["n"]) if spy is not None else 0, spy_rate=float(spy["r"]) if spy is not None else None, funds_above=above,
                                           survivor=bool(ok), per_fund={k: [int(v.n), round(float(v.r), 3), round(float(v.b), 3)] for k, v in per.iterrows()}))
    return surv, detail


def run(disc, conf, cs, keep_detail=False):
    st, base = disc_stats(disc, cs); sel, info = [], {}
    for dirn in ("UP", "DOWN"):
        for j in np.where(passes(st[dirn]))[0]:
            sel.append((dirn, int(j))); n, h = st[dirn][j, :2]; info[(dirn, int(j))] = dict(disc_n=int(n), disc_rate=float(h / n), disc_base=base[dirn])
    surv, detail = confirm(conf, cs, sel, keep_detail, info); return sel, surv, detail, base, st


def shift_seg(s, k):
    o = dict(s); o["up"], o["dn"], o["ok"] = (np.roll(s[x], k, axis=0) for x in ("up", "dn", "ok")); return o


def shifted(disc, conf, rng):
    D = []
    for s in disc:
        n = len(s["days"]); assert n > 600; D.append(shift_seg(s, int(rng.integers(250, n - 250))))
    nseg = {len(v) for v in conf.values()}; assert nseg == {1}, nseg
    grid = np.unique(np.concatenate([v[0]["days"] for v in conf.values()])); n = len(grid); assert n > 600; k = int(rng.integers(250, n - 250)); C = {}
    for f, v in conf.items():
        s = v[0]; src = grid[(np.searchsorted(grid, s["days"]) - k) % n]; i = np.minimum(np.searchsorted(s["days"], src), len(s["days"]) - 1); hit = s["days"][i] == src
        o = dict(s); o["up"], o["dn"], o["ok"] = (np.where(hit[:, None], s[x][i], False) for x in ("up", "dn", "ok")); C[f] = [o]
    return D, C


if __name__ == "__main__":
    cs = combos(); disc = build("SPY", D_LO, D_HI); conf = {f: build(f, C_LO, C_HI) for f in FUNDS}
    assert not any(int(x) in EARLY for v in list(conf.values()) + [disc] for s in v for x in s["days"]), "an early-close day survived"   # review 2
    for v in list(conf.values()) + [disc]:
        for s in v: assert HO.keep(s["days"]).all()
    P("[hss] combos", len(cs), "| discovery segments", [(int(s["days"][0]), int(s["days"][-1]), len(s["days"]), int(s["ok"].sum()), s["amb"]) for s in disc],
      "| confirmation", {f: [(int(s["days"][0]), int(s["days"][-1]), len(s["days"]), int((s["ok"] & s["fe"]).sum()), s["next_missing"]) for s in v] for f, v in conf.items()}, "| wicks clamped", WICKS, "| disc next-session gaps", [s["next_missing"] for s in disc])
    assert len(disc) == 1 and all(len(v) == 1 for v in conf.values()), "segments: expected one discovery and one confirmation segment per fund"
    _ = shifted(disc, conf, np.random.default_rng(0))                                                     # smoke test of the luck-check code before any rate
    if os.environ.get("HSS_DRY") == "1": raise SystemExit("dry run: data and features only, no rates computed")
    sel, surv, detail, base, st = run(disc, conf, cs, keep_detail=True); P("[hss] real: discovery passes", len(sel), "survivors", len(surv))
    rng = np.random.default_rng(2026); plac = []
    for r in range(NPLAC):
        D, C = shifted(disc, conf, rng); s2, v2, _, _, _ = run(D, C, cs); plac.append([len(s2), len(v2)]); P(f"[hss] shifted run {r + 1}: discovery {len(s2)}, survivors {len(v2)}")
    Dt = pd.DataFrame(detail)
    if len(Dt): Dt.to_csv(os.path.join(OUT, "hss_detail_v1.csv"), index=False)
    out = dict(combos=len(cs), discovery_passes=len(sel), survivors=len(surv), placebo=plac, placebo_max_survivors=int(max(s for _, s in plac)),
               FOUND=bool(len(surv) > max(s for _, s in plac)), base_discovery=base, survivor_list=Dt[Dt.survivor].to_dict("records") if len(Dt) else [])
    json.dump(out, open(os.path.join(OUT, "hss_result_v1.json"), "w"), indent=1, default=float); print("HSS_END", {k: out[k] for k in ("combos", "discovery_passes", "survivors", "placebo_max_survivors", "FOUND")})
