"""Round-3 coder module: John Carter, Mastering the Trade (2nd ed., 2012) CARTER-01..26 and Linda Raschke, Trading Sardines (2019)
RASCHKE-TS-01..14, as extracted in SETUPS_EXTRACT_2026-11-26.md (PREREG_2026-11-26_specialist-book-r3_v1.md).

build(F) -> {setup name: [(i, pnl_bp), ...]} with i the entry day, pnl net of F.COST. Uses only r3_framework.Frame.
Coded / skipped list, conversions and every [inferred] choice: r3_carter_NOTES.md.

Point conversions (plan rule): ES / SP index points -> fraction of today's price with the book's era index level:
  Carter 1,400 (1 ES pt = 0.0714 %), Raschke 2,800 (1 SP pt = 0.0357 %). YM points = ES points x 10 (Carter's own 10:1).
Execution is on SPY regular-hours minutes. Setups Carter runs on a 24-hour ES chart take their signals from ES k-minute bars
(clock aligned) and execute at the SPY close of the same clock minute; ES levels (pivots, SMAs) are put in SPY units with the
SPY / ES price ratio. Carter's flat time is 16:10 futures / 15:58 stocks and ETFs (CARTER-03) -> SPY j = 387.
"""
import warnings
import numpy as np, pandas as pd

CL = 1400.0                 # Carter era index level (2012)
RL = 2800.0                 # Raschke era index level (2019)
ES1 = 1.0 / CL              # 1 ES point as a fraction of price (Carter)
SP1 = 1.0 / RL              # 1 SP point as a fraction of price (Raschke)
J_FLAT = 387                # 15:58 (C[i, 387] is known at 15:58): Carter's stock / ETF flat time
J_LAST_ENTRY = 384          # ES-bar setups: no entry on a bar ending after 15:55 [inferred]
TRACE = None                # set to a list to record trade details (checks only)


def _rec(out, name, i, pnl, **kw):
    out.setdefault(name, []).append((int(i), float(pnl)))
    if TRACE is not None:
        TRACE.append(dict(setup=name, i=int(i), **kw))


# ------------------------------------------------------------------ minute runners
def _hit_stop(side, h, l, stop):
    return stop is not None and ((side > 0 and l <= stop) or (side < 0 and h >= stop))


def _hit_tgt(side, h, l, t):
    return t is not None and ((side > 0 and h >= t) or (side < 0 and l <= t))


def _fill_stop(side, o, stop):
    return min(stop, o) if side > 0 else max(stop, o)


def _fill_tgt(side, o, t):
    return max(t, o) if side > 0 else min(t, o)


def run_min(F, i, side, j_in, e, stop=None, target=None, j_end=385):
    """As F.run but also returns the exit minute: (exit price, exit j, reason)."""
    for j in range(j_in + 1, j_end + 1):
        o, h, l = F.O[i, j], F.H[i, j], F.L[i, j]
        if _hit_stop(side, h, l, stop):
            return _fill_stop(side, o, stop), j, "stop"
        if _hit_tgt(side, h, l, target):
            return _fill_tgt(side, o, target), j, "target"
    return F.C[i, j_end], j_end, "time"


def run_half(F, i, side, j_in, e, stop, t1, t2, stop2, j_end):
    """Half at t1, half at t2 (None: the second half holds to the time exit); after t1 the stop on the rest moves to stop2.
    A t2 not beyond t1 is set to t1. Returns (pnl_bp, exit j)."""
    if t2 is not None and side * (t2 - t1) <= 0:
        t2 = t1
    h1 = None; st = stop
    for j in range(j_in + 1, j_end + 1):
        o, h, l = F.O[i, j], F.H[i, j], F.L[i, j]
        if h1 is None:
            if _hit_stop(side, h, l, st):
                return F.bp(side, e, _fill_stop(side, o, st)), j
            if _hit_tgt(side, h, l, t1):
                h1 = F.bp(side, e, _fill_tgt(side, o, t1))
                st = stop2 if stop2 is not None else stop
                if _hit_tgt(side, h, l, t2):
                    return 0.5 * h1 + 0.5 * F.bp(side, e, _fill_tgt(side, o, t2)), j
        else:
            if _hit_stop(side, h, l, st):
                return 0.5 * h1 + 0.5 * F.bp(side, e, _fill_stop(side, o, st)), j
            if _hit_tgt(side, h, l, t2):
                return 0.5 * h1 + 0.5 * F.bp(side, e, _fill_tgt(side, o, t2)), j
    x = F.bp(side, e, F.C[i, j_end])
    return (x if h1 is None else 0.5 * h1 + 0.5 * x), j_end


def run_days(F, i, side, j_in, e, stop, target, eod=None, max_days=None, cap=250):
    """Multi-day hold on minutes from the minute after j_in of day i. Stop before target within a minute; a gap through
    fills at the minute's open. eod(d, stop, best) may return a new stop after day d's close. max_days: exit at the close of
    the max_days-th day (entry day = 1). Returns (exit price, exit day) or (None, None) if still open at the data end."""
    d = i; j0 = j_in + 1; best = e
    while d < F.ND and d - i < cap:
        if j0 <= 389:
            Ls, Hs, Os = F.L[d, j0:], F.H[d, j0:], F.O[d, j0:]; n = len(Os)
            if side > 0:
                hs = (Ls <= stop) if stop is not None else np.zeros(n, bool); ht = (Hs >= target) if target is not None else np.zeros(n, bool)
            else:
                hs = (Hs >= stop) if stop is not None else np.zeros(n, bool); ht = (Ls <= target) if target is not None else np.zeros(n, bool)
            ks = int(np.argmax(hs)) if hs.any() else n; kt = int(np.argmax(ht)) if ht.any() else n
            if ks < n and ks <= kt:
                return _fill_stop(side, Os[ks], stop), d
            if kt < n:
                return _fill_tgt(side, Os[kt], target), d
            best = max(best, Hs.max()) if side > 0 else min(best, Ls.min())
        if max_days is not None and d - i + 1 >= max_days:
            return F.C[d, 389], d
        if eod is not None:
            stop = eod(d, stop, best)
        d += 1; j0 = 0
    return None, None


