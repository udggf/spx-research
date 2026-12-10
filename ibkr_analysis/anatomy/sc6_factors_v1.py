#!/usr/bin/env python3
"""sc6 factor coding for PREREG_2026-12-10_full-scorecard-5min-30-60_v1.md: every factor of CHECKLIST_2026-12-09_all-factors_v1.md
and CHECKLIST_2026-12-10_factors-addendum-carbon-etc_v1.md that is FREE-NOW / FREE-FROM-2018-11, can be coded as written, and is not
already coded in fs2_train2_v1.py. Pure functions of arrays: nothing here opens a file. Builder's choices are marked [fill] and listed
in the PREREG section "sc6 factor table".
Conventions (as fs2):
  minute arrays (N days, 390): column i = the 1m bar 09:30+i .. 09:31+i, known at its close (clock i+1).
  clock arrays (N, 391): column k = the value known at 09:30 + k minutes (k = 0 the open, 390 = 16:00).
  daily arrays (one value per session, in session order): the value at that session's close unless the function says "day" (known
  before or at that session's open). seg = segment id: a break of more than 4 calendar days starts a new one (fs2).
  bar arrays (N, nb): fs2 bars_of; bar m closes at clock min((m+1) b, 390).
Every function returns {sub-number: array}. `python sc6_factors_v1.py` (or sc6_train2_v1.py fixtures) runs the fixtures: hand-worked
values on synthetic bars, at least one per factor ID."""
import os, sys, json
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fs2_train2_v1 as F2
nan = np.nan
usual, shift, roll = F2.usual, F2.shift, F2.roll
KD = np.arange(5, 326, 5)                                   # decision clocks: 09:35 .. 14:55 (65)
SQ = np.sqrt


# ----------------------------------------------------------------------------------------------------------- helpers
def dsh(x, k, seg):
    """daily value k sessions back inside the same segment."""
    out = shift(np.asarray(x, float), k); s = shift(np.asarray(seg, float), k); out[np.asarray(seg) != s] = nan; return out


def droll(x, w, fn, seg):
    return roll(np.asarray(x, float), w, fn, np.asarray(seg))


def ewm_seg(x, alpha, seg):
    s = pd.Series(np.asarray(x, float))
    return np.array(s.groupby(np.asarray(seg)).transform(lambda q: q.ewm(alpha=alpha, adjust=False, ignore_na=True).mean()).to_numpy(), float)


def sd1(a, axis): return np.std(a, axis=axis, ddof=1)


def colsh(A, k):
    """shift columns right by k inside each row (NaN pad)."""
    out = np.full(A.shape, nan)
    if k < A.shape[1]: out[:, k:] = A[:, :A.shape[1] - k]
    return out


def mk_bars(O, H, L, C, V, b):
    return F2.bars_of(dict(N=O.shape[0], O=O, H=H, L=L, C=C, V=V), b)


def bar_atr(B, seg):
    """fs2's 20-bar ATR of the bar length, across days inside a segment."""
    sr = F2.Ser(B, np.asarray(seg)); _, _, atr, _ = F2.ctx_raw(sr.c(B["H"]), sr.c(B["L"]), sr.c(B["C"]), sr.seg); return sr.back(atr)


def bar_to_clock(A, b):
    N, nb = A.shape; out = np.full((N, 391), nan); out[:, np.minimum((np.arange(nb) + 1) * b, 390)] = A; return out


def ser_apply(B, seg, fn):
    """apply fn to the compressed (valid bars, time order) close series of one bar length; back to (N, nb)."""
    sr = F2.Ser(B, np.asarray(seg)); return sr.back(fn(sr.c(B["C"]), sr.seg, sr))


def clockP(O, C):
    return F2.clock(C, O[:, 0])


def vwap_clock(H, L, C, V):
    tp = (H + L + C) / 3; cv = np.nancumsum(V, 1); cpv = np.nancumsum(np.nan_to_num(tp * V), 1)
    out = F2.clock(cpv / np.where(cv > 0, cv, nan)); out[:, 1:][~np.isfinite(C)] = nan; return out


def sess_hl_clock(H, L, C):
    sh = F2.clock(np.fmax.accumulate(H, 1)); sl = F2.clock(np.fmin.accumulate(L, 1))
    sh[:, 1:][~np.isfinite(C)] = nan; sl[:, 1:][~np.isfinite(C)] = nan; return sh, sl


def logret_min(O, C):
    prevC = np.concatenate([O[:, :1], C[:, :-1]], 1); return np.log(C / prevC)     # fs2 lm: first minute vs the open


class Flat:
    """the 1m bars of all days in time order (valid minutes only), with segment ids, for windows that cross sessions."""
    def __init__(s, O, H, L, C, V, seg):
        N = O.shape[0]; ok = np.isfinite(C) & np.isfinite(H) & np.isfinite(L) & np.isfinite(O); s.idx = np.flatnonzero(ok.ravel())
        s.O, s.H, s.L, s.C = O.ravel()[s.idx], H.ravel()[s.idx], L.ravel()[s.idx], C.ravel()[s.idx]
        s.V = np.nan_to_num(V.ravel()[s.idx]); s.seg = np.asarray(seg)[s.idx // 390]
        s.pos = np.full(N * 390, -1, np.int64); s.pos[s.idx] = np.arange(len(s.idx)); s.pos = s.pos.reshape(N, 390)
        st = np.r_[True, s.seg[1:] != s.seg[:-1]]; s.start = np.maximum.accumulate(np.where(st, np.arange(len(s.idx)), 0))   # first position of the segment

    def at(s, k):
        """flat position of the 1m bar closing at clock k (k >= 1), per day; -1 if missing."""
        return s.pos[:, k - 1]


def gather(x, p, W):
    """x[p - W + 1 .. p] for each p (rows), oldest first; caller checks the segment."""
    return x[p[:, None] + np.arange(-W + 1, 1)[None, :]]


# ----------------------------------------------------------------------------------------------------------- calendars
def nyse_days(y0, y1):
    """NYSE sessions y0..y1 from the holiday rules (no file read)."""
    out = []
    for y in range(y0, y1 + 1):
        def obs(d):
            return d - pd.Timedelta(days=1) if d.weekday() == 5 else d + pd.Timedelta(days=1) if d.weekday() == 6 else d
        def nth(m, wd, n):
            d = pd.Timestamp(y, m, 1); d += pd.Timedelta(days=(wd - d.weekday()) % 7); return d + pd.Timedelta(weeks=n - 1)
        def last(m, wd):
            d = pd.Timestamp(y, m, 1) + pd.offsets.MonthEnd(0)
            while d.weekday() != wd: d -= pd.Timedelta(days=1)
            return d
        hol = {nth(1, 0, 3), nth(2, 0, 3), F2.easter(y) - pd.Timedelta(days=2), last(5, 0), obs(pd.Timestamp(y, 7, 4)), nth(9, 0, 1), nth(11, 3, 4),
               obs(pd.Timestamp(y, 12, 25))}
        nd = pd.Timestamp(y, 1, 1)
        if nd.weekday() != 5: hol.add(obs(nd))                         # a Saturday New Year is not observed on the Friday before
        if y >= 2022: hol.add(obs(pd.Timestamp(y, 6, 19)))
        hol |= {pd.Timestamp(x) for x in ("2018-12-05", "2025-01-09", "2012-10-29", "2012-10-30") if pd.Timestamp(x).year == y}
        for d in pd.date_range(f"{y}-01-01", f"{y}-12-31", freq="B"):
            if d not in hol: out.append(d.strftime("%Y-%m-%d"))
    return np.array(out)


def t05_fomc(days, fomc):
    """T05 (day): 1 on FOMC statement days (the drift runs from the prior close to 13:55), else 0."""
    s = set(fomc); return {"": np.array([1.0 if d in s else 0.0 for d in days])}


def t09_dow(days):
    """T09 (day): weekday 0 (Monday) .. 4 (Friday); its fifths are Monday vs Friday (5 values: lowest / highest)."""
    return {"": np.array([float(pd.Timestamp(d).weekday()) for d in days])}


def c16_rsi2(cum_prev):
    """C16 (day): the project's RSI2_sum at the prior close, lockbox column L4_B_cumrsi2_prev, read as is."""
    return {"": np.asarray(cum_prev, float)}


def c61_earn(days, filings):
    """C61 (day): number of the seven largest companies whose earnings filing (8-K) was accepted at or after 16:00 New York on that day
    ([fill] 'several' kept as the count). filings: {ticker: list of acceptance times as pandas Timestamps in UTC}."""
    cnt = {}
    for tk, ts in filings.items():
        for t in ts:
            ny = t.tz_convert("America/New_York")
            if ny.hour >= 16: cnt[ny.strftime("%Y-%m-%d")] = cnt.get(ny.strftime("%Y-%m-%d"), 0) + 1
    return {"": np.array([float(cnt.get(d, 0)) for d in days])}


def month_pos(cal):
    """per calendar session: sessions before it and after it in the same month (rb6 kst / kend)."""
    ym = np.array([d[:7] for d in cal]); kst = np.zeros(len(cal), int); kend = np.zeros(len(cal), int)
    for m in np.unique(ym):
        ii = np.flatnonzero(ym == m); kst[ii] = np.arange(len(ii)); kend[ii] = np.arange(len(ii))[::-1]
    return kst, kend


def t07_month(cal):
    """T07 (day): rb6's month cycle: -1 when 4 <= sessions left in the month <= 8 (T-8 .. T-4); +1 when <= 3 left or <= 2 before; else 0."""
    kst, kend = month_pos(cal)
    return {"": np.where((kend >= 4) & (kend <= 8), -1.0, np.where((kend <= 3) | (kst <= 2), 1.0, 0.0))}


def c11_vix_wed(cal):
    """C11 (day): VIX settlement Wednesday = 30 days before the third Friday of the next month; [fill] a holiday moves it to the session before."""
    cs = set(cal); out = set()
    for y in range(int(cal[0][:4]) - 1, int(cal[-1][:4]) + 1):
        for m in range(1, 13):
            y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1); f = pd.Timestamp(y2, m2, 1); f += pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
            w = f - pd.Timedelta(days=30)
            while w.strftime("%Y-%m-%d") not in cs and w > pd.Timestamp(cal[0]): w -= pd.Timedelta(days=1)
            out.add(w.strftime("%Y-%m-%d"))
    return {"": np.array([1.0 if d in out else 0.0 for d in cal])}


# ----------------------------------------------------------------------------------------------------------- daily: SPY
def atr14d(H, L, C, seg):
    Cp = dsh(C, 1, seg); TR = np.fmax(H, Cp) - np.fmin(L, Cp); TR[~np.isfinite(Cp)] = nan; return droll(TR, 14, np.mean, seg)


def rv20(C, seg):
    r = np.log(np.asarray(C, float) / dsh(C, 1, seg)); return droll(r, 20, sd1, seg) * SQ(252)


def t01_band(vix, C, seg):
    """T01 / T04 / C51 band unit at the close: min(VIX, 1.15 RV20) / sqrt(252) (rb2 / rb3 `sh`)."""
    return np.fmin(np.asarray(vix, float) / 100, 1.15 * rv20(C, seg)) / SQ(252) * np.where(np.isfinite(vix) & np.isfinite(rv20(C, seg)), 1, nan)


def pct_last(x, w, seg):
    """share of the last w values (incl. this one) at or below this one; NaN unless all w are finite."""
    def fn(a, axis): return np.where(np.isfinite(a).all(axis), (a <= a[:, -1:]).mean(axis), nan)
    return droll(x, w, fn, seg)


def t18_overnight(O, C, seg):
    """T18 (day): EWMA, lambda 1/121, of overnight log returns including today's gap ([fill] restarted at a segment start)."""
    on = np.log(np.asarray(O, float) / dsh(C, 1, seg)); return {"": ewm_seg(on, 1 / 121, seg)}


def t19a_gap(O, H, L, C, seg):
    """T19a (day): (open - previous close) / ATR14d of the previous close."""
    return {"a": (np.asarray(O, float) - dsh(C, 1, seg)) / dsh(atr14d(H, L, C, seg), 1, seg)}


def t31_vol(vix, C, seg):
    return {"a": np.asarray(vix, float), "b": pct_last(rv20(C, seg), 252, seg)}


def t32_term(vix, vix9d, vix3m):
    return {"a": np.asarray(vix9d, float) / vix, "b": np.asarray(vix, float) / vix3m}


def t33_200d(C, seg):
    return {"": np.sign(np.asarray(C, float) - droll(C, 200, np.mean, seg))}


def t39_dix(dix, seg):
    return {"": pct_last(dix, 250, seg)}


def t15a_autocorr(C):
    """T15a (close): lag-1 autocorrelation of the day's 5-min returns (closes at minute ends 5, 10, ... as rb6)."""
    out = np.full(C.shape[0], nan)
    for j in range(C.shape[0]):
        c5 = C[j, 4::5]; c5 = c5[np.isfinite(c5)]
        if len(c5) > 5:
            r = np.diff(np.log(c5))
            if np.std(r[:-1]) > 0 and np.std(r[1:]) > 0: out[j] = np.corrcoef(r[:-1], r[1:])[0, 1]
    return {"a": out}


# ----------------------------------------------------------------------------------------------------------- daily: VIX state (C)
def c01_z(vix, seg):
    return {"": np.log(np.asarray(vix, float)) - np.log(droll(vix, 63, np.median, seg))}


def c02_spike(vix, seg):
    """C02 (close): a = VIX >= 18 and VIX / min(prior 10 closes) >= 1.25, no earlier start in the 10 sessions before; b [fill] the strict
    variant: VIX >= 30 with the same ratio, de-clustered 10 sessions."""
    v = np.asarray(vix, float); lo = dsh(droll(v, 10, np.min, seg), 1, seg); ok = np.isfinite(v) & np.isfinite(lo); out = {}
    for nm, lev in (("a", 18.0), ("b", 30.0)):
        cand = ok & (v >= lev) & (v / np.where(ok, lo, 1) >= 1.25); f = np.zeros(len(v)); last = -99; ps = None
        for t in range(len(v)):
            if seg[t] != ps: last = -99; ps = seg[t]
            if cand[t] and t - last > 10: f[t] = 1; last = t
        f[~ok] = nan; out[nm] = f
    return out


def c03_turn(vix, vix9d, seg):
    """C03 (close): after a C02a start t0, the first session s in t0+1 .. t0+15 (same segment) with Z >= 0.18 and (VIX <= 0.93 x max VIX
    over t0..s, or VIX9D crossing from at/above to below VIX)."""
    v = np.asarray(vix, float); v9 = np.asarray(vix9d, float); Z = c01_z(v, seg)[""]; st = c02_spike(v, seg)["a"]
    out = np.where(np.isfinite(Z), 0.0, nan)
    for t0 in np.flatnonzero(st == 1):
        for s in range(t0 + 1, min(t0 + 16, len(v))):
            if seg[s] != seg[t0]: break
            cross = v9[s - 1] >= v[s - 1] and v9[s] < v[s]
            if Z[s] >= 0.18 and (v[s] <= 0.93 * np.max(v[t0:s + 1]) or cross): out[s] = 1.0; break
    return {"": out}


