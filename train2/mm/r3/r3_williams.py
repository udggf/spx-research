"""Round 3 (PREREG_2026-11-26_specialist-book-r3_v1.md), group WILLIAMS: Larry Williams, Long-Term Secrets to Short-Term Trading (1999).
Setups from SETUPS_EXTRACT_2026-11-26.md (WILLIAMS-01 .. WILLIAMS-29). build(F) -> {name: [(i, pnl_bp), ...]}, uses r3_framework only.

Conventions here (see r3_williams_NOTES.md):
  * Dollar stops: the book's own point value, $250 a point (printouts' "P. Value $2.500"; big S&P contract cut to $250 in Nov 1997),
    index level 1,000: $X stop = X / 250 points = X / 250,000 of price, applied as a fraction of the entry price ($1,500 = 0.60%,
    $1,750 = 0.70%, $2,000 = 0.80%, $2,500 = 1.00%, $3,000 = 1.20%, $3,250 = 1.30%, $3,500 = 1.40%). Coordinator's correction of the
    brief (was $500 a point), made before any scoring.
  * Multi-day setups hold one position at a time (a new signal is ignored while a trade of the same setup is open) [inferred: the
    book's single-contract system printouts]; trades are booked on their entry day.
  * MOO = O[i, 0] (stop checked from bar 0); MOC = C[i, 389]; stop entries fill by F.first_hit (level or gapped open);
    "first profitable open" (bailout) = the first dO[k], k > entry day, beyond the entry price; a stop gapped through at an open fills there.
"""
import numpy as np


def usd(x):
    """S&P dollar amount -> fraction of price ($250 a point, index 1,000)."""
    return x / 250.0 / 1000.0


# ---------------------------------------------------------------- engines
def _pick(F, k, ev):
    """earliest event; same minute -> the level nearer that minute's open (touched first)."""
    jmin = min(e[0] for e in ev)
    ev = [e for e in ev if e[0] == jmin]
    if len(ev) > 1:
        o = F.O[k, jmin]; ev.sort(key=lambda e: abs(e[2] - o))
    return ev[0]


def sim(F, orders, stop=None, bail=False, hold=None, no_stop_day0=False, reverse=False, log=None):
    """Day-by-day single-position simulator.
    orders: {day k: [(side, kind, level, oid), ...]}, kind 'open' (MOO), 'stop' (stop entry resting all of day k), 'close' (MOC).
    An order id fills once (multi-day windows). stop: fraction of entry; bail: exit on the first profitable open after the entry day;
    hold: exit at the close of entry day + hold; no_stop_day0: protective stop inactive on the entry day; reverse: an opposite-side stop
    entry order of the day exits and reverses."""
    tr = []; filled = set(); pos = None

    def book(p, k, j, x, why):
        tr.append((p[2], F.bp(p[0], p[1], x)))
        if log is not None:
            log.append((p[2], p[3], p[0], p[1], k, j, x, why))

    for k in range(F.ND):
        ords = orders.get(k, [])
        j0 = 0
        if pos is not None and bail and k > pos[2] and pos[0] * (F.O[k, 0] - pos[1]) > 0:
            book(pos, k, 0, F.O[k, 0], "bail"); pos = None
        if pos is None:
            for o in ords:
                if o[1] == "open" and o[3] not in filled:
                    pos = (o[0], F.O[k, 0], k, -1); filled.add(o[3]); break
        while True:
            ev = []
            if pos is not None:
                jst = max(j0, pos[3] + 1) if k == pos[2] else j0
                if stop is not None and not (no_stop_day0 and k == pos[2]):
                    h = F.first_hit(k, pos[1] * (1 - pos[0] * stop), -pos[0], jst)
                    if h:
                        ev.append((h[0], "stop", h[1], None))
                if reverse:
                    for o in ords:
                        if o[1] == "stop" and o[0] == -pos[0] and o[3] not in filled:
                            h = F.first_hit(k, o[2], o[0], jst)
                            if h:
                                ev.append((h[0], "rev", h[1], o))
            else:
                for o in ords:
                    if o[1] == "stop" and o[3] not in filled:
                        h = F.first_hit(k, o[2], o[0], j0)
                        if h:
                            ev.append((h[0], "entry", h[1], o))
            if not ev:
                break
            j, kind, px, o = _pick(F, k, ev)
            if kind == "stop":
                book(pos, k, j, px, "stop"); pos = None
            elif kind == "rev":
                book(pos, k, j, px, "rev"); pos = (o[0], px, k, j); filled.add(o[3])
            else:
                pos = (o[0], px, k, j); filled.add(o[3])
            j0 = j + 1
        if pos is not None and hold is not None and k == pos[2] + hold:
            book(pos, k, 389, F.C[k, 389], "time"); pos = None
        if pos is None:
            for o in ords:
                if o[1] == "close" and o[3] not in filled:
                    pos = (o[0], F.C[k, 389], k, 389); filled.add(o[3]); break
    return tr  # a position still open at the end of the data is dropped