def daily_stop_fill(F, k, side, stop, entry_day_open=False):
    """Daily-bar stop check on day k (gap through -> open). Returns fill price or None."""
    if stop is None:
        return None
    if side > 0:
        if not entry_day_open and F.dO[k] <= stop:
            return F.dO[k]
        return stop if F.dL[k] <= stop else None
    if not entry_day_open and F.dO[k] >= stop:
        return F.dO[k]
    return stop if F.dH[k] >= stop else None


# ------------------------------------------------------------------ ES helpers
class ESKit:
    """ES k-minute bars mapped to SPY days / minutes, SPY/ES price ratio per day, 24-hour sessions in SPY units."""

    def __init__(self, F):
        self.F = F
        self.Dn = F.d0 // 1440
        tdn = F.t64 // 1440; mod = F.t64 % 1440
        p = np.searchsorted(self.Dn, tdn); p = np.minimum(p, F.ND - 1); ok = self.Dn[p] == tdn
        sel = ok & (mod >= 570) & (mod < 960)
        EC = np.full((F.ND, 390), np.nan); EC[p[sel], (mod[sel] - 570)] = F.ec[sel]
        with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            self.rr = np.nanmedian(F.C / EC, axis=1)
        self.EC = EC
        self._kb = {}

    def kbars(self, k):
        if k in self._kb:
            return self._kb[k]
        F = self.F
        key = (F.t64 // k) * k
        idx = np.r_[0, np.flatnonzero(np.diff(key)) + 1]
        last = np.r_[idx[1:] - 1, len(key) - 1]
        st = key[idx]; end = st + k
        b = dict(st=st, end=end, o=F.eo[idx], h=np.maximum.reduceat(F.eh, idx), l=np.minimum.reduceat(F.el, idx),
                 c=F.ec[last], v=np.add.reduceat(F.ev, idx))
        dn = (end - 1) // 1440
        p = np.searchsorted(self.Dn, dn); p = np.minimum(p, F.ND - 1); ok = self.Dn[p] == dn
        j = (end - 1) - (dn * 1440 + 570)
        valid = ok & (j >= 0) & (j <= 389)
        b["i"] = np.where(valid, p, -1); b["j"] = np.where(valid, j, -1)
        self._kb[k] = b
        return b

    def sessions(self):
        """Per trading day k: the 24-hour ES session 16:30 previous day .. 16:15 day k (H, L, C at 16:15) in SPY units
        (x SPY 16:00 close / ES 16:00 close of day k). Roll nights (es_night_ok False) and missing data -> NaN."""
        F = self.F
        sH = np.full(F.ND, np.nan); sL = sH.copy(); sC = sH.copy()
        for k in range(F.ND):
            if not F.es_night_ok[k]:
                continue
            b = F.es_bars(k, -450, 975)
            if len(b["off"]) < 300:
                continue
            e16 = F.es_close_at(k, 959); e1615 = F.es_close_at(k, 974)
            if not (np.isfinite(e16) and np.isfinite(e1615)):
                continue
            r = F.C[k, 389] / e16
            sH[k] = b["h"].max() * r; sL[k] = b["l"].min() * r; sC[k] = e1615 * r
        return sH, sL, sC


def floor_pivots(H, L, C):
    P = (H + L + C) / 3.0; R1 = 2 * P - L; S1 = 2 * P - H; rg = H - L
    return [S1 - rg, P - rg, S1, P, R1, P + rg, R1 + rg]       # S3, S2, S1, P, R1, R2, R3


class Pivots:
    """Carter multipivot levels per day (CARTER-03/04/05): daily floor pivots of the prior 24-hour ES session, daily midpoints
    where adjacent daily levels are more than 4 ES points apart [inferred 4.00 ES = 40 YM], weekly and monthly floor pivots of the
    prior completed week / month of 24-hour sessions; ES 5-minute volume day type."""

    def __init__(self, F, kit):
        sH, sL, sC = kit.sessions()
        ND = F.ND
        self.daily = [None] * ND; self.levels = [None] * ND
        wk = pd.to_datetime(pd.Series(F.days)).dt.isocalendar(); wid = (wk.year.values * 100 + wk.week.values)
        mid = np.array([int(d[:4]) * 100 + int(d[5:7]) for d in F.days])

        def agg(ids, mn):
            res = {}
            for g in np.unique(ids):
                k = np.where(ids == g)[0]; h = sH[k]; ok = np.isfinite(h)
                if ok.sum() >= mn and np.isfinite(sC[k[-1]]):
                    res[g] = (np.nanmax(h), np.nanmin(sL[k]), sC[k[-1]])
            return res
        W = agg(wid, 3); M = agg(mid, 10)                         # [inferred] at least 3 / 10 valid sessions
        uw = np.unique(wid); um = np.unique(mid)
        for i in range(1, ND):
            if not np.isfinite(sH[i - 1]):
                continue
            d = floor_pivots(sH[i - 1], sL[i - 1], sC[i - 1]); self.daily[i] = d
            lv = list(d)
            for a, b in zip(d[:-1], d[1:]):
                if (b - a) / d[3] > 4 * ES1:
                    lv.append((a + b) / 2)
            pw = uw[np.searchsorted(uw, wid[i]) - 1] if np.searchsorted(uw, wid[i]) > 0 else None
            if pw is not None and pw in W:
                lv += floor_pivots(*W[pw])
            pm = um[np.searchsorted(um, mid[i]) - 1] if np.searchsorted(um, mid[i]) > 0 else None
            if pm is not None and pm in M:
                lv += floor_pivots(*M[pm])
            self.levels[i] = np.unique(np.round(np.array(lv), 6))
        # day type from ES 5-minute volume 09:30-10:00: trend if >= 4 of the 6 bars >= 25,000 contracts, choppy if >= 4 below
        self.dtype = np.zeros(ND, int)
        for i in range(ND):
            b = F.es_bars(i, 570, 600)
            if len(b["off"]) < 25:
                continue
            v = np.bincount(((b["off"] - 570) // 5).astype(int), weights=b["v"], minlength=6)[:6]
            if (v >= 25000).sum() >= 4:
                self.dtype[i] = 1
            elif (v < 25000).sum() >= 4:
                self.dtype[i] = -1


# ------------------------------------------------------------------ CARTER setups
def carter01(F, out):
    """Opening gap fade: |gap| >= 1 ES pt; skip Monday, monthly opex Friday, first trading day of the month. Fade at 09:30
    open, stop 1.5 x gap (gap < 4 ES) or 1.0 x gap, target = prior close (100 % fill, light-volume version), exit 16:00."""
    name = "CARTER-01 opening gap fade"
    dom = np.array([int(d[8:10]) for d in F.days])
    for i in range(1, F.ND):
        if F.wd[i] == 0 or (F.wd[i] == 4 and 15 <= dom[i] <= 21) or F.tdm[i] == 1:
            continue
        pc = F.dC[i - 1]; o = F.O[i, 0]; g = o - pc
        if abs(g) < ES1 * pc:
            continue
        side = -1 if g > 0 else 1
        k = 1.5 if abs(g) < 4 * ES1 * pc else 1.0
        stop = o - side * k * abs(g)
        px, jx, why = run_min(F, i, side, -1, o, stop, pc, 389)
        _rec(out, name, i, F.bp(side, o, px), j_in=0, e=o, jx=jx, x=px, why=why)


def carter03(F, P, out):
    name = "CARTER-03 pivot trend-day pullback"
    for i in range(1, F.ND):
        Lv = P.levels[i]
        if P.dtype[i] != 1 or Lv is None or len(Lv) < 3:
            continue
        n = len(Lv); gaps = np.diff(Lv); buf = 0.25 * ES1 * F.dO[i]
        below = np.zeros(n, bool); above = np.zeros(n, bool)
        lk = -1; sk = -1; losses = 0; j = 0
        while j <= 359 and losses < 2:
            o, h, l = F.O[i, j], F.H[i, j], F.L[i, j]
            fl = lk >= 0 and l <= Lv[lk] + buf
            fs = sk >= 0 and h >= Lv[sk] - buf
            if j < 30 or (fl and fs):                    # orders rest only from 10:00 (day type known): a pullback before
                if fl:                                   # cancels the order (a new dip below the level is needed); both at once: none
                    below[lk] = False; lk = -1
                if fs:
                    above[sk] = False; sk = -1
            elif fl or fs:
                if fl:
                    k = lk; side = 1; e = min(Lv[k] + buf, o); t1 = Lv[k + 1] - buf; t2 = Lv[k + 2] - buf if k + 2 < n else None; st2 = Lv[k] - buf
                else:
                    k = sk; side = -1; e = max(Lv[k] - buf, o); t1 = Lv[k - 1] + buf; t2 = Lv[k - 2] + buf if k - 2 >= 0 else None; st2 = Lv[k] + buf
                r, jx = run_half(F, i, side, j, e, e * (1 - side * 2 * ES1), t1, t2, st2, J_FLAT)
                _rec(out, name, i, r, j_in=j, e=e, side=side, lvl=Lv[k], jx=jx)
                losses = losses + 1 if r < 0 else 0
                below[:] = False; above[:] = False; lk = sk = -1; j = jx + 1
                continue
            cl = np.flatnonzero(below[:-1] & (h >= Lv[:-1] + 0.25 * gaps))
            if cl.size:
                lk = max(lk, int(cl[-1]))
            cs = np.flatnonzero(above[1:] & (l <= Lv[1:] - 0.25 * gaps)) + 1
            if cs.size:
                sk = int(cs[0]) if sk < 0 else min(sk, int(cs[0]))
            below |= l < Lv; above |= h > Lv
            j += 1


def carter04(F, P, out):
    name = "CARTER-04 pivot choppy-day fade"
    for i in range(1, F.ND):
        Lv = P.levels[i]
        if P.dtype[i] != -1 or Lv is None or len(Lv) < 3:
            continue
        n = len(Lv); buf = 0.25 * ES1 * F.dO[i]; j = 30; losses = 0
        while j <= 359 and losses < 2:
            ref = F.C[i, j - 1]; o, h, l = F.O[i, j], F.H[i, j], F.L[i, j]
            kb = int(np.searchsorted(Lv + buf, ref, "left")) - 1
            ks = int(np.searchsorted(Lv - buf, ref, "right"))
            fl = kb >= 0 and l <= Lv[kb] + buf
            fs = ks < n and h >= Lv[ks] - buf
            if fl == fs:
                j += 1; continue
            if fl:
                side = 1; k = kb; e = min(Lv[k] + buf, o); t2 = Lv[k + 1] - buf if k + 1 < n else None; st2 = Lv[k] - buf
            else:
                side = -1; k = ks; e = max(Lv[k] - buf, o); t2 = Lv[k - 1] + buf if k - 1 >= 0 else None; st2 = Lv[k] + buf
            r, jx = run_half(F, i, side, j, e, e * (1 - side * 2 * ES1), e * (1 + side * ES1), t2, st2, J_FLAT)
            _rec(out, name, i, r, j_in=j, e=e, side=side, lvl=Lv[k], jx=jx)
            losses = losses + 1 if r < 0 else 0; j = jx + 1


def _pivot_fade(F, P, i, lvl, side, j0, out, name):
    """CARTER-05 trade: limit at lvl +/- buffer on the first test (from session start); a first test before j0 skips;
    choppy-day target structure [inferred]: T1 +1 ES, T2 next pivot -/+ buffer, stop 2 ES, then the pivot -/+ buffer."""
    Lv = P.levels[i]; buf = 0.25 * ES1 * F.dO[i]
    lim = lvl + side * buf
    hit = F.limit_hit(i, lim, side, 0, 359)
    if hit is None or hit[0] < j0:
        return
    j, e = hit
    nxt = Lv[Lv > lvl + 1e-9] if side > 0 else Lv[Lv < lvl - 1e-9]
    t2 = (nxt[0] - buf if side > 0 else nxt[-1] + buf) if nxt.size else None
    r, jx = run_half(F, i, side, j, e, e * (1 - side * 2 * ES1), e * (1 + side * ES1), t2, lvl - side * buf, J_FLAT)
    _rec(out, name, i, r, j_in=j, e=e, side=side, lvl=lvl, jx=jx)


def carter05(F, P, out):
    na = "CARTER-05A central pivot first-test fade"; nb = "CARTER-05B R3/S3 exhaustion fade"
    for i in range(1, F.ND):
        d = P.daily[i]
        if d is None or P.levels[i] is None:
            continue
        pc = F.dC[i - 1]; o = F.O[i, 0]
        j0 = 0 if abs(o - pc) > ES1 * pc else 15
        S3, P0, R3 = d[0], d[3], d[6]
        if o > P0:
            _pivot_fade(F, P, i, P0, 1, j0, out, na)
        elif o < P0:
            _pivot_fade(F, P, i, P0, -1, j0, out, na)
        if o > S3:
            _pivot_fade(F, P, i, S3, 1, j0, out, nb)
        if o < R3:
            _pivot_fade(F, P, i, R3, -1, j0, out, nb)


def carter11(F, out):
    """Daily VIX close above its 20/2 Bollinger band (first close above) -> long SPY next open, exit at the close of the 5th
    session [inferred: entry and holding period not given; no stop given]."""
    name = "CARTER-11 VIX upper-band panic long"
    v = pd.Series(F.vix_close); up = (v.rolling(20).mean() + 2 * v.rolling(20).std(ddof=0)).values
    above = F.vix_close > up
    t = 21; busy = -1
    while t < F.ND - 5:
        if above[t] and not above[t - 1] and t + 1 > busy:
            e = F.dO[t + 1]; x = F.dC[t + 5]
            _rec(out, name, t + 1, F.bp(1, e, x), e=e, x=x)
            busy = t + 5
        t += 1


def _daily_squeeze(F):
    c = F.dC; s = pd.Series(c)
    sd = s.rolling(20).std(ddof=0).values; atr20 = F.sma(F.true_range(), 20)
    with np.errstate(invalid="ignore"):
        sq = (2 * sd < 1.5 * atr20) & np.isfinite(sd) & np.isfinite(atr20)
    mom = c - np.r_[np.full(12, np.nan), c[:-12]]
    return sq, mom


def carter12(F, out):
    """RTM: daily 13-EMA mean, bands 13-EMA +/- 1.5 x ATR14. Uptrend (13-EMA rising) and prior close above the mean: buy limit at
    the mean; stop at the lower band; target +1.0 ATR; no time exit. Mirror for shorts. No trade while a daily squeeze is active."""
    name = "CARTER-12 RTM Keltner mean pullback"
    m = F.ema(F.dC, 13); atr = F.atr(14); sq, mom = _daily_squeeze(F)
    act = np.zeros(F.ND, bool); on = False; dd = 0; cnt = 0
    for t in range(1, F.ND):
        if sq[t - 1] and not sq[t] and np.isfinite(mom[t]) and mom[t] != 0:
            on = True; dd = np.sign(mom[t]); cnt = 0
        elif on:
            weak = (dd > 0 and mom[t] < mom[t - 1]) or (dd < 0 and mom[t] > mom[t - 1])
            cnt = cnt + 1 if weak else 0
            if cnt >= 2:
                on = False
        act[t] = on
    i = 15
    while i < F.ND:
        a = i - 1
        if act[a] or not np.isfinite(atr[a]):
            i += 1; continue
        side = 1 if (m[a] > m[a - 1] and F.dC[a] > m[a]) else (-1 if (m[a] < m[a - 1] and F.dC[a] < m[a]) else 0)
        if side == 0:
            i += 1; continue
        hit = F.limit_hit(i, m[a], side, 0, 389)
        if hit is None:
            i += 1; continue
        j, e = hit
        stop = m[a] - side * 1.5 * atr[a]; tgt = e + side * atr[a]
        px, dx = run_days(F, i, side, j, e, stop, tgt)
        if px is None:
            break
        _rec(out, name, i, F.bp(side, e, px), j_in=j, e=e, x=px, dx=dx)
        i = dx + 1


def carter13(F, kit, out):
    """Intraday squeeze on 24-hour ES 5-minute bars: BB(20, 2) inside KC(20 SMA, 1.5 x SMA20 TR) [inferred TradeStation
    defaults], release bar -> sign of 12-bar momentum (C - C[12]) [inferred]. Stop 2 ES; exit at the bar close of the first
    weakening momentum bar or if the very next bar re-compresses; flat 15:58."""
    name = "CARTER-13 squeeze intraday 5m ES"
    b = kit.kbars(5); c = pd.Series(b["c"]); h, l = b["h"], b["l"]
    pc = c.shift(1).values
    tr = np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)])
    sd = c.rolling(20).std(ddof=0).values; atr = pd.Series(tr).rolling(20).mean().values
    with np.errstate(invalid="ignore"):
        sq = (2 * sd < 1.5 * atr) & np.isfinite(sd) & np.isfinite(atr)
    mom = (c - c.shift(12)).values
    _es_engine(F, b, out, name, lambda bb, pos: _sq_logic(bb, pos, sq, mom), stop_frac=2 * ES1)