def c04_har(vix, seg):
    lv = np.log(np.asarray(vix, float)); m63 = np.log(droll(vix, 63, np.median, seg)); v5 = droll(lv, 5, np.mean, seg)
    return {"a": v5 - m63, "b": droll(lv, 22, np.mean, seg) - m63, "c": lv - v5}           # c [fill]: the "1d vs 5d" spread


def c05_mom(vix, seg):
    lv = np.log(np.asarray(vix, float)); return {"a": lv - dsh(lv, 1, seg), "b": lv - dsh(lv, 5, seg), "c": lv - dsh(lv, 20, seg)}


def c08_fear(vix, vix3m):
    v = np.asarray(vix, float); x = np.where((v >= 20) & (v / vix3m >= 1), 1.0, 0.0); x[~(np.isfinite(v) & np.isfinite(vix3m))] = nan; return {"": x}


def c09_vixhigh(vix, C, seg):
    """a: VIX above the max of the prior 5 closes and SPY below the min of its prior 5 closes; b [fill]: VIX at its 20-day high and SPY below its 5-day SMA."""
    v = np.asarray(vix, float); C = np.asarray(C, float)
    a = (v > dsh(droll(v, 5, np.max, seg), 1, seg)) & (C < dsh(droll(C, 5, np.min, seg), 1, seg))
    b = (v >= droll(v, 20, np.max, seg)) & (C < droll(C, 5, np.mean, seg))
    fa = np.isfinite(dsh(droll(v, 5, np.max, seg), 1, seg)) & np.isfinite(dsh(droll(C, 5, np.min, seg), 1, seg)); fb = np.isfinite(droll(v, 20, np.max, seg)) & np.isfinite(droll(C, 5, np.mean, seg))
    return {"a": np.where(fa, a.astype(float), nan), "b": np.where(fb, b.astype(float), nan)}


# ----------------------------------------------------------------------------------------------------------- daily: SPY price state (C)
def c13_asym(C, seg):
    r5 = np.log(np.asarray(C, float)) - np.log(dsh(C, 5, seg)); return {"a": np.fmin(r5, 0) + 0 * r5, "b": np.fmax(r5, 0) + 0 * r5}


def c14_dd(C, seg):
    return {"": np.asarray(C, float) / droll(C, 252, np.max, seg) - 1}


def c15_regime(C, vix, seg):
    C = np.asarray(C, float); sma = droll(C, 200, np.mean, seg); dd = c14_dd(C, seg)[""]; m63 = droll(vix, 63, np.median, seg)
    bull = (C > sma) & (dd > -0.10) & (m63 < 22.0); bear = ((C < sma) & (dd <= -0.12)) | ((C < sma) & (m63 >= 22.0))
    x = np.where(bull, 1.0, np.where(bear, -1.0, 0.0)); x[~(np.isfinite(sma) & np.isfinite(dd) & np.isfinite(m63))] = nan; return {"": x}


def c17_sma20(C, H, L, seg):
    d = (np.asarray(C, float) - droll(C, 20, np.mean, seg)) / atr14d(H, L, C, seg); return {"a": d, "b": np.sign(d)}


def c18_sma5(C, seg):
    m = droll(C, 5, np.mean, seg); return {"": np.where(np.isfinite(m), (np.asarray(C, float) >= m).astype(float), nan)}


def c19_low10(C, seg):
    m = dsh(droll(C, 9, np.min, seg), 1, seg); return {"": np.where(np.isfinite(m), (np.asarray(C, float) <= m).astype(float), nan)}


def c20_three(C, seg):
    C = np.asarray(C, float); c1, c2, c3 = dsh(C, 1, seg), dsh(C, 2, seg), dsh(C, 3, seg)
    return {"": np.where(np.isfinite(c3), ((C < c1) & (c1 < c2) & (c2 < c3)).astype(float), nan)}


def c21_stall(C, rsi2s_prev, seg):
    """C21 (day j): close j-1 below close j-2, after RSI2_sum >= 80 within the 3 closes before (j-4 .. j-2).
    rsi2s_prev[j] = the project's RSI2_sum at close j-1 (lockbox L4_B_cumrsi2_prev); C = daily closes aligned to the same sessions."""
    C = np.asarray(C, float); r = np.asarray(rsi2s_prev, float); c1, c2 = dsh(C, 1, seg), dsh(C, 2, seg)
    mx = np.fmax(np.fmax(dsh(r, 1, seg), dsh(r, 2, seg)), dsh(r, 3, seg))                  # sums at closes j-2, j-3, j-4
    ok = np.isfinite(c1) & np.isfinite(c2) & np.isfinite(dsh(r, 1, seg)) & np.isfinite(dsh(r, 3, seg))
    return {"": np.where(ok, ((c1 < c2) & (mx >= 80)).astype(float), nan)}


def c22_stretch(C, H, L, seg):
    C = np.asarray(C, float); e5 = ewm_seg(C, 2 / 6, seg); e5[~np.isfinite(dsh(C, 4, seg))] = nan      # [fill] EMA span 5, from the 5th session of a segment
    r5 = np.log(C) - np.log(dsh(C, 5, seg))
    return {"a": (C - e5) / atr14d(H, L, C, seg), "b": r5 / droll(r5, 252, sd1, seg)}                  # b [fill] z vs the trailing 252-session sd


def c23_echo(C, seg):
    """C23 (close; the build removes days with a Fed / CPI / jobs release the next session): a calm day (|r| <= 0.65%) on which a
    |r| >= 2% day leaves the 10- or 20-day window and that window's realised vol steps down >= 15% from the day before."""
    C = np.asarray(C, float); r = C / dsh(C, 1, seg) - 1; calm = np.abs(r) <= 0.0065; f = np.zeros(len(C), bool)
    for W in (10, 20):
        vol = droll(r, W, sd1, seg); leave = np.abs(dsh(r, W, seg)) >= 0.02; f |= leave & (vol <= 0.85 * dsh(vol, 1, seg))
    ok = np.isfinite(dsh(droll(r, 10, sd1, seg), 1, seg)) & np.isfinite(dsh(r, 10, seg))       # the 20-day leg counts when its inputs exist
    return {"": np.where(ok, (calm & f).astype(float), nan)}


# ----------------------------------------------------------------------------------------------------------- daily: gamma (T02)
def t02_gamma(gd, gv, days, dv):
    """as fs2 gamma_low: gn = yesterday's GEX / mean dollar volume of the 20 sessions before; med = median of the last 126 gn.
    T02a = gn - med; T02b = sign of yesterday's GEX. Also returns the LOW flag (1 / 0 / -1), which must equal fs2's."""
    N = len(days); gn_ = np.full(N, nan); md_ = np.full(N, nan); sg = np.full(N, nan); low = np.full(N, -1, np.int8); gh = []
    for j in range(N):
        prev = list(range(max(0, j - 20), j)); adv = float(np.mean(dv[prev])) if len(prev) == 20 else nan
        k = np.searchsorted(gd, days[j]) - 1; gn = gv[k] / adv if k >= 0 and np.isfinite(adv) and adv > 0 else nan
        if k >= 0: sg[j] = np.sign(gv[k])
        med = float(np.median(gh[-126:])) if len(gh) >= 126 else nan
        if np.isfinite(gn) and np.isfinite(med): low[j] = 1 if gn <= med else 0
        gn_[j], md_[j] = gn, med
        if np.isfinite(gn): gh.append(gn)
    return {"a": gn_ - md_, "b": sg}, low


# ----------------------------------------------------------------------------------------------------------- intraday (clock arrays)
def t01_gtbr(Pc, pc, sh, low):
    """T01: sign of the move since yesterday's close when gamma is LOW and |move| >= 0.75 sqrt(f) sh, f = 0.5 + 0.5 (minutes since 09:30) / 390
    (rb2); 0 otherwise; missing without a gamma state."""
    k = np.arange(391.0); f = 0.5 + 0.5 * k / 390; m = Pc / pc[:, None] - 1; band = 0.75 * SQ(f)[None, :] * np.asarray(sh, float)[:, None]
    with np.errstate(invalid="ignore"):
        s = np.where((np.abs(m) >= band) & (m != 0), np.sign(m), 0.0) * (np.asarray(low) == 1)[:, None]
    s[~np.isfinite(m) | ~np.isfinite(band) | (np.asarray(low) < 0)[:, None]] = nan
    return {"": s}


def t04_letf(Pc, pc, sh):
    """T04 at the 60m closes 13:30 and 14:30 (15:30 is after the last decision): sign of the move since yesterday's close when |move| >= k
    ([fill] k = rb3's band 0.75 sqrt(f) sh) and it has the sign of yesterday's close -> 10:00 move; else 0. Other closes missing."""
    out = np.full(Pc.shape, nan); m10 = Pc[:, 30] / pc - 1
    for k in (240, 300):
        m = Pc[:, k] / pc - 1; thr = 0.75 * SQ(0.5 + 0.5 * k / 390) * sh
        with np.errstate(invalid="ignore"):
            s = np.where((np.abs(m) >= thr) & (m != 0) & (np.sign(m) == np.sign(m10)), np.sign(m), 0.0)
        s[~(np.isfinite(m) & np.isfinite(m10) & np.isfinite(thr))] = nan; out[:, k] = s
    return {"": out}


def t06_release(Pc, Pe, es510, es525, events):
    """T06: on release days, a = the first 15 minutes' move after the latest 08:30 / 10:00 / 14:00 release whose 15 minutes are complete
    (bp; 08:30 releases read on ES 08:30 -> 08:45), b = the share of that move still held at the clock (SPY, or ES for 08:30).
    events: {day row: [(NY minute, kind), ...]}. Other days missing."""
    N = Pc.shape[0]; A = np.full((N, 391), nan); B = np.full((N, 391), nan); k = np.arange(391)
    for j, lst in events.items():
        for mnt in sorted({m for m, _ in lst}):
            if mnt == 510:
                b0, b1 = es510[j], es525[j]; path = Pe[j]; k0 = 0
            elif 570 <= mnt <= 945:
                b0, b1 = Pc[j, mnt - 570], Pc[j, mnt - 555]; path = Pc[j]; k0 = mnt - 555
            else:
                continue
            if not (np.isfinite(b0) and np.isfinite(b1) and b0 > 0): continue
            sel = k >= k0; A[j, sel] = np.log(b1 / b0) * 1e4
            B[j, sel] = (path[sel] - b0) / (b1 - b0) if b1 != b0 else nan
    return {"a": A, "b": B}


def t08_6040(Pc, Ptl, spy_pm, tlt_pm, last5):
    """T08 (form B): on the last 5 sessions of a month [fill 5]: SPY month-to-date minus TLT month-to-date (bp), both from the previous
    month's last close to the clock. Other days missing."""
    x = ((Pc / spy_pm[:, None] - 1) - (Ptl / tlt_pm[:, None] - 1)) * 1e4; x[~np.asarray(last5, bool)] = nan; return {"": x}


def t10_noise(Pc, O0, pc, vw):
    """T10: a = distance beyond the noise band max/min(open, prev close) x (1 +/- 14-day same-minute mean |move from the open|) (bp; 0
    inside); b = side of the session VWAP. [fill] the 14-day mean needs 10 of the 14 days."""
    mv = np.abs(Pc / O0[:, None] - 1); sg = usual(mv, "mean", n=14, need=10)
    UB = np.fmax(O0, pc)[:, None] * (1 + sg); LB = np.fmin(O0, pc)[:, None] * (1 - sg)
    a = np.where(Pc > UB, (Pc / UB - 1) * 1e4, np.where(Pc < LB, (Pc / LB - 1) * 1e4, 0.0)); a[~(np.isfinite(UB) & np.isfinite(Pc))] = nan
    return {"a": a, "b": np.sign(Pc - vw)}


def t11_smooth(Pc):
    """T11 on 5m closes, the last 12 bars of the session [fill N = 12]: a = share of sum |r| from the 3 largest; b = share of bars with the
    sign of the 12-bar net move."""
    r = np.log(Pc[:, 5::5] / Pc[:, :-5:5]); N = r.shape[0]; A = np.full((N, 391), nan); B = np.full((N, 391), nan)
    if r.shape[1] >= 12:
        W = swv(r, 12, axis=1); ab = np.sort(np.abs(W), -1); tot = ab.sum(-1)
        with np.errstate(all="ignore"):
            a = ab[..., -3:].sum(-1) / tot; b = (np.sign(W) == np.sign(W.sum(-1))[..., None]).mean(-1)
        a[~np.isfinite(W).all(-1)] = nan; b[~np.isfinite(W).all(-1)] = nan
        cols = 5 * (np.arange(11, r.shape[1]) + 1); A[:, cols] = a; B[:, cols] = b
    return {"a": A, "b": B}


def t12_ext(Pc, lm, V):
    """T12: a = 30-min log return / sqrt(sum over its 30 minutes of the 20-day same-minute median squared 1m return); b = a when the 30
    minutes' volume >= 1.5 x its usual (20-day same-clock median), else 0."""
    q = usual(lm ** 2, "median"); cq = F2.clock(np.cumsum(q, 1), 0.0); cv = F2.clock(np.nancumsum(V, 1), 0.0)
    N = Pc.shape[0]; z = np.full((N, 391), nan); v30 = np.full((N, 391), nan)
    z[:, 30:] = np.log(Pc[:, 30:] / Pc[:, :-30]) / SQ(cq[:, 30:] - cq[:, :-30]); v30[:, 30:] = cv[:, 30:] - cv[:, :-30]; v30[~np.isfinite(Pc)] = nan
    uv = usual(v30, "median"); b = np.where(v30 >= 1.5 * uv, z, 0.0); b[~(np.isfinite(uv) & np.isfinite(z))] = nan
    return {"a": z, "b": b}


def t13_jump(Pc):
    r5 = np.full(Pc.shape, nan); r5[:, 5:] = np.log(Pc[:, 5:] / Pc[:, :-5]); return {"": r5 / usual(np.abs(r5), "median")}


