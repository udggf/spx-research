#!/usr/bin/env python3
"""PREREG_2026-12-05_setup-first-plan-test_v1.md (Amendment 1): finds trigger setups (touch + wick, then a momentum candle) in two modules
(open: 1-minute candles 09:31-09:40; day: 5-minute candles 09:40-14:30) at real levels and at fake levels (shifted 0.4 x the 20-day average range),
records the three confluence readings, regime labels and the SPY plan path (stop / target / time stop, one re-entry) for each.
Writes su_out/su_events.parquet. Prints COUNTS only. SU_TRUNC=1: look-ahead test."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "su_out"); os.makedirs(OUT, exist_ok=True); np.seterr(all="ignore"); TR = os.environ.get("SU_TRUNC") == "1"
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); CUT = {}
if TR:
    dd = np.sort(r["di"].unique()); g_ = np.random.default_rng(8); pick = g_.choice(dd[300:], 25, replace=False); CUT = {int(d): int(g_.integers(600, 880)) for d in pick}
    bad = r["m"].to_numpy() > r["di"].map(CUT).to_numpy(float)
    for c in ("open", "high", "low", "close", "volume"): r[c] = np.where(bad, r[c].to_numpy(float) * 1.37, r[c].to_numpy(float))
px = LC.Px(r); days = px.days; nd = len(days); ERA = px.era; U15 = px.U(15)


def mat(c): return r.pivot_table(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)


O, H, L, C = mat("open"), px.HM, px.LM, px.CM                                                   # [day, j], j = m - 571 (END-labelled minutes)
HD = {20181123, 20181224, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
def agg(k, j0, j1):                                                                              # candle from minutes j0..j1 inclusive
    o, h, l, c = O[k, j0], np.nanmax(H[k, j0:j1 + 1]), np.nanmin(L[k, j0:j1 + 1]), C[k, j1]; return o, h, l, c
# daily candles and 20-day average range
DO, DH, DL, DC = O[:, 0], np.nanmax(H, 1), np.nanmin(L, 1), np.array([C[k, np.flatnonzero(np.isfinite(C[k]))[-1]] if np.isfinite(C[k]).any() else np.nan for k in range(nd)])
def prev(k, n): q = [x for x in range(k - n, k) if x >= 0 and ERA[x] == ERA[k]]; return q if len(q) == n else None
AR20 = np.array([np.nanmean(DH[p] - DL[p]) if (p := prev(k, 20)) else np.nan for k in range(nd)])
# 5-minute EMA20 on the continuous series of each era (value at each 5-minute close)
C5 = C[:, 4::5]; E20 = np.full(C5.shape, np.nan)
for e in np.unique(ERA):
    ks = np.flatnonzero(ERA == e); s = pd.Series(C5[ks].reshape(-1)).ffill(); E20[ks] = s.ewm(span=20, adjust=False).mean().to_numpy().reshape(len(ks), -1)
def ema_at(k, j):                                                                                # EMA20 of the last finished 5-minute candle at minute j
    b = (j + 1) // 5 - 1
    if b >= 0: return E20[k, b]
    p = prev(k, 1); return E20[p[0], -1] if p else np.nan


def trend(z): z = np.asarray(z, float); z = z[np.isfinite(z)]; s = np.abs(np.diff(z)).sum(); return (z[-1] - z[0]) / s if len(z) > 2 and s > 0 else np.nan


def rej(cands, hi, lo):                                                                          # lower wicks in the bottom fifth minus upper wicks in the top fifth, in average ranges
    q = np.array(cands, float)
    if len(q) == 0 or not hi > lo: return np.nan
    rg = hi - lo; mr = np.nanmean(q[:, 1] - q[:, 2]); lw = np.minimum(q[:, 0], q[:, 3]) - q[:, 2]; uw = q[:, 1] - np.maximum(q[:, 0], q[:, 3])
    return float((lw[q[:, 2] <= lo + 0.2 * rg].sum() - uw[q[:, 1] >= hi - 0.2 * rg].sum()) / mr) if mr > 0 else np.nan


def hourly(k, j_end):                                                                            # finished 60-minute candles of a session up to minute j_end
    out = []
    for a in range(0, 390, 60):
        b = min(a + 59, 389)
        if b > j_end: break
        if np.isfinite(C[k, b]): out.append(agg(k, a, b))
    return out


def halfday(k, j_end):                                                                           # 195-minute candles (two a session)
    return [agg(k, a, a + 194) for a in (0, 195) if a + 194 <= j_end and np.isfinite(C[k, a + 194])]


def readings(k, j, side, trig):                                                                  # R1 trend + EMA side, R2 higher-timeframe rejection wick value, R3 EMA wick-reject on the trigger candle
    S = C[k, j]; p2, p5 = prev(k, 2), prev(k, 5); x = {}
    if p2:
        hc = sum((hourly(q, 389) for q in p2), []) + hourly(k, j); x["tr_h1"] = trend([c[3] for c in hc] + [S])
    if p5:
        x["tr_w"] = trend([DC[q] for q in p5] + [S])
        dcs = [(DO[q], DH[q], DL[q], DC[q]) for q in p5]; x["rj_w"] = rej(dcs, max(c[1] for c in dcs), min(c[2] for c in dcs))
        p3 = p5[-3:]; hd = sum((halfday(q, 389) for q in p3), []) + halfday(k, j)
        if hd: x["rj_h4"] = rej(hd, max(c[1] for c in hd), min(c[2] for c in hd))
    e = ema_at(k, j); x["ema_side"] = float(np.sign(S - e)) if np.isfinite(e) else np.nan
    to, th, tl, tc = trig; et = ema_at(k, j - (1 if trig is not None else 0))
    x["ema_rej"] = float(1 if (tl < et < tc and tl < et) else (-1 if (th > et > tc) else 0)) if np.isfinite(et) else np.nan
    return x


def sim(k, j0, side, stop, target, tmax):                                                        # SPY path after the decision minute j0; stop first if both in one minute
    jmax = min(j0 + tmax, 379)                                                                   # flat by 15:50 (j 379)
    for j in range(j0 + 1, jmax + 1):
        h, l = (H[k, j], L[k, j]) if side > 0 else (-L[k, j], -H[k, j])
        if not np.isfinite(h): continue
        if l <= side * stop: return j, "stop", stop
        if h >= side * target: return j, "target", target
    return jmax, "time", C[k, jmax]


def levels(k, j):                                                                                # (name, price) known at minute j
    out = []; p1, p2, p5 = prev(k, 1), prev(k, 2), prev(k, 5)
    if p1: out += [("pd_h", DH[p1[0]]), ("pd_l", DL[p1[0]]), ("pd_c", DC[p1[0]])]
    if p2: out += [("d2_h", max(DH[q] for q in p2)), ("d2_l", min(DL[q] for q in p2))]
    if p5: out += [("wk_h", max(DH[q] for q in p5)), ("wk_l", min(DL[q] for q in p5))]
    if j >= 15: out += [("or_h", np.nanmax(H[k, :15])), ("or_l", np.nanmin(L[k, :15]))]       # opening range known from 09:46
    S = C[k, j]
    if np.isfinite(S): out += [("r5", 5.0 * q) for q in range(int((S * 0.985) // 5), int((S * 1.015) // 5) + 2)]
    return out


def find(k, fake):
    ev = []; shift = 0.4 * AR20[k] if fake else 0.0
    if not np.isfinite(AR20[k]): return ev
    sgn = 1 if (k % 2 == 0) else -1                                                              # fake levels: shifted up on even days, down on odd days (fixed now)
    mods = [("open", [(j, j) for j in range(1, 9)])] + [("day", [(j - 4, j) for j in range(9 + 5, 300, 5)])]   # open: candles ending 09:32..09:39 as t; day: 5-minute candles ending 09:45..14:30
    taken = 0
    for mod, cands in mods:
        prev_c = None
        for a, b in cands:
            if mod == "open": t = agg(k, a, a); tm1 = agg(k, a - 1, a - 1); tm2 = agg(k, a - 2, a - 2) if a >= 2 else None
            else: t = agg(k, a, b); tm1 = agg(k, a - 5, b - 5); tm2 = agg(k, a - 10, b - 10) if a >= 10 else None
            j = b; u = U15[k, j]
            if not (np.all(np.isfinite(t)) and np.all(np.isfinite(tm1)) and np.isfinite(u) and u > 0): continue
            tol = 0.03 + 0.05 * u; best = None
            for nm, lv in levels(k, j):
                lv = lv + sgn * shift if fake else lv
                for side in (1, -1):
                    o1, h1, l1, c1 = tm1; rg = h1 - l1
                    if rg <= 0: continue
                    touch = (l1 <= lv + tol and c1 > lv and (min(o1, c1) - l1) >= 0.4 * rg) if side > 0 else (h1 >= lv - tol and c1 < lv and (h1 - max(o1, c1)) >= 0.4 * rg)
                    came = tm2 is None or (tm2[3] > lv if side > 0 else tm2[3] < lv)
                    o, h, l, c = t; rg2 = h - l
                    push = rg2 > 0 and side * (c - o) >= 0.5 * rg2 and side * (c - lv) > 0
                    if touch and came and push:
                        d = abs(C[k, j] - lv)
                        if best is None or d < best[0]: best = (d, nm, lv, side)
            if best is None: continue
            _, nm, lv, side = best; S = C[k, j]; tip = tm1[2] if side > 0 else tm1[1]; stop = tip - side * 0.03; risk = side * (S - stop)
            risk_c = float(np.clip(risk, 0.25, 1.50)); stop = S - side * risk_c; tgt = S + side * 1.5 * risk_c
            x = readings(k, j, side, tm1)
            for tmax in (20, 60):
                je, why, px_e = sim(k, j, side, stop, tgt, tmax); x[f"R_{tmax}"] = side * (px_e - S) / risk_c; x[f"exit_j_{tmax}"] = je; x[f"why_{tmax}"] = why
                re = None
                if why == "stop":                                                                # one re-entry: within 10 minutes a 1-minute candle closes back beyond the level with body >= half its range
                    for jj in range(je + 1, min(je + 11, 379)):
                        oo, hh, ll, cc = O[k, jj], H[k, jj], L[k, jj], C[k, jj]
                        if np.isfinite(cc) and hh > ll and side * (cc - lv) > 0 and side * (cc - oo) >= 0.5 * (hh - ll): re = jj; break
                if re is not None:
                    S2 = C[k, re]; tip2 = L[k, re] if side > 0 else H[k, re]; rk2 = float(np.clip(side * (S2 - (tip2 - side * 0.03)), 0.25, 1.5))
                    je2, why2, pe2 = sim(k, re, side, S2 - side * rk2, S2 + side * 1.5 * rk2, tmax); x.update({f"re_j_{tmax}": re, f"re_R_{tmax}": side * (pe2 - S2) / rk2, f"re_exit_j_{tmax}": je2, f"re_risk_{tmax}": rk2, f"re_S_{tmax}": S2})
            ev.append(dict(di=int(days[k]), j=int(j), m=int(j + 571), module=mod, level=nm, lv=float(lv), side=side, S=float(S), risk=risk_c, raw_risk=float(risk), fake=int(fake), u=float(u), **x))
    return ev


rows = []
for k in range(nd):
    if int(days[k]) in HD or not np.isfinite(C[k, 379]): continue
    rows += find(k, False) + find(k, True)
E = pd.DataFrame(rows)
# regimes known at the day's open: price vs 200-session average (era-limited), 20-day realised volatility tercile vs the previous 252 sessions, VIX and VIX / VIX3M (previous close)
lr = np.log(DC); rv20 = np.full(nd, np.nan); sma200 = np.full(nd, np.nan)
for k in range(nd):
    p = prev(k, 21)
    if p: rv20[k] = np.nanstd(np.diff(lr[p])) * np.sqrt(252)
    p2 = prev(k, 200)
    if p2: sma200[k] = np.nanmean(DC[p2])
terc = np.full(nd, np.nan)
for k in range(nd):
    p = [x for x in range(k - 252, k) if x >= 0 and np.isfinite(rv20[x])]
    if len(p) >= 120 and np.isfinite(rv20[k]): a, b = np.nanpercentile(rv20[p], [33.3, 66.7]); terc[k] = 0 if rv20[k] <= a else (1 if rv20[k] <= b else 2)
V = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); V["di"] = pd.to_datetime(V["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
V3 = pd.read_csv(os.path.expanduser("~/mm/in/vix3m_cboe_raw.csv")); V3["di"] = pd.to_datetime(V3["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
import holdout_2021 as HO
V, V3 = V[HO.keep(V["di"].to_numpy())].sort_values("di"), V3[HO.keep(V3["di"].to_numpy())].sort_values("di")
vd, vv = V["di"].to_numpy(), V["CLOSE"].to_numpy(float); v3d, v3v = V3["di"].to_numpy(), V3["CLOSE"].to_numpy(float)
kpos = {int(d): i for i, d in enumerate(days)}
def lastbefore(dd, vals, d): i = np.searchsorted(dd, d) - 1; return vals[i] if i >= 0 else np.nan
if len(E):
    E["k"] = E["di"].map(kpos); E["above200"] = [float(DC[prev(k, 1)[0]] > sma200[k]) if prev(k, 1) and np.isfinite(sma200[k]) else np.nan for k in E["k"]]
    E["rv_terc"] = terc[E["k"].to_numpy()]; E["vix"] = [lastbefore(vd, vv, d) for d in E["di"]]; E["vix_vix3m"] = [lastbefore(vd, vv, d) / lastbefore(v3d, v3v, d) for d in E["di"]]
if TR:
    A = pd.read_parquet(os.path.join(OUT, "su_events.parquet")); ks = np.sort(list(CUT)); kp = {q: kpos[q] for q in ks}
    clean = [q for q in ks if not any(0 < kp[q] - kp[e] <= 260 for e in ks if e != q)]
    a = E[E["di"].isin(clean) & (E["m"] <= E["di"].map(CUT))]; b = A[A["di"].isin(clean) & (A["m"] <= A["di"].map(CUT))]
    J = a.merge(b, on=["di", "m", "fake", "module"], suffixes=("", "_a"), how="outer", indicator=True)
    cols = ["side", "lv", "S", "risk", "tr_h1", "tr_w", "rj_w", "rj_h4", "ema_side", "ema_rej", "above200", "rv_terc", "vix"]
    print("clean spoiled days", len(clean), "| events before the cut: spoiled run", len(a), "saved", len(b), "| unmatched", int((J["_merge"] != "both").sum()))
    JJ = J[J["_merge"] == "both"]
    for c in cols: print("  ", c, "%.2e" % float(np.nanmax(np.abs(JJ[c].to_numpy(float) - JJ[c + "_a"].to_numpy(float)))) if len(JJ) else "-")
    print("SU_TRUNC_END"); sys.exit()
E.to_parquet(os.path.join(OUT, "su_events.parquet"), index=False)
E["yr"] = E["di"] // 10000
print("events", len(E)); print(E.groupby(["fake", "module", "yr"]).size().unstack(0).to_string())
print("by level (real):", E[E.fake == 0]["level"].value_counts().to_dict()); print("sides (real):", E[E.fake == 0]["side"].value_counts().to_dict())
print("readings present (real):", E[E.fake == 0][["tr_h1", "tr_w", "rj_w", "rj_h4", "ema_side", "ema_rej"]].notna().mean().round(3).to_dict())
print("re-entries (real, 20-minute plan):", int(E[E.fake == 0].get("re_j_20", pd.Series(dtype=float)).notna().sum())); print("SU_BUILD_END")
