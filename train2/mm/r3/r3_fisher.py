"""Round 3, source group Fisher, The Logical Trader (FISHER-ACD-01 .. 33). PREREG_2026-11-26_specialist-book-r3_v1.md.
build(F) -> {"FISHER-ACD-xx name": [(i, pnl_bp), ...]}; F = r3_framework.Frame. Notes and every [inferred] choice: r3_fisher_NOTES.md.

Shared conversions (book era S&P 500 index level 1,200; Table A.5 S&P futures convention used for SPY):
  opening range OR = 15 minutes (j 0..14, 09:30-09:45);  A = 2.00 pts = 0.1667 % of today's open;  C = 1.50 pts = 0.125 % of today's open;
  1 tick = 0.25 pt = 0.0208 % of price (as round 2's TK = 0.0002);  10 handles (FISHER-ACD-31) = 0.833 %.
  Time confirmation "half the OR" = 7.5 min -> 8 consecutive 1-minute closes at / beyond the level, all after the OR [inferred: consecutive
  closes, 7.5 rounded up to whole minutes]; entry at the close of the 8th minute.
  "Failed" level (A or C): price comes within 1 tick of the level (or trades through it) without completing the confirmation, and the
  snap-back is the first minute close back on the near side of the level [inferred]; entry at that close.
  Time stop "not moved in the expected direction within N minutes": close N minutes after entry not beyond the entry price [inferred].
  "Exit if price trades below X" -> stop X - 1 tick; "stop at X" -> stop X.
"""
import numpy as np
import pandas as pd

IDX = 1200.0
A_PCT = 2.00 / IDX
C_PCT = 1.50 / IDX
TK = 0.25 / IDX
ORN = 15                       # opening range minutes
HOLD = 8                       # 7.5-minute confirmation in whole minutes
JE = 385                       # 15:55 exit bar
DEBUG = None                   # set to a list to record (name, i, side, entry, exit) for code checks


# ------------------------------------------------------------------ generic helpers
def conf(F, i, level, side, j0):
    """confirm bar (end of 8 consecutive closes at / beyond level, run starting >= j0) or None"""
    if j0 > 389 - HOLD + 1:
        return None
    m = (F.C[i, j0:] >= level) if side > 0 else (F.C[i, j0:] <= level)
    if m.sum() < HOLD:
        return None
    cs = np.convolve(m.astype(int), np.ones(HOLD, int), "valid")
    k = np.where(cs == HOLD)[0]
    return None if len(k) == 0 else j0 + int(k[0]) + HOLD - 1


def touch(F, i, level, side, j0, j1=389):
    """first minute in [j0, j1] that trades at / beyond level (side +1: H >= level; -1: L <= level)"""
    if j0 > j1:
        return None
    seg = F.H[i, j0:j1 + 1] >= level if side > 0 else F.L[i, j0:j1 + 1] <= level
    return j0 + int(np.argmax(seg)) if seg.any() else None


def close_back(F, i, level, side, j0, j1=389):
    """first minute in [j0, j1] whose close is back on the near side of level (side +1 = level above price: C < level)"""
    if j0 is None or j0 > j1:
        return None
    seg = F.C[i, j0:j1 + 1] < level if side > 0 else F.C[i, j0:j1 + 1] > level
    return j0 + int(np.argmax(seg)) if seg.any() else None


def sim(F, i, side, j_in, e, stop=None, target=None, tstop=None, j_end=JE, extra=None):
    """hold from the minute after j_in; stop / target intrabar (stop first, framework fill rules); time stop at close of j_in + tstop
    when not beyond entry; extra(j) -> True exits at C[i, j]; else C[i, j_end]. Returns exit price."""
    for j in range(j_in + 1, j_end + 1):
        if stop is not None and ((side > 0 and F.L[i, j] <= stop) or (side < 0 and F.H[i, j] >= stop)):
            return min(stop, F.O[i, j]) if side > 0 else max(stop, F.O[i, j])
        if target is not None and ((side > 0 and F.H[i, j] >= target) or (side < 0 and F.L[i, j] <= target)):
            return max(target, F.O[i, j]) if side > 0 else min(target, F.O[i, j])
        if tstop is not None and j == j_in + tstop and side * (F.C[i, j] - e) <= 0:
            return F.C[i, j]
        if extra is not None and extra(j):
            return F.C[i, j]
    return F.C[i, j_end]


def stop_day(F, k, side, stop, j0=0):
    """exit price if a protective stop (long side +1: sell stop at stop) fills on day k from minute j0, else None"""
    f = F.first_hit(k, stop, -side, j0, 389)
    return None if f is None else f[1]


def pivot(h, l, c):
    p = (h + l + c) / 3.0; d = abs(p - (h + l) / 2.0)
    return p - d, p + d