def t14_cgw(Pc, V):
    """T14 (30m): a = (log 30-min volume - 20-day same-clock mean) / sd; b = sign of the 30-min return when a >= 1.5 and |return| >= its
    20-day same-clock median ([fill] "a large bar"), else 0."""
    cv = F2.clock(np.nancumsum(V, 1), 0.0); N = Pc.shape[0]; lv = np.full((N, 391), nan); r = np.full((N, 391), nan)
    with np.errstate(divide="ignore"): lv[:, 30:] = np.log(cv[:, 30:] - cv[:, :-30])
    lv[~np.isfinite(lv)] = nan; r[:, 30:] = np.log(Pc[:, 30:] / Pc[:, :-30])
    vz = (lv - usual(lv, "mean")) / usual(lv, "sd"); big = np.abs(r) >= usual(np.abs(r), "median")
    b = np.where((vz >= 1.5) & big, np.sign(r), 0.0); b[~(np.isfinite(vz) & np.isfinite(usual(np.abs(r), "median")))] = nan
    return {"a": vz, "b": b}


def t15b_regime(Pc, rho_prev):
    """T15b (30m [fill]): rb6's switch: sign of the last 30 minutes' move, x +1 if yesterday's 5-min autocorrelation > 0.10, -1 if < -0.10, else 0."""
    rg = np.where(rho_prev > 0.10, 1.0, np.where(rho_prev < -0.10, -1.0, 0.0)); rg[~np.isfinite(rho_prev)] = nan
    out = np.full(Pc.shape, nan); out[:, 30:] = np.sign(Pc[:, 30:] - Pc[:, :-30]) * rg[:, None]; return {"b": out}


def t16_openrun(O, H, L, C, V, pc):
    """T16 (1m), rb3 #3: at a 1m close, two same-sign 1m bodies, true range <= 2 x and volume <= 2.5 x their 20-day same-minute medians,
    close in the top 35% (bottom 35%) of the bar, in 09:31-09:59 or (09:59-15:25) when the 15-minute RV is above its usual; +1 / -1, else 0."""
    pC = np.concatenate([pc[:, None], C[:, :-1]], 1); TR = np.fmax(H, pC) - np.fmin(L, pC); lm = np.log(C / pC); lm[:, 0] = nan
    RV = np.full(C.shape, nan); cs = np.cumsum(np.nan_to_num(lm ** 2), 1); cn = np.cumsum(np.isfinite(lm), 1)
    RV[:, 15:] = cs[:, 15:] - cs[:, :-15]; RV[:, 15:][(cn[:, 15:] - cn[:, :-15]) < 15] = nan
    mTR, mV, mRV = usual(TR, "median"), usual(V, "median"), usual(RV, "median")
    b = C - O; bp = colsh(b, 1); i = np.arange(390)[None, :]
    okw = ((i >= 1) & (i <= 29)) | ((i >= 30) & (i <= 354) & (RV > mRV))
    ibs = (C - L) / np.fmax(H - L, 0.01)
    with np.errstate(invalid="ignore"):
        s = np.where(okw & (b != 0) & (np.sign(b) == np.sign(bp)) & (TR <= 2 * mTR) & (V <= 2.5 * mV) & (((b > 0) & (ibs >= 0.65)) | ((b < 0) & (ibs <= 0.35))), np.sign(b), 0.0)
    s[~(np.isfinite(mTR) & np.isfinite(mV) & np.isfinite(b))] = nan
    return {"": F2.clock(s)}


def t17_slot(Pc, prevok):
    """T17: sign of yesterday's return over the slot about to start: a 30 minutes (rb6), b 60 minutes."""
    Py = np.full(Pc.shape, nan); Py[1:] = Pc[:-1]; Py[~np.asarray(prevok, bool)] = nan; out = {}
    for nm, L_ in (("a", 30), ("b", 60)):
        x = np.full(Pc.shape, nan); x[:, :391 - L_] = np.sign(np.log(Py[:, L_:] / Py[:, :391 - L_])); out[nm] = x
    return out


def t19b_gaphold(Pc, pc):
    """T19b: share of the opening gap still held at 10:00, (close 10:00 - prev close) / (open - prev close), from 10:00."""
    g = Pc[:, 0] - pc; x = np.where(g != 0, (Pc[:, 30] - pc) / np.where(g != 0, g, 1), nan); out = np.full(Pc.shape, nan); out[:, 30:] = x[:, None]; return {"b": out}


def t20_ib(H, L, Pc, atr_prev):
    """T20 (30m [fill]): a = initial balance (09:30-10:30) width / ATR14d, from 10:30; b = 11:00 close above IB high +1, below IB low -1, else 0, from 11:00."""
    ibh, ibl = np.nanmax(H[:, :60], 1), np.nanmin(L[:, :60], 1); N = Pc.shape[0]; a = np.full((N, 391), nan); b = np.full((N, 391), nan)
    a[:, 60:] = ((ibh - ibl) / atr_prev)[:, None]; c = Pc[:, 90]
    bb = np.where(c > ibh, 1.0, np.where(c < ibl, -1.0, 0.0)); bb[~np.isfinite(c)] = nan; b[:, 90:] = bb[:, None]; return {"a": a, "b": b}


def t21_orb(H, L, Pc, V):
    """T21 (5m [fill]): direction of the first 5m close beyond the opening range of 5 / 15 / 30 minutes (a / b / c; 0 until one; missing
    before the range is complete); d = first-5-minute volume / its 20-day median."""
    N = Pc.shape[0]; out = {}
    for nm, n in (("a", 5), ("b", 15), ("c", 30)):
        hi, lo = np.nanmax(H[:, :n], 1), np.nanmin(L[:, :n], 1); x = np.full((N, 391), nan); st = np.zeros(N)
        for k in range(n + 5, 391, 5):
            c = Pc[:, k]; nw = (st == 0) & np.isfinite(c); st = np.where(nw & (c > hi[:]), 1.0, np.where(nw & (c < lo), -1.0, st)); x[:, k] = st
        x[:, n + 5:][~np.isfinite(Pc[:, n + 5:])] = nan; out[nm] = x
    v5 = np.nansum(V[:, :5], 1)[:, None]; u = usual(v5, "median")[:, 0]; d = np.full((N, 391), nan); d[:, 5:] = (v5[:, 0] / u)[:, None]; out["d"] = d
    return out


def value_area(C, V, frac=0.70):
    """per day: (VAL, VAH) of the 10-cent volume-at-price of minute closes; from the POC add the larger adjacent bin until >= 70% [fill]."""
    N = C.shape[0]; val = np.full(N, nan); vah = np.full(N, nan)
    for j in range(N):
        ok = np.isfinite(C[j]) & np.isfinite(V[j])
        if ok.sum() < 30: continue
        bn = np.floor(C[j, ok] * 10 + 1e-9).astype(np.int64); b0 = bn.min(); hv = np.bincount(bn - b0, V[j, ok]); tot = hv.sum()
        if tot <= 0: continue
        lo = hi = int(np.argmax(hv)); s = hv[lo]
        while s < frac * tot:
            dn = hv[lo - 1] if lo > 0 else -1; up = hv[hi + 1] if hi + 1 < len(hv) else -1
            if up >= dn: hi += 1; s += up
            else: lo -= 1; s += dn
        val[j], vah[j] = (lo + b0) / 10, (hi + b0 + 1) / 10
    return val, vah


def t22_80rule(Pc, yval, yvah):
    """T22 (30m): open above yesterday's value area -> -1, below -> +1, once two consecutive 30-min closes are inside it ([fill]); 0 before
    that and on days opening inside."""
    N = Pc.shape[0]; o = Pc[:, 0]; dr = np.where(o > yvah, -1.0, np.where(o < yval, 1.0, 0.0)); out = np.full((N, 391), nan)
    run = np.zeros(N); on = np.zeros(N, bool)
    for k in range(30, 391, 30):
        ins = (Pc[:, k] >= yval) & (Pc[:, k] <= yvah); run = np.where(ins, run + 1, 0); on |= run >= 2; out[:, k] = np.where(on, dr, 0.0)
    out[~(np.isfinite(yval) & np.isfinite(o))] = nan; return {"": out}


def t23_pdlevels(B5, yH, yL):
    """T23 (5m [fill]): a = close above yesterday's high +1, below its low -1, else 0; b = rejection: one of the last 3 bars [fill n = 3]
    traded beyond yesterday's high (low) and this bar closes back inside: -1 (+1); both 0."""
    C, H, L = B5["C"], B5["H"], B5["L"]; yH, yL = yH[:, None], yL[:, None]
    a = np.where(C > yH, 1.0, np.where(C < yL, -1.0, 0.0)); h3 = np.fmax(np.fmax(H, colsh(H, 1)), colsh(H, 2)); l3 = np.fmin(np.fmin(L, colsh(L, 1)), colsh(L, 2))
    up = (h3 > yH) & (C <= yH); dn = (l3 < yL) & (C >= yL); b = np.where(up & ~dn, -1.0, np.where(dn & ~up, 1.0, 0.0))
    bad = ~(np.isfinite(C) & np.isfinite(yH) & np.isfinite(yL)); a[bad] = nan; b[bad] = nan
    return {"a": bar_to_clock(a, 5), "b": bar_to_clock(b, 5)}


def sweep(L3, H3, C, lo, hi):
    up = (L3 < lo) & (C > lo); dn = (H3 > hi) & (C < hi); x = np.where(up & ~dn, 1.0, np.where(dn & ~up, -1.0, 0.0))
    x[~(np.isfinite(C) & np.isfinite(lo) & np.isfinite(hi))] = nan; return x


def t24_sweep(B5, yH, yL, onH, onL, seg):
    """T24 (5m [fill]): a low (high) reference traded through by one of the last 3 bars and this bar closes back inside: +1 (-1).
    References: a prior-day low / high; b overnight ES low / high mapped to SPY by the 09:30 basis; c the 20 bars before those 3 bars
    (5m bars across sessions in a segment)."""
    C, H, L = B5["C"], B5["H"], B5["L"]; h3 = np.fmax(np.fmax(H, colsh(H, 1)), colsh(H, 2)); l3 = np.fmin(np.fmin(L, colsh(L, 1)), colsh(L, 2))
    out = {"a": sweep(l3, h3, C, yL[:, None], yH[:, None]), "b": sweep(l3, h3, C, onL[:, None], onH[:, None])}
    sr = F2.Ser(B5, np.asarray(seg)); Hc, Lc, Cc = sr.c(H), sr.c(L), sr.c(C)
    lo = shift(roll(Lc, 20, np.min, sr.seg), 3); hi = shift(roll(Hc, 20, np.max, sr.seg), 3); s3 = shift(sr.seg.astype(float), 3); lo[sr.seg != s3] = nan; hi[sr.seg != s3] = nan
    out["c"] = sr.back(sweep(roll(Lc, 3, np.min, sr.seg), roll(Hc, 3, np.max, sr.seg), Cc, lo, hi))
    return {k: bar_to_clock(v, 5) for k, v in out.items()}


def t25_round(B5, atr5):
    C = B5["C"]; return {"a": bar_to_clock((C - np.round(C)) / atr5, 5), "b": bar_to_clock((C - 5 * np.round(C / 5)) / atr5, 5)}


def t27_vwap(B15, vw, atr15):
    """T27 (15m bars, ATR15 = 20-bar ATR of 15m bars [fill]): a = bar low inside [VWAP, VWAP + 0.3 ATR] and close above VWAP +1 (mirror -1);
    b = close crossing VWAP since the previous 15m close of the day: +1 up, -1 down, else 0."""
    nb = B15["nb"]; cols = np.minimum((np.arange(nb) + 1) * 15, 390); v = vw[:, cols]; C, H, L = B15["C"], B15["H"], B15["L"]
    a = np.where((L >= v) & (L <= v + 0.3 * atr15) & (C > v), 1.0, np.where((H <= v) & (H >= v - 0.3 * atr15) & (C < v), -1.0, 0.0))
    a[~(np.isfinite(C) & np.isfinite(v) & np.isfinite(atr15))] = nan
    d = np.sign(C - v); dp = colsh(d, 1); b = np.where((d > 0) & (dp < 0), 1.0, np.where((d < 0) & (dp > 0), -1.0, 0.0)); b[~np.isfinite(d)] = nan
    return {"a": bar_to_clock(a, 15), "b": bar_to_clock(b, 15)}


def newext(B):
    pH = np.concatenate([np.full((B["H"].shape[0], 1), nan), np.fmax.accumulate(B["H"], 1)[:, :-1]], 1)
    pL = np.concatenate([np.full((B["L"].shape[0], 1), nan), np.fmin.accumulate(B["L"], 1)[:, :-1]], 1)
    return B["H"] > pH, B["L"] < pL


def t28_wick(B5):
    """T28 (5m [fill]): on a bar making a new session low (high) with volume >= 1.5 x its 20-day same-slot median: + lower-wick share
    (- upper-wick share) when that share > 0.5; else 0. [fill] level touches are not used (no level named)."""
    O, H, L, C, V = B5["O"], B5["H"], B5["L"], B5["C"], B5["V"]; nh, nl = newext(B5); rg = H - L; uv = usual(V, "median")
    with np.errstate(all="ignore"):
        uw = np.where(rg > 0, (H - np.fmax(O, C)) / rg, 0.0); lw = np.where(rg > 0, (np.fmin(O, C) - L) / rg, 0.0); big = V >= 1.5 * uv
    x = np.where(nl & big & (lw > 0.5), lw, np.where(nh & big & (uw > 0.5), -uw, 0.0)); x[~(np.isfinite(C) & np.isfinite(uv))] = nan
    return {"": bar_to_clock(x, 5)}


def t29_bovol(B5):
    """T29 (5m [fill]): on a bar making a new session high (low) [fill: the breakout], + (-) its volume / 20-day same-slot median; else 0."""
    V = B5["V"]; nh, nl = newext(B5); uv = usual(V, "median")
    x = np.where(nh & ~nl, V / uv, np.where(nl & ~nh, -V / uv, 0.0)); x[~(np.isfinite(B5["C"]) & np.isfinite(uv))] = nan; return {"": bar_to_clock(x, 5)}


def t30_ibs(B5, Pc, sH, sL):
    rg = B5["H"] - B5["L"]; a = np.where(rg > 0, (B5["C"] - B5["L"]) / np.where(rg > 0, rg, 1), 0.5); a[~np.isfinite(B5["C"])] = nan
    d = sH - sL; b = np.where(d > 0, (Pc - sL) / np.where(d > 0, d, 1), 0.5); b[~np.isfinite(Pc) | ~np.isfinite(d)] = nan
    return {"a": bar_to_clock(a, 5), "b": b}


def bs_iv(price, S, K, tau, call):
    """Black-Scholes implied vol (r = q = 0) by bisection; NaN outside the no-arbitrage range."""
    price, S, K, tau = (np.asarray(x, float) for x in (price, S, K, tau)); lo = np.full(price.shape, 1e-4); hi = np.full(price.shape, 8.0)
    def bs(sig):
        with np.errstate(all="ignore"):
            d1 = (np.log(S / K) + 0.5 * sig ** 2 * tau) / (sig * SQ(tau)); d2 = d1 - sig * SQ(tau)
            return np.where(call, S * norm.cdf(d1) - K * norm.cdf(d2), K * norm.cdf(-d2) - S * norm.cdf(-d1))
    intr = np.where(call, np.fmax(S - K, 0), np.fmax(K - S, 0)); ok = np.isfinite(price) & (price > intr) & (tau > 0) & (price < np.where(call, S, K))
    for _ in range(60):
        mid = 0.5 * (lo + hi); hi_ = bs(mid) > price; hi = np.where(hi_, mid, hi); lo = np.where(hi_, lo, mid)
    return np.where(ok, 0.5 * (lo + hi), nan)