def _sq_logic(bb, pos, sq, mom):
    """returns (exit_now, new_side)"""
    ex = False
    if pos is not None:
        s = pos["side"]
        if bb == pos["bar"] + 1 and sq[bb]:
            ex = True
        elif (s > 0 and mom[bb] < mom[bb - 1]) or (s < 0 and mom[bb] > mom[bb - 1]):
            ex = True
    new = 0
    if sq[bb - 1] and not sq[bb] and np.isfinite(mom[bb]) and mom[bb] != 0:
        new = int(np.sign(mom[bb]))
    return ex, new


def _es_engine(F, b, out, name, logic, stop_frac=None, t1_frac=None, sar=False, j_time=J_FLAT):
    """Generic ES-bar signal engine with SPY execution. logic(bar, pos) -> (exit_now, new_side). One position at a time;
    a new signal while flat (or, with sar, an opposite signal while in a position) opens at the SPY close of the bar's minute.
    Stop / T1 (half) are fractions of the SPY entry, checked on SPY minutes."""
    bi, bj = b["i"], b["j"]; pos = None
    for bb in range(30, len(bi)):
        i, j = int(bi[bb]), int(bj[bb])
        if pos is not None:
            if i != pos["i"] or j > j_time:
                r = _advance(F, pos, j_time)
                _close(F, out, name, pos, F.C[pos["i"], j_time] if r is None else None, r, j_time if r is None else pos["j"]); pos = None
            else:
                r = _advance(F, pos, j)
                if r is not None:
                    _close(F, out, name, pos, None, r, pos["j"]); pos = None
        ex, new = logic(bb, pos)
        if pos is not None and (ex or (sar and new != 0 and new != pos["side"])):
            _close(F, out, name, pos, F.C[i, j], None, j); pos = None
        if pos is None and new != 0 and i >= 0 and 0 <= j <= J_LAST_ENTRY and F.es_night_ok[i]:
            e = F.C[i, j]
            pos = dict(side=new, i=i, j=j, j_in=j, e=e, bar=bb, acc=0.0, size=1.0,
                       stop=None if stop_frac is None else e * (1 - new * stop_frac),
                       t1=None if t1_frac is None else e * (1 + new * t1_frac))


