"""Minute input matrix v1 - Wave 1A blocks base, L1, L2, L3a, L4 on every 1-minute row 2016-2023 plus the pre-open row 569.
Owner 22 Nov 2026: minute by minute; inputs = all outputs of frozen Layers 1-4; the model learns what to use. NO outcome columns.
Column dictionary and every known-at rule: MINUTE_MATRIX_COLUMNS_v1.md. Every input is cut at 2023-12-31 when it is loaded.

Row (date, minute m): the state at the CLOSE of the 1-minute bar starting at m (m = 570..959); m = 569 is the pre-open row.
A value is on a row only if it is final at that row's `asof` clock time.

python -I minute_matrix_v1.py build <panel.parquet> <spy_daily.csv> <VIX_History.csv> <dividends.csv> <out dir> [--workers 8] [--variants full,cutday,cutintra]
python -I minute_matrix_v1.py check <out dir>"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, TF_ENDS, N_OF, layer1  # noqa: E402

np.seterr(all="ignore")
NM = 390
LAST_DATE = "2023-12-31"
HALF_DAYS = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29",
             "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24",   # NYSE 13:00 closes
             # 2024-26 (for the holdout builds only; dates after LAST_DATE are never loaded otherwise). Source: exchange_calendars
             # 4.13.3 XNYS, whose 2016-23 list equals the 15 above exactly; 2026 also matches nyse.com/markets/hours-calendars.
             "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
HALF_LAST_T = 209                                                     # 12:59 bar
VARIANTS = {"full": (LAST_DATE, None), "cutday": ("2020-12-31", None), "cutintra": ("2020-12-31", 700)}
TFS = ["1m", "15m", "1h", "4h", "daily"]
HTF = ["15m", "1h", "4h", "daily"]
N1 = dict(N_OF, **{"1m": 5})
DAY_LV = ["PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"]
F32 = np.float32


# ======================================================================= data
class PanelCal(Panel):
    """context_lib.Panel with the owner's 22 Nov day rules: every session kept (no end-of-day bar-count filter); the 15 scheduled
    early closes end at 12:59 (later prints are extended hours, discarded; the 390-minute grid is completed with flat synthetic
    bars, volume 0); a missing minute is forward-filled from the last print (never back-filled), volume 0, flagged."""

    def __init__(self, parq, cut_date=LAST_DATE, cut_minute=None):
        A = pd.read_parquet(parq, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
        A = A[A.d <= min(cut_date, LAST_DATE)]
        if cut_minute is not None:
            A = A[(A.d < cut_date) | (A.m <= cut_minute)]
        A = A[~A.d.isin(HALF_DAYS) | (A.m < 570 + HALF_LAST_T + 1)]
        A = A[(A.m >= 570) & (A.m <= 959)]
        self.DAYS = np.array(sorted(A.d.unique())); D = self.D = len(self.DAYS)
        self.di = {d: i for i, d in enumerate(self.DAYS)}
        self.HALF = np.isin(self.DAYS, sorted(HALF_DAYS))
        r, cidx = A.d.map(self.di).values, A.m.values - 570
        pres = np.zeros((D, NM), bool); pres[r, cidx] = True; self.PRESENT = pres
        self.G = {}
        for c in ("open", "high", "low", "close", "volume"):
            g = np.full((D, NM), np.nan); g[r, cidx] = A[c].values
            if c == "volume":
                self.G[c] = np.nan_to_num(g)
            else:
                self.G[c] = g
        cl = pd.DataFrame(self.G["close"].T).ffill().values.T                   # carry the last print within the day
        prev_last = np.r_[np.nan, cl[:-1, -1]]
        cl = np.where(np.isnan(cl), prev_last[:, None], cl)                     # a day without its first print: previous close
        for c in ("open", "high", "low"):
            g = self.G[c]; self.G[c] = np.where(pres, g, cl)                    # synthetic minute: o = h = l = c = last price
        self.G["close"] = cl
        self.YEAR = np.array([d[:4] for d in self.DAYS])
        self.WEEK = pd.PeriodIndex(pd.to_datetime(self.DAYS), freq="W-FRI"); self.MONTH = pd.PeriodIndex(pd.to_datetime(self.DAYS), freq="M")
        self._bars = {}

    def bars(self, tf):
        if tf != "1m":
            return Panel.bars(self, tf)
        if "1m" in self._bars:
            return self._bars["1m"]
        G, D = self.G, self.D
        o, h, l, c, v = (G[k].ravel() for k in ("open", "high", "low", "close", "volume"))
        day = np.repeat(np.arange(D), NM); endm = np.tile(np.arange(NM), D)
        pc = np.r_[np.nan, c[:-1]]
        tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
        atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
        st, piv = layer1(h, l, c, 5)
        vg = G["volume"]; med = np.full(vg.shape, np.nan)
        for i in range(20, D):
            med[i] = np.median(vg[i - 20:i], 0)                                # same-slot median of the previous 20 sessions
        B = dict(o=o, h=h, l=l, c=c, v=v, rv=(vg / med).ravel(), day=day, bar=endm, endm=endm, key=day * 1000 + endm, nb=NM, atr=atr,
                 st=st, piv=piv, n=len(c))
        self._bars["1m"] = B
        return B


def rows_of(P):
    I, T = [], []
    for i in range(P.D):
        last = HALF_LAST_T if P.HALF[i] else NM - 1
        I.append(np.full(last + 2, i, np.int32)); T.append(np.arange(-1, last + 1, dtype=np.int16))
    return np.concatenate(I), np.concatenate(T)


def asof(B, I, T):
    """index of the last bar of B completed at the close of minute index T of day I (T = -1: before the open); -1 if none."""
    return np.searchsorted(B["key"], I.astype(np.int64) * 1000 + T, side="right") - 1


def take(a, j):
    a = np.asarray(a, dtype=float)
    return np.where(j >= 0, a[np.clip(j, 0, None)], np.nan)


def row_price(P, I, T):
    """B_close on rows t >= 0; the previous session's last close on the pre-open row."""
    C = P.G["close"]; px = C[I, np.clip(T, 0, None)]
    prev = np.r_[np.nan, C[:-1, -1]][I]
    return np.where(T >= 0, px, prev)