def t34_skew_day(spot, Ks, Cm, Pm):
    """T34 level for one expiry day: spot (389,) at minutes 571..959; Ks strikes; Cm / Pm (389, nK) call / put mids. Put IV at the
    nearest strike at or below spot minus call IV at the nearest strike at or above ([fill]), vol points. tau = minutes to 16:00 / (365 x 1440) [fill]."""
    n = len(spot); out = np.full(n, nan); tau = (960 - np.arange(571, 960)) / (365 * 1440.0)
    Kp = np.where((Ks[None, :] <= spot[:, None]) & np.isfinite(Pm), Ks[None, :], -np.inf).max(1); Kc = np.where((Ks[None, :] >= spot[:, None]) & np.isfinite(Cm), Ks[None, :], np.inf).min(1)
    ok = np.isfinite(Kp) & np.isfinite(Kc) & np.isfinite(spot)
    if not ok.any(): return out
    ip = np.searchsorted(Ks, np.where(ok, Kp, Ks[0])); ic = np.searchsorted(Ks, np.where(ok, Kc, Ks[0])); r = np.arange(n)
    vp = bs_iv(Pm[r, ip], spot, Ks[ip], tau, False); vc = bs_iv(Cm[r, ic], spot, Ks[ic], tau, True)
    out[ok] = ((vp - vc) * 100)[ok]; return out


def t34_skew(SK):
    """T34: a = skew level (clock); b, c = its change over 15 and 30 minutes."""
    b = np.full(SK.shape, nan); c = np.full(SK.shape, nan); b[:, 15:] = SK[:, 15:] - SK[:, :-15]; c[:, 30:] = SK[:, 30:] - SK[:, :-30]
    return {"a": SK, "b": b, "c": c}


def t35_ivsurprise(st, Pc, nref=200):
    """T35 (xfa's form at the decision clocks): fear = straddle(T) / straddle(T-15) - 1; fall = SPY(T) / SPY(T-15) - 1; the line fitted on
    the 200 latest earlier decision rows on strictly earlier days [fill]; value = fear minus the fitted fear. st = straddle price clock array."""
    N = Pc.shape[0]; out = np.full((N, 391), nan)
    fe = np.full((N, len(KD)), nan); fa = np.full((N, len(KD)), nan); kk = KD[KD >= 15]; ii = np.flatnonzero(KD >= 15)
    fe[:, ii] = st[:, kk] / st[:, kk - 15] - 1; fa[:, ii] = Pc[:, kk] / Pc[:, kk - 15] - 1
    rx, ry = np.zeros(0), np.zeros(0)
    for j in range(N):
        ok = np.isfinite(fe[j]) & np.isfinite(fa[j])
        if len(rx) >= nref and ok.any():
            b, a = np.polyfit(rx[-nref:], ry[-nref:], 1); out[j, KD[ok]] = fe[j, ok] - (a + b * fa[j, ok])
        if ok.any(): rx = np.r_[rx, fa[j, ok]][-nref:]; ry = np.r_[ry, fe[j, ok]][-nref:]
    return {"": out}


def flow_window(A, Lmin):
    """sum of 5-minute flow bars completed by each 5-minute clock over the last Lmin minutes (bars start-stamped, fs2); [fill] the window
    is cut at 09:30 (fs1). Returns clock array (values at multiples of 5)."""
    N = A.shape[0]; out = np.full((N, 391), nan); cs = np.concatenate([np.zeros((N, 1)), np.nancumsum(A, 1)], 1); cn = np.concatenate([np.zeros((N, 1)), np.cumsum(np.isfinite(A), 1)], 1)
    for k in range(5, 391, 5):
        s1 = k // 5; s0 = max(0, s1 - Lmin // 5); v = cs[:, s1] - cs[:, s0]; v[(cn[:, s1] - cn[:, s0]) == 0] = nan; out[:, k] = v
    return out


def t36_flow(FL):
    out = {}
    for nm, Lm in (("a", 30), ("b", 60)):
        w = {c: flow_window(FL[c], Lm) for c in ("call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium", "call_premium", "put_premium")}
        tot = w["call_premium"] + w["put_premium"]
        with np.errstate(all="ignore"): out[nm] = ((w["call_ask_premium"] - w["call_bid_premium"]) - (w["put_ask_premium"] - w["put_bid_premium"])) / np.where(tot > 0, tot, nan)
    return out


def t37_putbuy(FL):
    out = {}
    for nm, Lm in (("a", 15), ("b", 60)):
        a, b = flow_window(FL["put_ask_volume"], Lm), flow_window(FL["put_bid_volume"], Lm)
        with np.errstate(all="ignore"): out[nm] = a / np.where(a + b > 0, a + b, nan)
    return out


def t38_pcr(FL):
    """T38: put / (put + call) volume over the last 30 minutes [fill], / its 20-day same-clock median. [fill] all strikes (no strike in the file)."""
    p, c = flow_window(FL["put_volume"], 30), flow_window(FL["call_volume"], 30)
    with np.errstate(all="ignore"): r = p / np.where(p + c > 0, p + c, nan)
    return {"": r / usual(r, "median")}


def t40_vpin(O, C, V, seg, nb=50):
    """T40 VPIN (bulk volume): buy share = Phi(1m return / sd of the 1m returns of the 20 sessions before); bucket = mean daily volume of
    those 20 sessions / 50; minutes go whole to the bucket of their end cumulative volume [fill]; VPIN = sum |buy - sell| / volume over
    the last 50 completed buckets, the bucket still filling at the clock excluded (across sessions in a segment)."""
    N = C.shape[0]; r = logret_min(O, C); dv = np.nansum(V, 1); seg = np.asarray(seg)
    sdd = np.array([np.nanstd(r[max(0, j - 20):j], ddof=1) if j >= 20 else nan for j in range(N)])
    vb = np.array([np.mean(dv[j - 20:j]) / nb if j >= 20 else nan for j in range(N)])
    for j in range(N):
        if j >= 20 and seg[j - 20] != seg[j]: sdd[j] = vb[j] = nan
    imb, vol, bseg, first, bidx = [], [], [], np.full(N, -1), np.full((N, 390), -1)
    for j in range(N):
        if not (np.isfinite(sdd[j]) and np.isfinite(vb[j]) and vb[j] > 0): continue
        v = np.nan_to_num(V[j]); ok = np.isfinite(r[j]); cv = np.cumsum(v); bi = np.floor((cv - 1e-9) / vb[j]).astype(int); bi = np.maximum(bi, 0)
        buy = v * norm.cdf(np.where(ok, r[j], 0) / sdd[j]); nbk = bi.max() + 1
        I = np.bincount(bi, 2 * buy - v, nbk); Vs = np.bincount(bi, v, nbk); keep = Vs > 0; ren = np.cumsum(keep) - 1
        first[j] = len(imb); imb.extend(np.abs(I[keep])); vol.extend(Vs[keep]); bseg.extend([seg[j]] * int(keep.sum())); bidx[j] = np.where(keep[bi], ren[bi], -1)
    out = np.full((N, 391), nan)
    if not imb: return {"": out}
    ci = np.r_[0, np.cumsum(imb)]; cvv = np.r_[0, np.cumsum(vol)]; bseg = np.array(bseg)
    for j in range(N):
        if first[j] < 0: continue
        for k in range(5, 391, 5):
            if bidx[j, k - 1] < 0: continue
            g = first[j] + bidx[j, k - 1]; g0 = g - nb
            if g0 < 0 or bseg[g0] != seg[j]: continue
            out[j, k] = (ci[g] - ci[g0]) / (cvv[g] - cvv[g0])
    return {"": out}


def t41_div(Pc, Pq, Hs, Ls, Hq, Lq):
    """T41 (form B, 30m): a = (SPY - QQQ 30-min return - its 20-day same-clock mean) / sd; c = SPY made a new session high in the last 30
    minutes while QQQ's high in them stayed below its earlier session high: -1; mirror for lows: +1; else 0. (b, d: the same with IWM.)"""
    N = Pc.shape[0]; sp = np.full((N, 391), nan); sp[:, 30:] = np.log(Pc[:, 30:] / Pc[:, :-30]) - np.log(Pq[:, 30:] / Pq[:, :-30])
    z = (sp - usual(sp, "mean")) / usual(sp, "sd")
    sHs, sLs = F2.clock(np.fmax.accumulate(Hs, 1)), F2.clock(np.fmin.accumulate(Ls, 1)); sHq, sLq = F2.clock(np.fmax.accumulate(Hq, 1)), F2.clock(np.fmin.accumulate(Lq, 1))
    d = np.full((N, 391), nan)
    for k in range(60, 391, 30):
        qh = np.nanmax(Hq[:, k - 30:k], 1); ql = np.nanmin(Lq[:, k - 30:k], 1)
        hi = (sHs[:, k] > sHs[:, k - 30]) & (qh < sHq[:, k - 30]); lo = (sLs[:, k] < sLs[:, k - 30]) & (ql > sLq[:, k - 30])
        x = np.where(hi & ~lo, -1.0, np.where(lo & ~hi, 1.0, 0.0)); x[~(np.isfinite(sHq[:, k - 30]) & np.isfinite(qh) & np.isfinite(sHs[:, k]))] = nan; d[:, k] = x
    return z, d


def t42_mega(Pc, big, smh):
    """T42 (form B, 60m): a = mean 60-min log return of the 7 mega caps (5+ present) minus SPY's (bp); b = SMH's minus SPY's."""
    N = Pc.shape[0]; rs = np.full((N, 391), nan); rs[:, 60:] = np.log(Pc[:, 60:] / Pc[:, :-60])
    R = []
    for P in big:
        r = np.full((N, 391), nan); r[:, 60:] = np.log(P[:, 60:] / P[:, :-60]); R.append(r)
    R = np.stack(R); cnt = np.isfinite(R).sum(0)
    with np.errstate(all="ignore"): m = np.where(cnt >= 5, np.nanmean(R, 0), nan)
    rm = np.full((N, 391), nan); rm[:, 60:] = np.log(smh[:, 60:] / smh[:, :-60])
    return {"a": (m - rs) * 1e4, "b": (rm - rs) * 1e4}


# ----------------------------------------------------------------------------------------------------------- intraday (C)
def c25_2d(B5, H2, L2, atr_prev):
    """C25 (5m), 09:35-13:30: a 5m bar's high within [H2d - 0.10 A, H2d + 0.35 A] closing back below H2d: -1; mirror at L2d: +1; else 0;
    missing after 13:30. H2d / L2d = high / low of the 2 prior sessions, A = ATR14d."""
    C, H, L = B5["C"], B5["H"], B5["L"]; A = atr_prev[:, None]; h2, l2 = H2[:, None], L2[:, None]
    hi = (H >= h2 - 0.10 * A) & (H <= h2 + 0.35 * A) & (C < h2); lo = (L <= l2 + 0.10 * A) & (L >= l2 - 0.35 * A) & (C > l2)
    x = np.where(hi & ~lo, -1.0, np.where(lo & ~hi, 1.0, 0.0)); x[~(np.isfinite(C) & np.isfinite(h2) & np.isfinite(l2) & np.isfinite(A))] = nan
    x[:, 48:] = nan; return {"": bar_to_clock(x, 5)}                                   # bars closing after 13:30 (bar 47 closes 13:30)


def c28_uncharted(Pc, H2):
    x = (Pc > H2[:, None]).astype(float); x[~(np.isfinite(Pc) & np.isfinite(H2)[:, None])] = nan; return {"": x}


def c30_ema_cross(B60, seg, H2, L2, wH, atr_prev):
    """C30 (60m): EMA(20) of 1h closes across sessions; -1 when the bar's low reaches the EMA after a close above it ([fill] touch from
    above) while the close is within 0.5 ATR14d of the 2-day high or last week's high, or the close breaks below the 2-day low; +1 mirror
    (2-day low / last week's low, or above the 2-day high); both 0."""
    ema = ser_apply(B60, seg, lambda c, sg, sr: ewm_seg(c, 2 / 21, sg)); C, H, L = B60["C"], B60["H"], B60["L"]
    sr = F2.Ser(B60, np.asarray(seg)); Cp = sr.back(shift(sr.c(C), 1)); Ep = sr.back(shift(sr.c(ema), 1)); s1 = sr.back(shift(sr.seg.astype(float), 1)); same = sr.back(sr.seg.astype(float)) == s1
    A = atr_prev[:, None]; h2, l2, wh, wl = H2[:, None], L2[:, None], wH[0][:, None], wH[1][:, None]
    near_hi = (np.abs(C - h2) <= 0.5 * A) | (np.abs(C - wh) <= 0.5 * A); near_lo = (np.abs(C - l2) <= 0.5 * A) | (np.abs(C - wl) <= 0.5 * A)
    put = ((L <= ema) & (Cp > Ep) & same & near_hi) | (C < l2); call = ((H >= ema) & (Cp < Ep) & same & near_lo) | (C > h2)
    x = np.where(put & ~call, -1.0, np.where(call & ~put, 1.0, 0.0)); x[~(np.isfinite(C) & np.isfinite(ema) & np.isfinite(A) & np.isfinite(h2))] = nan
    return {"": bar_to_clock(x, 60)}


DY = [2 ** e for e in range(1, 12)]                        # 2 .. 2048 one-minute bars


def flat_windows(fl, p, W, x):
    """x over the W bars ending at flat position p (oldest first); rows whose window leaves the segment or p < 0 are NaN."""
    n = len(x); ok = (p >= 0) & (p - W + 1 >= 0) & (p < n); pp = np.where(ok, p, min(W - 1, n - 1)); ok &= fl.start[pp] <= pp - W + 1
    ix = np.clip(pp[:, None] + np.arange(-W + 1, 1)[None, :], 0, n - 1); G = x[ix].astype(float); G[~ok] = nan; return G


def c26_channel(fl, p, H2, L2, H3, L3, P):
    """C26 (1m): (2P - H_W - L_W) / (H_W - L_W) over the last W 1m bars (W = 2 .. 2048, across sessions in a segment), [fill] side s
    dropped (the fitted sign plays it); and over the 2 / 3 prior sessions' range."""
    out = {}
    for W in DY:
        hw = flat_windows(fl, p, W, fl.H).max(1); lw = flat_windows(fl, p, W, fl.L).min(1)
        with np.errstate(all="ignore"): out[f"w{W}"] = (2 * P - hw - lw) / (hw - lw + 1e-9)
    with np.errstate(all="ignore"):
        out["d2"] = (2 * P - H2 - L2) / (H2 - L2 + 1e-9); out["d3"] = (2 * P - H3 - L3) / (H3 - L3 + 1e-9)
    return out