def _advance(F, pos, j_to):
    """advance SPY minutes pos['j']+1 .. j_to: stop (whole remaining size) then T1 (half). Returns closed pnl or None."""
    i, s, e = pos["i"], pos["side"], pos["e"]
    for j in range(pos["j"] + 1, j_to + 1):
        o, h, l = F.O[i, j], F.H[i, j], F.L[i, j]
        if _hit_stop(s, h, l, pos["stop"]):
            pos["j"] = j; pos["x"] = _fill_stop(s, o, pos["stop"]); pos["why"] = "stop"
            return pos["acc"] + pos["size"] * F.bp(s, e, pos["x"])
        if _hit_tgt(s, h, l, pos["t1"]):
            pos["acc"] += 0.5 * F.bp(s, e, _fill_tgt(s, o, pos["t1"])); pos["size"] = 0.5; pos["t1"] = None
        if _hit_tgt(s, h, l, pos.get("tgt")):
            pos["j"] = j; pos["x"] = _fill_tgt(s, o, pos["tgt"]); pos["why"] = "target"
            return pos["acc"] + pos["size"] * F.bp(s, e, pos["x"])
    pos["j"] = max(pos["j"], j_to)
    return None


def _close(F, out, name, pos, px, r, jx):
    if r is None:
        r = pos["acc"] + pos["size"] * F.bp(pos["side"], pos["e"], px); pos["x"] = px; pos.setdefault("why", "signal/time")
    _rec(out, name, pos["i"], r, j_in=pos["j_in"], e=pos["e"], side=pos["side"], jx=jx, x=pos.get("x"), why=pos.get("why"))