# ------------------------------------------------------------------ ACD day engine
def acd_day(F, i):
    o = F.dO[i]; tk = TK * o
    orh = F.H[i, :ORN].max(); orl = F.L[i, :ORN].min()
    D = dict(orh=orh, orl=orl, mid=(orh + orl) / 2, tk=tk, a_up=orh + A_PCT * o, a_dn=orl - A_PCT * o, c_up=orh + C_PCT * o, c_dn=orl - C_PCT * o)
    ju = conf(F, i, D["a_up"], 1, ORN); jd = conf(F, i, D["a_dn"], -1, ORN)
    if ju is not None and (jd is None or ju < jd):
        D["a"], D["ja"] = 1, ju
    elif jd is not None:
        D["a"], D["ja"] = -1, jd
    else:
        D["a"], D["ja"] = 0, None
    jlim = D["ja"] if D["ja"] is not None else 390        # failed A attempts only before the day's A (one A a session)
    # failed A-up: within 1 tick of A-up, then a close back below it, before any confirmed A
    t = touch(F, i, D["a_up"] - tk, 1, ORN); s = close_back(F, i, D["a_up"], 1, t)
    D["fa_up"] = s if (s is not None and s < jlim) else None
    t = touch(F, i, D["a_dn"] + tk, -1, ORN); s = close_back(F, i, D["a_dn"], -1, t)
    D["fa_dn"] = s if (s is not None and s < jlim) else None
    # C after A, failed C, Point D
    D["jc"] = D["fc"] = D["d_hit"] = None
    if D["a"] != 0:
        a, ja = D["a"], D["ja"]
        lev = D["c_dn"] if a > 0 else D["c_up"]
        jc = conf(F, i, lev, -a, ja + 1); D["jc"] = jc
        t = touch(F, i, lev + tk if a > 0 else lev - tk, -a, ja + 1); s = close_back(F, i, lev, -a, t)
        D["fc"] = s if (s is not None and (jc is None or s < jc)) else None
        if jc is not None:
            dl = orh + tk if a > 0 else orl - tk                   # Point D: 1 tick beyond the far OR edge
            D["d_hit"] = touch(F, i, dl, a, jc + 1)
    return D


def score_day(F, i, D):
    """daily Macro ACD score (FISHER-ACD-20), one consistent reading of Figs 4.1-4.26 [inferred where the figures conflict]"""
    c = F.dC[i]; above = c > D["orh"]; below = c < D["orl"]
    a = D["a"]
    if a != 0:
        beyond = above if a > 0 else below
        against = below if a > 0 else above
        if D["jc"] is not None:
            if D["d_hit"] is not None:
                return 0
            return -4 * a if against else 0
        if D["fc"] is not None:
            return 3 * a if not against else 0                    # good A + failed C closing in OR or beyond A side = +-3
        fopp = D["fa_dn"] if a > 0 else D["fa_up"]               # failed opposite A before this A
        if fopp is not None:
            return 3 * a if beyond else (1 * a if not against else 0)
        return 2 * a if beyond else 0
    fu, fd = D["fa_up"] is not None, D["fa_dn"] is not None
    if fu and fd:
        return 0
    if fd:
        return 1 if not below else 0
    if fu:
        return -1 if not above else 0
    return 0