# ======================================================================= base
def part_base(P, I, T, ctx):
    G = P.G; Tc = np.clip(T, 0, None); pre = T < 0; out = {}
    for k in ("open", "high", "low", "close", "volume"):
        out["B_" + k] = np.where(pre, np.nan, G[k][I, Tc])
    out["B_ffill"] = np.where(pre, 0, ~P.PRESENT[I, Tc]).astype(np.int8)
    run = np.zeros((P.D, NM), np.int16); miss = ~P.PRESENT
    for t in range(NM):
        run[:, t] = np.where(miss[:, t], (run[:, t - 1] if t else 0) + 1, 0)
    out["B_ffill_run"] = np.where(pre, 0, run[I, Tc]).astype(np.int16)
    out["B_half_day"] = P.HALF[I].astype(np.int8)
    out["B_day_index"] = I.astype(np.int16)
    sess = np.where(P.HALF[I], HALF_LAST_T + 1, NM)
    out["B_minutes_to_close"] = (sess - 1 - T).astype(np.int16)
    out["B_prev_close"] = np.r_[np.nan, G["close"][:-1, -1]][I]
    out["B_prev_close_off"] = ctx["prev_close_off"][I]
    out["B_session_open"] = np.where(pre, np.nan, G["open"][I, 0])
    out["B_gap_bp"] = (out["B_session_open"] / out["B_prev_close"] - 1) * 1e4
    hs = np.maximum.accumulate(G["high"], axis=1); ls = np.minimum.accumulate(G["low"], axis=1)
    out["B_hi_sofar"] = np.where(pre, np.nan, hs[I, Tc]); out["B_lo_sofar"] = np.where(pre, np.nan, ls[I, Tc])
    tp = (G["high"] + G["low"] + G["close"]) / 3; cv = np.cumsum(G["volume"], 1); cpv = np.cumsum(tp * G["volume"], 1)
    vw = np.where(cv > 0, cpv / np.where(cv > 0, cv, 1), np.nan)
    out["B_vwap_hlc3"] = np.where(pre, np.nan, vw[I, Tc])
    for tf in HTF:
        ends = np.array(TF_ENDS[tf]); k = np.searchsorted(ends, np.arange(NM)); start = np.where(k > 0, ends[np.clip(k - 1, 0, None)] + 1, 0)
        fo = np.full((P.D, NM), np.nan); fh = fo.copy(); fl = fo.copy(); fv = fo.copy()
        for s, e in zip(np.r_[0, ends[:-1] + 1], ends):
            fo[:, s:e + 1] = G["open"][:, s:s + 1]
            fh[:, s:e + 1] = np.maximum.accumulate(G["high"][:, s:e + 1], axis=1)
            fl[:, s:e + 1] = np.minimum.accumulate(G["low"][:, s:e + 1], axis=1)
            fv[:, s:e + 1] = np.cumsum(G["volume"][:, s:e + 1], axis=1)
        for nm, a in (("open", fo), ("high", fh), ("low", fl), ("volume", fv)):
            out[f"B_F{tf}_{nm}"] = np.where(pre, np.nan, a[I, Tc])
        out[f"B_F{tf}_min_in"] = np.where(pre, 0, (np.arange(NM) - start + 1)[Tc]).astype(np.int16)
        out[f"B_F{tf}_done"] = np.where(pre, 0, np.isin(np.arange(NM), ends)[Tc]).astype(np.int8)
        B = P.bars(tf); j = asof(B, I, T)
        out[f"B_age_{tf}"] = np.where(j >= 0, (I - B["day"][np.clip(j, 0, None)]) * NM + (T - B["endm"][np.clip(j, 0, None)]), -1).astype(np.int16)
    return out


# ======================================================================= L1
def l1_bar_arrays(B):
    n = B["n"]; piv = sorted(B["piv"]); st = B["st"]
    ra, lH, lL, pH, pL, labH, labL, page, pkind = (np.full(n, np.nan) for _ in range(9))
    Hs, Ls, jj, lk, kd = [], [], 0, -1, 0
    for t in range(n):
        while jj < len(piv) and piv[jj][0] <= t:
            k, _, kind, p = piv[jj]
            (Hs if kind == "H" else Ls).append(p); lk = k; kd = 1 if kind == "H" else -1; jj += 1
        if Hs:
            lH[t] = Hs[-1]
            if len(Hs) >= 2:
                pH[t] = Hs[-2]; labH[t] = np.sign(Hs[-1] - Hs[-2])
        if Ls:
            lL[t] = Ls[-1]
            if len(Ls) >= 2:
                pL[t] = Ls[-2]; labL[t] = np.sign(Ls[-1] - Ls[-2])
        if len(Hs) >= 2 and len(Ls) >= 2:
            ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
        if lk >= 0:
            page[t] = t - lk; pkind[t] = kd
    stf = np.where(st == 0, np.nan, st).astype(float)
    chg = np.r_[True, st[1:] != st[:-1]]; grp_start = np.maximum.accumulate(np.where(chg, np.arange(n), 0))
    stage = np.where(st == 0, np.nan, np.arange(n) - grp_start)
    return dict(state=stf, ruleA=ra, ruleB=np.sign(stf), lastH=lH, lastL=lL, prevH=pH, prevL=pL, labH=labH, labL=labL,
                pivage=page, pivkind=pkind, stage=stage, atr_bp=B["atr"] / B["c"] * 1e4)