def sar(F, buy, sell, log=None, beyond=False):
    """Always-in stop and reverse: buy stop buy[k], sell stop sell[k] resting all of day k (NaN = none).
    beyond: a swing level the market had already crossed when the position was taken (a buy level at or below a short's entry, a sell
    level at or above a long's entry) is stale and ignored until a new swing point replaces it [inferred]."""
    tr = []; pos = None; stale = np.nan
    for k in range(F.ND):
        j0 = 0
        while True:
            ev = []
            if pos is None or (pos[0] < 0 and not (beyond and buy[k] == stale)):
                h = F.first_hit(k, buy[k], +1, j0)
                if h:
                    ev.append((h[0], +1, h[1]))
            if pos is None or (pos[0] > 0 and not (beyond and sell[k] == stale)):
                h = F.first_hit(k, sell[k], -1, j0)
                if h:
                    ev.append((h[0], -1, h[1]))
            if not ev:
                break
            j, s, px = _pick(F, k, ev)
            if pos is not None:
                tr.append((pos[2], F.bp(pos[0], pos[1], px)))
                if log is not None:
                    log.append((pos[2], pos[3], pos[0], pos[1], k, j, px, "rev"))
            pos = (s, px, k, j); j0 = j + 1
            lv = sell[k] if s > 0 else buy[k]
            stale = lv if (np.isfinite(lv) and s * (px - lv) <= 0) else np.nan
    return tr


def swings(H, L):
    """Williams short-term swing points (inside bars excluded): a non-inside bar whose high (low) is strictly above (below) the
    adjacent non-inside bars on both sides. Returns SH, SL: level of the most recent swing high / low CONFIRMED by the end of bar n
    (confirmation = the next non-inside bar has closed)."""
    n = len(H); SH = np.full(n, np.nan); SL = np.full(n, np.nan); sh = sl = np.nan; q = p = None
    for m in range(n):
        inside = m > 0 and H[m] <= H[m - 1] and L[m] >= L[m - 1]
        if not inside:
            if q is not None and p is not None:
                if H[p] > H[q] and H[p] > H[m]:
                    sh = H[p]
                if L[p] < L[q] and L[p] < L[m]:
                    sl = L[p]
            q, p = p, m
        SH[m] = sh; SL[m] = sl
    return SH, SL


def lag(x, n=1):
    return np.r_[np.full(n, np.nan), x[:-n]]