def carter14(F, out):
    """Daily squeeze on SPY regular-session daily bars: release bar -> sign of 12-day momentum; enter next open; stop 15 ES pts;
    exit at the next open after the first weakening momentum bar."""
    name = "CARTER-14 squeeze daily swing"
    sq, mom = _daily_squeeze(F); t = 21
    while t < F.ND - 2:
        if not (sq[t - 1] and not sq[t] and np.isfinite(mom[t]) and mom[t] != 0):
            t += 1; continue
        side = int(np.sign(mom[t])); en = t + 1; e = F.dO[en]; stop = e * (1 - side * 15 * ES1); x = None; k = en
        while k < F.ND - 1:
            f = daily_stop_fill(F, k, side, stop, entry_day_open=(k == en))
            if f is not None:
                x = f; break
            if (side > 0 and mom[k] < mom[k - 1]) or (side < 0 and mom[k] > mom[k - 1]):
                k += 1; x = F.dO[k]; break
            k += 1
        if x is None:
            break
        _rec(out, name, en, F.bp(side, e, x), e=e, x=x, dx=k)
        t = k


def _scalper_signals(c, h, l):
    """Carter scalper alert sequence: 3 higher (lower) closes, reversing signals only, consolidation filter (a short needs a break
    below the bar-1 low of the latest 3-higher-close sequence, and vice versa). Bar 1 = first bar of the three closes [inferred].
    The filter reference is updated by every same-direction sequence, acted on or not [inferred: with a reference frozen at the
    last acted-on signal the state locks after the first signal - 1 daily signal pair in 10 years]. Returns
    (signal array, painted stop level array)."""
    n = len(c); sig = np.zeros(n, int); lvl = np.full(n, np.nan); dirn = 0; pl = ph = np.nan
    for t in range(3, n):
        up = c[t] > c[t - 1] > c[t - 2] > c[t - 3]; dn = c[t] < c[t - 1] < c[t - 2] < c[t - 3]
        if up:
            if dirn != 1 and (dirn != -1 or max(h[t - 2], h[t - 1], h[t]) > ph):
                dirn = 1; sig[t] = 1; lvl[t] = l[t - 2]
            pl = l[t - 2]
        elif dn:
            if dirn != -1 and (dirn != 1 or min(l[t - 2], l[t - 1], l[t]) < pl):
                dirn = -1; sig[t] = -1; lvl[t] = h[t - 2]
            ph = h[t - 2]
    return sig, lvl


def carter15_5m(F, kit, out):
    name = "CARTER-15 scalper alert 5m ES (SAR)"
    b = kit.kbars(5); sig, _ = _scalper_signals(b["c"], b["h"], b["l"])
    _es_engine(F, b, out, name, lambda bb, pos: (False, int(sig[bb])), sar=True)


def carter15_daily(F, out):
    """Daily scalper alert on SPY daily bars: enter at the signal close, hard stop at bar 1's low / high, exit and reverse at the
    close of an opposing signal."""
    name = "CARTER-15 scalper alert daily"
    sig, lvl = _scalper_signals(F.dC, F.dH, F.dL); pos = None
    for k in range(3, F.ND):
        if pos is not None:
            f = daily_stop_fill(F, k, pos["side"], pos["stop"])
            if f is not None:
                _rec(out, name, pos["i"], F.bp(pos["side"], pos["e"], f), e=pos["e"], x=f, dx=k, why="stop"); pos = None
        if sig[k] != 0:
            if pos is not None and pos["side"] != sig[k]:
                _rec(out, name, pos["i"], F.bp(pos["side"], pos["e"], F.dC[k]), e=pos["e"], x=F.dC[k], dx=k, why="reverse"); pos = None
            if pos is None:
                pos = dict(side=int(sig[k]), i=k, e=F.dC[k], stop=lvl[k])