def part_L1(tf):
    def f(P, I, T, ctx):
        B = P.bars(tf); A = l1_bar_arrays(B); j = asof(B, I, T); px = row_price(P, I, T); out = {}
        for k in ("state", "ruleA", "ruleB", "lastH", "lastL", "prevH", "prevL", "labH", "labL", "pivage", "pivkind", "stage", "atr_bp"):
            out[f"L1_{k}_{tf}"] = take(A[k], j)
        out[f"L1_dH_bp_{tf}"] = (px - out[f"L1_lastH_{tf}"]) / px * 1e4
        out[f"L1_dL_bp_{tf}"] = (px - out[f"L1_lastL_{tf}"]) / px * 1e4
        return out
    return f


JB = np.arange(29, 330, 5)                                             # 61 grid minutes: closes 10:00 .. 15:00


def vol_arrays(P):
    """rv60 per minute (frozen) and the CAUSAL refit of the time-of-day profile and M60 scale (previous <= 252 full sessions)."""
    O, C = P.G["open"], P.G["close"]; D = P.D
    lr = np.diff(np.log(np.c_[O[:, :1], C]), axis=1); cs = np.cumsum(lr ** 2, axis=1)
    rv = np.empty_like(cs)
    for t in range(NM):
        a = cs[:, t] - (cs[:, t - 60] if t >= 60 else 0); rv[:, t] = np.sqrt(a * 60 / min(60, t + 1)) * 1e4
    act = np.abs(C[:, JB + 60] / C[:, JB] - 1) * 1e4
    full = np.where(~P.HALF)[0]
    prof = np.full((D, NM), np.nan); scale = np.full(D, np.nan)
    for i in range(D):
        w = full[full < i][-252:]
        if len(w) < 60:
            continue
        aw = act[w]; ps = np.nanmean(aw, 0) / np.nanmean(aw)
        prof[i] = np.interp(np.arange(NM), JB, ps)
        scale[i] = np.median(aw) / np.median(rv[w][:, JB] * ps[None, :])
    M60 = np.maximum(rv * prof * scale[:, None], 3.0)
    M60[np.isnan(prof).any(1)] = np.nan
    return rv, prof, M60


def part_L1vol(P, I, T, ctx):
    rv, prof, _ = ctx_vol(P, ctx); Tc = np.clip(T, 0, None); pre = T < 0
    r = np.where(pre, np.nan, rv[I, Tc]); p = np.where(pre, np.nan, prof[I, Tc])
    return {"L1_rv60_bp": r, "L1_rv60_n": np.where(pre, np.nan, np.minimum(60, T + 1)), "L1_tod_prof": p, "L1_volread_bp": r * p}


def ctx_vol(P, ctx):
    if "vol" not in ctx:
        ctx["vol"] = vol_arrays(P)
    return ctx["vol"]


# ======================================================================= L2
def named_day_levels(P):
    G = P.G; H, L, C = G["high"], G["low"], G["close"]; out = {}; wk_prof = {}
    for i in range(1, P.D):
        lv = {"PDH": (H[i - 1].max(), -1), "PDL": (L[i - 1].min(), -1), "PDC": (C[i - 1, -1], -1),
              "ORH": (H[i, :30].max(), 29), "ORL": (L[i, :30].min(), 29)}                        # OR final at the close of t = 29
        pw = np.where(P.WEEK < P.WEEK[i])[0]
        if len(pw):
            wk = P.WEEK[pw[-1]]; wd = np.where(P.WEEK == wk)[0]
            lv["PWH"], lv["PWL"] = (H[wd].max(), -1), (L[wd].min(), -1)
            if wk not in wk_prof:
                wk_prof[wk] = P.profile(list(wd))
            if wk_prof[wk]:
                lv["wPOC"], lv["wVAH"], lv["wVAL"] = ((x, -1) for x in wk_prof[wk])
        pm = np.where(P.MONTH < P.MONTH[i])[0]
        if len(pm):
            md = np.where(P.MONTH == P.MONTH[pm[-1]])[0]
            lv["PMH"], lv["PML"] = (H[md].max(), -1), (L[md].min(), -1)
        vp = P.profile([i - 1])
        if vp:
            lv["POC"], lv["VAH"], lv["VAL"] = ((x, -1) for x in vp)
        out[i] = lv
    return out


def scan_touches(c, hi, lo, band_bp, Lv, t0, t1):
    """frozen layer2_behaviour.scan without the outcomes: touches (t, side) at t in [max(t0,30), min(t1,330)], 30-minute lock."""
    t0, t1 = max(t0, 30), min(t1, 330)
    if t0 > t1:
        return []
    ts = np.arange(t0, t1 + 1); b = Lv * band_bp[ts] / 1e4
    up = (c[ts - 1] > Lv + b) & (lo[ts] <= Lv + b); dn = (c[ts - 1] < Lv - b) & (hi[ts] >= Lv - b)
    side = np.where(up, 1, np.where(dn, -1, 0)); out = []; lock = -1
    for k in np.nonzero(side)[0]:
        t = ts[k]
        if t <= lock:
            continue
        out.append((int(t), int(side[k]))); lock = t + 30
    return out