# ---------------------------------------------------------------- setups
def build(F, logs=None):
    out = {}
    ND = F.ND; dO, dH, dL, dC, rng, wd = F.dO, F.dH, F.dL, F.dC, F.rng, F.wd
    ix = np.arange(ND)

    def L_(nm):
        if logs is None:
            return None
        logs[nm] = []; return logs[nm]

    def add(nm, orders, **kw):
        out[nm] = sim(F, orders, log=L_(nm), **kw)

    # WILLIAMS-01 Ch. 9 trend-change: always in, long above the latest confirmed daily swing high, short below the latest swing low.
    SH, SL = swings(dH, dL)
    nm = "WILLIAMS-01 swing-point trend change SAR"
    out[nm] = sar(F, lag(SH), lag(SL), log=L_(nm), beyond=True)

    # WILLIAMS-02 Monday open below Friday close: buy MOO, $3,000 stop (1.20%), exit Monday close (Fig. 3.9, the primary version).
    o = {i: [(+1, "open", np.nan, i)] for i in range(1, ND) if wd[i] == 0 and dO[i] < dC[i - 1]}
    nm = "WILLIAMS-02 Monday lower open buy"
    lg = L_(nm); out[nm] = []
    for i in o:
        x, why = F.run(i, +1, -1, dO[i], stop=dO[i] * (1 - usd(3000)), j_end=389); out[nm].append((i, F.bp(+1, dO[i], x)))
        if lg is not None:
            lg.append((i, -1, +1, dO[i], i, 389, x, why))

    # WILLIAMS-03 always-in volatility breakout, open anchor, 50% of yesterday's range both ways, no stop (Table 4.3).
    nm = "WILLIAMS-03 always-in O+-50% range SAR"
    R1 = lag(rng)
    out[nm] = sar(F, dO + 0.5 * R1, dO - 0.5 * R1, log=L_(nm))

    # WILLIAMS-04 TDW volatility breakout: long Mon-Wed above O + k*R, short Thu/Fri below O - k*R; $1,500 stop [inferred], bailout,
    # exit and reverse on an opposite signal. Two printed variants: 50/50 (Fig. 4.18) and 40/200 (Fig. 4.19).
    for kb, ks, tag in ((0.5, 0.5, "50/50"), (0.4, 2.0, "40/200")):
        o = {}
        for i in range(1, ND):
            if wd[i] <= 2:
                o[i] = [(+1, "stop", dO[i] + kb * rng[i - 1], i)]
            elif wd[i] >= 3:
                o[i] = [(-1, "stop", dO[i] - ks * rng[i - 1], i)]
        add(f"WILLIAMS-04 TDW vol breakout {tag}", o, stop=usd(1500), bail=True, reverse=True)

    # WILLIAMS-05 three-day swing breakout: SV = max(H[t-4]-L[t-1], H[t-2]-L[t-4]) (t-1 = yesterday); long O + 0.8 SV, short O - 1.2 SV;
    # $1,750 stop (0.70%), bailout, exit and reverse.
    o = {}
    for i in range(4, ND):
        sv = max(dH[i - 4] - dL[i - 1], dH[i - 2] - dL[i - 4])
        if sv > 0:  # [inferred] no order on a non-positive swing value
            o[i] = [(+1, "stop", dO[i] + 0.8 * sv, ("b", i)), (-1, "stop", dO[i] - 1.2 * sv, ("s", i))]
    add("WILLIAMS-05 3-day swing vol breakout", o, stop=usd(1750), bail=True, reverse=True)

    # WILLIAMS-07 Monday bias: buy Monday MOO, no stop; exit Monday close, or close 3 trading days after entry (Table 6.5).
    mon = [i for i in range(ND) if wd[i] == 0]
    out["WILLIAMS-07 Monday open-to-close"] = [(i, F.bp(+1, dO[i], dC[i])) for i in mon]
    out["WILLIAMS-07 Monday 3-day hold"] = [(i, F.bp(+1, dO[i], dC[i + 3])) for i in mon if i + 3 < ND]

    # WILLIAMS-08 Monday buy stop at O + 5% of Friday's range, $3,000 stop [inferred from Fig. 6.2], exit Monday close.
    nm = "WILLIAMS-08 Monday O+5% Fri range"
    lg = L_(nm); out[nm] = []
    for i in mon:
        if i == 0:
            continue
        h = F.first_hit(i, dO[i] + 0.05 * rng[i - 1], +1, 0, 389)
        if h:
            x, why = F.run(i, +1, h[0], h[1], stop=h[1] * (1 - usd(3000)), j_end=389); out[nm].append((i, F.bp(+1, h[1], x)))
            if lg is not None:
                lg.append((i, h[0], +1, h[1], i, 389, x, why))

    # WILLIAMS-09 TDM 6,7,8,19,20,21,22 buy MOO, exit close of entry + 3; no stop on entry day, $2,000 after [inferred: p. 88 para 5].
    # Each TDM tested on its own as in Table 6.6 (positions of different TDMs may overlap) [inferred].
    nm = "WILLIAMS-09 TDM 6-8/19-22 3-day hold"
    out[nm] = []; lg = L_(nm)
    for v in (6, 7, 8, 19, 20, 21, 22):
        o = {i: [(+1, "open", np.nan, i)] for i in range(ND) if F.tdm[i] == v}
        out[nm] += sim(F, o, stop=usd(2000), hold=3, no_stop_day0=True, log=lg)
    out[nm].sort(key=lambda t: t[0])

    # WILLIAMS-10 after 1 down close / 3 down closes: buy next MOO, $3,250 stop (1.30%), exit next day's close (entry + 1) [inferred].
    o1 = {i: [(+1, "open", np.nan, i)] for i in range(2, ND) if dC[i - 1] < dC[i - 2]}
    o3 = {i: [(+1, "open", np.nan, i)] for i in range(4, ND) if dC[i - 1] < dC[i - 2] < dC[i - 3] < dC[i - 4]}
    add("WILLIAMS-10 after 1 down close", o1, stop=usd(3250), hold=1)
    add("WILLIAMS-10 after 3 down closes", o3, stop=usd(3250), hold=1)

    # WILLIAMS-11 C[t] > C[t-30] and C[t] < C[t-9]: buy next MOO, exit next day's close (entry + 1), $3,250 stop [inferred];
    # variants all days / Monday entries only.
    s11 = [i for i in range(31, ND) if dC[i - 1] > dC[i - 31] and dC[i - 1] < dC[i - 10]]
    add("WILLIAMS-11 30d up 9d pullback", {i: [(+1, "open", np.nan, i)] for i in s11}, stop=usd(3250), hold=1)
    add("WILLIAMS-11 30d up 9d pullback Monday", {i: [(+1, "open", np.nan, i)] for i in s11 if wd[i] == 0}, stop=usd(3250), hold=1)

    # WILLIAMS-12 outside day closing below the prior low, next open below that close: buy MOO, $2,000 stop, bailout;
    # variants all days / not Thursday entries.
    s12 = [i for i in range(2, ND) if dH[i - 1] > dH[i - 2] and dL[i - 1] < dL[i - 2] and dC[i - 1] < dL[i - 2] and dO[i] < dC[i - 1]]
    add("WILLIAMS-12 outside down day lower open", {i: [(+1, "open", np.nan, i)] for i in s12}, stop=usd(2000), bail=True)
    add("WILLIAMS-12 outside down day lower open ex-Thu", {i: [(+1, "open", np.nan, i)] for i in s12 if wd[i] != 3}, stop=usd(2000), bail=True)

    # WILLIAMS-13 Tuesday = 3rd up close and close above Monday's high: short the next day's open [inferred MOO], $2,000 stop, bailout.
    o = {i: [(-1, "open", np.nan, i)] for i in range(4, ND)
         if wd[i - 1] == 1 and dC[i - 1] > dC[i - 2] > dC[i - 3] > dC[i - 4] and dC[i - 1] > dH[i - 2]}
    add("WILLIAMS-13 Tuesday 3 up closes sell Wed", o, stop=usd(2000), bail=True)

    # WILLIAMS-14 smash day (naked close): close below prior low -> buy stop at its high next day only; close above prior high -> sell
    # stop at its low next day only. Stop $2,000 [inferred], bailout [inferred].
    o = {}
    for i in range(2, ND):
        e = []
        if dC[i - 1] < dL[i - 2]:
            e.append((+1, "stop", dH[i - 1], ("b", i)))
        if dC[i - 1] > dH[i - 2]:
            e.append((-1, "stop", dL[i - 1], ("s", i)))
        if e:
            o[i] = e
    add("WILLIAMS-14 smash day reversal", o, stop=usd(2000), bail=True)

    # WILLIAMS-15 hidden smash day: up close in the lower 25% of the range -> buy stop above its high next day; down close in the upper
    # 25% and above its open -> sell stop below its low next day. Stop $2,000 [inferred], bailout [inferred].
    o = {}
    for i in range(2, ND):
        r = rng[i - 1]
        if r <= 0:
            continue
        pc = (dC[i - 1] - dL[i - 1]) / r; e = []
        if dC[i - 1] > dC[i - 2] and pc <= 0.25:
            e.append((+1, "stop", dH[i - 1], ("b", i)))
        if dC[i - 1] < dC[i - 2] and pc >= 0.75 and dC[i - 1] > dO[i - 1]:
            e.append((-1, "stop", dL[i - 1], ("s", i)))
        if e:
            o[i] = e
    add("WILLIAMS-15 hidden smash day", o, stop=usd(2000), bail=True)

    # WILLIAMS-16 specialists' trap. Box/trend [inferred]: breakout bar t closes beyond the 10-day extreme (box <= 10 bars), none of the
    # 5 bars before t closed beyond its own prior 10-day extreme (box >= 5 bars), trend = C[t-6] vs C[t-36] (Williams' 30-day test).
    # Sell trap: up trend, close above the box -> sell stop at min(L[t], C[t-1]) on t+1..t+3. Buy trap mirrored with max(H[t], C[t-1]).
    # Stop $2,000 [inferred], bailout [inferred].
    hh10 = lag(np.array([dH[max(0, k - 9):k + 1].max() for k in range(ND)]))  # max H[t-10..t-1]
    ll10 = lag(np.array([dL[max(0, k - 9):k + 1].min() for k in range(ND)]))
    upb = dC > hh10; dnb = dC < ll10
    o = {}
    for t in range(36, ND - 1):
        if upb[t] and not upb[t - 5:t].any() and dC[t - 6] > dC[t - 36]:
            lv = min(dL[t], dC[t - 1])
            for k in range(t + 1, min(t + 4, ND)):
                o.setdefault(k, []).append((-1, "stop", lv, ("s", t)))
        if dnb[t] and not dnb[t - 5:t].any() and dC[t - 6] < dC[t - 36]:
            lv = max(dH[t], dC[t - 1])
            for k in range(t + 1, min(t + 4, ND)):
                o.setdefault(k, []).append((+1, "stop", lv, ("b", t)))
    add("WILLIAMS-16 specialists trap", o, stop=usd(2000), bail=True)

    # WILLIAMS-17 Oops!: buy (Mon/Tue/Fri) after an open below yesterday's low, buy stop at that low; sell (Thu) after an open above
    # yesterday's high, sell stop at that high. $2,000 stop, bailout.
    o = {}
    for i in range(1, ND):
        if wd[i] in (0, 1, 4) and dO[i] < dL[i - 1]:
            o[i] = [(+1, "stop", dL[i - 1], i)]
        elif wd[i] == 3 and dO[i] > dH[i - 1]:
            o[i] = [(-1, "stop", dH[i - 1], i)]
    add("WILLIAMS-17 Oops TDW", o, stop=usd(2000), bail=True)

    # WILLIAMS-18 Oops! with the 9-day MA slope: buy Tue/Wed/Fri when SMA9[t-1] < SMA9[t-2]; sell Wed when SMA9[t-1] > SMA9[t-2].
    m9 = F.sma(dC, 9); o = {}
    for i in range(10, ND):
        if wd[i] in (1, 2, 4) and m9[i - 1] < m9[i - 2] and dO[i] < dL[i - 1]:
            o[i] = [(+1, "stop", dL[i - 1], i)]
        elif wd[i] == 2 and m9[i - 1] > m9[i - 2] and dO[i] > dH[i - 1]:
            o[i] = [(-1, "stop", dH[i - 1], i)]
    add("WILLIAMS-18 Oops 9d MA filter", o, stop=usd(2000), bail=True)

    # WILLIAMS-19 Oops! buy after the 17th trading day of the month (TDM >= 18); $2,000 stop [inferred], bailout [inferred].
    o = {i: [(+1, "stop", dL[i - 1], i)] for i in range(1, ND) if F.tdm[i] >= 18 and dO[i] < dL[i - 1]}
    add("WILLIAMS-19 Oops after TDM 17", o, stop=usd(2000), bail=True)

    # WILLIAMS-21 intraday GSV fade: limit buy at O - 1.8 * mean(O-L, 4 prior days), stop O - 2.25 * that; limit sell at
    # O + 1.8 * mean(H-O, 4 prior days), stop O + 2.25 * that. Exit 15:55 [inferred: no exit given]. Sides independent [inferred].
    nm = "WILLIAMS-21 intraday GSV fade"; out[nm] = []; lg = L_(nm)
    for i in range(4, ND):
        ss = np.mean(dO[i - 4:i] - dL[i - 4:i]); bs = np.mean(dH[i - 4:i] - dO[i - 4:i])
        for s, sw in ((+1, ss), (-1, bs)):
            if not sw > 0:
                continue
            h = F.limit_hit(i, dO[i] - s * 1.8 * sw, s, 0, 384)
            if h:
                x, why = F.run(i, s, h[0], h[1], stop=dO[i] - s * 2.25 * sw)
                out[nm].append((i, F.bp(s, h[1], x)))
                if lg is not None:
                    lg.append((i, h[0], s, h[1], i, 385, x, why))
    out[nm].sort(key=lambda t: t[0])

    # WILLIAMS-23 three-bar high/low system on 15-minute bars (continuous RTH series), trend from 15-minute swing points.
    nm = "WILLIAMS-23 3-bar MA 15m swing trend"
    out[nm] = three_bar(F, log=L_(nm))

    # WILLIAMS-25 first trading day of the month: buy MOO, no stop on the entry day, $1,500 stop after, bailout. Base / target months.
    o = {i: [(+1, "open", np.nan, i)] for i in range(ND) if F.tdm[i] == 1}
    add("WILLIAMS-25 TDM1 buy", o, stop=usd(1500), bail=True, no_stop_day0=True)
    o = {i: v for i, v in o.items() if int(F.days[i][5:7]) not in (1, 2, 10)}
    add("WILLIAMS-25 TDM1 buy target months", o, stop=usd(1500), bail=True, no_stop_day0=True)

    # WILLIAMS-26 turn of month (two printed specifications): prose = buy MOO on the 3rd-to-last trading day, $1,500 stop, exit close
    # of the 6th session (entry day = session 1); chart = buy MOO on TDM 1, no stop, exit close of TDM 4.
    add("WILLIAMS-26 3rd-last TDM 6-session hold", {i: [(+1, "open", np.nan, i)] for i in range(ND) if F.tdm_left[i] == 2},
        stop=usd(1500), hold=5)
    add("WILLIAMS-26 TDM1 to TDM4 close", {i: [(+1, "open", np.nan, i)] for i in range(ND) if F.tdm[i] == 1}, hold=3)

    # WILLIAMS-28 close in the top 35% of the range (>= 65% from the low): buy MOC, exit close 5 days later (first printed hold);
    # $3,500 stop [inferred: Truth 2 on the next page].
    o = {i: [(+1, "close", np.nan, i)] for i in range(ND) if rng[i] > 0 and (dC[i] - dL[i]) / rng[i] >= 0.65}
    add("WILLIAMS-28 close top 35% 5-day hold", o, stop=usd(3500), hold=5)

    # WILLIAMS-29 X = 1 (first printed lookback): yesterday's high below the day before's high, buy stop at yesterday's high,
    # $3,500 stop, exit close 13 trading days after entry.
    o = {i: [(+1, "stop", dH[i - 1], i)] for i in range(2, ND) if dH[i - 1] < dH[i - 2]}
    add("WILLIAMS-29 1-day high breakout 13-day hold", o, stop=usd(3500), hold=13)
    return out