# ------------------------------------------------------------------ build
def build(F):
    import r3_framework
    ND = F.ND; O, H, L, C = F.O, F.H, F.L, F.C; dO, dH, dL, dC = F.dO, F.dH, F.dL, F.dC
    T = {}

    def add(name, i, e, x, side):
        if e is not None and x is not None and np.isfinite(e) and np.isfinite(x):
            T.setdefault(name, []).append((int(i), float(F.bp(side, e, x))))
            if DEBUG is not None:
                DEBUG.append((name, int(i), side, float(e), float(x)))

    ACD = [acd_day(F, i) for i in range(ND)]
    # day i whose previous real session was an early close (removed from the data): prior-day levels and gaps are not those of the
    # real prior session, so setups built on them skip that day (data hygiene, not a rule choice)
    after_early = np.zeros(ND, bool)
    for i in range(1, ND):
        after_early[i] = any(F.days[i - 1] < d < F.days[i] for d in r3_framework.EARLY)
    PRl = np.full(ND, np.nan); PRh = np.full(ND, np.nan)
    for i in range(1, ND):
        if not after_early[i]:
            PRl[i], PRh[i] = pivot(dH[i - 1], dL[i - 1], dC[i - 1])

    def inside_run(i, lo, hi):
        """consecutive-closes-inside-[lo, hi] counter for each minute of day i"""
        ins = (C[i] >= lo) & (C[i] <= hi); out = np.zeros(390, int); n = 0
        for j in range(390):
            n = n + 1 if ins[j] else 0; out[j] = n
        return out

    N01 = "FISHER-ACD-01 Point A ORB (15m OR, A 0.167%, Point B stop)"
    N02 = "FISHER-ACD-02 Point C reversal (C 0.125%, Point D stop)"
    N03 = "FISHER-ACD-03 failed Point A rubber band"
    N04 = "FISHER-ACD-04 Point A pullback bounce"
    N05 = "FISHER-ACD-05 failed Point C fade"
    N06 = "FISHER-ACD-06 daily pivot range bounce"
    N07 = "FISHER-ACD-07 daily pivot range breakout"
    N08 = "FISHER-ACD-08 narrow pivot range + Point A"
    N09 = "FISHER-ACD-09 pivot on gap day retest fade"
    N10 = "FISHER-ACD-10 3-day rolling pivot breakout, RPR trail"
    N11 = "FISHER-ACD-11 plus/minus day 30 days back, OR aligned"
    N12 = "FISHER-ACD-12 half-year 2-week pivot breakout"
    N13 = "FISHER-ACD-13 good Point A through the pivot"
    N14 = "FISHER-ACD-14 failed Point A within the pivot"
    N15 = "FISHER-ACD-15 Point C through the pivot"
    N16 = "FISHER-ACD-16 late-day Point C pivot, overnight carry"
    N17 = "FISHER-ACD-17 pivot first-hour high/low"
    N20 = "FISHER-ACD-20 Macro ACD number line +-9 two days"
    N21 = "FISHER-ACD-21 PMA 14/30/50 slope alignment"
    N22 = "FISHER-ACD-22 moving average fake-out"
    N23 = "FISHER-ACD-23 island reversal + ACD signal, PMAs confused"
    N25 = "FISHER-ACD-25 ACD reversal trade"
    N27 = "FISHER-ACD-27 trend reversal trade (walk around the block)"
    N28a = "FISHER-ACD-28 MAH post-holiday, combined TRT form"
    N28b = "FISHER-ACD-28 MAH post-holiday, pure gap-into-prior-range"
    N29 = "FISHER-ACD-29 sushi roll 10-minute bars"
    N30w = "FISHER-ACD-30 outside reversal week"
    N30m = "FISHER-ACD-30 outside reversal month"
    N31 = "FISHER-ACD-31 market misses the overnight ES call"

    # ---------------- 01 Point A ORB; 08 narrow pivot range + Point A
    res01 = {}
    for i in range(ND):
        D = ACD[i]
        if D["a"] == 0 or D["ja"] >= JE:
            continue
        s, j = D["a"], D["ja"]; e = C[i, j]
        st = D["orl"] - D["tk"] if s > 0 else D["orh"] + D["tk"]
        x = sim(F, i, s, j, e, stop=st, tstop=ORN)                  # time stop 1x OR [extract: p.19 / p.33]
        res01[i] = (e, x, s); add(N01, i, e, x, s)
    for i in range(1, ND):
        pr_w = PRh[i] - PRl[i]; r_prev = dH[i - 1] - dL[i - 1]
        if i in res01 and r_prev > 0 and pr_w <= 0.06 * r_prev:       # [inferred] narrow = width <= 6% of prior range (book example 5.6%)
            e, x, s = res01[i]; add(N08, i, e, x, s)

    # ---------------- 02 Point C reversal
    for i in range(ND):
        D = ACD[i]
        if D["a"] == 0 or D["jc"] is None or D["jc"] >= JE:
            continue
        s = -D["a"]; j = D["jc"]; e = C[i, j]
        st = D["orh"] + D["tk"] if s < 0 else D["orl"] - D["tk"]      # Point D: 1 tick beyond the far OR edge
        add(N02, i, e, sim(F, i, s, j, e, stop=st, tstop=ORN), s)    # [inferred] time stop 1x OR (book: 1x-2x)

    # ---------------- 03 failed Point A rubber band
    for i in range(ND):
        D = ACD[i]
        ev = [(D["fa_up"], -1), (D["fa_dn"], 1)]
        ev = [(j, s) for j, s in ev if j is not None]
        if not ev:
            continue
        j, s = min(ev)
        if len(ev) == 2 and ev[0][0] == ev[1][0]:
            continue
        if j >= JE:
            continue
        e = C[i, j]; st = D["a_up"] if s < 0 else D["a_dn"]
        far = D["orl"] if s < 0 else D["orh"]; state = {"broke": False}

        def back_in(jj, s=s, far=far, state=state, i=i):
            if not state["broke"]:
                if (s < 0 and L[i, jj] < far) or (s > 0 and H[i, jj] > far):
                    state["broke"] = True
                return False
            return (C[i, jj] > far) if s < 0 else (C[i, jj] < far)    # [inferred] back into the OR = a close back inside
        add(N03, i, e, sim(F, i, s, j, e, stop=st, tstop=2 * ORN, extra=back_in), s)

    # ---------------- 04 Point A pullback bounce
    for i in range(ND):
        D = ACD[i]
        if D["a"] == 0:
            continue
        s, ja = D["a"], D["ja"]; alev = D["a_up"] if s > 0 else D["a_dn"]
        bstop = D["orl"] - D["tk"] if s > 0 else D["orh"] + D["tk"]
        jp = close_back(F, i, alev, s, ja + 1)                          # pullback: first close back through A
        if jp is None:
            continue
        ext = L[i, jp] if s > 0 else H[i, jp]; ref = H[i, jp] if s > 0 else L[i, jp]; ent = None
        for j in range(jp, JE):
            if (s > 0 and L[i, j] <= bstop) or (s < 0 and H[i, j] >= bstop):
                break                                                 # Point B violated: no trade
            if (s > 0 and L[i, j] < ext) or (s < 0 and H[i, j] > ext):
                ext = L[i, j] if s > 0 else H[i, j]; ref = H[i, j] if s > 0 else L[i, j]; continue
            if j > jp and ((s > 0 and C[i, j] > ref) or (s < 0 and C[i, j] < ref)):
                ent = j; break                                        # [inferred] bounce = close beyond the dip bar's high (low)
        if ent is None:
            continue
        e = C[i, ent]; add(N04, i, e, sim(F, i, s, ent, e, stop=bstop), s)

    # ---------------- 05 failed Point C fade
    for i in range(ND):
        D = ACD[i]
        if D["a"] == 0 or D["fc"] is None or D["fc"] >= JE:
            continue
        s = D["a"]; j = D["fc"]; e = C[i, j]; st = D["c_dn"] if s > 0 else D["c_up"]
        add(N05, i, e, sim(F, i, s, j, e, stop=st, tstop=ORN), s)    # time stop 1x OR (p.33)

    # ---------------- 06 pivot range bounce; 07 pivot range breakout
    for i in range(1, ND):
        lo, hi = PRl[i], PRh[i]; tk = TK * dO[i]; ins = inside_run(i, lo, hi)
        ext = lambda jj, ins=ins: ins[jj] > 3 * ORN                   # sits inside the PR longer than 3x OR -> exit
        cp = dC[i - 1]
        if cp > hi and dO[i] > hi:
            t = touch(F, i, hi, -1, 0, JE - 1)                         # [inferred] "near" = touch
            if t is not None:
                s_ = close_back(F, i, hi, -1, t, JE - 1)
                if s_ is not None and L[i, t:s_ + 1].min() > lo - tk:
                    e = C[i, s_]; add(N06, i, e, sim(F, i, 1, s_, e, stop=lo - tk, extra=ext), 1)
        elif cp < lo and dO[i] < lo:
            t = touch(F, i, lo, 1, 0, JE - 1)
            if t is not None:
                s_ = close_back(F, i, lo, 1, t, JE - 1)
                if s_ is not None and H[i, t:s_ + 1].max() < hi + tk:
                    e = C[i, s_]; add(N06, i, e, sim(F, i, -1, s_, e, stop=hi + tk, extra=ext), -1)
        seen = 0
        for j in range(JE):
            if j > 0 and ins[j - 1] > 3 * ORN:
                break                                                  # pivot invalidated for the day
            if j > 0 and seen == 1 and L[i, j] <= lo - tk:
                e = min(lo - tk, O[i, j]); add(N07, i, e, sim(F, i, -1, j, e, stop=hi + tk, extra=ext), -1); break
            if j > 0 and seen == -1 and H[i, j] >= hi + tk:
                e = max(hi + tk, O[i, j]); add(N07, i, e, sim(F, i, 1, j, e, stop=lo - tk, extra=ext), 1); break
            if C[i, j] > hi:
                seen = 1
            elif C[i, j] < lo:
                seen = -1

    # ---------------- 09 pivot on gap day, first retest within 20 days
    zones = []                                                         # (t, side_of_trade, lo, hi)
    for t in range(1, ND):
        if dO[t] < PRl[t] and dH[t] < PRl[t]:
            zones.append((t, -1, PRl[t], PRh[t]))
        elif dO[t] > PRh[t] and dL[t] > PRh[t]:
            zones.append((t, 1, PRl[t], PRh[t]))
    cand = {}
    for t, s, lo, hi in zones:
        for k in range(t + 1, min(t + 21, ND)):                        # [inferred] level active 20 trading days, dies at first touch
            if s < 0 and dH[k] >= lo:
                if dO[k] < lo:
                    f = F.limit_hit(k, lo, -1, 0, JE - 1)              # sell limit at the zone's near edge
                    if f is not None:
                        cand.setdefault(k, []).append((f[0], f[1], s, hi + TK * dO[k]))
                break
            if s > 0 and dL[k] <= hi:
                if dO[k] > hi:
                    f = F.limit_hit(k, hi, 1, 0, JE - 1)
                    if f is not None:
                        cand.setdefault(k, []).append((f[0], f[1], s, lo - TK * dO[k]))
                break
    for k, lst in cand.items():
        j, e, s, st = min(lst, key=lambda z: z[0])                     # one trade a day, first touch
        add(N09, k, e, sim(F, k, s, j, e, stop=st), s)

    # ---------------- 10 3-day rolling pivot range breakout with RPR trailing stop
    RL = np.full(ND, np.nan); RH = np.full(ND, np.nan)
    for i in range(3, ND):
        RL[i], RH[i] = pivot(dH[i - 3:i].max(), dL[i - 3:i].min(), dC[i - 1])

    def rpr_hold(i, j, s, e, stop_today):
        """hold from (i, j); today's stop, then the day's RPR far edge 1 tick beyond each later day; exit price"""
        x = stop_day(F, i, s, stop_today, j + 1) if j < 389 else None
        if x is not None:
            return x, i
        for k in range(i + 1, ND):
            st = RL[k] - TK * dO[k] if s > 0 else RH[k] + TK * dO[k]
            x = stop_day(F, k, s, st, 0)
            if x is not None:
                return x, k
        return dC[ND - 1], ND - 1

    i = 3
    while i < ND:
        tk = TK * dO[i]
        a = F.first_hit(i, RH[i] + tk, 1, 0, 389); b = F.first_hit(i, RL[i] - tk, -1, 0, 389)
        if a is None and b is None or (a is not None and b is not None and a[0] == b[0]):
            i += 1; continue
        s, (j, e) = (1, a) if (b is None or (a is not None and a[0] < b[0])) else (-1, b)
        x, kx = rpr_hold(i, j, s, e, RL[i] - tk if s > 0 else RH[i] + tk)
        add(N10, i, e, x, s)
        i = kx + 1                                                     # [inferred] flat until the next day, no reversal

    # ---------------- 11 plus / minus day 30 days back
    plus = np.zeros(ND, int)
    for k in range(1, ND):
        D = ACD[k]
        if D["orh"] < PRl[k] and dC[k] > PRh[k]:
            plus[k] = 1
        elif D["orl"] > PRh[k] and dC[k] < PRl[k]:
            plus[k] = -1
    for i in range(31, ND):
        D = ACD[i]
        if plus[i - 30] == 1 and D["orh"] < PRl[i]:
            s = 1
        elif plus[i - 30] == -1 and D["orl"] > PRh[i]:
            s = -1
        else:
            continue
        e = C[i, ORN - 1]; add(N11, i, e, C[i, JE], s)                  # [inferred] standalone: enter 09:45, no stop, exit 15:55

    # ---------------- 12 half-year 2-week pivot breakout (Table A.11 form: H_2w + A / L_2w - A)
    dts = pd.to_datetime(pd.Series(F.days)); ym = np.array([d[:7] for d in F.days])
    for y in range(2016, 2026):
        for m0, mlast in ((1, 6), (7, 12)):
            mk = np.where(ym == f"{y}-{m0:02d}")[0]
            if len(mk) == 0:
                continue
            d0 = dts[mk[0]]; fri = d0 - pd.Timedelta(days=d0.weekday()) + pd.Timedelta(days=11)
            win = [k for k in mk if dts[k] <= fri]                    # [inferred] first trading day .. Friday of the following week
            end_m = np.where(ym == f"{y}-{mlast:02d}")[0]
            last = end_m[-1] if len(end_m) else ND - 1                 # data end 2025-10-31 closes the 2025 H2 trade
            h2, l2, c2 = dH[win].max(), dL[win].min(), dC[win[-1]]
            plo, phi = pivot(h2, l2, c2); av = A_PCT * c2
            for k in range(win[-1] + 1, last + 1):
                tk = TK * dO[k]
                a = F.first_hit(k, h2 + av, 1, 0, 389); b = F.first_hit(k, l2 - av, -1, 0, 389)
                if a is None and b is None:
                    continue
                if a is not None and b is not None and a[0] == b[0]:
                    break
                s, (j, e) = (1, a) if (b is None or (a is not None and a[0] < b[0])) else (-1, b)
                st = plo - tk if s > 0 else phi + tk; x = None
                if j < 389:
                    x = stop_day(F, k, s, st, j + 1)
                kk = k
                while x is None and kk < last:
                    kk += 1; x = stop_day(F, kk, s, plo - TK * dO[kk] if s > 0 else phi + TK * dO[kk], 0)
                if x is None:
                    x = dC[last]
                add(N12, k, e, x, s); break                            # [inferred] one trade a half-year

    # ---------------- 13 good Point A through the pivot
    for i in range(1, ND):
        D = ACD[i]; lo, hi = PRl[i], PRh[i]
        if D["a"] == 0:
            continue
        s, ja, tk = D["a"], D["ja"], D["tk"]
        if (s > 0 and not hi > D["orh"]) or (s < 0 and not lo < D["orl"]):
            continue                                                   # [inferred] PR near / beyond A = part of the PR beyond the OR edge
        ins = inside_run(i, lo, hi); ext = lambda jj, ins=ins: ins[jj] > 3 * ORN
        if (s > 0 and C[i, ja] > hi) or (s < 0 and C[i, ja] < lo):
            j, e = ja, C[i, ja]
        else:
            f = F.first_hit(i, hi + tk if s > 0 else lo - tk, s, ja + 1, JE - 1)
            if f is None:
                continue
            j, e = f
        if j > 0 and ins[:j].max() > 3 * ORN:
            continue                                                   # stalled inside the PR > 45 min before entry
        add(N13, i, e, sim(F, i, s, j, e, stop=lo - tk if s > 0 else hi + tk, tstop=ORN, extra=ext), s)

    # ---------------- 14 failed Point A within the pivot
    for i in range(1, ND):
        D = ACD[i]; lo, hi = PRl[i], PRh[i]; ev = []
        if D["fa_up"] is not None and lo <= D["a_up"] <= hi:
            ev.append((D["fa_up"], -1))
        if D["fa_dn"] is not None and lo <= D["a_dn"] <= hi:
            ev.append((D["fa_dn"], 1))
        if not ev:
            continue
        j, s = min(ev)
        if j >= JE:
            continue
        e = C[i, j]; st = hi + D["tk"] if s < 0 else lo - D["tk"]
        add(N14, i, e, sim(F, i, s, j, e, stop=st, tstop=2 * ORN), s)  # [inferred] time stop 2x OR as FISHER-ACD-03

    # ---------------- 15 Point C through the pivot; 16 late-day version carried overnight
    for i in range(1, ND - 1):
        D = ACD[i]; lo, hi = PRl[i], PRh[i]
        if D["a"] == 0 or D["jc"] is None:
            continue
        s = -D["a"]; tk = D["tk"]; jc = D["jc"]
        if (s > 0 and not D["orh"] < lo) or (s < 0 and not D["orl"] > hi):
            continue
        if (s > 0 and C[i, jc] > hi) or (s < 0 and C[i, jc] < lo):
            j, e = jc, C[i, jc]
        else:
            f = F.first_hit(i, hi + tk if s > 0 else lo - tk, s, jc + 1, 388)
            if f is None:
                continue
            j, e = f
        st = lo - tk if s > 0 else hi + tk
        if j < JE:
            add(N15, i, e, sim(F, i, s, j, e, stop=st), s)
        if j >= 330:                                                   # [inferred] late = entry in the last hour (from 15:00)
            x = sim(F, i, s, j, e, stop=st, j_end=389)
            cl = dC[i]; clev = D["c_up"] if s > 0 else D["c_dn"]
            stopped = (s > 0 and L[i, j + 1:].min() <= st) or (s < 0 and H[i, j + 1:].max() >= st) if j < 389 else False
            if not stopped and ((s > 0 and cl > clev and cl > hi) or (s < 0 and cl < clev and cl < lo)):
                x = dO[i + 1]                                          # carry overnight, exit next open
            add(N16, i, e, x, s)

    # ---------------- 17 pivot first-hour high / low
    for i in range(1, ND):
        D = ACD[i]; lo, hi = PRl[i], PRh[i]
        if D["a"] == 0 or D["ja"] > 59:
            continue
        fh, fl, p = H[i, :60].max(), L[i, :60].min(), C[i, 59]
        if fh <= fl:
            continue
        s = D["a"]
        if s > 0 and lo <= fl <= hi and (fh - p) / (fh - fl) <= 0.15:
            add(N17, i, p, sim(F, i, 1, 59, p, stop=D["a_up"], tstop=2 * ORN), 1)
        elif s < 0 and lo <= fh <= hi and (p - fl) / (fh - fl) <= 0.15:
            add(N17, i, p, sim(F, i, -1, 59, p, stop=D["a_dn"], tstop=2 * ORN), -1)

    # ---------------- 20 Macro ACD 30-day number line
    sc = np.array([score_day(F, i, ACD[i]) for i in range(ND)])
    NL = pd.Series(sc).rolling(30).sum().values
    arm_l = arm_s = False; i = 30
    while i < ND - 1:
        if NL[i] <= 0:
            arm_l = True
        if NL[i] >= 0:
            arm_s = True
        s = 0
        if arm_l and NL[i - 1] >= 9 and NL[i] >= 9:
            s = 1; arm_l = False
        elif arm_s and NL[i - 1] <= -9 and NL[i] <= -9:
            s = -1; arm_s = False
        if s == 0:
            i += 1; continue
        e = dC[i]; x = None; k = i
        for k in range(i + 1, ND):
            if k - 1 >= i + 1 and s * NL[k - 1] <= 0 and s * NL[k] <= 0:
                x = dC[k]; break                                       # number line back through 0 two days
            if k == i + 3 and s * (dC[k] - e) <= 0:
                x = dC[k]; break                                       # [inferred] instant gratification: no gain by the 3rd close
        if x is None:
            x, k = dC[ND - 1], ND - 1
        add(N20, i, e, x, s)
        for kk in range(i + 1, k + 1):                                 # arming continues through the hold
            if NL[kk] <= 0:
                arm_l = True
            if NL[kk] >= 0:
                arm_s = True
        i = k + 1

    # ---------------- PMAs (21, 22, 23)
    Pp = (dH + dL + dC) / 3.0
    P14, P30, P50 = F.sma(Pp, 14), F.sma(Pp, 30), F.sma(Pp, 50)
    sl = np.vstack([np.r_[np.nan, np.diff(x)] for x in (P14, P30, P50)])
    up_all = np.all(sl > 0, axis=0); dn_all = np.all(sl < 0, axis=0)
    aligned = {1: up_all, -1: dn_all}

    # 21: enter at the close of the first day all three slopes agree, exit at the close of the first day they do not
    for s in (1, -1):
        al = aligned[s]; i = 51
        while i < ND - 1:
            if al[i] and not al[i - 1]:
                k = i + 1
                while k < ND - 1 and al[k]:
                    k += 1
                add(N21, i, dC[i], dC[k], s); i = k
            i += 1

    # 22: moving average fake-out
    for s in (1, -1):
        al = aligned[s]; seen = False; inpb = False; ext = np.nan; i = 51
        while i < ND - 1:
            if not al[i]:
                seen = inpb = False; i += 1; continue
            if not inpb:
                if (s > 0 and dC[i] > max(P14[i], P30[i], P50[i])) or (s < 0 and dC[i] < min(P14[i], P30[i], P50[i])):
                    seen = True
                elif seen and s * (dC[i] - P14[i]) < 0:                # [inferred] pullback = close back through PMA 14
                    if (s > 0 and dL[i] <= P30[i]) or (s < 0 and dH[i] >= P30[i]):
                        seen = False
                    else:
                        inpb = True; ext = dL[i] if s > 0 else dH[i]
                i += 1; continue
            if (s > 0 and dL[i] <= P30[i]) or (s < 0 and dH[i] >= P30[i]):
                seen = inpb = False; i += 1; continue                  # crossed PMA 30: cancelled
            ext = min(ext, dL[i]) if s > 0 else max(ext, dH[i])
            if s * (dC[i] - P14[i]) > 0:                               # [inferred] close back across PMA 14 = entry at the close
                e = dC[i]; st = ext - TK * e if s > 0 else ext + TK * e; x = None; k = i
                for k in range(i + 1, ND):
                    x = stop_day(F, k, s, st, 0)
                    if x is not None:
                        break
                    if not al[k]:
                        x = dC[k]; break                               # [inferred] exit when slope consensus breaks
                if x is None:
                    x, k = dC[ND - 1], ND - 1
                add(N22, i, e, x, s); seen = inpb = False; i = k + 1; continue
            i += 1

    # 23: island reversal (day 3 = today) + first ACD signal against the island, PMAs confused
    for i in range(52, ND):
        if up_all[i - 1] or dn_all[i - 1] or after_early[i] or after_early[i - 1]:
            continue                                                   # [inferred] confused/neutral = slopes do not all agree
        D = ACD[i]
        for s in (-1, 1):
            if s < 0 and not (dL[i - 1] > dH[i - 2] and dO[i] < dL[i - 1]):
                continue
            if s > 0 and not (dH[i - 1] < dL[i - 2] and dO[i] > dH[i - 1]):
                continue
            ev = []
            if s < 0:
                ev += [D["fa_up"]] + ([D["ja"]] if D["a"] == -1 else []) + ([D["jc"]] if D["a"] == 1 else [])
            else:
                ev += [D["fa_dn"]] + ([D["ja"]] if D["a"] == 1 else []) + ([D["jc"]] if D["a"] == -1 else [])
            ev = [j for j in ev if j is not None and j < JE]
            if not ev:
                continue
            j = min(ev)
            if s < 0 and not (H[i, :j + 1].max() < dL[i - 1] and L[i, :j + 1].min() <= dH[i - 2]):
                continue                                               # island intact and back into day 1's range by entry
            if s > 0 and not (L[i, :j + 1].min() > dH[i - 1] and H[i, :j + 1].max() >= dL[i - 2]):
                continue
            e = C[i, j]; st = dH[i - 1] if s < 0 else dL[i - 1]; tg = P14[i - 1]
            tg = tg if s * (tg - e) > 0 else None                       # [inferred] target = PMA 14 (mean reversion), exit 15:55
            add(N23, i, e, sim(F, i, s, j, e, stop=st, target=tg), s)

    # ---------------- 25 ACD reversal trade
    sig = [(i, ACD[i]["a"], ACD[i]["a_up"] if ACD[i]["a"] > 0 else ACD[i]["a_dn"]) for i in range(ND) if ACD[i]["a"] != 0]
    run_dir, run = 0, []
    busy_until = -1
    for n, (d, a, lev) in enumerate(sig):
        gap_ok = bool(run) and d - run[-1][0] - 1 <= 2                  # [inferred] at most 2 neutral days (no confirmed A) between
        if gap_ok and a == run_dir:
            run.append((d, a, lev)); continue
        if gap_ok and a == -run_dir and len(run) == 2 and ACD[run[1][0]]["jc"] is None and d > busy_until:
            p1, p2 = run[0][2], run[1][2]
            if (a > 0 and lev > max(p1, p2)) or (a < 0 and lev < min(p1, p2)):
                D = ACD[d]; e = C[d, D["ja"]]; x = None; kx = d
                if D["jc"] is not None:
                    x = C[d, D["jc"]]                                  # opposite Point C on entry day
                else:
                    for k in range(d + 1, ND):
                        if ACD[k]["a"] == -a:
                            x = C[k, ACD[k]["ja"]]; kx = k; break      # later day's opposite Point A
                    if x is None:
                        x, kx = dC[ND - 1], ND - 1
                add(N25, d, e, x, a); busy_until = kx
        run_dir, run = a, [(d, a, lev)]

    # ---------------- 27 trend reversal trade; 28 MAH
    def trt(i, s, j0=None):
        """s = trade side (-1 after a gap-up top). Returns (entry bar, entry, stop, target, attempt bar) or None. TRT sequence:
        confirmed A against the gap, a C attempt (new intraday extreme or within 1 tick of C) not confirmed, then the retracement."""
        D = ACD[i]
        if D["a"] != s:
            return None
        ja = D["ja"]; clev = D["c_up"] if s < 0 else D["c_dn"]; tk = D["tk"]; jc = D["jc"]
        att = None
        for j in range(ja + 1, JE):
            prior = H[i, :j].max() if s < 0 else L[i, :j].min()
            if (s < 0 and (H[i, j] > prior or H[i, j] >= clev - tk)) or (s > 0 and (L[i, j] < prior or L[i, j] <= clev + tk)):
                att = j; break
        if att is None:
            return None
        return att, clev, jc

    for i in range(64, ND):
        if after_early[i]:
            continue
        s = -1 if dO[i] > dH[i - 63:i].max() else (1 if dO[i] < dL[i - 63:i].min() else 0)   # [inferred] new 63-day (3-month) high / low
        if s == 0:
            continue
        r = trt(i, s)
        if r is None:
            continue
        att, clev, jc = r; D = ACD[i]
        f = F.first_hit(i, D["mid"], s, att + 1, JE - 1)                # retrace to the middle of the OR
        if f is None or (jc is not None and jc < f[0]):
            continue
        j, e = f
        tg = (L[i, :j + 1].min() - D["tk"]) if s < 0 else (H[i, :j + 1].max() + D["tk"])   # new intraday low / high
        add(N27, i, e, sim(F, i, s, j, e, stop=clev, target=tg, tstop=2 * ORN), s)

    early = set(r3_framework.EARLY); dset = set(F.days)
    for i in range(64, ND):
        d_prev, d_now = dts[i - 1], dts[i]
        skipped = [d_prev + pd.Timedelta(days=n) for n in range(1, (d_now - d_prev).days)]
        hol = [d for d in skipped if d.weekday() < 5 and d.strftime("%Y-%m-%d") not in early and d.strftime("%Y-%m-%d") not in dset]
        if not hol or after_early[i]:
            continue                                                   # first session after a market holiday
        if dO[i] > dH[i - 1] and dO[i] > dH[i - 63:i].max():
            s, lev = -1, dH[i - 1]
        elif dO[i] < dL[i - 1] and dO[i] < dL[i - 63:i].min():
            s, lev = 1, dL[i - 1]
        else:
            continue
        # pure: first trade back into the prior day's range; stop the session extreme so far [inferred]; RPR trail after day 1
        f = F.first_hit(i, lev, s, 0, JE - 1)
        if f is not None:
            j, e = f
            tk = TK * dO[i]; st = H[i, :j + 1].max() + tk if s < 0 else L[i, :j + 1].min() - tk
            x, _ = rpr_hold(i, j, s, e, st); add(N28b, i, e, x, s)
        r = trt(i, s)
        if r is not None:
            att, clev, jc = r
            f = F.first_hit(i, lev, s, att + 1, JE - 1)
            if f is not None and (jc is None or jc >= f[0]):
                j, e = f; x, _ = rpr_hold(i, j, s, e, clev); add(N28a, i, e, x, s)

    # ---------------- 29 sushi roll, 10-minute bars, rolling
    for i in range(ND):
        B = F.bars(i, 10)
        for t in range(9, 38):
            hp, lp = B["h"][t - 9:t - 4].max(), B["l"][t - 9:t - 4].min()
            a0, a1 = (t - 4) * 10, t * 10 + 9
            hu = touch(F, i, hp + 1e-9, 1, a0, a1); ld = touch(F, i, lp - 1e-9, -1, a0, a1)
            if hu is None or ld is None or hu == ld:
                continue
            cl = B["c"][t]
            if hu < ld and cl < lp:
                s = -1; st = H[i, a0:a1 + 1].max()
            elif ld < hu and cl > hp:
                s = 1; st = L[i, a0:a1 + 1].min()
            else:
                continue
            add(N29, i, cl, sim(F, i, s, a1, cl, stop=st), s); break     # [inferred] first roll of the day; stop = window extreme

    # ---------------- 30 outside reversal week / month
    def outside(name, keys):
        grp = pd.Series(np.arange(ND)).groupby(keys).apply(list).tolist()
        grp.sort(key=lambda z: z[0])
        sigs = []
        for g1, g2 in zip(grp[:-1], grp[1:]):
            h1, l1 = dH[g1].max(), dL[g1].min(); h2, l2 = dH[g2].max(), dL[g2].min(); k = g2[-1]; c2 = dC[k]
            if not (h2 > h1 and l2 < l1):
                continue
            ku = next(d for d in g2 if dH[d] > h1); kd = next(d for d in g2 if dL[d] < l1)
            if ku == kd:                                               # same day: minute order
                ju = touch(F, ku, h1 + 1e-9, 1, 0); jd = touch(F, kd, l1 - 1e-9, -1, 0)
                if ju == jd:
                    continue
                up_first = ju < jd
            else:
                up_first = ku < kd
            if up_first and c2 < l1:
                sigs.append((k, -1, h2))
            elif not up_first and c2 > h1:
                sigs.append((k, 1, l2))
        for n, (k, s, st) in enumerate(sigs):
            if k >= ND - 1:
                continue
            opp = next((z[0] for z in sigs[n + 1:] if z[1] == -s), None)
            x = None
            for kk in range(k + 1, ND):
                x = stop_day(F, kk, s, st, 0)
                if x is not None:
                    break
                if opp is not None and kk == opp:
                    x = dC[kk]; break                                  # [inferred] exit at the opposite signal's close
            if x is None:
                x = dC[ND - 1]
            add(name, k, dC[k], x, s)
    iso = dts.dt.isocalendar()
    outside(N30w, (iso.year.astype(str) + "-" + iso.week.astype(str)).values)
    outside(N30m, ym)

    # ---------------- 31 market misses the overnight ES call
    for i in range(10, ND):
        if not F.es_night_ok[i] or after_early[i]:
            continue
        e915, e16 = F.es_close_at(i, 555), F.es_close_at(i - 1, 960)
        if not (np.isfinite(e915) and np.isfinite(e16)) or e16 <= 0:
            continue
        r_on = e915 / e16 - 1; call = dC[i - 1] * (1 + r_on); g = dO[i] / dC[i - 1] - 1; tk = TK * dO[i]
        if r_on >= 10 / IDX and call > dH[i - 9:i].max() and g <= 0.6 * r_on:          # [inferred] miss = >= 40% shortfall
            f = F.first_hit(i, dO[i] - tk, -1, 0, ORN - 1)                             # [inferred] "immediately" = in the OR
            if f is not None:
                j, e = f; add(N31, i, e, sim(F, i, -1, j, e, stop=call, target=dC[i - 1]), -1)
        elif r_on <= -10 / IDX and call < dL[i - 9:i].min() and g >= 0.6 * r_on:
            f = F.first_hit(i, dO[i] + tk, 1, 0, ORN - 1)
            if f is not None:
                j, e = f; add(N31, i, e, sim(F, i, 1, j, e, stop=call, target=dC[i - 1]), 1)
    return T