def part_L2day(P, I, T, ctx):
    _, _, M60 = ctx_vol(P, ctx); band = 0.1 * M60; DL = named_day_levels(P); G = P.G
    rows_by_day = np.split(np.arange(len(I)), np.flatnonzero(np.diff(I)) + 1)
    px = row_price(P, I, T); out = {f"L2_{x}_{k}": np.full(len(I), np.nan) for x in DAY_LV for k in ("px", "touch", "ntouch")}
    out["L2_M60_bp"] = np.where(T >= 0, M60[I, np.clip(T, 0, None)], np.nan); out["L2_band_bp"] = 0.1 * out["L2_M60_bp"]
    for rr in rows_by_day:
        i = I[rr[0]]; Ti = T[rr]
        if i not in DL:
            continue
        c, hi, lo = G["close"][i], G["high"][i], G["low"][i]; ok = np.isfinite(band[i]).all()
        win = (Ti >= 30) & (Ti <= 330)
        for x, (Lv, kt) in DL[i].items():
            out[f"L2_{x}_px"][rr] = np.where(Ti >= kt, Lv, np.nan)
            if not ok:
                continue
            tch = scan_touches(c, hi, lo, band[i], Lv, 30 if kt == 29 else 0, 389)
            s = np.zeros(NM); cnt = np.zeros(NM)
            for t, sd in tch:
                s[t] = sd; cnt[t] = 1
            cnt = np.cumsum(cnt); tc = np.clip(Ti, 0, None)
            out[f"L2_{x}_touch"][rr] = np.where(win, s[tc], np.nan)
            out[f"L2_{x}_ntouch"][rr] = np.where(Ti >= 0, cnt[tc], 0)
    for x in DAY_LV:
        out[f"L2_{x}_d_bp"] = (px - out[f"L2_{x}_px"]) / px * 1e4
    return out


def swing_list(B):
    """frozen Layer 2 swing levels of one timeframe: price, kind (+1 from H, -1 from L), known key, broken key, known bar index."""
    c = B["c"]; rows = []
    for known, i, kind, p in B["piv"]:
        after = c[known + 1:]
        hit = np.where(after > p)[0] if kind == "H" else np.where(after < p)[0]
        kb = B["key"][known + 1 + hit[0]] if len(hit) else 10 ** 12
        rows.append((p, 1 if kind == "H" else -1, B["key"][known], kb, known))
    a = np.array(rows, dtype=float)
    return a[np.argsort(a[:, 2], kind="stable")]