def three_bar(F, log=None, k=15):
    """WILLIAMS-23. 15-minute bars of RTH, continuous across days. Trend: up when price trades above the latest confirmed 15-minute swing
    high, down below the latest swing low. Up trend + flat: limit buy at the 3-bar mean of lows (last 3 completed bars) unless that is at or
    below the latest swing low; target = 3-bar mean of highs (from the next bar); stop = a trade below the latest swing low. Mirror short.
    Flat at 15:55 [inferred]; at most one entry per bar [inferred]; a swing level already crossed at the previous trend change is stale
    until a new swing point replaces it [inferred]."""
    nb = 390 // k; ND = F.ND
    H15 = np.array([[F.H[i, b * k:(b + 1) * k].max() for b in range(nb)] for i in range(ND)]).ravel()
    L15 = np.array([[F.L[i, b * k:(b + 1) * k].min() for b in range(nb)] for i in range(ND)]).ravel()
    SH, SL = swings(H15, L15)
    MH = np.convolve(H15, np.ones(3) / 3, "full")[:len(H15)]; MH[:2] = np.nan
    ML = np.convolve(L15, np.ones(3) / 3, "full")[:len(L15)]; ML[:2] = np.nan
    tr = []; trend = 0; stale = np.nan
    for i in range(ND):
        pos = 0; e = je = eb = None
        Oi, Hi, Li = F.O[i], F.H[i], F.L[i]
        for b in range(nb):
            n = i * nb + b
            if n == 0:
                continue
            sh, sl, mh, ml = SH[n - 1], SL[n - 1], MH[n - 1], ML[n - 1]
            entered = False
            for j in range(b * k, min((b + 1) * k, 386)):
                o, h, l = Oi[j], Hi[j], Li[j]
                if pos != 0 and j > je:
                    if pos > 0 and l < sl:
                        x = min(sl, o); tr.append((i, F.bp(1, e, x))); log is not None and log.append((i, je, 1, e, i, j, x, "swing"))
                        pos = 0
                    elif pos < 0 and h > sh:
                        x = max(sh, o); tr.append((i, F.bp(-1, e, x))); log is not None and log.append((i, je, -1, e, i, j, x, "swing"))
                        pos = 0
                    elif b > eb and pos > 0 and h >= mh:
                        x = max(mh, o); tr.append((i, F.bp(1, e, x))); log is not None and log.append((i, je, 1, e, i, j, x, "target"))
                        pos = 0
                    elif b > eb and pos < 0 and l <= ml:
                        x = min(ml, o); tr.append((i, F.bp(-1, e, x))); log is not None and log.append((i, je, -1, e, i, j, x, "target"))
                        pos = 0
                if pos == 0 and not entered and j < 385:
                    if trend > 0 and np.isfinite(ml) and np.isfinite(sl) and ml > sl and l <= ml:
                        pos, e, je, eb, entered = 1, min(ml, o), j, b, True
                    elif trend < 0 and np.isfinite(mh) and np.isfinite(sh) and mh < sh and h >= mh:
                        pos, e, je, eb, entered = -1, max(mh, o), j, b, True
                # trend change: break of the latest swing level; a level already crossed at the last trend change is stale until a
                # new swing point replaces it [inferred]
                up = trend <= 0 and np.isfinite(sh) and h > sh and sh != stale
                dn = trend >= 0 and np.isfinite(sl) and l < sl and sl != stale
                if up and dn:  # only from trend 0: nearer level touched first, the later break wins
                    up, dn = (False, True) if abs(sh - o) < abs(sl - o) else (True, False)
                if up:
                    trend = 1; stale = sl if (np.isfinite(sl) and sl >= sh) else np.nan
                elif dn:
                    trend = -1; stale = sh if (np.isfinite(sh) and sh <= sl) else np.nan
        if pos != 0:
            x = F.C[i, 385]; tr.append((i, F.bp(pos, e, x)))
            if log is not None:
                log.append((i, je, pos, e, i, 385, x, "time"))
    return tr