def c31_ols(fl, p):
    """C31 (1m): OLS of log close on bar number over [t - W, t] (W + 1 bars): slope t statistic (t) and R squared (r)."""
    out = {}
    for W in DY:
        y = np.log(flat_windows(fl, p, W + 1, fl.C)); n = W + 1; x = np.arange(n) - (n - 1) / 2; sxx = (x ** 2).sum()
        ym = y.mean(1, keepdims=True); b = ((y - ym) * x).sum(1) / sxx; sst = ((y - ym) ** 2).sum(1); ssr = np.fmax(sst - b ** 2 * sxx, 0)
        with np.errstate(all="ignore"):
            se = SQ(ssr / (n - 2) / sxx); out[f"t{W}"] = np.where(se > 0, b / se, nan); out[f"r{W}"] = np.where(sst > 0, 1 - ssr / sst, nan)
    return out


def c32_slope(fl, p, sig):
    """C32 (1m): change over one bar of the W-bar moving mean of log close, / sigma_t (W = 8 .. 512)."""
    out = {}; lc = np.log(fl.C)
    for W in (8, 16, 32, 64, 128, 256, 512):
        G = flat_windows(fl, p, W + 1, lc); out[f"w{W}"] = (G[:, -1] - G[:, 0]) / W / sig
    return out


def c33_dd(fl, p, sig):
    """C33 (1m): (log P - log H_W) / (sigma_t sqrt(W)) (a) and (log P - log L_W) / (sigma_t sqrt(W)) (b), W = 2 .. 2048 [fill]."""
    out = {}
    for W in DY:
        G = flat_windows(fl, p, W, fl.C); lp = np.log(G[:, -1]); hw = flat_windows(fl, p, W, fl.H).max(1); lw = flat_windows(fl, p, W, fl.L).min(1)
        out[f"a{W}"] = (lp - np.log(hw)) / (sig * SQ(W)); out[f"b{W}"] = (lp - np.log(lw)) / (sig * SQ(W))
    return out


def c34_tsince(fl, p):
    """C34 (1m): (t - t_high) / W - (t - t_low) / W over the last W bars; [fill] ties go to the latest bar."""
    out = {}
    for W in DY:
        Hw = flat_windows(fl, p, W, fl.H); Lw = flat_windows(fl, p, W, fl.L); ok = np.isfinite(Hw).all(1)
        ih = W - 1 - np.argmax(np.nan_to_num(Hw, nan=-np.inf)[:, ::-1], 1); il = W - 1 - np.argmin(np.nan_to_num(Lw, nan=np.inf)[:, ::-1], 1)
        out[f"w{W}"] = np.where(ok, ((W - 1 - ih) - (W - 1 - il)) / W, nan)
    return out


def zigzag(Hc, Lc, thr, seg, U):
    """C35 trend on one bar series: zigzag reversal at `thr` (price), swing points confirmed at reversal; up when the latest two swing lows
    L1, L2 and highs H1, H2 have L2 > L1 - 0.1U and H2 > H1 + 0.25U (AR's fix); down mirror (H2 < H1 + 0.1U and L2 < L1 - 0.25U) [fill]."""
    n = len(Hc); out = np.full(n, nan); ps = None; dr = 0; ext = hi = lo = nan; HS, LS = [], []
    for i in range(n):
        if seg[i] != ps: ps = seg[i]; dr = 0; hi, lo = Hc[i], Lc[i]; HS, LS = [], []; ext = nan
        h, l, th, u = Hc[i], Lc[i], thr[i], U[i]
        if not np.isfinite(th): dr = 0; hi, lo = h, l; HS, LS = [], []; continue          # no scale yet: start afresh when there is one
        if dr == 0:
            hi, lo = max(hi, h), min(lo, l)
            if h - lo >= th: LS.append(lo); dr = 1; ext = h
            elif hi - l >= th: HS.append(hi); dr = -1; ext = l
        elif dr == 1:
            if h > ext: ext = h
            elif ext - l >= th: HS.append(ext); dr = -1; ext = l
        else:
            if l < ext: ext = l
            elif h - ext >= th: LS.append(ext); dr = 1; ext = h
        if len(HS) >= 2 and len(LS) >= 2:
            H1, H2 = HS[-2], HS[-1]; L1, L2 = LS[-2], LS[-1]
            up = (L2 > L1 - 0.1 * u) and (H2 > H1 + 0.25 * u); dn = (H2 < H1 + 0.1 * u) and (L2 < L1 - 0.25 * u)
            out[i] = 1.0 if up and not dn else -1.0 if dn and not up else 0.0
        else:
            out[i] = 0.0
    return out