def part_L2sw(tf):
    def f(P, I, T, ctx):
        _, _, M60 = ctx_vol(P, ctx); band = 0.1 * M60; G = P.G; B = P.bars(tf); S = swing_list(B)
        px_l, kind_l, kk, kb, kidx = S.T; kk = kk.astype(np.int64); kb = kb.astype(np.int64)
        tcount = np.zeros(len(S)); pfx = f"L2_sw{tf}_"; n = len(I)
        names = ["up1_d_bp", "up2_d_bp", "dn1_d_bp", "dn2_d_bp", "up1_kind", "dn1_kind", "up1_age", "dn1_age", "up1_ntouch", "dn1_ntouch",
                 "n_up_1pct", "n_dn_1pct", "touch", "touch_fresh"]
        out = {pfx + k: np.full(n, np.nan) for k in names}
        jrow = asof(B, I, T); px = row_price(P, I, T)
        rows_by_day = np.split(np.arange(n), np.flatnonzero(np.diff(I)) + 1)
        for rr in rows_by_day:
            i = int(I[rr[0]]); Ti = T[rr].astype(np.int64); k0 = i * 1000; keys = k0 + Ti
            lv = np.where((kk <= k0 + NM - 1) & (kb > k0 - 1))[0]
            if len(lv) == 0:
                continue
            Lp = px_l[lv]; A = (kk[lv][:, None] <= keys[None, :]) & (keys[None, :] < kb[lv][:, None])
            pr = px[rr]; d = (pr[None, :] - Lp[:, None]) / pr[None, :] * 1e4
            # ---- touches today (frozen scan scope: levels within 3% of today's 09:30 open; window = active minutes)
            op = G["open"][i, 0]; touch_t = {}; ok = np.isfinite(band[i]).all()
            cnt_today = np.zeros((len(lv), NM))
            side_today = np.zeros((len(lv), NM))
            prior = tcount[lv].copy()
            if ok:
                c, hi, lo = G["close"][i], G["high"][i], G["low"][i]
                for a_, l in enumerate(lv):
                    if abs(px_l[l] / op - 1) >= 0.03 or not (kk[l] < k0 + 389 and kb[l] > k0):
                        continue
                    t0 = int(kk[l] - k0 + 1) if kk[l] >= k0 else 0
                    t1 = int(kb[l] - k0 - 1) if kb[l] < k0 + 1000 else 389
                    for t, sd in scan_touches(c, hi, lo, band[i], px_l[l], t0, t1):
                        cnt_today[a_, t] += 1; side_today[a_, t] = sd
                tcount[lv] += cnt_today.sum(1)
            cum = prior[:, None] + np.cumsum(cnt_today, 1)                       # touches up to and including minute t
            tc = np.clip(Ti, 0, None); cum_r = np.where(Ti[None, :] >= 0, cum[:, tc], prior[:, None])
            prior_r = cum_r - np.where(Ti[None, :] >= 0, cnt_today[:, tc], 0)    # before this row's touch
            above = A & (d < 0); below = A & (d >= 0)
            da = np.where(above, d, -np.inf); db = np.where(below, d, np.inf)
            oa = np.argsort(-da, axis=0); ob = np.argsort(db, axis=0); cols = np.arange(len(rr))
            u1, u2, b1, b2 = oa[0], oa[1] if len(lv) > 1 else oa[0], ob[0], ob[1] if len(lv) > 1 else ob[0]
            has_u1 = above[u1, cols]; has_u2 = above[u2, cols] & (len(lv) > 1); has_b1 = below[b1, cols]; has_b2 = below[b2, cols] & (len(lv) > 1)
            jr = jrow[rr]
            out[pfx + "up1_d_bp"][rr] = np.where(has_u1, d[u1, cols], np.nan)
            out[pfx + "up2_d_bp"][rr] = np.where(has_u2, d[u2, cols], np.nan)
            out[pfx + "dn1_d_bp"][rr] = np.where(has_b1, d[b1, cols], np.nan)
            out[pfx + "dn2_d_bp"][rr] = np.where(has_b2, d[b2, cols], np.nan)
            out[pfx + "up1_kind"][rr] = np.where(has_u1, kind_l[lv][u1], np.nan)
            out[pfx + "dn1_kind"][rr] = np.where(has_b1, kind_l[lv][b1], np.nan)
            out[pfx + "up1_age"][rr] = np.where(has_u1, jr - kidx[lv][u1], np.nan)
            out[pfx + "dn1_age"][rr] = np.where(has_b1, jr - kidx[lv][b1], np.nan)
            out[pfx + "up1_ntouch"][rr] = np.where(has_u1, cum_r[u1, cols], np.nan)
            out[pfx + "dn1_ntouch"][rr] = np.where(has_b1, cum_r[b1, cols], np.nan)
            out[pfx + "n_up_1pct"][rr] = (above & (d >= -100)).sum(0)
            out[pfx + "n_dn_1pct"][rr] = (below & (d <= 100)).sum(0)
            win = (Ti >= 30) & (Ti <= 330)
            if ok:
                st_r = np.where(Ti[None, :] >= 0, side_today[:, tc], 0) * A
                tou = st_r != 0
                dist = np.where(tou, np.abs(d), np.inf); nn = np.argmin(dist, axis=0); any_t = tou.any(0)
                out[pfx + "touch"][rr] = np.where(win, np.where(any_t, st_r[nn, cols], 0), np.nan)
                out[pfx + "touch_fresh"][rr] = np.where(win, np.where(any_t, (prior_r[nn, cols] == 0).astype(float), 0), np.nan)
        return out
    return f


# ======================================================================= L3a
def part_L3a(P, I, T, ctx):
    G, D = P.G, P.D; out = {}; Tc = np.clip(T, 0, None); pre = T < 0
    for tf in TFS:
        ends = list(range(NM)) if tf == "1m" else TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
        v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
        norm = np.full(v.shape, np.nan); sd = np.full(v.shape, np.nan)
        for i in range(20, D):
            norm[i] = np.median(v[i - 20:i], 0); sd[i] = v[i - 20:i].std(0, ddof=1)
        rvol = v / norm; cls = np.where(rvol >= 2.5, 3, np.where(rvol >= 1.5, 2, np.where(rvol <= 0.7, 0, 1))).astype(float)
        surge = (v > norm + 2 * sd).astype(float); cls[np.isnan(rvol)] = np.nan; surge[np.isnan(rvol)] = np.nan
        nb = len(ends); key = np.arange(D)[:, None] * 1000 + np.array(ends)[None, :]
        j = np.searchsorted(key.ravel(), I.astype(np.int64) * 1000 + T, side="right") - 1
        for nm, a in (("rvol", rvol), ("cls", cls), ("surge", surge)):
            out[f"L3a_{nm}_{tf}"] = take(a.ravel(), j)
        slot = np.searchsorted(np.array(ends), Tc)                              # slot the current minute belongs to (pre-open: first)
        nn = norm[I, slot]
        out[f"L3a_norm_now_{tf}"] = nn
        if tf != "1m":
            s0 = np.array(starts)[slot]; cumv = np.cumsum(G["volume"], 1)
            fv = cumv[I, Tc] - np.where(s0 > 0, cumv[I, np.clip(s0 - 1, 0, None)], 0)
            out[f"L3a_xform_ratio_{tf}"] = np.where(pre, np.nan, fv / nn)
    return out


