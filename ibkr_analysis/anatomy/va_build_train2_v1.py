#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-stepA-level-break-models_v1.md: builds the event sets for step A (touch -> does the level hold; break -> does the break hold),
5-minute and daily, real levels and their random twins. Prints counts only, never an outcome rate.
Prices in "s-space": for a level above price s = +1 and prices are used as they are; for a level below s = -1 and every price is negated (high <-> -low),
so every rule is written once, for a level above. VA_TRUNC=1: look-ahead test (writes nothing, compares inputs with the saved files)."""
import os, sys, zlib
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "va_out"); os.makedirs(OUT, exist_ok=True); TR = os.environ.get("VA_TRUNC") == "1"; np.seterr(all="ignore")
X_INTRA = ["ltype", "dist", "age", "last_near", "touches", "rej", "trend", "approach", "ewick", "ebody", "vol", "volr", "tod"]
X_DAILY = ["ltype", "dist", "age", "last_near", "touches", "rej", "trend5", "trend20", "approach", "ewick", "ebody", "vol", "vix", "vix5"]


def twin_shift(t, lv):                                                                          # fixed per (type, level value): 1 to 3 typical moves, either side
    g = np.random.default_rng(zlib.crc32(f"{t}:{lv:.2f}".encode()) ^ 20261208); return float(g.choice([-1.0, 1.0]) * g.uniform(1.0, 3.0))


def first(mask): w = np.flatnonzero(mask); return int(w[0]) if len(w) else 10 ** 9


# ---------------- intraday ----------------
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); CUT = {}
if TR:
    dd = np.sort(r["di"].unique()); g_ = np.random.default_rng(4); pick = g_.choice(dd[30:], 20, replace=False); CUT = {int(d): int(g_.integers(620, 880)) for d in pick}
    bad = r["m"].to_numpy() > r["di"].map(CUT).to_numpy(float)
    for c in ("open", "high", "low", "close", "volume"): r[c] = np.where(bad, r[c].to_numpy(float) * 1.37, r[c].to_numpy(float))
px = LC.Px(r); days = px.days; nd = len(days); ERA = px.era; U15 = px.U(15)


def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)


O, H, L, C, V = mat("open"), px.HM, px.LM, px.CM, mat("volume")
O5, C5 = O[:, 0::5], C[:, 4::5]; H5, L5 = np.nanmax(H.reshape(nd, 78, 5), 2), np.nanmin(L.reshape(nd, 78, 5), 2); V5 = np.nansum(V.reshape(nd, 78, 5), 2)
FULL = np.isfinite(C[:, 389 - 10])                                                              # half-days (no 15:50 price) give levels but no events
TYPES_I = ["td_hi", "td_lo", "pd_hi", "pd_lo", "pd_c", "d2_hi", "d2_lo", "d5_hi", "d5_lo", "or_hi", "or_lo"]


def levels_intra(k, k5):                                                                        # list of (type, value, set minute as global index k*390+j); only finished data
    j_end = 5 * k5 + 4; out = []; g0 = k * 390
    def ext(rows, hi):
        A = H[rows] if hi else L[rows]
        if not np.isfinite(A).any(): return None
        f = np.nanargmax(A) if hi else np.nanargmin(A); rr, jj = np.unravel_index(f, A.shape); return float(A[rr, jj]), (rows[0] + rr) * 390 + jj
    if j_end - 30 >= 0:
        for t, hi in (("td_hi", 1), ("td_lo", 0)):
            A = (H if hi else L)[k, : j_end - 30 + 1]
            if np.isfinite(A).any(): f = int(np.nanargmax(A) if hi else np.nanargmin(A)); out.append((t, float(A[f]), g0 + f))
    for n, (a, b) in ((1, ("pd_hi", "pd_lo")), (2, ("d2_hi", "d2_lo")), (5, ("d5_hi", "d5_lo"))):
        rows = list(range(k - n, k))
        if rows[0] < 0 or (ERA[rows] != ERA[k]).any(): continue
        for t, hi in ((a, 1), (b, 0)):
            e = ext(rows, hi)
            if e: out.append((t, e[0], e[1]))
        if n == 1:
            cc = C[k - 1]; f = np.flatnonzero(np.isfinite(cc))
            if len(f): out.append(("pd_c", float(cc[f[-1]]), (k - 1) * 390 + f[-1]))
    for t, hi in (("or_hi", 1), ("or_lo", 0)):
        A = (H if hi else L)[k, :15]
        if np.isfinite(A).any(): f = int(np.nanargmax(A) if hi else np.nanargmin(A)); out.append((t, float(A[f]), g0 + f))
    return out


def sp(s, k, sl, which):                                                                        # minute series in s-space
    if s > 0: return {"h": H, "l": L, "c": C, "o": O}[which][k, sl]
    return -{"h": L, "l": H, "c": C, "o": O}[which][k, sl]


def ev_intra(k, k5, s, lv, t, gset, age_parent, kind, u):
    """One event: inputs and outcome. lv in real prices; all comparisons in s-space."""
    j_end = 5 * k5 + 4; LV = s * lv; m = 575 + 5 * k5
    c5 = s * C5[k, k5]; o5 = s * O5[k, k5]; h5 = s * (H5[k, k5] if s > 0 else L5[k, k5]); l5 = s * (L5[k, k5] if s > 0 else H5[k, k5])
    # outcome: 1-minute path after the candle, 60 minutes
    sl = slice(j_end + 1, min(j_end + 61, 390)); hh, ll, cc = sp(s, k, sl, "h"), sp(s, k, sl, "l"), sp(s, k, sl, "c")
    if kind == "touch": a, b = first(ll <= c5 - 0.5 * u), first(hh >= LV + 0.5 * u); y = int(a < b)
    else: a, b = first(hh >= c5 + 1.0 * u), first(cc <= LV - 0.1 * u); y = int(a < b)                 # 1 u further from the close (Amendment 2)
    # window: 2 previous sessions (same era) + today before the event candle
    rows = [q for q in (k - 2, k - 1) if q >= 0 and ERA[q] == ERA[k]] + [k]
    W5 = []
    for q in rows:
        n5 = 78 if q < k else k5
        hq, lq = (H5[q, :n5], L5[q, :n5]) if s > 0 else (-L5[q, :n5], -H5[q, :n5]); W5.append(np.column_stack([s * O5[q, :n5], hq, lq, s * C5[q, :n5]]))
    W5 = np.concatenate(W5); W5 = W5[np.isfinite(W5).all(1)]
    tc = (W5[:, 1] >= LV - 0.1 * u) & (W5[:, 2] <= LV + 0.1 * u); touches = int((tc & ~np.r_[False, tc[:-1]]).sum()) if len(tc) else 0
    rg = (W5[:, 1] - W5[:, 2]); mr = np.nanmean(rg) if len(rg) else np.nan; nearside = W5[:, 3] < LV
    rej = float(((W5[:, 1] - np.maximum(W5[:, 0], W5[:, 3])) * (tc & nearside)).sum() / mr) if mr > 0 else np.nan
    z = W5[:, 3]; trend = float((z[-1] - z[0]) / np.abs(np.diff(z)).sum()) if len(z) > 2 and np.abs(np.diff(z)).sum() > 0 else np.nan
    # last near: minutes since price was last within 0.1u, before the event candle
    MH = np.concatenate([sp(s, q, slice(0, 390 if q < k else j_end - 4), "h") for q in rows]); ML = np.concatenate([sp(s, q, slice(0, 390 if q < k else j_end - 4), "l") for q in rows])
    w = np.flatnonzero((MH >= LV - 0.1 * u) & (ML <= LV + 0.1 * u)); last_near = float(len(MH) - 1 - w[-1] + 5) if len(w) else 1200.0
    c30 = s * C[k, j_end - 30] if j_end - 30 >= 0 else np.nan
    pv = [q for q in range(k - 20, k) if q >= 0 and ERA[q] == ERA[k]]; vmed = np.nanmedian(V5[pv, k5]) if len(pv) >= 15 else np.nan; umed = np.nanmedian(U15[pv, j_end]) if len(pv) >= 15 else np.nan
    x = dict(ltype=TYPES_I.index(t), dist=float((LV - c5) / u if kind == "touch" else (c5 - LV) / u), age=float(k * 390 + j_end - gset) if age_parent is None else age_parent, last_near=last_near,
             touches=touches, rej=rej, trend=trend, approach=float((c5 - c30) / u), ewick=float((h5 - max(o5, c5)) / u), ebody=float((c5 - o5) / u),
             vol=float(np.log(max(V5[k, k5], 1) / vmed)) if vmed and vmed > 0 else np.nan, volr=float(U15[k, j_end] / umed) if umed and umed > 0 else np.nan, tod=(m - 570) / 390)
    return dict(di=int(days[k]), m=m, era=int(ERA[k]), s=s, kind=kind, y=y, lv=lv, **x)


def day_intra(k):
    if not FULL[k]: return []
    rows = []
    for k5 in range(3, 66):                                                                     # candles ending 09:50 .. 15:00
        j_end = 5 * k5 + 4; u = U15[k, j_end]
        if not (np.isfinite(u) and u > 0 and np.isfinite(C5[k, k5]) and np.isfinite(C5[k, k5 - 1])): continue
        real = levels_intra(k, k5); vals = [v for _, v, _ in real]; u_day = np.nanmedian(U15[k, 19:330])
        twins = []
        for t, v, gs in real:
            tv = v + twin_shift(t, v) * u_day
            if all(abs(tv - q) >= 0.5 * u for q in vals): twins.append((t, tv, gs))
        for setname, LVL in (("real", real), ("twin", twins)):
            best = {"touch": None, "break": None}
            for t, v, gs in LVL:
                if C5[k, k5 - 1] == v: continue                                                    # prior close exactly on the level: side undefined
                s = 1 if C5[k, k5 - 1] < v else -1; LV = s * v; c5 = s * C5[k, k5]; h5 = s * (H5[k, k5] if s > 0 else L5[k, k5])
                sc = (gs % 390) // 5 if gs // 390 == k else -1; q0 = max(k5 - 6, sc + 1, 0) if setname == "real" else max(k5 - 6, 0)                           # candles after the one that set the level
                hq = H5[k, q0:k5] if s > 0 else -L5[k, q0:k5]; cq = s * C5[k, q0:k5]
                if h5 >= LV - 0.1 * u and c5 < LV and not (hq >= LV - 0.1 * u).any():
                    d = LV - c5
                    if best["touch"] is None or d < best["touch"][0]: best["touch"] = (d, t, v, gs, s)
                if c5 >= LV + 0.1 * u and not (cq >= LV + 0.1 * u).any():
                    d = c5 - LV
                    if best["break"] is None or d < best["break"][0]: best["break"] = (d, t, v, gs, s)
            for kind, b in best.items():
                if b is None: continue
                _, t, v, gs, s = b; ev = ev_intra(k, k5, s, v, t, gs, None, kind, u); ev["set"] = setname
                if setname == "twin": ev["age"] = float(k * 390 + j_end - gs)                    # the parent's age (prereg)
                rows.append(ev)
    return rows


# ---------------- daily ----------------
import holdout_2021 as HO                                                                         # daily: Yahoo 1993-2014 + Yahoo 2015-2023 + the minute-built file 2024 on (all unadjusted; the 2018-2023 overlap agrees, median ratio 1.00000)
def _rd(p, a=None, b=None):
    q = pd.read_csv(os.path.expanduser(p)); q["di"] = pd.to_datetime(q["date"]).dt.strftime("%Y%m%d").astype(np.int64); q = q[HO.keep(q["di"].to_numpy())]
    return q.rename(columns={"open": "o", "high": "h", "low": "l", "close": "c", "volume": "v"})[["di", "o", "h", "l", "c", "v"]]
_p = pd.read_parquet(os.path.join(HERE, "lw_out", "daily_SPY.parquet")); _p = _p[(_p["di"] >= 20240101) & _p["o"].notna() & ~_p["reserved"].fillna(False).astype(bool)][["di", "o", "h", "l", "c", "v"]]
D = pd.concat([_rd("~/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"), _rd("~/mm/in/spy_daily_to2023.csv"), _p]).sort_values("di").drop_duplicates("di")
D = D[HO.keep(D["di"].to_numpy()) & ((D["di"] < 20210101) | (D["di"] >= 20220101)) & (D["di"] <= 20251119)].reset_index(drop=True)
VIX = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); VIX["di"] = pd.to_datetime(VIX["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
DCUT = None
if TR:
    DCUT = int(np.random.default_rng(5).choice(D["di"][(D["di"] > 20100101) & (D["di"] < 20191231)].to_numpy()))
    for c in ("o", "h", "l", "c", "v"): D.loc[D["di"] > DCUT, c] = D.loc[D["di"] > DCUT, c] * 1.37
    VIX.loc[VIX["di"] > DCUT, "CLOSE"] *= 1.37
vx = D["di"].map(dict(zip(VIX["di"], VIX["CLOSE"]))).to_numpy(float); Do, Dh, Dl, Dc, Dv, Ddi = (D[c].to_numpy(float) for c in ("o", "h", "l", "c", "v", "di")); Ddi = Ddi.astype(np.int64); DE = np.where(Ddi < 20210101, 1, 2)
TYPES_D = ["pd_hi", "pd_lo", "d5_hi", "d5_lo", "d20_hi", "d20_lo"]


def day_daily(t_):
    if t_ < 60 or DE[t_ - 60] != DE[t_]: return []
    u = np.mean(Dh[t_ - 20:t_] - Dl[t_ - 20:t_]); out = []
    real = []
    for n, (a, b) in ((1, ("pd_hi", "pd_lo")), (5, ("d5_hi", "d5_lo")), (20, ("d20_hi", "d20_lo"))):
        i = t_ - n + int(np.argmax(Dh[t_ - n:t_])); real.append((a, Dh[i], i)); i = t_ - n + int(np.argmin(Dl[t_ - n:t_])); real.append((b, Dl[i], i))
    vals = [v for _, v, _ in real]; twins = [(t, v + twin_shift(t, v) * u, i) for t, v, i in real]; twins = [w for w in twins if all(abs(w[1] - q) >= 0.5 * u for q in vals)]
    for setname, LVL in (("real", real), ("twin", twins)):
        best = {"touch": None, "break": None}
        for t, v, i in LVL:
            if Dc[t_ - 1] == v: continue
            s = 1 if Dc[t_ - 1] < v else -1; LV = s * v; hh = Dh if s > 0 else -Dl; cc = s * Dc
            q0 = max(t_ - 5, i + 1) if setname == "real" else t_ - 5; hq, cq = hh[q0:t_], cc[q0:t_]
            if hh[t_] >= LV - 0.1 * u and cc[t_] < LV and not (hq >= LV - 0.1 * u).any():
                d = LV - cc[t_]
                if best["touch"] is None or d < best["touch"][0]: best["touch"] = (d, t, v, i, s)
            if cc[t_] >= LV + 0.1 * u and not (cq >= LV + 0.1 * u).any():
                d = cc[t_] - LV
                if best["break"] is None or d < best["break"][0]: best["break"] = (d, t, v, i, s)
        for kind, b in best.items():
            if b is None: continue
            _, t, v, i, s = b; LV = s * v; hh, ll, cc, oo = (Dh, Dl, s * Dc, s * Do) if s > 0 else (-Dl, -Dh, s * Dc, s * Do)
            fw = slice(t_ + 1, t_ + 6)
            if t_ + 5 >= len(Dc) or DE[t_ + 5] != DE[t_]: continue
            if kind == "touch":
                hit_a, hit_b = ll[fw] <= cc[t_] - 0.5 * u, hh[fw] >= LV + 0.5 * u; a, b_ = first(hit_a & ~hit_b), first(hit_b); y = int(a < b_)
            else:
                hit_a, hit_b = hh[fw] >= cc[t_] + 1.0 * u, cc[fw] <= LV - 0.1 * u; a, b_ = first(hit_a & ~hit_b), first(hit_b); y = int(a < b_)
            W = slice(t_ - 20, t_); tc = (hh[W] >= LV - 0.1 * u) & (ll[W] <= LV + 0.1 * u); mr = np.mean(Dh[W] - Dl[W])
            nb = np.flatnonzero((hh[t_ - 60:t_] >= LV - 0.1 * u) & (ll[t_ - 60:t_] <= LV + 0.1 * u)); z5, z20 = cc[t_ - 5:t_ + 1], cc[t_ - 20:t_ + 1]
            x = dict(ltype=TYPES_D.index(t), dist=float((LV - cc[t_]) / u if kind == "touch" else (cc[t_] - LV) / u), age=float(t_ - i), last_near=float(60 - nb[-1]) if len(nb) else 61.0,
                     touches=int((tc & ~np.r_[False, tc[:-1]]).sum()), rej=float(((hh[W] - np.maximum(oo[W], cc[W])) * (tc & (cc[W] < LV))).sum() / mr),
                     trend5=float((z5[-1] - z5[0]) / np.abs(np.diff(z5)).sum()), trend20=float((z20[-1] - z20[0]) / np.abs(np.diff(z20)).sum()), approach=float((cc[t_] - cc[t_ - 5]) / u),
                     ewick=float((hh[t_] - max(oo[t_], cc[t_])) / u), ebody=float((cc[t_] - oo[t_]) / u), vol=float(np.log(Dv[t_] / np.mean(Dv[t_ - 20:t_]))) if np.mean(Dv[t_ - 20:t_]) > 0 else np.nan,
                     vix=float(vx[t_]), vix5=float(vx[t_] - vx[t_ - 5]))
            out.append(dict(di=int(Ddi[t_]), era=int(DE[t_]), s=s, kind=kind, y=y, lv=v, set=setname, **x))
    return out


if __name__ == "__main__":
    with Pool(6) as p: I = pd.DataFrame([e for rows in p.map(day_intra, range(nd), chunksize=8) for e in rows])
    Dd = pd.DataFrame([e for t_ in range(len(Dc)) for e in day_daily(t_)])
    if TR:
        A = pd.read_parquet(os.path.join(OUT, "va_intra.parquet")); key = ["di", "m", "set", "kind"]; ks = np.sort(list(CUT)); kpos = {d: int(np.searchsorted(days, d)) for d in ks}
        clean = [d for d in ks if not any(0 < kpos[d] - kpos[e] <= 45 for e in ks if e != d)]                      # a spoiled day with another spoiled day in its previous 45 sessions (volatility ratio reaches back 40) is not a clean comparison
        Ic = I[I["di"].isin(clean) & (I["m"] <= I["di"].map(CUT))]; Ic = Ic.merge(A, on=key, suffixes=("", "_a")); print("clean spoiled days", len(clean), "of", len(ks))
        for c in X_INTRA: print("  ", c, "%.2e" % float(np.nanmax(np.abs(Ic[c].to_numpy(float) - Ic[c + "_a"].to_numpy(float)))) if len(Ic) else "-")
        diff = max(float(np.nanmax(np.abs(Ic[c].to_numpy(float) - Ic[c + "_a"].to_numpy(float)))) for c in X_INTRA); nm = sum(int((np.isnan(Ic[c].to_numpy(float)) != np.isnan(Ic[c + "_a"].to_numpy(float))).sum()) for c in X_INTRA)
        n_in = int((I["di"].isin(CUT) & (I["m"] <= I["di"].map(CUT))).sum()); print("intraday look-ahead: events on spoiled days before the cut", n_in, "matched", len(Ic), "| largest difference %.2e" % diff, "| missing mismatches", nm)
        B = pd.read_parquet(os.path.join(OUT, "va_daily.parquet")); key = ["di", "set", "kind"]; Dc_ = Dd[Dd["di"] <= DCUT].merge(B, on=key, suffixes=("", "_a"))
        diff = max(float(np.nanmax(np.abs(Dc_[c].to_numpy(float) - Dc_[c + "_a"].to_numpy(float)))) for c in X_DAILY); print("daily look-ahead: cut", DCUT, "events before", int((Dd["di"] <= DCUT).sum()), "matched", len(Dc_), "| largest difference %.2e" % diff); print("VA_TRUNC_END"); sys.exit()
    I.to_parquet(os.path.join(OUT, "va_intra.parquet"), index=False); Dd.to_parquet(os.path.join(OUT, "va_daily.parquet"), index=False)
    for nm_, F in (("intraday", I), ("daily", Dd)):
        print(nm_, "events by set and kind:", F.groupby(["set", "kind"]).size().to_dict(), "| days", F["di"].nunique(), "| first / last", F["di"].min(), F["di"].max())
        print("  missing share of inputs:", F[X_INTRA if nm_ == "intraday" else X_DAILY].isna().mean().round(3).to_dict())
    print("VA_BUILD_END")