def carter16(F, kit, out):
    """Brick play, Carter's method: three-line-break lines on 24-hour ES 5-minute closes [inferred brick = three-line break];
    long when a close breaks above the top of the 3rd down brick back (short mirrored), entered at that bar close; stop 20 YM =
    2 ES; half off at +15 YM = 1.5 ES; rest until the opposing brick reversal; flat 15:58."""
    name = "CARTER-16 brick reversal 5m ES"
    b = kit.kbars(5); c = b["c"]; n = len(c); sig = np.zeros(n, int)
    lines = []; trend = 0; ref = c[0]
    for t in range(1, n):
        x = c[t]
        if not lines:
            if x > ref: lines.append((ref, x)); trend = 1
            elif x < ref: lines.append((x, ref)); trend = -1
            continue
        lo, hi = lines[-1]
        if trend == 1:
            if x > hi:
                lines.append((hi, x))
            elif x < min(q[0] for q in lines[-3:]):
                lines.append((x, lo)); trend = -1; sig[t] = -1
        else:
            if x < lo:
                lines.append((x, lo))
            elif x > max(q[1] for q in lines[-3:]):
                lines.append((hi, x)); trend = 1; sig[t] = 1
        if len(lines) > 3:
            lines = lines[-3:]
    _es_engine(F, b, out, name, lambda bb, pos: (False, int(sig[bb])), stop_frac=2 * ES1, t1_frac=1.5 * ES1, sar=True)


def carter17(F, kit, out):
    """Ping-pong on 24-hour ES 2-minute bars: SMA200 / SMA500 channel. Momentum: prior close outside both, bar closes inside ->
    trade toward the far SMA. Fade: prior close inside, bar touches a boundary SMA and closes back inside -> trade toward the
    other SMA. Stop 1 % of price; target: SPY touches the opposite SMA (ES level x SPY/ES ratio, updated each 2-minute bar);
    trail to the entry SMA only if the SMAs are > 1 % apart and the trade is +1 %; time exit 16:00 [extract inferred]."""
    b = kit.kbars(2); c = pd.Series(b["c"])
    s2 = c.rolling(200).mean().values; s5 = c.rolling(500).mean().values; c = b["c"]; h, l = b["h"], b["l"]
    lo = np.minimum(s2, s5); hi = np.maximum(s2, s5)
    for kind in ("momentum", "fade"):
        name = f"CARTER-17 ping-pong {kind} 2m ES"
        bi, bj = b["i"], b["j"]; pos = None
        for bb in range(501, len(c)):
            i, j = int(bi[bb]), int(bj[bb])
            if pos is not None:
                if i != pos["i"] or j > 389:
                    r = _advance(F, pos, 389)
                    _close(F, out, name, pos, F.C[pos["i"], 389] if r is None else None, r, 389 if r is None else pos["j"]); pos = None
                else:
                    r = _advance(F, pos, j)
                    if r is not None:
                        _close(F, out, name, pos, None, r, pos["j"]); pos = None
                    else:
                        rr = kit.rr[i]; s = pos["side"]
                        pos["tgt"] = (hi[bb] if s > 0 else lo[bb]) * rr
                        if pos["wide"] and (F.H[i, pos["j_in"] + 1:j + 1].max() >= pos["e"] * 1.01 if s > 0 else F.L[i, pos["j_in"] + 1:j + 1].min() <= pos["e"] * 0.99):
                            pos["stop"] = (lo[bb] if s > 0 else hi[bb]) * rr
            if pos is not None or not (i >= 0 and 0 <= j <= J_LAST_ENTRY and F.es_night_ok[i]) or not np.isfinite(kit.rr[i]):
                continue
            inside = lo[bb] < c[bb] < hi[bb]; side = 0
            if kind == "momentum" and inside:
                if c[bb - 1] < lo[bb - 1]: side = 1
                elif c[bb - 1] > hi[bb - 1]: side = -1
            elif kind == "fade" and inside and lo[bb - 1] < c[bb - 1] < hi[bb - 1]:
                if l[bb] <= lo[bb]: side = 1
                elif h[bb] >= hi[bb]: side = -1
            if side:
                e = F.C[i, j]
                pos = dict(side=side, i=i, j=j, j_in=j, e=e, bar=bb, acc=0.0, size=1.0, stop=e * (1 - side * 0.01), t1=None,
                           tgt=(hi[bb] if side > 0 else lo[bb]) * kit.rr[i], wide=(hi[bb] - lo[bb]) / c[bb] > 0.01)


def carter18(F, out):
    """3:52 play on SPY: price at 15:52 at least 1 ES pt from the 15:30 price -> fade at the 15:52 open, stop 2 ES, exit 16:00."""
    name = "CARTER-18 3:52 play"
    for i in range(F.ND):
        p30 = F.C[i, 359]; p52 = F.C[i, 381]; d = p52 - p30
        if abs(d) < ES1 * p30:
            continue
        side = -1 if d > 0 else 1; e = F.O[i, 382]
        px, jx, why = run_min(F, i, side, 381, e, e * (1 - side * 2 * ES1), None, 389)
        _rec(out, name, i, F.bp(side, e, px), j_in=382, e=e, jx=jx, x=px, why=why)