# ======================================================================= L4 (context, Playbooks B and E)
def shift(x, k=1):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def official_daily(daily_csv, div_csv, cut):
    S = pd.read_csv(daily_csv); S["date"] = S.date.astype(str).str[:10]
    S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
    dates = S.date.values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close")); v = S.volume.values.astype(float)
    dv = pd.read_csv(div_csv); dv = dv[dv.ex_date <= cut]; Dv = np.zeros(n)
    for e, a in zip(dv.ex_date, dv.amount):
        k = int(np.searchsorted(dates, e))
        if k < n:
            Dv[k] += a
    tr = np.empty(n); tr[0] = c[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    fac = tr / c; ah, al, ac = h * fac, l * fac, c * fac
    d = pd.Series(ac).diff(); u = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean().values; dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean().values
    r2 = 100 * u / (u + dn); cum = r2 + shift(r2)
    sma5 = pd.Series(ac).rolling(5).mean().values; sma200 = pd.Series(ac).rolling(200).mean().values
    pc = shift(ac); trr = np.maximum(ah - al, np.maximum(np.abs(ah - pc), np.abs(al - pc))); atr14 = pd.Series(trr).rolling(14).mean().values
    _, piv = layer1(ah, al, ac, 3); ra = np.full(n, np.nan); swl = np.full(n, np.nan); Hs, Ls, jj = [], [], 0; pv = sorted(piv)
    for t in range(n):
        while jj < len(pv) and pv[jj][0] <= t:
            (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3]); jj += 1
        if Ls:
            swl[t] = Ls[-1]
        if len(Hs) >= 2 and len(Ls) >= 2:
            ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
    wk = pd.to_datetime(pd.Series(dates)).dt.to_period("W-FRI").astype(str).values
    wlow = pd.Series(al).groupby(wk).transform("min").values; first = {}
    for k in range(n):
        first.setdefault(wk[k], k)
    pwl = np.array([wlow[first[wk[k]] - 1] if first[wk[k]] > 0 else np.nan for k in range(n)])
    relvol = v / pd.Series(v).rolling(20).median().shift(1).values
    lvs = np.column_stack([swl, shift(al), pwl, sma200]); dd = (ac[:, None] - lvs) / atr14[:, None]; dd = np.where(lvs <= ac[:, None], dd, np.inf)
    sup = np.min(np.where(np.isfinite(dd), dd, np.inf), 1); sup[~np.isfinite(sup)] = np.nan
    return dict(dates=dates, c=c, tr=tr, ac=ac, u=u, dn=dn, r2=r2, cum=cum, sma5=sma5, sma200=sma200, ra=ra, relvol=relvol, sup=sup,
                Dv_by_date=dict(zip(dv.ex_date, dv.amount)))


def load_vix(vix_csv, cut):
    V = pd.read_csv(vix_csv); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V = V[(V.d >= "2014-01-01") & (V.d <= cut)]
    return V.set_index("d").CLOSE.astype(float)


def build_ctx(P, daily_csv, vix_csv, div_csv, cut_official):
    OD = official_daily(daily_csv, div_csv, cut_official); days = P.DAYS
    kprev = np.searchsorted(OD["dates"], days, side="left") - 1                 # last official session strictly before the day
    ctx = dict(OD=OD, kprev=kprev, prev_close_off=np.where(kprev >= 0, OD["c"][np.clip(kprev, 0, None)], np.nan))
    ctx["div_today"] = np.array([OD["Dv_by_date"].get(d, 0.0) for d in days])
    V = load_vix(vix_csv, cut_official)
    vd = V.index.values; vv = V.values; ew = pd.Series(vv).ewm(alpha=0.05, adjust=False).mean().values
    kv = np.searchsorted(vd, days, side="left") - 1
    ok = kv >= 0; kvc = np.clip(kv, 0, None)
    ctx["vix_prev"] = np.where(ok, vv[kvc], np.nan); ctx["vix_ewm_prev"] = np.where(ok, ew[kvc], np.nan)
    pct = np.array([np.mean(vv[max(0, k - 251):k + 1] <= vv[k]) if k >= 251 else np.nan for k in range(len(vv))])
    ctx["vix_pct_prev"] = np.where(ok, pct[kvc], np.nan)
    return ctx


def calendar(P):
    dt = pd.to_datetime(pd.Series(P.DAYS)); ym = dt.dt.strftime("%Y-%m").values
    tdom = pd.Series(1, index=range(P.D)).groupby(ym).cumsum().values
    tdom_rev = pd.Series(1, index=range(P.D)).groupby(ym).transform("sum").values - tdom
    third_fri = {}
    for y_m in np.unique(ym):
        d0 = pd.Timestamp(y_m + "-01"); fr = d0 + pd.Timedelta(days=(4 - d0.weekday()) % 7) + pd.Timedelta(days=14); third_fri[y_m] = fr
    wk = dt.dt.to_period("W-FRI").values; tf_wk = {y_m: pd.Period(third_fri[y_m], freq="W-FRI") for y_m in third_fri}
    opw = np.array([wk[k] == tf_wk[ym[k]] for k in range(P.D)])
    opd = np.zeros(P.D, bool)
    for y_m, fr in third_fri.items():
        idx = np.where((ym == y_m) & (dt.values <= np.datetime64(fr)) & opw)[0]
        if len(idx):
            opd[idx[-1]] = True
    return dict(dow=dt.dt.weekday.values, tdom=tdom, tdom_rev=tdom_rev, opex_week=opw.astype(float), opex_day=opd.astype(float))