def c35_zigzag(B, seg, Uday, mult):
    sr = F2.Ser(B, np.asarray(seg)); U = Uday[sr.idx // B["nb"]]
    return sr.back(zigzag(sr.c(B["H"]), sr.c(B["L"]), mult * U, sr.seg, U))


def sigma_t(lm, seg):
    """C36c sigma_t: 1m log returns divided by their 20-day same-minute median |r|, EWMA (alpha 1/64 [fill]) of the square across sessions,
    times the minute's median again (log-return units per minute) [fill]."""
    prof = usual(np.abs(lm), "median"); d = lm / prof; N = lm.shape[0]
    E = ewm_seg(d.ravel() ** 2, 1 / 64, np.repeat(np.asarray(seg), 390)).reshape(N, 390); E[~np.isfinite(d)] = nan
    return prof * SQ(E)


def c36_scales(H, L, C, O, lm, Pc, seg, prevok):
    """C36 (1m): a V_t = sqrt(EWMA (alpha 2/21) of squared 1m true range) [fill first minute: H - L], bp of price; b B_t = RMS of the 12
    latest non-overlapping 5-min changes, those before today's open taken from the previous session's close-side changes x (today's first
    5-min range / its 20-day median) [fill], bp of price, at 5-minute clocks; c sigma_t (bp)."""
    N = C.shape[0]; pC = np.concatenate([C[:, :1] * nan, C[:, :-1]], 1); TR = np.where(np.isfinite(pC), np.fmax(H, pC) - np.fmin(L, pC), H - L)
    E = ewm_seg(TR.ravel() ** 2, 2 / 21, np.repeat(np.asarray(seg), 390)).reshape(N, 390); a = F2.clock(SQ(E) / C * 1e4)
    r0 = np.nanmax(H[:, :5], 1) - np.nanmin(L[:, :5], 1); sc = r0 / usual(r0[:, None], "median")[:, 0]
    Py = np.full(Pc.shape, nan); Py[1:] = Pc[:-1]; Py[~np.asarray(prevok, bool)] = nan; b = np.full((N, 391), nan)
    dt = Pc[:, 5::5] - Pc[:, :-5:5]; dy = (Py[:, 5::5] - Py[:, :-5:5]) * sc[:, None]
    for k in range(5, 391, 5):
        m = k // 5; tod = dt[:, max(0, m - 12):m]; need = 12 - tod.shape[1]
        allc = np.concatenate([dy[:, 78 - need:], tod], 1) if need > 0 else tod
        b[:, k] = SQ(np.mean(allc ** 2, 1)) / Pc[:, k] * 1e4
    return {"a": a, "b": b, "c": F2.clock(sigma_t(lm, seg)) * 1e4}


def c37_edm(Pc, H, L, C, iv931, seg):
    """C37 (1m): Expected_Daily_Move x Clock_Factor. EDM = 0.5 sqrt(EWMA, 10-day half-life, of the prior sessions' RV of 5-min returns)
    + 0.5 x the 09:31 ATM straddle / spot (expiry days only; [fill] fs2's straddle); Clock_Factor = the minute's median 1m range / price over
    the 60 prior sessions / the median over all their minutes."""
    N = Pc.shape[0]; r5 = np.log(Pc[:, 5::5] / Pc[:, :-5:5]); rv = np.nansum(r5 ** 2, 1); rv[~np.isfinite(r5).all(1)] = nan
    ew = ewm_seg(rv, 1 - 0.5 ** 0.1, seg); edm_rv = SQ(dsh(ew, 1, seg)); edm = 0.5 * edm_rv + 0.5 * iv931
    rg = (H - L) / C; med = usual(rg, "median", n=60, need=45); full = np.full(N, nan)
    for j in range(60, N): full[j] = np.nanmedian(rg[j - 60:j])
    return {"": F2.clock(edm[:, None] * med / full[:, None]) * 1e4}


def c38_candles(fl, p, sig, P):
    """C38: candle vector on rolling 1 / 5 / 15-minute bars ending at the clock (the last 32 / 24 / 16; bar 0 = latest), across sessions:
    body C - O (b), lower wick (l), upper wick (u), gap O - previous bar close (g), each / (sigma_t x price x sqrt(bar minutes)) [fill:
    [fill] side s dropped; supporting / opposing wick = lower / upper]."""
    out = {}
    for D, n in ((1, 32), (5, 24), (15, 16)):
        span = D * n + 1; O_ = flat_windows(fl, p, span, fl.O); H_ = flat_windows(fl, p, span, fl.H); L_ = flat_windows(fl, p, span, fl.L); C_ = flat_windows(fl, p, span, fl.C)
        den = sig * P * SQ(D)
        for m in range(n):
            e = span - 1 - m * D; s = e - D + 1                                         # columns of the bar: s .. e (oldest first)
            o, c = O_[:, s], C_[:, e]; h = H_[:, s:e + 1].max(1); l = L_[:, s:e + 1].min(1); pcl = C_[:, s - 1]
            out[f"b{D}_{m:02d}"] = (c - o) / den; out[f"l{D}_{m:02d}"] = (np.fmin(o, c) - l) / den
            out[f"u{D}_{m:02d}"] = (h - np.fmax(o, c)) / den; out[f"g{D}_{m:02d}"] = (o - pcl) / den
    return out


def rsi(c, seg, n):
    d = np.diff(np.r_[nan, c]); s0 = np.r_[True, seg[1:] != seg[:-1]]; d[s0] = nan
    g = ewm_seg(np.where(d > 0, d, np.where(np.isfinite(d), 0.0, nan)), 1 / n, seg); l_ = ewm_seg(np.where(d < 0, -d, np.where(np.isfinite(d), 0.0, nan)), 1 / n, seg)
    with np.errstate(all="ignore"): out = np.where(l_ > 0, 100 - 100 / (1 + g / l_), np.where(g > 0, 100.0, 50.0))
    cnt = pd.Series(np.isfinite(d).astype(int)).groupby(seg).cumsum().to_numpy(); out[cnt < n] = nan; return out
    # [fill] Wilder smoothing (alpha 1/n); values from the n-th change of a segment


def c40_rsi6(B, seg):
    return ser_apply(B, seg, lambda c, sg, sr: rsi(c, sg, 6))


def macd_hist(c, seg):
    e12, e26 = ewm_seg(c, 2 / 13, seg), ewm_seg(c, 2 / 27, seg); m = e12 - e26; sgn = ewm_seg(m, 2 / 10, seg)
    cnt = pd.Series(np.ones(len(c))).groupby(seg).cumsum().to_numpy(); out = (m - sgn) / c * 1e4; out[cnt < 35] = nan; return out
    # [fill] histogram (MACD - signal) in bp of price, from the 35th bar of a segment


def c41_macd(B, seg):
    return ser_apply(B, seg, lambda c, sg, sr: macd_hist(c, sg))


def c42_ema(B, seg, k):
    def f(c, sg, sr):
        e = ewm_seg(c, 2 / (k + 1), sg); cnt = pd.Series(np.ones(len(c))).groupby(sg).cumsum().to_numpy(); out = (c - e) / c * 1e4; out[cnt < k] = nan; return out
    return ser_apply(B, seg, f)


def c45_impulse(B5, O, H, L, C, V, H2, L2, H5, L5, atr5):
    """C45 (5m): direction of the day's first impulse bar so far, 5m bars closing 09:35-10:50 with |C - O| >= 0.5 (H - L) and
    H - L >= 0.5 x the 20-day same-slot median 5m range [fill]; 0 before one. C46 / C47 / C27 (1m, held from the reclaim on, missing
    before): its virtual stop (L - 0.00005 S, mirror) breached by a 1m bar and a 1m close back beyond it 1-10 minutes later [fill]:
    C46 latency (minutes); C47 = d (reclaim close - stop) / R1 x reclaim-bar volume / its 20-day same-minute median, R1 = |impulse close -
    stop| clamped to [0.5, 2] x the median range; C27 = exp(-distance of the stop to the nearest prior 2- or 5-session high / low / ATR_5m)."""
    N = C.shape[0]; rg = B5["H"] - B5["L"]; ur = usual(rg, "median"); uv = usual(V, "median")
    with np.errstate(invalid="ignore"): imp = (np.abs(B5["C"] - B5["O"]) >= 0.5 * rg) & (rg >= 0.5 * ur) & (rg > 0)
    c45 = np.full((N, 391), nan); c46 = np.full((N, 391), nan); c47 = np.full((N, 391), nan); c27 = np.full((N, 391), nan)
    for j in range(N):
        if not np.isfinite(ur[j, :16]).all(): continue
        ms = np.flatnonzero(imp[j, :16]); c45[j, 5:] = 0.0
        if not len(ms): continue
        m0 = ms[0]; k0 = 5 * (m0 + 1); d = np.sign(B5["C"][j, m0] - B5["O"][j, m0]); c45[j, k0:] = d; S = B5["C"][j, m0]
        stop = B5["L"][j, m0] - 0.00005 * S if d > 0 else B5["H"][j, m0] + 0.00005 * S
        br = np.flatnonzero((L[j, k0:] < stop) if d > 0 else (H[j, k0:] > stop))
        if not len(br): continue
        ib = k0 + br[0]; rc = [i for i in range(ib + 1, min(ib + 11, 390)) if (C[j, i] > stop if d > 0 else C[j, i] < stop)]
        if not rc: continue
        i1 = rc[0]; kk = i1 + 1; R1 = np.clip(abs(S - stop), 0.5 * ur[j, m0], 2.0 * ur[j, m0])
        c46[j, kk:] = i1 - ib; c47[j, kk:] = d * (C[j, i1] - stop) / R1 * V[j, i1] / uv[j, i1]
        lv = np.array([H2[j], L2[j], H5[j], L5[j]]); a5 = atr5[j, kk // 5 - 1] if kk >= 5 else nan
        c27[j, kk:] = np.exp(-np.nanmin(np.abs(stop - lv)) / a5) if np.isfinite(lv).any() else nan
    return {"C45": c45, "C46": c46, "C47": c47, "C27": c27}


def c51_beyond(Pc, pc, sh, gsign):
    """C51 (1m): minutes since 09:31 with |move since yesterday's close| >= T01's band, signed by the side of the move at the clock (a);
    b = a when yesterday's GEX is negative, else 0 ([fill] the gamma sign)."""
    k = np.arange(391.0); band = 0.75 * SQ(0.5 + 0.5 * k / 390)[None, :] * np.asarray(sh, float)[:, None]; m = Pc / pc[:, None] - 1
    bey = (np.abs(m) >= band).astype(float); bey[:, 0] = 0; cnt = np.cumsum(bey, 1); a = cnt * np.sign(m); a[~(np.isfinite(m) & np.isfinite(band))] = nan
    b = np.where(np.asarray(gsign)[:, None] < 0, a, 0.0); b[~np.isfinite(a) | ~np.isfinite(np.asarray(gsign, float))[:, None]] = nan
    return {"a": a, "b": b}


def c55_auction(Pc, Ptl, auc, rho, sd):
    """C55 (form B, 1m): on 10/20/30-year 1 pm auction days, from 13:02: sign(TLT 12:59 -> 13:02) x sign(60-session SPY-TLT correlation
    to yesterday) when the TLT move >= 1.5 x its 20-session sd, |corr| > 0.15 and SPY moved <= 0.35%; else 0 (also other days)."""
    dT = Ptl[:, 212] / Ptl[:, 209] - 1; dS = Pc[:, 212] / Pc[:, 209] - 1; N = Pc.shape[0]
    s = np.where(auc & (np.abs(dT) >= 1.5 * sd) & (np.abs(rho) > 0.15) & (np.abs(dS) <= 0.0035), np.sign(dT) * np.sign(rho), 0.0)
    s[auc & ~(np.isfinite(dT) & np.isfinite(sd) & np.isfinite(rho) & np.isfinite(dS))] = nan
    out = np.zeros((N, 391)); out[:, 212:] = s[:, None]; out[~np.isfinite(Pc)] = nan; return {"": out}


# ----------------------------------------------------------------------------------------------------------- fixtures
FIX = {}


def fx(name):
    def deco(f): FIX[name] = f; return f
    return deco


def close(a, b, tol=1e-6):
    a = np.asarray(a, float); b = np.asarray(b, float)
    return bool(np.all((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= tol * np.maximum(1, np.abs(b)))))


def mkday(N=21, p=100.0, v=1000.0):
    O = np.full((N, 390), p); H = O + 0.0; L = O + 0.0; C = O + 0.0; V = np.full((N, 390), v); return O, H, L, C, V


@fx("T01")
def _():
    Pc = np.full((2, 391), 100.0); Pc[:, 390] = 100.8; Pc[:, 0] = 100.5; pc = np.array([100.0, 100.0]); sh = np.array([0.01, 0.01]); low = np.array([1, 0])
    s = t01_gtbr(Pc, pc, sh, low)[""]
    # k=390: f=1, band=0.0075, move 0.008 -> +1 on the LOW day, 0 on the HIGH day; k=0: band=0.75*sqrt(.5)*.01=0.0053033, move .005 -> 0
    return close([s[0, 390], s[1, 390], s[0, 0]], [1, 0, 0]) and np.isnan(t01_gtbr(Pc, pc, sh, np.array([-1, 1]))[""][0, 5])


@fx("T02")
def _():
    days = np.array([f"2016-01-{d:02d}" for d in range(1, 31)] + [f"2016-02-{d:02d}" for d in range(1, 29)] + [f"2016-03-{d:02d}" for d in range(1, 32)] +
                    [f"2016-04-{d:02d}" for d in range(1, 31)] + [f"2016-05-{d:02d}" for d in range(1, 32)])[:150]
    dv = np.full(150, 10.0); gd = days.copy(); gv = np.arange(150, dtype=float) + 1.0; gv[50] = -5
    x, low = t02_gamma(gd, gv, days, dv)
    # day 20: yesterday's GEX = gv[19] = 20, adv = 10 -> gn = 2; day 147: gn = gv[146]/10 = 14.7, median of gn of days 20..146 (127 values, last 126 = days 21..146:
    # gv 21..146 /10 except day 51 whose yesterday is gv[50] = -5) -> sorted middle; check sign and LOW flag instead of the median itself
    gns = np.array([gv[j - 1] / 10 for j in range(20, 147)]); med = np.median(gns[-126:])
    return close(x["b"][51], -1) and close(x["a"][147], 14.7 - med) and low[147] == 0 and low[10] == -1 and close(x["b"][20], 1)


@fx("T04")
def _():
    Pc = np.full((1, 391), 100.0); Pc[0, 30] = 100.2; Pc[0, 240] = 100.9; Pc[0, 300] = 99.5; pc = np.array([100.0]); sh = np.array([0.01])
    x = t04_letf(Pc, pc, sh)[""]
    # 13:30: f = .5+.5*240/390 = .80769, thr = .75*.89872*.01 = .0067404; move .009 >= thr, same sign as 10:00 (+.002) -> +1
    # 14:30: move -.005, thr = .75*sqrt(.88462)*.01 = .0070541 -> 0; other closes missing
    return close([x[0, 240], x[0, 300]], [1, 0]) and np.isnan(x[0, 180])


@fx("T05")
def _():
    return close(t05_fomc(np.array(["2016-03-15", "2016-03-16", "2016-03-17"]), ["2016-03-16"])[""], [0, 1, 0])


@fx("T06")
def _():
    Pc = np.full((2, 391), 100.0); Pc[0, 30] = 100.0; Pc[0, 45] = 100.5; Pc[0, 60] = 100.25; Pe = np.full((2, 391), 2000.0); Pe[1, 100] = 2010.0
    ev = {0: [(600, "JOLTS")], 1: [(510, "CPI")]}; x = t06_release(Pc, Pe, np.array([nan, 2000.0]), np.array([nan, 2020.0]), ev)
    # day 0: 10:00 base 100, 10:15 100.5 -> a = ln(1.005)*1e4 = 49.8754 from clock 45; held at clock 60: .25/.5 = 0.5; before clock 45 missing
    # day 1: 08:30 ES 2000 -> 2020: a = ln(1.01)*1e4 = 99.5033 all day; held at clock 100: (2010-2000)/20 = 0.5
    return close([x["a"][0, 45], x["b"][0, 60], x["a"][1, 5], x["b"][1, 100]], [49.87542, 0.5, 99.50331, 0.5], 1e-5) and np.isnan(x["a"][0, 44])


@fx("T07")
def _():
    cal = np.array([f"2016-03-{d:02d}" for d in (1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24, 28, 29, 30, 31)])
    s = t07_month(cal)[""]
    # 22 sessions: index 0..2 kst<=2 -> +1; kend of index i = 21 - i: 4..8 -> i = 13..17 -> -1; kend <= 3 -> i >= 18 -> +1; else 0
    return close(s[[0, 2, 3, 12, 13, 17, 18, 21]], [1, 1, 0, 0, -1, -1, 1, 1])


@fx("T08")
def _():
    Pc = np.full((2, 391), 102.0); Ptl = np.full((2, 391), 99.0); x = t08_6040(Pc, Ptl, np.array([100.0, 100.0]), np.array([100.0, 100.0]), np.array([True, False]))[""]
    return close(x[0, 10], (0.02 + 0.01) * 1e4) and np.isnan(x[1, 10])                   # SPY +2%, TLT -1% -> +300 bp


@fx("T09")
def _():
    return close(t09_dow(np.array(["2016-03-07", "2016-03-09", "2016-03-11"]))[""], [0, 2, 4])     # Monday, Wednesday, Friday


@fx("T10")
def _():
    N = 15; Pc = np.full((N, 391), 100.0); Pc[:14, 60] = 101.0; Pc[14, 60] = 102.0; Pc[14, 61] = 99.5; O0 = np.full(N, 100.0); pc = np.full(N, 100.0); pc[14] = 100.5
    vw = np.full((N, 391), 100.0); x = t10_noise(Pc, O0, pc, vw)
    # day 14: sigma at clock 60 = mean |101/100-1| over 14 days = .01; UB = max(100,100.5)*1.01 = 101.505; 102 -> (102/101.505-1)*1e4 = 48.766
    # clock 61: sigma 0 -> LB = 100 -> 99.5 -> -50 bp; VWAP side at 60: +1
    return close([x["a"][14, 60], x["a"][14, 61], x["b"][14, 60]], [48.76607, -50.0, 1.0], 1e-5)


@fx("T11")
def _():
    Pc = np.full((1, 391), 100.0); r = np.array([1, 1, 1, 1, 1, 1, 1, 1, 1, 4, -2, -3]) * 1e-3; p = 100 * np.exp(np.cumsum(r))
    Pc[0, 5:61:5] = p; x = t11_smooth(Pc)
    # bars 1..12 end at clocks 5..60: |r| sum = 9+4+2+3 = 18 (x1e-3), top three 4+3+2 = 9 -> 0.5; net +8e-3, 10 of 12 positive -> 10/12
    return close([x["a"][0, 60], x["b"][0, 60]], [0.5, 10 / 12]) and np.isnan(x["a"][0, 55])


@fx("T12")
def _():
    N = 21; O, H, L, C, V = mkday(N); lm = np.full((N, 390), 1e-4); Pc = np.full((N, 391), 100.0); Pc[20, 60] = 100 * np.exp(0.003); V[20, 30:60] = 2000.0
    x = t12_ext(Pc, lm, V)
    # usual median squared return 1e-8 per minute, 30 minutes -> sqrt(3e-7) = 5.4772e-4; z = .003 / 5.4772e-4 = 5.4772; volume 60000 vs 30000 -> b = a
    return close([x["a"][20, 60], x["b"][20, 60]], [5.477226, 5.477226], 1e-5) and np.isnan(x["b"][19, 60])     # day 19 has no 20-day usual


@fx("T13")
def _():
    N = 21; Pc = np.full((N, 391), 100.0); Pc[:, 10] = 100 * np.exp(0.001); Pc[20, 10] = 100 * np.exp(-0.004)
    x = t13_jump(Pc)[""]                                                           # usual |r5| at clock 10 = 0.001 -> z = -4
    return close(x[20, 10], -4.0)


@fx("T14")
def _():
    N = 21; Pc = np.full((N, 391), 100.0); V = np.full((N, 390), 1000.0); V[np.arange(0, 20, 2), :] = 1100.0
    Pc[:20, 60] = 100.1; Pc[20, 60] = 100.5; V[20, 30:60] = 3000.0; x = t14_cgw(Pc, V)
    lv = np.log(np.where(np.arange(20) % 2 == 0, 33000.0, 30000.0)); vz = (np.log(90000.0) - lv.mean()) / np.std(lv, ddof=1)
    return close([x["a"][20, 60], x["b"][20, 60]], [vz, 1.0], 1e-6)                 # vz >> 1.5 and |r| .005 >= .001 -> +1


@fx("T15")
def _():
    C = np.full((2, 390), 100.0); c5 = 100 * np.exp(np.cumsum(np.tile([1e-3, -1e-3], 39))); C[0, 4::5] = c5
    a = t15a_autocorr(C)["a"]                                                       # alternating returns -> autocorrelation -1
    Pc = np.full((1, 391), 100.0); Pc[0, 60] = 100.3; b = t15b_regime(Pc, np.array([-0.5]))["b"]
    return close(a[0], -1.0) and close(b[0, 60], -1.0) and close(b[0, 90], 1.0)        # 60 -> 90 falls: sign -1 x regime -1


@fx("T16")
def _():
    N = 21; O, H, L, C, V = mkday(N); H += 0.05; L -= 0.05; pc = np.full(N, 100.0)
    O[20, 9], C[20, 9], H[20, 9], L[20, 9] = 100.0, 100.03, 100.05, 99.95
    O[20, 10], C[20, 10], H[20, 10], L[20, 10] = 100.03, 100.06, 100.07, 100.02     # two up bodies, TR .05 <= 2 x .1, close at 0.8 of the bar
    x = t16_openrun(O, H, L, C, V, pc)[""]
    return close([x[20, 11], x[20, 10]], [1.0, 0.0]) and np.isnan(x[19, 11])     # minute 10 closes at clock 11; minute 9 has a zero body before it; day 19 has no usual


@fx("T17")
def _():
    Pc = np.full((2, 391), 100.0); Pc[0, 40] = 101.0; Pc[0, 70] = 99.0; x = t17_slot(Pc, np.array([False, True]))
    # day 1 at clock 10: yesterday 10 -> 40 up (+1); 10 -> 70 down (-1)
    return close([x["a"][1, 10], x["b"][1, 10]], [1.0, -1.0]) and np.isnan(x["a"][0, 10])


@fx("T18")
def _():
    O = np.array([100.0, 101.0, 99.0]); C = np.array([100.0, 100.0, 100.0]); seg = np.zeros(3, int); e = t18_overnight(O, C, seg)[""]
    # day 1: ln(101/100) = .0099503; day 2: e + (ln(.99) - e)/121 = .0099503 + (-.0100503 - .0099503)/121 = .0097850
    return close(e[1:], [0.0099503, 0.0097850], 1e-6)


@fx("T19")
def _():
    O = np.array([100.0, 102.0]); C = np.array([100.0, 101.0]); H = O + 1; L = O - 1; seg = np.zeros(2, int)
    a = t19a_gap(O, H, L, C, seg)["a"]                                              # ATR14d needs 14 days -> missing here
    Pc = np.full((1, 391), 101.0); Pc[0, 0] = 102.0; Pc[0, 30] = 101.5; b = t19b_gaphold(Pc, np.array([100.0]))["b"]
    return np.isnan(a[1]) and close(b[0, 30], 0.75) and np.isnan(b[0, 29])            # (101.5-100)/(102-100)


@fx("T20")
def _():
    N = 1; O, H, L, C, V = mkday(N); H[0, 10] = 101.0; L[0, 20] = 99.0; Pc = np.full((1, 391), 100.0); Pc[0, 90] = 101.2
    x = t20_ib(H, L, Pc, np.array([4.0]))
    return close([x["a"][0, 60], x["b"][0, 90], x["b"][0, 120]], [0.5, 1.0, 1.0]) and np.isnan(x["b"][0, 89])


@fx("T21")
def _():
    N = 21; O, H, L, C, V = mkday(N); Pc = np.full((N, 391), 100.0); H[20, :5] = 100.2; L[20, :5] = 99.9; Pc[20, 20] = 100.3; Pc[20, 25] = 99.0
    V[20, :5] = 2000.0; x = t21_orb(H, L, Pc, V)
    # 5-min range [99.9, 100.2]: first close beyond at clock 20 (100.3) -> +1 and stays +1 after the later break down; first-5-min volume 10000 / 5000 = 2
    return close([x["a"][20, 15], x["a"][20, 20], x["a"][20, 25], x["d"][20, 5]], [0.0, 1.0, 1.0, 2.0]) and np.isnan(x["a"][20, 5])


@fx("T22")
def _():
    C = np.full((1, 390), 100.0); V = np.full((1, 390), 1.0); C[0, :200] = 100.05; C[0, 200:300] = 100.15; C[0, 300:] = 100.55
    val, vah = value_area(C, V)
    # bins: 1000 (200 v... no: 100.05 -> bin 1000 (200), 100.15 -> 1001 (100), 100.55 -> 1005 (90); POC 1000 (200/390 = 51%), add 1001 -> 77% -> VA [100.0, 100.2)
    Pc = np.full((1, 391), 100.1); Pc[0, 0] = 101.0; x = t22_80rule(Pc, val, vah)[""]
    return close([val[0], vah[0], x[0, 30], x[0, 60]], [100.0, 100.2, 0.0, -1.0])


@fx("T23")
def _():
    B = dict(C=np.array([[100.5, 101.2, 100.8]]), H=np.array([[100.6, 101.5, 101.0]]), L=np.array([[100.4, 100.9, 100.7]]))
    x = t23_pdlevels(B, np.array([101.0]), np.array([99.0]))
    return close([x["a"][0, 10], x["a"][0, 15], x["b"][0, 15], x["b"][0, 10]], [1.0, 0.0, -1.0, 0.0])    # bar 3 closes back under 101 after bar 2 broke it


@fx("T24")
def _():
    nb = 30; C = np.full((1, nb), 100.0); H = C + 0.1; L = C - 0.1; L[0, 25] = 98.5; C[0, 26] = 100.0
    B = dict(C=C, H=H, L=L, O=C.copy(), V=np.ones((1, nb)), nb=nb); x = t24_sweep(B, np.array([101.0]), np.array([99.0]), np.array([nan]), np.array([nan]), np.zeros(1, int))
    # bar 25 trades to 98.5 below yesterday's low 99 and below the 20-bar low 99.9; bar 26 (clock 135) closes 100 inside -> +1 for a and c
    return close([x["a"][0, 135], x["c"][0, 135], x["a"][0, 100]], [1.0, 1.0, 0.0]) and np.isnan(x["b"][0, 135])


@fx("T25")
def _():
    B = dict(C=np.array([[101.3, 104.0]])); x = t25_round(B, np.array([[0.5, 0.5]]))
    return close([x["a"][0, 5], x["b"][0, 5], x["b"][0, 10]], [0.6, 2.6, -2.0])     # (101.3-101)/.5; (101.3-100)/.5; (104-105)/.5


@fx("T27")
def _():
    B = dict(C=np.array([[100.5, 100.3, 99.8]]), H=np.array([[100.6, 100.4, 100.0]]), L=np.array([[100.4, 100.05, 99.7]]), nb=3)
    vw = np.full((1, 391), 100.0); x = t27_vwap(B, vw, np.array([[1.0, 1.0, 1.0]]))
    # bar 1: low 100.4 above the band -> 0; bar 2: low 100.05 in [100, 100.3], close above -> +1; bar 3: high 100.0 in [99.7, 100], close
    # below -> -1, and it closes below VWAP after a close above -> b = -1
    return close([x["a"][0, 15], x["a"][0, 30], x["a"][0, 45], x["b"][0, 45], x["b"][0, 30]], [0.0, 1.0, -1.0, -1.0, 0.0])


@fx("T28")
def _():
    N = 21; nb = 3; O = np.full((N, nb), 100.0); C = O.copy(); H = O + 0.1; L = O - 0.1; V = np.full((N, nb), 100.0)
    O[20, 2], C[20, 2], H[20, 2], L[20, 2], V[20, 2] = 100.0, 100.05, 100.1, 99.0, 200.0
    x = t28_wick(dict(O=O, H=H, L=L, C=C, V=V, nb=nb))[""]                           # new low, lower wick (100-99)/1.1 = .90909, volume 2x
    return close([x[20, 15], x[20, 10]], [1 / 1.1, 0.0])


@fx("T29")
def _():
    N = 21; nb = 3; H = np.full((N, nb), 100.1); L = np.full((N, nb), 99.9); V = np.full((N, nb), 100.0); H[20, 1] = 100.5; V[20, 1] = 300.0
    x = t29_bovol(dict(H=H, L=L, V=V, C=H * 0 + 100, nb=nb))[""]
    return close([x[20, 10], x[20, 15]], [3.0, 0.0])


@fx("T30")
def _():
    B = dict(C=np.array([[100.75]]), H=np.array([[101.0]]), L=np.array([[100.0]])); Pc = np.full((1, 391), 100.2)
    x = t30_ibs(B, Pc, np.full((1, 391), 101.0), np.full((1, 391), 100.0)); return close([x["a"][0, 5], x["b"][0, 7]], [0.75, 0.2])


@fx("T31")
def _():
    t = np.arange(280); r = np.where(t % 2 == 0, 1, -1) * (0.01 + 1e-5 * t); C = 100 * np.exp(np.cumsum(np.r_[0, r])); seg = np.zeros(len(C), int)
    x = t31_vol(np.full(len(C), 15.0), C, seg)
    # returns grow in size -> RV20 rises every day -> today's is the highest of its 252 -> share 1; RV20 exists from day 20, the share from day 271
    return close(x["a"][5], 15.0) and close(x["b"][-1], 1.0) and np.isnan(x["b"][270]) and np.isfinite(x["b"][271])


@fx("T32")
def _():
    x = t32_term(np.array([20.0]), np.array([22.0]), np.array([25.0])); return close([x["a"][0], x["b"][0]], [1.1, 0.8])


@fx("T33")
def _():
    C = np.r_[np.full(199, 100.0), 103.0]; return close(t33_200d(C, np.zeros(200, int))[""][-1], 1.0)


@fx("T34")
def _():
    S, K, tau = 100.5, np.array([99.0, 100.0, 101.0]), 60 / (365 * 1440.0)
    def bs(K_, sig, call):
        d1 = (np.log(S / K_) + 0.5 * sig ** 2 * tau) / (sig * SQ(tau)); d2 = d1 - sig * SQ(tau)
        return S * norm.cdf(d1) - K_ * norm.cdf(d2) if call else K_ * norm.cdf(-d2) - S * norm.cdf(-d1)
    i = 900 - 571                                                                    # the quote minute 15:00: 60 minutes to 16:00
    Cm = np.full((389, 3), nan); Pm = np.full((389, 3), nan); Cm[i] = [bs(k, 0.20, True) for k in K]; Pm[i] = [bs(k, 0.25, False) for k in K]
    spot = np.full(389, nan); spot[i] = S; out = t34_skew_day(spot, K, Cm, Pm)
    # spot 100.5: put at strike 100 priced at IV .25, call at strike 101 priced at IV .20 -> skew (.25 - .20) x 100 = 5 vol points
    x = t34_skew(np.array([[1.0] * 20 + [3.0] * 371]))                               # level 1 to clock 19, 3 from 20: 15-min change at 25 = 2, 30-min at 45 = 2, none at 25
    return close(out[i], 5.0, 1e-6) and np.isnan(out[i - 1]) and close([x["b"][0, 25], x["c"][0, 45]], [2.0, 2.0]) and np.isnan(x["c"][0, 25])


@fx("T35")
def _():
    N = 4; Pc = np.full((N, 391), 100.0); st = np.full((N, 391), 1.0); k = np.arange(391)
    for j, c in enumerate((1e-5, -2e-5, 3e-5)):                                       # reference days: steady drift c a minute, straddle with fear = -2 x fall exactly
        Pc[j] = 100 * np.exp(c * k); st[j] = np.exp(np.log(1 - 2 * (np.exp(15 * c) - 1)) / 15 * k)
    Pc[3, 45] = 100.0; Pc[3, 60] = 101.0; st[3, 60] = 0.99                          # day 3 at 10:30: fall +.01, fear -.01; fitted fear -.02 -> +0.01
    x = t35_ivsurprise(st, Pc, nref=100)[""]
    # day 0 has 63 rows (< 100, no value), day 1 fits on them, day 3 fits on the last 100 rows (days 1-2): exact line, intercept 0, slope -2
    return close(x[3, 60], 0.01, 1e-6) and np.isnan(x[0, 60]) and close(x[3, 100], 0.0, 1e-6)


@fx("T36")
def _():
    FL = {c: np.full((1, 78), 1.0) for c in ("call_ask_premium", "call_bid_premium", "put_ask_premium", "put_bid_premium", "call_premium", "put_premium")}
    FL["call_ask_premium"][:] = 3.0; FL["call_premium"][:] = 5.0; FL["put_premium"][:] = 5.0
    x = t36_flow(FL)                                                                 # each 5-min bar: ((3-1)-(1-1))/10 = 0.2
    return close([x["a"][0, 30], x["a"][0, 5], x["b"][0, 60]], [0.2, 0.2, 0.2]) and np.isnan(x["a"][0, 7])


@fx("T37")
def _():
    FL = {"put_ask_volume": np.full((1, 78), 3.0), "put_bid_volume": np.full((1, 78), 1.0)}; x = t37_putbuy(FL); return close(x["a"][0, 15], 0.75)


@fx("T38")
def _():
    FL = {"put_volume": np.full((21, 78), 1.0), "call_volume": np.full((21, 78), 3.0)}; FL["put_volume"][20] = 3.0
    x = t38_pcr(FL)[""]; return close(x[20, 30], 0.5 / 0.25)                            # .5 vs usual .25


@fx("T39")
def _():
    d = np.r_[np.arange(249, dtype=float), 100.0]; return close(t39_dix(d, np.zeros(250, int))[""][-1], 102 / 250)   # 0..100 and itself


@fx("T40")
def _():
    N = 22; O, H, L, C, V = mkday(N); seg = np.zeros(N, int); a = 1e-3; i = np.arange(390)
    C[:20] = np.where(i % 2 == 0, 100 * np.exp(a), 100.0)                           # days 0-19: 1m returns +a, -a, +a, ... (minute 0 vs the open 100)
    C[20] = 100 * np.exp(a * (i + 1))                                               # day 20: +a every minute
    # one bucket a day (nb = 1 for the fixture: bucket = mean daily volume 390,000; the build uses 50). Day 20's minutes: buy share
    # Phi(a / sd), sd = sd of days 0-19's returns = a sqrt(7800 / 7799) -> VPIN read on day 21 = |2 Phi - 1| over day 20's bucket
    x = t40_vpin(O, C, V, seg, nb=1)[""]; want = 2 * norm.cdf(1 / SQ(7800 / 7799)) - 1
    return close(x[21, 200], want, 1e-9) and np.isnan(x[19, 100])


@fx("T41")
def _():
    N = 21; Pc = np.full((N, 391), 100.0); Pq = np.full((N, 391), 100.0); Pc[:20, 60] = np.where(np.arange(20) % 2 == 0, 100.1, 99.9); Pc[20, 60] = 100.3
    Hs = np.full((N, 390), 100.0); Ls = Hs.copy(); Hq = Hs.copy(); Lq = Hs.copy(); Hs[20, 0] = 100.1; Hs[20, 45] = 100.4; Hq[20, 0] = 100.3; Hq[20, 45] = 100.2
    z, d = t41_div(Pc, Pq, Hs, Ls, Hq, Lq)
    sp = np.log(np.where(np.arange(20) % 2 == 0, 100.1, 99.9) / 100); zz = (np.log(1.003) - sp.mean()) / np.std(sp, ddof=1)
    return close(z[20, 60], zz, 1e-6) and close(d[20, 60], -1.0)                   # SPY new high 30-60, QQQ's high there 100.2 < its earlier 100.3


@fx("T42")
def _():
    Pc = np.full((1, 391), 100.0); Pc[0, 60] = 100.5; big = [np.full((1, 391), 100.0) for _ in range(7)]
    for P in big: P[0, 60] = 101.0
    x = t42_mega(Pc, big, big[0]); return close(x["a"][0, 60], (np.log(1.01) - np.log(1.005)) * 1e4)


@fx("C01")
def _():
    v = np.r_[np.full(62, 20.0), 30.0]; return close(c01_z(v, np.zeros(63, int))[""][-1], np.log(1.5))


@fx("C02")
def _():
    v = np.r_[np.full(10, 16.0), 20.0, 21.0, np.full(10, 16.0), 35.0]; x = c02_spike(v, np.zeros(len(v), int))
    # day 10: 20 >= 18 and 20/16 = 1.25 -> start; day 11: 21/16 >= 1.25 but a start 1 day before -> 0; day 22: 35/16 -> start (11 days after) and strict
    return close(x["a"][[10, 11, 22]], [1, 0, 1]) and close(x["b"][[10, 22]], [0, 1])


@fx("C03")
def _():
    v = np.r_[np.full(62, 15.0), 20.0, 24.0, 22.0]; v9 = v.copy(); seg = np.zeros(len(v), int); x = c03_turn(v, v9, seg)[""]
    # start at day 62 (20 >= 18, 20/15 >= 1.25); day 63: Z = ln(24/15) = .47 >= .18 but 24 is the max -> no; day 64: Z = ln(22/15) = .38, 22 <= .93 x 24 = 22.32 -> turn
    return close(x[[63, 64]], [0, 1])


@fx("C04")
def _():
    v = np.r_[np.full(60, 10.0), 20.0, 20.0, 20.0]; x = c04_har(v, np.zeros(63, int))
    # M63 = 10; 5-day mean of ln v = (2 ln10 + 3 ln20)/5 -> minus ln 10 = 0.6 ln2; c = ln20 - that = ln2 - 0.6 ln2 = 0.4 ln2
    return close([x["a"][-1], x["c"][-1]], [0.6 * np.log(2), 0.4 * np.log(2)])


@fx("C05")
def _():
    v = np.r_[np.full(20, 10.0), 12.0]; x = c05_mom(v, np.zeros(21, int)); return close([x["a"][-1], x["c"][-1]], [np.log(1.2), np.log(1.2)])


@fx("C08")
def _():
    return close(c08_fear(np.array([21.0, 21.0, 19.0]), np.array([20.0, 22.0, 18.0]))[""], [1, 0, 0])


@fx("C09")
def _():
    v = np.r_[np.full(20, 15.0), 18.0]; C = np.r_[np.full(20, 100.0), 99.0]; x = c09_vixhigh(v, C, np.zeros(21, int))
    return close([x["a"][-1], x["b"][-1], x["a"][-2]], [1, 1, 0])


@fx("C11")
def _():
    cal = nyse_days(2017, 2017); x = c11_vix_wed(cal)[""]
    # Feb 2017 third Friday = Feb 17 -> Jan 18 2017 (Wednesday) is the January VIX settlement
    return close(x[list(cal).index("2017-01-18")], 1.0) and x.sum() == 12


@fx("C13")
def _():
    C = np.array([100.0, 100, 100, 100, 100, 95.0]); x = c13_asym(C, np.zeros(6, int)); return close([x["a"][-1], x["b"][-1]], [np.log(0.95), 0.0])


@fx("C14")
def _():
    C = np.r_[np.full(251, 100.0), 90.0]; C[100] = 120.0; return close(c14_dd(C, np.zeros(252, int))[""][-1], 90 / 120 - 1)


@fx("C15")
def _():
    C = np.r_[np.full(251, 100.0), 101.0]; v = np.full(252, 15.0); return close(c15_regime(C, v, np.zeros(252, int))[""][-1], 1.0)


@fx("C16")
def _():
    x = c16_rsi2(np.array([12.5, nan, 180.0]))[""]; return close(x, [12.5, nan, 180.0])     # the lockbox value, read as is


@fx("C17")
def _():
    C = np.r_[np.full(19, 100.0), 104.0]; H = C + 1; L = C - 1; x = c17_sma20(C, H, L, np.zeros(20, int))
    # SMA20 = 100.2, ATR14: TRs 2 (13 days) and 104+1 - (100) = 5 on the last -> (13*2+5)/14 = 2.214286; (104-100.2)/2.214286 = 1.716129
    return close(x["a"][-1], 3.8 / (31 / 14), 1e-6)


@fx("C18")
def _():
    return close(c18_sma5(np.array([100.0, 100, 100, 100, 99]), np.zeros(5, int))[""][-1], 0.0)


@fx("C19")
def _():
    C = np.r_[np.full(9, 100.0), 99.0]; return close(c19_low10(C, np.zeros(10, int))[""][-1], 1.0)


@fx("C20")
def _():
    return close(c20_three(np.array([103.0, 102, 101, 100]), np.zeros(4, int))[""][-1], 1.0)


@fx("C21")
def _():
    C = np.array([100.0, 100, 100, 101, 100.5, 100]); r = np.array([10.0, 10, 85, 10, 10, 10]); x = c21_stall(C, r, np.zeros(6, int))[""]
    # day 5: close 4 (100.5) < close 3 (101); RSI2 sums at closes 1..3 = r[2..4] = 85, 10, 10 -> max 85 >= 80 -> 1
    return close(x[5], 1.0)


@fx("C22")
def _():
    C = np.array([100.0, 100, 100, 100, 100, 110]); H = C + 1; L = C - 1; x = c22_stretch(C, H, L, np.zeros(6, int))
    # EMA5 alpha 1/3: 100 ... then 100 + (110-100)/3 = 103.333; ATR14 missing (6 days) -> a missing
    return np.isnan(x["a"][-1]) and close(ewm_seg(C, 2 / 6, np.zeros(6, int))[-1], 103.33333, 1e-6)


@fx("C23")
def _():
    r = np.r_[0.0, 0.003 * np.tile([1, -1], 2), 0.025, 0.003 * np.tile([1, -1], 6)]; C = 100 * np.cumprod(1 + r)    # 17 sessions, the 2.5% day is session 5
    x = c23_echo(C, np.zeros(len(C), int))[""]
    # session 15: |r| .3% calm; the 10-day window 6..15 has just dropped session 5 (2.5%), its sd falls from ~.0085 to ~.0032 (> 15% down) -> 1
    # session 14: the day leaving (4) is 0.3% -> 0; session 10: the 10-day sd at 9 needs returns 0..9 and r0 is missing -> missing
    return close(x[[14, 15]], [0.0, 1.0]) and np.isnan(x[10])


@fx("C25")
def _():
    B = dict(C=np.array([[100.9] + [100.0] * 50]), H=np.array([[101.2] + [100.1] * 50]), L=np.array([[100.5] + [99.9] * 50]))
    x = c25_2d(B, np.array([101.0]), np.array([95.0]), np.array([1.0]))[""]
    # high 101.2 within [100.9, 101.35], close 100.9 < 101 -> -1 at clock 5; after 13:30 missing
    return close([x[0, 5], x[0, 10]], [-1.0, 0.0]) and np.isnan(x[0, 245])


@fx("C26")
def _():
    O, H, L, C, V = mkday(2); C[1] = 100 + np.arange(390) * 0.01; H[1] = C[1] + 0.005; L[1] = C[1] - 0.005; fl = Flat(O, H, L, C, V, np.zeros(2, int))
    p = fl.at(100)[1:]; P = C[1, 99:100]; x = c26_channel(fl, p, np.array([101.0]), np.array([99.0]), np.array([102.0]), np.array([98.0]), P)
    # W = 2: bars 98, 99 -> H = 100.995, L = 99.975 -> (2*100.99 - 100.995 - 99.975)/(1.02) wait: C99 = 100.99, H_W = 100.995, L_W = C98 - .005 = 100.975 -> (201.98 - 201.97)/0.02 = 0.5
    return close([x["w2"][0], x["d2"][0]], [0.5, (2 * 100.99 - 200) / 2], 1e-5)


@fx("C27")
def _():
    return True        # C27 is computed with C46 / C47 inside c45_impulse; its fixture is C45's


@fx("C28")
def _():
    Pc = np.full((1, 391), 101.0); return close(c28_uncharted(Pc, np.array([100.5]))[""][0, 10], 1.0)


@fx("C30")
def _():
    nb = 30; C = np.full((1, nb), 100.0); H = C + 0.1; L = C - 0.1; C[0, 29] = 98.0; L[0, 29] = 97.9
    B = dict(O=C, H=H, L=L, C=C, V=np.ones((1, nb)), nb=nb); x = c30_ema_cross(B, np.zeros(1, int), np.array([101.0]), np.array([99.0]), (np.array([102.0]), np.array([97.0])), np.array([1.0]))[""]
    return close(x[0, 390], -1.0)                                                   # the last bar closes 98, below the 2-day low 99 -> -1 (bar 29 maps past 390 -> clipped to 390)


@fx("C31")
def _():
    O, H, L, C, V = mkday(1); C[0] = 100 * np.exp(np.arange(390) * 1e-4); C[0, 99] *= np.exp(1e-4); fl = Flat(O, C, C, C, V, np.zeros(1, int))
    x = c31_ols(fl, fl.at(100))
    # W = 2: y = (0, 1e-4, 3e-4) + const; slope 1.5e-4; residuals (1/6, -1/3, 1/6) e-4 -> SSR = 1/6 e-8; se = sqrt(SSR / 1 / 2) = 2.88675e-5 -> t = 5.19615; R2 = 1 - (1/6)/(4.6667) = .964286
    return close([x["t2"][0], x["r2"][0]], [5.196152, 0.9642857], 1e-5)


@fx("C32")
def _():
    O, H, L, C, V = mkday(1); C[0] = 100 * np.exp(np.arange(390) * 1e-4); fl = Flat(O, C, C, C, V, np.zeros(1, int))
    x = c32_slope(fl, fl.at(100), np.array([2e-4])); return close(x["w8"][0], 0.5)                # 1e-4 per bar / 2e-4


@fx("C33")
def _():
    O, H, L, C, V = mkday(1); C[0, 98] = 101.0; fl = Flat(O, C, C, C, V, np.zeros(1, int)); x = c33_dd(fl, fl.at(100), np.array([0.01]))
    return close([x["a2"][0], x["b2"][0]], [np.log(100 / 101) / (0.01 * SQ(2)), 0.0])


@fx("C34")
def _():
    O, H, L, C, V = mkday(1); H[0, 96] = 101.0; L[0, 98] = 99.0; fl = Flat(O, H, L, C, V, np.zeros(1, int)); x = c34_tsince(fl, fl.at(100))
    # W = 4: bars 96..99: high at 96 (3 bars ago), low at 98 (1 ago) -> (3 - 1)/4 = 0.5
    return close(x["w4"][0], 0.5)


@fx("C35")
def _():
    h = np.array([1, 3, 2, 4, 3, 6, 5.0]); l = h - 0.0; z = zigzag(h, l, np.full(7, 1.0), np.zeros(7, int), np.full(7, 1.0))
    # swings: up from 1 to 3 (low 1 confirmed), down to 2 (high 3), up to 4 (low 2), down to 3 (high 4), up to 6 (low 3): lows 2, 3 and highs 3, 4 -> up
    return close(z[-2:], [1.0, 1.0]) and close(z[3], 0.0)


@fx("C36")
def _():
    N = 21; lm = np.full((N, 390), 1e-4); s = sigma_t(lm, np.zeros(N, int)); O, H, L, C, V = mkday(N); H += 0.05; L -= 0.05
    Pc = np.full((N, 391), 100.0); x = c36_scales(H, L, C, O, lm, Pc, np.zeros(N, int), np.ones(N, bool))
    # sigma: d = 1 every minute -> EWMA 1 -> sigma = 1e-4; V_t: TR = 0.1 every minute -> 0.1 / 100 = 10 bp; B_t: no 5-min change -> 0
    return close([s[20, 50], x["a"][20, 50], x["b"][20, 50]], [1e-4, 10.0, 0.0])


@fx("C37")
def _():
    N = 61; Pc = np.full((N, 391), 100.0); Pc[:, 5::10] = 100.1; O, H, L, C, V = mkday(N); H += 0.1; L -= 0.1; H[:, 0] = 100.2; L[:, 0] = 99.8
    x = c37_edm(Pc, H, L, C, np.full(N, 0.01), np.zeros(N, int))[""]
    r = np.log(100.1 / 100); rv = 78 * r * r                                         # every 5-min return +-r; EWMA of a constant -> rv
    edm = 0.5 * SQ(rv) + 0.005; cf0 = 0.4 / 0.2                                       # minute 0 range .4 vs .2 elsewhere (median .2)
    return close([x[60, 1], x[60, 2]], [edm * cf0 * 1e4, edm * 1e4], 1e-5)


@fx("C38")
def _():
    O, H, L, C, V = mkday(1); O[0, 99], H[0, 99], L[0, 99], C[0, 99] = 100.0, 100.3, 99.9, 100.2; fl = Flat(O, H, L, C, V, np.zeros(1, int))
    x = c38_candles(fl, fl.at(100), np.array([0.001]), np.array([100.2]))
    d = 0.001 * 100.2; return close([x["b1_00"][0], x["l1_00"][0], x["u1_00"][0], x["g1_00"][0]], [0.2 / d, 0.1 / d, 0.1 / d, 0.0], 1e-6)


@fx("C40")
def _():
    c = np.r_[np.full(6, 100.0), 100 + np.arange(1, 8)]; r = rsi(c, np.zeros(len(c), int), 6)
    return close(r[-1], 100.0) and np.isnan(r[5])                                    # only gains after the flat start -> RSI 100


@fx("C41")
def _():
    c = np.full(40, 100.0); h = macd_hist(c, np.zeros(40, int)); return close(h[-1], 0.0) and np.isnan(h[33])


@fx("C42")
def _():
    c = np.r_[np.full(19, 100.0), 110.0]; sg = np.zeros(20, int); e = ewm_seg(c, 2 / 9, sg)
    B = dict(C=c[None, :], H=c[None, :], L=c[None, :], nb=20); x = c42_ema(B, np.zeros(1, int), 8)
    return close(x[0, -1], (110 - (100 + 10 * 2 / 9)) / 110 * 1e4)


@fx("C45")
def _():
    N = 21; O, H, L, C, V = mkday(N); H += 0.05; L -= 0.05
    B5 = mk_bars(O, H, L, C, V, 5); B5["O"][20, 2], B5["H"][20, 2], B5["L"][20, 2], B5["C"][20, 2] = 100.0, 100.5, 99.95, 100.45     # impulse up, bar closes at clock 15
    L[20, 20] = 99.9; C[20, 20] = 99.92; C[20, 21] = 99.92; C[20, 22] = 100.0         # breach at minute 20 (low 99.9 < stop 99.95 - .005), first close back above at minute 22
    # stop = 99.94498; minute 22 is 2 minutes after the breach -> C46 = 2 from clock 23; R1 = .505 clamped to 2 x median range .1 = .2;
    # reclaim volume 1000 / median 1000 = 1; nearest level to the stop: the 2-day low 99.0 at .94498 / ATR_5m 1 -> exp(-.94498)
    x = c45_impulse(B5, O, H, L, C, V, np.full(N, 101.0), np.full(N, 99.0), np.full(N, 102.0), np.full(N, 98.0), np.ones((N, 78)))
    stop = 99.95 - 0.00005 * 100.45; R1 = np.clip(100.45 - stop, 0.05, 0.2)
    return close([x["C45"][20, 10], x["C45"][20, 15], x["C46"][20, 23], x["C47"][20, 23], x["C27"][20, 23]],
                  [0.0, 1.0, 2.0, (100.0 - stop) / R1, np.exp(-(stop - 99.0) / 1.0)], 1e-6) and np.isnan(x["C46"][20, 22])


@fx("C46")
def _():
    return FIX["C45"]()


@fx("C47")
def _():
    return FIX["C45"]()


@fx("C51")
def _():
    Pc = np.full((1, 391), 100.0); Pc[0, 1:4] = 101.0; x = c51_beyond(Pc, np.array([100.0]), np.array([0.01]), np.array([-1.0]))
    return close([x["a"][0, 3], x["a"][0, 10], x["b"][0, 3]], [3.0, 0.0, 3.0])          # minutes 1-3 beyond (1% >= .53%); at clock 10 the move is 0 -> sign 0


@fx("C55")
def _():
    Pc = np.full((2, 391), 100.0); Ptl = np.full((2, 391), 100.0); Ptl[:, 212] = 100.3; x = c55_auction(Pc, Ptl, np.array([True, False]), np.array([-0.3, -0.3]), np.array([0.001, 0.001]))[""]
    return close([x[0, 212], x[0, 211], x[1, 212]], [-1.0, 0.0, 0.0])                # TLT +0.3% >= 1.5 x .1%, corr negative -> -1


@fx("C61")
def _():
    fil = {"AAPL": [pd.Timestamp("2016-01-26T21:31:06Z")], "MSFT": [pd.Timestamp("2016-01-28T21:05:00Z")], "AMZN": [pd.Timestamp("2016-01-28T21:01:00Z")],
           "META": [pd.Timestamp("2016-01-27T13:00:00Z")]}                          # META at 08:00 New York (before the open) does not count
    return close(c61_earn(np.array(["2016-01-26", "2016-01-27", "2016-01-28"]), fil)[""], [1, 0, 2])


def run_fixtures():
    res = {}
    for k in sorted(FIX):
        try: res[k] = bool(FIX[k]())
        except Exception as e: res[k] = f"ERROR {type(e).__name__}: {e}"
    return res


if __name__ == "__main__":
    r = run_fixtures(); print(json.dumps(r, indent=0)); print("all pass:", all(v is True for v in r.values()))