def carter20(F, out):
    """HOLP / LOHP on SPY daily bars: after a new 20-day low (high), track the low (high) bar of the move; a close above its high
    (below its low) enters at that close. Initial stop = the extreme of that bar (intrabar [inferred]) for days 1-2; from day 3
    a close below the lowest low (above the highest high) of the prior two bars exits at that close."""
    name = "CARTER-20 HOLP/LOHP daily"
    lb = hb = None; pos = None
    for t in range(20, F.ND):
        if pos is not None:
            s = pos["side"]; age = t - pos["i"]; x = None
            if age <= 2:
                x = daily_stop_fill(F, t, s, pos["stop"])
            else:
                tl = min(F.dL[t - 1], F.dL[t - 2]) if s > 0 else max(F.dH[t - 1], F.dH[t - 2])
                if (s > 0 and F.dC[t] < tl) or (s < 0 and F.dC[t] > tl):
                    x = F.dC[t]
            if x is not None:
                _rec(out, name, pos["i"], F.bp(s, pos["e"], x), e=pos["e"], x=x, dx=t); pos = None
        if F.dL[t] <= F.dL[t - 19:t + 1].min() and (lb is None or F.dL[t] < F.dL[lb]):
            lb = t
        if F.dH[t] >= F.dH[t - 19:t + 1].max() and (hb is None or F.dH[t] > F.dH[hb]):
            hb = t
        if lb is not None and t > lb and F.dC[t] > F.dH[lb]:
            if pos is None:
                pos = dict(side=1, i=t, e=F.dC[t], stop=F.dL[lb])
            lb = None
        if hb is not None and t > hb and F.dC[t] < F.dL[hb]:
            if pos is None:
                pos = dict(side=-1, i=t, e=F.dC[t], stop=F.dH[hb])
            hb = None


def carter25(F, out):
    """Propulsion, stock-index daily rules on SPY daily bars: 8-EMA above 21-EMA and prior close above the 8-EMA -> buy limit at
    the 8-EMA; stop = wider of 0.50 % or the 21-EMA; target +1.00 %; after +0.50 % (watermark) the stop trails at the 21-EMA,
    updated at each close; no time exit. Shorts mirrored."""
    name = "CARTER-25 propulsion 8/21 EMA daily"
    e8 = F.ema(F.dC, 8); e21 = F.ema(F.dC, 21); i = 22
    while i < F.ND:
        a = i - 1
        side = 1 if (e8[a] > e21[a] and F.dC[a] > e8[a]) else (-1 if (e8[a] < e21[a] and F.dC[a] < e8[a]) else 0)
        if side == 0:
            i += 1; continue
        hit = F.limit_hit(i, e8[a], side, 0, 389)
        if hit is None:
            i += 1; continue
        j, e = hit
        stop = min(e * 0.995, e21[a]) if side > 0 else max(e * 1.005, e21[a])
        wm = e * (1 + side * 0.005)

        def eod(d, st, best, wm=wm, side=side):
            return e21[d] if (best >= wm if side > 0 else best <= wm) else st
        px, dx = run_days(F, i, side, j, e, stop, e * (1 + side * 0.01), eod=eod)
        if px is None:
            break
        _rec(out, name, i, F.bp(side, e, px), j_in=j, e=e, x=px, dx=dx)
        i = dx + 1


# ------------------------------------------------------------------ RASCHKE (Trading Sardines) setups
def _adx(F, n=14):
    pH = np.r_[F.dH[0], F.dH[:-1]]; pL = np.r_[F.dL[0], F.dL[:-1]]
    up = F.dH - pH; dn = pL - F.dL
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    atr = F.wilder(F.true_range(), n)
    with np.errstate(invalid="ignore", divide="ignore"):
        pdi = 100 * F.wilder(pdm, n) / atr; mdi = 100 * F.wilder(mdm, n) / atr
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    return F.wilder(np.nan_to_num(dx), n)


def raschke01(F, out):
    """3/10 oscillator (SMA3 - SMA10 of closes) divergence: two successive swing lows (2-bar fractal [inferred]) 8-12 bars apart,
    second lower in price and higher in the oscillator -> long at the next open after the swing is confirmed; exit at the close
    3 days after entry [inferred 3 of '3-4']; ADX(14) >= 20 [inferred 'not low']; no stop. Shorts mirrored."""
    name = "RASCHKE-TS-01 3/10 divergence 8-12 bars"
    osc = F.sma(F.dC, 3) - F.sma(F.dC, 10); adx = _adx(F); H, L = F.dH, F.dL
    lows = []; highs = []; busy = -1
    for t in range(14, F.ND - 5):
        k = t - 2                      # candidate swing bar, confirmed at the close of t
        sig = 0
        if L[k] < min(L[k - 1], L[k - 2]) and L[k] <= min(L[k + 1], L[k + 2]):
            if lows and 8 <= k - lows[-1] <= 12 and L[k] < L[lows[-1]] and osc[k] > osc[lows[-1]]:
                sig = 1
            lows.append(k)
        if H[k] > max(H[k - 1], H[k - 2]) and H[k] >= max(H[k + 1], H[k + 2]):
            if highs and 8 <= k - highs[-1] <= 12 and H[k] > H[highs[-1]] and osc[k] < osc[highs[-1]]:
                sig = -1 if sig == 0 else 0
            highs.append(k)
        if sig and adx[t] >= 20 and t + 1 > busy:
            en = t + 1; e = F.dO[en]; x = F.dC[en + 3]
            _rec(out, name, en, F.bp(sig, e, x), e=e, x=x, dx=en + 3); busy = en + 3


def raschke08(F, out):
    """Burning Dog: gap > 4 SP pts -> fade at the open, target a 4-point retracement from the open, exit 12:00; no stop."""
    name = "RASCHKE-TS-08 Burning Dog gap fade"
    for i in range(1, F.ND):
        pc = F.dC[i - 1]; o = F.O[i, 0]; g = o - pc
        if abs(g) <= 4 * SP1 * pc:
            continue
        side = -1 if g > 0 else 1
        px, jx, why = run_min(F, i, side, -1, o, None, o * (1 + side * 4 * SP1), 149)
        _rec(out, name, i, F.bp(side, o, px), j_in=0, e=o, jx=jx, x=px, why=why)


def raschke09(F, out):
    """Gap > 4 SP pts not retraced 4 points from the open by 12:00 -> go with the gap at 12:00, exit 16:00; no stop."""
    name = "RASCHKE-TS-09 unfilled gap noon continuation"
    for i in range(1, F.ND):
        pc = F.dC[i - 1]; o = F.O[i, 0]; g = o - pc
        if abs(g) <= 4 * SP1 * pc:
            continue
        s = 1 if g > 0 else -1
        if (s > 0 and F.L[i, :150].min() <= o * (1 - 4 * SP1)) or (s < 0 and F.H[i, :150].max() >= o * (1 + 4 * SP1)):
            continue
        e = F.C[i, 149]; x = F.C[i, 389]
        _rec(out, name, i, F.bp(s, e, x), j_in=149, e=e, jx=389, x=x)


