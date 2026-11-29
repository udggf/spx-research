"""Specialist book round 2: book setups (PREREG_2026-11-26_specialist-book-r2-books_v1.md).
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore specialist_book_r2_v1.py ~/mm/in/lockbox_build <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

BD, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
P = lambda *a: print(*a, flush=True)  # noqa: E731
COST = 1.0; TK = 0.0002
YEARS = [str(y) for y in range(2016, 2027)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_high", "B_low", "B_close", "B_volume"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int); b = b[~b.date.isin(EARLY)]
days = sorted(b.date.unique()); ND = len(days); dord = {d: i for i, d in enumerate(days)}
inn = (b.minute >= 570) & (b.minute <= 959); di = b.date.map(dord).values
M = {}
for c in ("B_open", "B_high", "B_low", "B_close", "B_volume"):
    g = np.full((ND, 390), np.nan); g[di[inn], b.minute.values[inn] - 570] = b[c].values[inn]
    M[c] = np.nan_to_num(g) if c == "B_volume" else pd.DataFrame(g.T).ffill().bfill().values.T
O, H, L, C, V = M["B_open"], M["B_high"], M["B_low"], M["B_close"], M["B_volume"]
dO, dH, dL, dC = O[:, 0], H.max(1), L.min(1), C[:, 389]; rng = dH - dL
yr = np.array([d[:4] for d in days])
P("days", ND)


def wilder(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values


def adx_di(n_adx, n_di):
    up = np.r_[0, np.diff(dH)]; dn = np.r_[0, -np.diff(dL)]
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = np.maximum.reduce([rng, np.abs(dH - np.r_[dC[0], dC[:-1]]), np.abs(dL - np.r_[dC[0], dC[:-1]])])
    def di(n):
        a = wilder(tr, n); return 100 * wilder(pdm, n) / a, 100 * wilder(mdm, n) / a
    p1, m1 = di(n_adx); dx = 100 * np.abs(p1 - m1) / np.maximum(p1 + m1, 1e-9); adx = wilder(dx, n_adx)
    p2, m2 = di(n_di); return adx, p2, m2, tr


ADX14, PDI14, MDI14, TR = adx_di(14, 14); ADX12, PDI28, MDI28, _ = adx_di(12, 28)
EMA20 = pd.Series(dC).ewm(span=20, adjust=False).mean().values; ATR20 = wilder(TR, 20)
mom = np.r_[0, np.diff(dC)]; d_ = pd.Series(mom).diff()
RSI3M = (100 - 100 / (1 + d_.clip(lower=0).ewm(alpha=1 / 3, adjust=False).mean() / (-d_.clip(upper=0)).ewm(alpha=1 / 3, adjust=False).mean().replace(0, np.nan))).values
lr = np.r_[0, np.diff(np.log(dC))]; HV6 = pd.Series(lr).rolling(6).std().values; HV100 = pd.Series(lr).rolling(100).std().values
r2 = pd.Series(dH).rolling(2).max().values - pd.Series(dL).rolling(2).min().values; r3 = pd.Series(dH).rolling(3).max().values - pd.Series(dL).rolling(3).min().values


def first_hit(i, level, side, j0, j1=389):
    """first minute >= j0 where a stop order at level fills; returns (j, price) or None"""
    if j0 > j1:
        return None
    seg = H[i, j0:j1 + 1] >= level if side > 0 else L[i, j0:j1 + 1] <= level
    if not seg.any():
        return None
    j = j0 + int(np.argmax(seg)); o = O[i, j]
    return j, (max(level, o) if side > 0 else min(level, o))


def run(i, side, j_in, entry, stop=None, target=None, j_end=385):
    """hold from minute j_in; exit at stop / target (checked from j_in + 1) or at C[i, j_end]; returns (price, stopped)"""
    for j in range(j_in + 1, j_end + 1):
        if stop is not None and ((side > 0 and L[i, j] <= stop) or (side < 0 and H[i, j] >= stop)):
            return (min(stop, O[i, j]) if side > 0 else max(stop, O[i, j])), True
        if target is not None and ((side > 0 and H[i, j] >= target) or (side < 0 and L[i, j] <= target)):
            return (max(target, O[i, j]) if side > 0 else min(target, O[i, j])), False
    return C[i, j_end], False


bp = lambda side, e, x: side * (x / e - 1) * 1e4 - COST  # noqa: E731
T = {}


def add(name, i, pnl):
    if np.isfinite(pnl):
        T.setdefault(name, []).append((i, pnl))


def orb(i, up, dn, j1=389, stop_other=True, only=None):
    """both-side stop entry; first fill trades; the other level is its stop; exit 15:55"""
    a = first_hit(i, up, 1, 0, j1) if only in (None, 1) else None; c = first_hit(i, dn, -1, 0, j1) if only in (None, -1) else None
    if a is None and c is None:
        return np.nan
    side, (j, e) = (1, a) if (c is None or (a is not None and a[0] <= c[0])) else (-1, c)
    if a is not None and c is not None and a[0] == c[0]:
        return np.nan                                                   # both levels inside one minute: order unknown, skip
    x, _ = run(i, side, j, e, stop=(dn if side > 0 else up) if stop_other else None)
    return bp(side, e, x)


for i in range(110, ND - 6):
    o = dO[i]; pv = i - 1
    # ---------------- Crabel
    nr4 = rng[pv] < rng[pv - 3:pv].min(); nr7 = rng[pv] < rng[pv - 6:pv].min(); idd = dH[pv] < dH[pv - 1] and dL[pv] > dL[pv - 1]
    c2 = r2[pv] < np.nanmin(r2[pv - 20:pv]); c3 = r3[pv] < np.nanmin(r3[pv - 20:pv])
    if nr4 or nr7 or (idd and nr4) or c2 or c3:
        add("CR1 contraction ORB 0.3%", i, orb(i, o * 1.003, o * 0.997)); add("CR2 contraction ORB 0.6%", i, orb(i, o * 1.006, o * 0.994))
    if rng[pv] > rng[pv - 3:pv].max() or rng[pv] > rng[pv - 6:pv].max():
        a = first_hit(i, o * 1.003, 1, 0); c = first_hit(i, o * 0.997, -1, 0)
        if a or c:
            if c is None or (a is not None and a[0] < c[0]):
                e = o * 1.003; x, _ = run(i, -1, a[0], e, stop=e * 1.003); add("CR3 expansion fade", i, bp(-1, e, x))
            elif a is None or c[0] < a[0]:
                e = o * 0.997; x, _ = run(i, 1, c[0], e, stop=e * 0.997); add("CR3 expansion fade", i, bp(1, e, x))
    st = np.mean(np.minimum(dH[i - 10:i] - dO[i - 10:i], dO[i - 10:i] - dL[i - 10:i]))
    add("CR4 stretch ORB first hour", i, orb(i, o + st, o - st, j1=60))
    a = first_hit(i, o * 1.008, 1, 0); c = first_hit(i, o * 0.992, -1, 0)
    if a or c:
        side, (j, e) = (1, a) if (c is None or (a is not None and a[0] < c[0])) else (-1, c)
        if not (a and c and a[0] == c[0]):
            add("CR5 move off open 0.8% continue", i, bp(side, e, C[i, 385]))
    dd = np.diff(dC[i - 4:i + 1])
    if (dd < 0).all():
        add("CR6 4 down closes -> next open", i, bp(1, dC[i], dO[i + 1]))
    if (dd > 0).all():
        add("CR6 4 down closes -> next open", i, bp(-1, dC[i], dO[i + 1]))
    gp = o / dC[pv] - 1
    if gp >= 0.0025:
        add("CR7 big gap continue", i, orb(i, o * 1.006, o * 0.994, stop_other=False, only=1))
    elif gp <= -0.0025:
        add("CR7 big gap continue", i, orb(i, o * 1.006, o * 0.994, stop_other=False, only=-1))
    if idd and dC[pv] > dC[pv - 1] and o > dC[pv]:
        add("CR8 inside day + open same way", i, bp(1, o, C[i, 385]))
    if idd and dC[pv] < dC[pv - 1] and o < dC[pv]:
        add("CR8 inside day + open same way", i, bp(-1, o, C[i, 385]))
    piv = [p for p in range(i - 20, i - 1) if dH[p] > dH[p - 1] and dH[p] > dH[p + 1]]
    if piv:
        p = piv[-1]
        if dH[i] > dH[p] and dC[i] < dC[i - 1] and dC[i] < dC[i - 2] and dC[i] < dH[p] and dC[i] < dO[i] and dC[i] < (dH[i] + dL[i]) / 2 and rng[i] > rng[i - 1]:
            add("CR9 buy upthrust close, 3 days", i, bp(1, dC[i], dC[i + 3]))
    # ---------------- Street Smarts
    for s_ in (1, -1):
        win = dL[i - 20:i] if s_ > 0 else dH[i - 20:i]
        lv = win.min() if s_ > 0 else win.max(); k = int(np.argmin(win) if s_ > 0 else np.argmax(win)); age = 20 - k
        newx = (dL[i] < lv) if s_ > 0 else (dH[i] > lv)
        if newx and age >= 4:
            jb = int(np.argmax(L[i] < lv)) if s_ > 0 else int(np.argmax(H[i] > lv))
            f = first_hit(i, lv * (1 + s_ * 0.0005), s_, jb + 1)
            if f:
                j, e = f; ext = L[i, :j + 1].min() if s_ > 0 else H[i, :j + 1].max(); stp = ext * (1 - s_ * TK)
                x, stopped = run(i, s_, j, e, stop=stp); add("SS1 Turtle Soup", i, bp(s_, e, x))
                x2, stopped2 = run(i, s_, j, e, stop=stp, j_end=389)
                add("SS1b Turtle Soup, hold to next close", i, bp(s_, e, x2 if stopped2 else dC[i + 1]))
        # Turtle Soup Plus One: day pv closed beyond the prior 20-day extreme (prior extreme >= 3 days before pv)
        win2 = dL[pv - 20:pv] if s_ > 0 else dH[pv - 20:pv]; lv2 = win2.min() if s_ > 0 else win2.max()
        k2 = int(np.argmin(win2) if s_ > 0 else np.argmax(win2)); age2 = 20 - k2
        cl = (dC[pv] <= lv2 and dL[pv] < lv2) if s_ > 0 else (dC[pv] >= lv2 and dH[pv] > lv2)
        if cl and age2 >= 3:
            f = first_hit(i, lv2, s_, 0)
            if f:
                j, e = f; ext = min(dL[pv], L[i, :j + 1].min()) if s_ > 0 else max(dH[pv], H[i, :j + 1].max())
                x, stopped = run(i, s_, j, e, stop=ext * (1 - s_ * TK), j_end=389); add("SS2 Turtle Soup Plus One", i, bp(s_, e, x if stopped else dC[i + 2]))
        # 80-20
        rr = rng[pv]
        if rr > 0:
            oq, cq = (dO[pv] - dL[pv]) / rr, (dC[pv] - dL[pv]) / rr
            if (s_ > 0 and oq >= 0.8 and cq <= 0.2) or (s_ < 0 and oq <= 0.2 and cq >= 0.8):
                lvl = dL[pv] if s_ > 0 else dH[pv]
                pen = (L[i] < lvl * (1 - 0.0005)) if s_ > 0 else (H[i] > lvl * (1 + 0.0005))
                if pen.any():
                    jb = int(np.argmax(pen)); f = first_hit(i, lvl, s_, jb + 1)
                    if f:
                        j, e = f; ext = L[i, :j + 1].min() if s_ > 0 else H[i, :j + 1].max()
                        x, _ = run(i, s_, j, e, stop=ext * (1 - s_ * TK)); add("SS3 80-20", i, bp(s_, e, x))
    # Momentum Pinball
    if np.isfinite(RSI3M[pv]) and (RSI3M[pv] < 30 or RSI3M[pv] > 70):
        s_ = 1 if RSI3M[pv] < 30 else -1; fh, fl = H[i, :60].max(), L[i, :60].min()
        f = first_hit(i, (fh * (1 + TK)) if s_ > 0 else (fl * (1 - TK)), s_, 60)
        if f:
            j, e = f; x, stopped = run(i, s_, j, e, stop=(fl if s_ > 0 else fh))
            if not stopped and s_ * (C[i, 385] - e) > 0:
                x = C[i + 1, 385]
            add("SS4 Momentum Pinball", i, bp(s_, e, x))
    # 2-period ROC flip (decided at the close of day i)
    piv_prev = dC[i - 1] - dC[i - 3] + dC[i - 2]; piv_prev2 = dC[i - 2] - dC[i - 4] + dC[i - 3]
    sig, sig_prev = np.sign(dC[i] - piv_prev), np.sign(dC[i - 1] - piv_prev2)
    if sig != 0 and sig != sig_prev:
        add("SS5 2-period ROC flip", i, bp(sig, dC[i], dC[i + 1]))
    # Holy Grail (daily)
    if ADX14[pv] > 30 or (ADX14[pv - 3:pv].max() > 30 and ADX14[pv - 3:pv].max() > ADX14[pv - 6]):   # Amendment 1: ADX > 30 (rising earlier); it may turn down in the pullback
        if PDI14[pv] > MDI14[pv] and dL[pv] <= EMA20[pv]:
            f = first_hit(i, dH[pv] * (1 + TK), 1, 0)
            if f:
                j, e = f; x, stopped = run(i, 1, j, e, stop=dL[pv], j_end=389); add("SS6 Holy Grail", i, bp(1, e, x if stopped else dC[i + 2]))
        if MDI14[pv] > PDI14[pv] and dH[pv] >= EMA20[pv]:
            f = first_hit(i, dL[pv] * (1 - TK), -1, 0)
            if f:
                j, e = f; x, stopped = run(i, -1, j, e, stop=dH[pv], j_end=389); add("SS6 Holy Grail", i, bp(-1, e, x if stopped else dC[i + 2]))
    # ADX Gapper
    if ADX12[pv] > 30:
        if PDI28[pv] > MDI28[pv] and o < dL[pv]:
            f = first_hit(i, dL[pv] * (1 + TK), 1, 0)
            if f:
                j, e = f; stp = L[i, :j + 1].min() * (1 - TK); x, stopped = run(i, 1, j, e, stop=stp, j_end=389); add("SS7 ADX Gapper", i, bp(1, e, x if stopped else dO[i + 1]))
        if MDI28[pv] > PDI28[pv] and o > dH[pv]:
            f = first_hit(i, dH[pv] * (1 - TK), -1, 0)
            if f:
                j, e = f; stp = H[i, :j + 1].max() * (1 + TK); x, stopped = run(i, -1, j, e, stop=stp, j_end=389); add("SS7 ADX Gapper", i, bp(-1, e, x if stopped else dO[i + 1]))
    # Whiplash
    if rng[i] > 0:
        cq = (dC[i] - dL[i]) / rng[i]
        if o < dL[pv] and dC[i] > o and cq >= 0.5:
            add("SS8 Whiplash", i, bp(1, dC[i], dO[i + 1] if dO[i + 1] < dC[i] else dC[i + 1]))
        if o > dH[pv] and dC[i] < o and cq <= 0.5:
            add("SS8 Whiplash", i, bp(-1, dC[i], dO[i + 1] if dO[i + 1] > dC[i] else dC[i + 1]))
    # 3-day unfilled gap (gap day = pv)
    for s_ in (1, -1):
        unf = (dO[pv] < dL[pv - 1] and dH[pv] < dL[pv - 1]) if s_ > 0 else (dO[pv] > dH[pv - 1] and dL[pv] > dH[pv - 1])
        if unf:
            lvl = dH[pv] * (1 + TK) if s_ > 0 else dL[pv] * (1 - TK); stp = dL[pv] if s_ > 0 else dH[pv]
            for k in range(3):
                f = first_hit(i + k, lvl, s_, 0)
                if f:
                    j, e = f; x, stopped = run(i + k, s_, j, e, stop=stp, j_end=389)
                    add("SS9 3-day unfilled gap reversal", i, bp(s_, e, x if stopped else dC[min(i + k + 5, ND - 1)])); break
    # ID/NR4 and HV + inside/NR4: both-side stops, same-day stop-and-reverse, exit next close
    def snr(name):
        up, dn = dH[pv] * (1 + TK), dL[pv] * (1 - TK); a = first_hit(i, up, 1, 0); c = first_hit(i, dn, -1, 0)
        if not (a or c) or (a and c and a[0] == c[0]):
            return
        side, (j, e) = (1, a) if (c is None or (a is not None and a[0] < c[0])) else (-1, c)
        rev = first_hit(i, dn if side > 0 else up, -side, j + 1)
        if rev:
            jr, er = rev; p1 = bp(side, e, er); p2 = bp(-side, er, dC[i + 1]); add(name, i, p1 + p2)
        else:
            add(name, i, bp(side, e, dC[i + 1]))
    if idd and nr4:
        snr("SS10 ID/NR4")
    if np.isfinite(HV100[pv]) and HV100[pv] > 0 and HV6[pv] / HV100[pv] < 0.5 and (idd or nr4):
        snr("SS11 HV ratio + ID or NR4")
    # Smart Money Index (decided at day i close, trade day i+1)
    smi = (-(C[i, 59] / dC[pv] - 1) + (C[i, 389] / C[i, 329] - 1)) * 100
    if abs(smi) > 0.4:
        add("SS12 Smart Money Index", i, bp(np.sign(smi), dO[i + 1], dC[i + 1]))
    # ---------------- Toolkit
    tp = (H[i] + L[i] + C[i]) / 3; vw = np.cumsum(tp * V[i]) / np.maximum(np.cumsum(V[i]), 1)
    pos, pnl, ent = 0, 0.0, None
    for j in list(range(30, 386, 30)) + [385]:
        new = 0 if j == 385 else int(np.sign(C[i, j] - vw[j]))
        if new != pos:
            if pos != 0:
                pnl += pos * (C[i, j] / ent - 1) * 1e4 - COST
            pos, ent = new, C[i, j]
    add("TK1 VWAP trend 30-min checks", i, pnl)
    below = C[i, :30] < vw[:30]; above = C[i, :30] > vw[:30]
    for j in range(30, 121):
        if below.any() and C[i, j - 1] < vw[j - 1] and C[i, j] > vw[j]:
            add("TK2 VWAP reclaim 10:00-11:30", i, bp(1, C[i, j], C[i, 385])); break
        if above.any() and C[i, j - 1] > vw[j - 1] and C[i, j] < vw[j]:
            add("TK2 VWAP reclaim 10:00-11:30", i, bp(-1, C[i, j], C[i, 385])); break
        below |= C[i, j] < vw[j]; above |= C[i, j] > vw[j]
    s5 = np.sign(C[i, 4] - O[i, 0])
    if s5 != 0:
        e = O[i, 5]; stp = L[i, :5].min() if s5 > 0 else H[i, :5].max(); rk = abs(e - stp)
        if rk > 0:
            x, _ = run(i, int(s5), 5, e, stop=stp, target=e + s5 * 10 * rk); add("TK3 first 5-min bar ORB", i, bp(int(s5), e, x))
    # ---------------- Grimes
    done = False
    for j5 in range(4, 385, 5):
        hi5, lo5, cl5 = H[i, j5 - 4:j5 + 1].max(), L[i, j5 - 4:j5 + 1].min(), C[i, j5]
        for s_, lvl in ((-1, dH[pv]), (1, dL[pv])):
            probe = (hi5 > lvl * 1.0005 and cl5 < lvl) if s_ < 0 else (lo5 < lvl * 0.9995 and cl5 > lvl)
            if probe:
                ext = H[i, :j5 + 1].max() if s_ < 0 else L[i, :j5 + 1].min(); rk = abs(cl5 - ext)
                if rk > 0:
                    x, _ = run(i, s_, j5, cl5, stop=ext, target=cl5 + s_ * rk); add("GR1 failure test at yesterday's high / low", i, bp(s_, cl5, x))
                done = True; break
        if done:
            break
    up_k, dn_k = EMA20[i] + 2.25 * ATR20[i], EMA20[i] - 2.25 * ATR20[i]
    if dC[i] > up_k:
        add("GR2 fade close outside Keltner", i, bp(-1, dO[i + 1], dC[i + 3]))
    elif dC[i] < dn_k:
        add("GR2 fade close outside Keltner", i, bp(1, dO[i + 1], dC[i + 3]))
    if (np.diff(dC[i - 3:i + 1]) < 0).all():
        add("GR3 3 down closes, buy close", i, bp(1, dC[i], dC[i + 1]))

PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}


def st(v):
    v = np.asarray(v, float)
    if len(v) < 5:
        return None
    sd = v.std(ddof=1); return dict(n=int(len(v)), mean=round(float(v.mean()), 2), hit=round(float((v > 0).mean()), 3), t=round(float(v.mean() / sd * np.sqrt(len(v))), 2) if sd > 0 else 0.0)


def passes(tr):
    a = st([p for i, p in tr if PER["2016-19"][i]]); c = st([p for i, p in tr if PER["2020-23"][i]]); ab = st([p for i, p in tr if yr[i] <= "2023"])
    return bool(a and c and ab and a["mean"] > 0 and c["mean"] > 0 and ab["t"] >= 2), a, c, ab


RES, passed = {}, []
for nm in sorted(T):
    ok, a, c, ab = passes(T[nm]); r = st([p for i, p in T[nm] if PER["2024-25"][i]])
    RES[nm] = dict(passes=ok, p1619=a, p2023=c, p1623=ab, p2425=r, total=len(T[nm]))
    if ok:
        passed.append(nm)
    f = lambda s: f"{s['n']:4d} tr {s['mean']:+6.1f} bp hit {100 * s['hit']:.0f}% t {s['t']:+.1f}" if s else "   -"  # noqa: E731
    P(f"{nm:42s} | 16-19 {f(a)} | 20-23 {f(c)} | 24-25 {f(r)}" + ("   <== PASSES 2016-23" if ok else ""))
rng_ = np.random.default_rng(7); null = []
for _ in range(500):
    k = 0
    for nm, tr in T.items():
        flips = [(i, p * (1 if rng_.random() < 0.5 else -1)) for i, p in tr]
        k += passes(flips)[0]
    null.append(k)
P(f"setups passing 2016-23: real {len(passed)} of {len(T)} | random sign-flip null mean {np.mean(null):.2f}, 95th {np.percentile(null, 95):.0f}")
OUTJ = dict(results=RES, passed=passed, null=null)
if passed:
    daily = np.zeros((len(passed), ND))
    for q, nm in enumerate(passed):
        for i, p in T[nm]:
            daily[q, i] += p
    BK = daily.mean(0); OUTJ["book"] = {}
    for nm, m in (("2016-19", PER["2016-19"]), ("2020-23", PER["2020-23"]), ("2024-25", PER["2024-25"]), ("2024", yr == "2024"), ("2025", yr == "2025")):
        v = BK[m]; bs = [rng_.choice(v, len(v)).mean() for _ in range(2000)]; cum = np.cumsum(v)
        OUTJ["book"][nm] = dict(mean_bp_day=round(float(v.mean()), 3), lo90=round(float(np.percentile(bs, 5)), 3), sharpe=round(float(v.mean() / v.std() * np.sqrt(252)), 2) if v.std() > 0 else 0,
                                active=int((v != 0).sum()), max_dd_bp=round(float((cum - np.maximum.accumulate(cum)).min()), 1))
        P("BOOK", nm, OUTJ["book"][nm])
    bk = OUTJ["book"]; OUTJ["PASS"] = bool(bk["2024-25"]["mean_bp_day"] > 0 and bk["2024-25"]["lo90"] > 0 and bk["2024"]["mean_bp_day"] > 0 and bk["2025"]["mean_bp_day"] > 0)
    P("BOOK PASS:", OUTJ["PASS"])
json.dump(OUTJ, open(os.path.join(OUT, "specialist_book_r2_v1.json"), "w"), indent=1)
pd.DataFrame([dict(setup=nm, date=days[i], pnl_bp=p) for nm, tr in T.items() for i, p in tr]).to_csv(os.path.join(OUT, "r2_trades.csv"), index=False); P("done")