def part_L4(P, I, T, ctx):
    out = {}; pre = T < 0; px = row_price(P, I, T); px_now = np.where(pre, np.nan, px)
    cal = calendar(P)
    out["L4_vix_prev"], out["L4_vix_prev_ewm"], out["L4_vix_pct252_prev"] = ctx["vix_prev"][I], ctx["vix_ewm_prev"][I], ctx["vix_pct_prev"][I]
    for k in ("dow", "tdom", "tdom_rev", "opex_week", "opex_day"):
        out["L4_" + k] = cal[k][I].astype(float)
    OD = ctx["OD"]; kp = ctx["kprev"][I]; okp = kp >= 0; kc = np.clip(kp, 0, None)
    g = lambda a: np.where(okp, a[kc], np.nan)  # noqa: E731
    out["L4_B_cumrsi2_prev"] = g(OD["cum"]); out["L4_B_above200_prev"] = np.where(okp, (OD["ac"] > OD["sma200"])[kc].astype(float), np.nan)
    out["L4_B_above200_prev"][np.isnan(g(OD["sma200"]))] = np.nan
    out["L4_B_signal_prev"] = np.where(np.isfinite(out["L4_B_cumrsi2_prev"]) & np.isfinite(out["L4_B_above200_prev"]),
                                       ((out["L4_B_cumrsi2_prev"] < 35) & (out["L4_B_above200_prev"] == 1)).astype(float), np.nan)
    out["L4_B_sma5_prev"] = g(OD["sma5"]); out["L4_B_relvol_prev"] = g(OD["relvol"]); out["L4_B_supdist_prev"] = g(OD["sup"])
    out["L4_B_ruleA_adj_prev"] = g(OD["ra"])
    # provisional "now": today's close replaced by the current 1-minute price (forward total-return factor through yesterday)
    ac_prev = g(OD["ac"]); ac_now = g(OD["tr"]) * (px_now + ctx["div_today"][I]) / g(OD["c"])
    dlt = ac_now - ac_prev
    u_now = 0.5 * g(OD["u"]) + 0.5 * np.maximum(dlt, 0); dn_now = 0.5 * g(OD["dn"]) + 0.5 * np.maximum(-dlt, 0)
    r2_now = 100 * u_now / (u_now + dn_now); out["L4_B_cumrsi2_now"] = r2_now + g(OD["r2"])
    acs = pd.Series(OD["ac"]); s199 = acs.rolling(199).sum().values; s4 = acs.rolling(4).sum().values
    sma200_now = (g(s199) + ac_now) / 200; sma5_now = (g(s4) + ac_now) / 5
    out["L4_B_above200_now"] = np.where(np.isfinite(sma200_now) & np.isfinite(ac_now), (ac_now > sma200_now).astype(float), np.nan)
    out["L4_B_signal_now"] = np.where(np.isfinite(out["L4_B_cumrsi2_now"]) & np.isfinite(out["L4_B_above200_now"]),
                                      ((out["L4_B_cumrsi2_now"] < 35) & (out["L4_B_above200_now"] == 1)).astype(float), np.nan)
    out["L4_B_exit_now"] = np.where(np.isfinite(sma5_now) & np.isfinite(ac_now), (ac_now > sma5_now).astype(float), np.nan)
    # Playbook E on row 958 (t = 388); sd60 / vrel baselines from previous FULL sessions only
    G = P.G; C, H, L, V = G["close"], G["high"], G["low"], G["volume"]; full = ~P.HALF
    r10 = np.where(full, C[:, 388] / C[:, 379] - 1, np.nan)
    vw = np.where(full, V[:, 380:389].sum(1), np.nan)
    fi = np.where(full)[0]
    sd = np.full(P.D, np.nan); sd[fi] = pd.Series(r10[fi]).rolling(60).std().shift(1).values
    vm = np.full(P.D, np.nan); vm[fi] = pd.Series(vw[fi]).rolling(20).median().shift(1).values
    hi, lo = H[:, :389].max(1), L[:, :389].min(1); posr = np.where(hi > lo, (C[:, 388] - lo) / (hi - lo), 0.5)
    at958 = T == 388
    out["L4_E_sd60"] = np.where(full[I], sd[I], np.nan)
    e = lambda a: np.where(at958, a[I], np.nan)  # noqa: E731
    out["L4_E_r10"] = e(r10); out["L4_E_posr"] = e(posr); out["L4_E_vrel"] = e(vw / vm)
    fire = np.isfinite(r10) & np.isfinite(sd) & (np.abs(r10) > 1.5 * sd)
    out["L4_E_fire"] = np.where(at958 & np.isfinite(sd[I]) & np.isfinite(r10[I]), fire[I].astype(float), np.nan)
    out["L4_E_side"] = np.where(at958 & np.isfinite(r10[I]), np.where(r10[I] > 0, -1.0, 1.0), np.nan)
    calm = (ctx["vix_prev"] < 35) & (ctx["vix_prev"] < ctx["vix_ewm_prev"])
    out["L4_E_calm_prev"] = np.where(at958 & np.isfinite(ctx["vix_prev"][I]), calm[I].astype(float), np.nan)
    out["L4_E_ruleA_adj_prev"] = np.where(at958, g(OD["ra"]), np.nan)
    return out


# ======================================================================= runner
PARTS = {"base": ("base", part_base), "L1vol": ("L1", part_L1vol), "L2day": ("L2", part_L2day), "L3a": ("L3a", part_L3a), "L4": ("L4", part_L4)}
for _tf in TFS:
    PARTS[f"L1_{_tf}"] = ("L1", part_L1(_tf))
for _tf in HTF:
    PARTS[f"L2sw_{_tf}"] = ("L2", part_L2sw(_tf))
PART_ORDER = ["base", "L1_1m", "L1_15m", "L1_1h", "L1_4h", "L1_daily", "L1vol", "L2day", "L2sw_15m", "L2sw_1h", "L2sw_4h", "L2sw_daily", "L3a", "L4"]
_CACHE = {}