def _bar_breakout(F, i, j_ref0, j_ref1, j0, j1):
    """first break of the reference bar's high + $0.01 / low - $0.01 in minutes j0..j1 (one and done; both in one minute: none)."""
    hi = F.H[i, j_ref0:j_ref1 + 1].max() + 0.01; lo = F.L[i, j_ref0:j_ref1 + 1].min() - 0.01
    a = F.first_hit(i, hi, 1, j0, j1); b = F.first_hit(i, lo, -1, j0, j1)
    if a is None and b is None:
        return None
    if a is not None and b is not None:
        if a[0] == b[0]:
            return None
        return (1,) + a if a[0] < b[0] else (-1,) + b
    return (1,) + a if a is not None else (-1,) + b


def raschke10(F, out):
    """First 15-minute bar (09:30-09:45) breakout: (a) breakout during the next 15-minute bar, exit 10:00; (b) breakout any time
    after 09:45, exit 1 hour after entry (or 16:00). Entry stop $0.01 beyond the bar [inferred]; no stop loss."""
    na = "RASCHKE-TS-10a 15m opening bar breakout, exit 10:00"; nb = "RASCHKE-TS-10b 15m opening bar breakout, exit +1h"
    for i in range(F.ND):
        r = _bar_breakout(F, i, 0, 14, 15, 29)
        if r is not None:
            s, j, e = r; px, jx, _ = run_min(F, i, s, j, e, None, None, 29)
            _rec(out, na, i, F.bp(s, e, px), j_in=j, e=e, jx=jx, x=px)
        r = _bar_breakout(F, i, 0, 14, 15, 388)
        if r is not None:
            s, j, e = r; je = min(j + 60, 389); px, jx, _ = run_min(F, i, s, j, e, None, None, je)
            _rec(out, nb, i, F.bp(s, e, px), j_in=j, e=e, jx=jx, x=px)


def raschke11(F, out):
    """Break of the 14:45-15:00 15-minute bar after 15:00 -> exit market on close 16:00; no stop."""
    name = "RASCHKE-TS-11 pre-last-hour 15m breakout to MOC"
    for i in range(F.ND):
        r = _bar_breakout(F, i, 315, 329, 330, 388)
        if r is not None:
            s, j, e = r; px, jx, _ = run_min(F, i, s, j, e, None, None, 389)
            _rec(out, name, i, F.bp(s, e, px), j_in=j, e=e, jx=jx, x=px)


def raschke13(F, out):
    """Midday 5-minute Bollinger fade [all parameters inferred]: SPY 5-minute bars of the day, BB(20, 2); a bar closing outside the
    band between 11:30 and 14:00 -> fade at that close; exit at the first bar close back at / through the middle band, else 15:55."""
    name = "RASCHKE-TS-13 midday 5m Bollinger fade"
    for i in range(F.ND):
        b = F.bars(i, 5); c = pd.Series(b["c"]); m = c.rolling(20).mean().values; sd = c.rolling(20).std(ddof=0).values; c = b["c"]
        bb = 23
        while bb <= 53:
            side = -1 if c[bb] > m[bb] + 2 * sd[bb] else (1 if c[bb] < m[bb] - 2 * sd[bb] else 0)
            if side == 0:
                bb += 1; continue
            e = F.C[i, b["j"][bb]]; x = None; xb = None
            for q in range(bb + 1, 77):
                if (side < 0 and c[q] <= m[q]) or (side > 0 and c[q] >= m[q]):
                    x = c[q]; xb = q; break
            jx = int(b["j"][xb]) if xb is not None else 385
            if x is None:
                x = F.C[i, 385]
            _rec(out, name, i, F.bp(side, e, x), j_in=int(b["j"][bb]), e=e, jx=jx, x=x)
            if xb is None:
                break
            bb = xb + 1


def raschke14(F, out):
    """Early-morning MACD [all parameters inferred]: MACD(12, 26, 9) on SPY 5-minute bars (continuous across days); the first
    signal-line cross on a bar ending 09:35-11:00 -> trade in its direction at that close; exit at the opposite cross, else 15:55."""
    name = "RASCHKE-TS-14 morning 5m MACD cross"
    C5 = np.concatenate([F.C[i, 4::5][:78] for i in range(F.ND)])
    mc = F.ema(C5, 12) - F.ema(C5, 26); sg = F.ema(mc, 9); d = mc - sg
    for i in range(1, F.ND):
        base = i * 78
        for bb in range(0, 18):
            g = base + bb
            side = 1 if (d[g - 1] <= 0 < d[g]) else (-1 if (d[g - 1] >= 0 > d[g]) else 0)
            if side == 0:
                continue
            e = F.C[i, 5 * bb + 4]; x = None; jx = 385
            for q in range(bb + 1, 77):
                gq = base + q
                if (side > 0 and d[gq] < 0) or (side < 0 and d[gq] > 0):
                    jx = 5 * q + 4; x = F.C[i, jx]; break
            if x is None:
                x = F.C[i, 385]
            _rec(out, name, i, F.bp(side, e, x), j_in=5 * bb + 4, e=e, jx=jx, x=x)
            break


# ------------------------------------------------------------------ build
def build(F):
    out = {}
    carter01(F, out); carter11(F, out); carter12(F, out); carter14(F, out); carter15_daily(F, out); carter18(F, out)
    carter20(F, out); carter25(F, out)
    raschke01(F, out); raschke08(F, out); raschke09(F, out); raschke10(F, out); raschke11(F, out); raschke13(F, out); raschke14(F, out)
    kit = ESKit(F)
    P = Pivots(F, kit)
    carter03(F, P, out); carter04(F, P, out); carter05(F, P, out)
    carter13(F, kit, out); carter15_5m(F, kit, out); carter16(F, kit, out); carter17(F, kit, out)
    return out