def get_world(args, variant):
    if variant not in _CACHE:
        panel, daily, vix, div = args
        cut, cutm = VARIANTS[variant]
        P = PanelCal(panel, cut, cutm)
        cut_off = cut if cutm is None else (pd.Timestamp(cut) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")   # official close not known intraday
        ctx = build_ctx(P, daily, vix, div, cut_off); ctx["vix_csv"], ctx["cut_official"] = vix, cut_off
        I, T = rows_of(P)
        _CACHE[variant] = (P, ctx, I, T)
    return _CACHE[variant]


def to_frame(d):
    out = {}
    for k, a in d.items():
        a = np.asarray(a)
        out[k] = a if a.dtype in (np.int8, np.int16) else a.astype(F32)
    return pd.DataFrame(out)


def run_part(args, variant, part, outdir):
    t0 = time.time(); P, ctx, I, T = get_world(args, variant)
    df = to_frame(PARTS[part][1](P, I, T, ctx))
    yr = P.YEAR[I]; d = os.path.join(outdir, variant, "parts", part); os.makedirs(d, exist_ok=True)
    for y in np.unique(yr):
        df[yr == y].reset_index(drop=True).to_parquet(os.path.join(d, f"{y}.parquet"), index=False)
    return variant, part, df.shape[1], round(time.time() - t0, 1)


def write_rows(args, variant, outdir):
    P, ctx, I, T = get_world(args, variant)
    m = (T + 570).astype(np.int16); clk = (m + 1).astype(int)
    K = pd.DataFrame({"date": pd.array(P.DAYS[I], dtype="string"), "minute": m, "t": T.astype(np.int16),
                      "asof": pd.array([f"{x // 60:02d}:{x % 60:02d}" for x in clk], dtype="string")})
    yr = P.YEAR[I]; d = os.path.join(outdir, variant, "_rows"); os.makedirs(d, exist_ok=True)
    for y in np.unique(yr):
        K[yr == y].reset_index(drop=True).to_parquet(os.path.join(d, f"{y}.parquet"), index=False)
    return variant, "_rows", 4, len(K)


def merge(outdir, variant):
    base = os.path.join(outdir, variant)
    years = sorted(f[:4] for f in os.listdir(os.path.join(base, "_rows")))
    blocks = {}
    for p in PART_ORDER:
        blocks.setdefault(PARTS[p][0], []).append(p)
    for blk, parts in blocks.items():
        os.makedirs(os.path.join(base, blk), exist_ok=True)
        for y in years:
            K = pd.read_parquet(os.path.join(base, "_rows", f"{y}.parquet"))
            dfs = [pd.read_parquet(os.path.join(base, "parts", p, f"{y}.parquet")) for p in parts]
            assert all(len(x) == len(K) for x in dfs), (blk, y)
            pd.concat([K] + dfs, axis=1).to_parquet(os.path.join(base, blk, f"{y}.parquet"), index=False)


def build(args, outdir, workers, variants):
    t0 = time.time(); jobs = [(v, "_rows") for v in variants] + [(v, p) for v in variants for p in PART_ORDER]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fut = {ex.submit(write_rows if p == "_rows" else run_part, args, v, *(() if p == "_rows" else (p,)), outdir): (v, p) for v, p in jobs}
        for f in as_completed(fut):
            print("done", f.result(), f"{time.time() - t0:.0f}s", flush=True)
    for v in variants:
        merge(outdir, v)
    print(f"merged; total {time.time() - t0:.0f}s", flush=True)


def _neq(a, b):
    a = a.to_numpy(); b = b.to_numpy()
    if a.dtype.kind in "fiub" and b.dtype.kind in "fiub":
        a = a.astype(float); b = b.astype(float)
        return ~((a == b) | (np.isnan(a) & np.isnan(b)))
    return a.astype(str) != b.astype(str)


def check(outdir):
    blocks = sorted(x for x in os.listdir(os.path.join(outdir, "full")) if x not in ("parts", "_rows"))
    rep = []
    for v, (cut, cutm) in (("cutday", VARIANTS["cutday"]), ("cutintra", VARIANTS["cutintra"])):
        for blk in blocks:
            nbad, ncell, worst = 0, 0, {}
            for y in [str(y) for y in range(2016, 2021)]:
                A = pd.read_parquet(os.path.join(outdir, "full", blk, f"{y}.parquet")); B = pd.read_parquet(os.path.join(outdir, v, blk, f"{y}.parquet"))
                lim = (A.date < cut) | ((A.date == cut) & (A.minute <= (cutm if cutm is not None else 959)))
                A = A[lim].reset_index(drop=True); B = B.iloc[:len(A)].reset_index(drop=True)
                assert (A.date.astype(str).values == B.date.astype(str).values).all() and (A.minute.values == B.minute.values).all(), (v, blk, y)
                for c in A.columns:
                    bad = _neq(A[c], B[c]); nb = int(bad.sum()); nbad += nb; ncell += len(bad)
                    if nb:
                        worst[c] = worst.get(c, 0) + nb
            rep.append((v, blk, ncell, nbad, sorted(worst.items(), key=lambda x: -x[1])[:8]))
            print(f"LOOK-AHEAD {v:8s} {blk:4s}: cells {ncell:,} mismatched {nbad:,} {'PASS' if nbad == 0 else 'FAIL'} {rep[-1][4] if nbad else ''}", flush=True)
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        panel, daily, vix, div, outdir = sys.argv[2:7]
        w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
        vs = sys.argv[sys.argv.index("--variants") + 1].split(",") if "--variants" in sys.argv else list(VARIANTS)
        build((panel, daily, vix, div), outdir, w, vs)
    elif cmd == "check":
        check(sys.argv[2])
