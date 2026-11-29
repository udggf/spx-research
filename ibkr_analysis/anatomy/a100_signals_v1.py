"""A100 signal builder: every Layer 4 setup that PASSED identification (LAYER4_IDENTIFICATION_PASSES_v1.md), detection code copied
unchanged from the scripts that judged them. LOCAL ONLY (contains the owner's confidential rule) - only event times leave the laptop.
build_events(P, vix) -> DataFrame(setup, tf, bar, dir).  Every signal uses only data up to its bar's close (pivots: only once known)."""
import numpy as np
import pandas as pd

from nison_patterns import detect as nison_detect

np.seterr(all="ignore")


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def roll_any(b, k):
    return pd.Series(b.astype(float)).rolling(k, min_periods=1).max().values > 0


def wilder(x, p):
    return pd.Series(x).ewm(alpha=1 / p, adjust=False).mean().values


def alternating(piv):
    seq = []
    for p in sorted(piv):
        if seq and seq[-1][2] == p[2]:
            if (p[2] == "H" and p[3] > seq[-1][3]) or (p[2] == "L" and p[3] < seq[-1][3]):
                seq[-1] = p
            continue
        seq.append(p)
    return seq


def spans(lo, hi, vals):
    lo, hi = min(lo, hi), max(lo, hi)
    return any(lo <= v <= hi for v in vals)


CSET = (0.382, 0.5, 0.618, 0.707, 0.786, 0.886)
HARM = {"Bat": ((0.382, 0.5), (1.618, 2.0, 2.24, 2.618), 0.886), "Butterfly": ((0.786,), (1.618, 2.0, 2.24), 1.27),
        "Crab": ((0.382, 0.5, 0.618), (2.618, 3.14, 3.618), 1.618), "Gartley": ((0.618,), (1.13, 1.27, 1.41, 1.618), 0.786)}
ABCD_EXT = (1.13, 1.27, 1.41, 1.618, 2.0, 2.24, 2.618, 3.14)


def harmonic(B, seq, bull):
    """part 4 (layer4_identify_part4_v1.py), unchanged."""
    h, l, n = B["h"], B["l"], B["n"]
    hh, ll = (h, l) if bull else (-l, -h)
    K = ("L", "H") if bull else ("H", "L")
    sig = {k: np.zeros(n, bool) for k in list(HARM) + ["AB=CD"]}
    for j in range(3, len(seq)):
        X, Ap, Bp, Cp = seq[j - 3], seq[j - 2], seq[j - 1], seq[j]
        if X[2] != K[0]:
            continue
        x, a, b, cc = [(p[3] if bull else -p[3]) for p in (X, Ap, Bp, Cp)]
        bi, ci = Bp[1], Cp[1]
        rb = ((a - hh[bi]) / (a - x), (a - ll[bi]) / (a - x)) if a != x else (np.nan, np.nan)
        rc = ((ll[ci] - b) / (a - b), (hh[ci] - b) / (a - b)) if a != b else (np.nan, np.nan)
        if not spans(*rc, CSET) or not (a > x and a > b and cc > b):
            continue
        start = Cp[0]
        for name, (bset, cdset, dr) in HARM.items():
            if not spans(*rb, bset):
                continue
            dpx = a - dr * (a - x)
            for t in range(start, min(start + 130, n)):
                if t > start and hh[t] > cc:
                    break
                if ll[t] <= dpx:
                    if spans((cc - hh[t]) / (cc - b), (cc - ll[t]) / (cc - b), cdset):
                        sig[name][t] = True
                    break
        first = cc - ABCD_EXT[0] * (cc - b)
        for t in range(start, min(start + 130, n)):
            if t > start and hh[t] > cc:
                break
            if ll[t] <= first:
                sig["AB=CD"][t] = True; break
    return sig


def upthrust_spring(B):
    """part 3 (layer4B2.py strict 4-rule), unchanged."""
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]; n = len(c); R = h - l; out = []
    for t in range(6, n):
        mid = (h[t] + l[t]) / 2
        if R[t] <= R[t - 1]:
            continue
        for p in range(t - 5, t - 1):
            if h[p] > h[p - 1] and h[p] > h[p + 1] and h[t] > h[p] and c[t] < min(c[t - 1], c[t - 2]) and c[t] < h[p] and c[t] < o[t] and c[t] < mid:
                out.append((t, -1)); break
        else:
            for p in range(t - 5, t - 1):
                if l[p] < l[p - 1] and l[p] < l[p + 1] and l[t] < l[p] and c[t] > max(c[t - 1], c[t - 2]) and c[t] > l[p] and c[t] > o[t] and c[t] > mid:
                    out.append((t, 1)); break
    return out


def build_events(P, vix):
    ev = []

    def add(setup, tf, mask, d):
        for k in np.where(mask)[0]:
            ev.append((setup, tf, int(k), int(d)))

    B15, B1h, B4h, Bd = P.bars("15m"), P.bars("1h"), P.bars("4h"), P.bars("daily")

    # ---------- owner's reversal rule (signals_v1.py S1), 15m
    B, H = B15, B1h
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]
    s = pd.Series(c); ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
    d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    rsi = (100 * up / (up + dn)).values
    hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
    mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
    hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1
    hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
    add("OWN_rev_L", "15m", (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25), 1)
    add("OWN_rev_S", "15m", (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80), -1)

    # ---------- part 1: Nison candles and volume sequences
    from nison_patterns import CODES as NC
    for tf, codes in (("15m", ["HAM", "SE", "DCC", "PRC", "DJS_T", "DJS_B", "SS", "HX_B", "CA_B", "CA_S", "SL_B", "SL_S", "DJ_N"]), ("1h", ["BE", "SS"])):
        B = P.bars(tf); F = nison_detect(B["o"], B["h"], B["l"], B["c"], B["st"])
        for cd in codes:
            add(f"NISON_{cd}", tf, F[cd], NC[cd][2])
    B = B15; o, h, l, c, rv, st = B["o"], B["h"], B["l"], B["c"], B["rv"], B["st"]
    Bd_, R = np.abs(c - o), h - l; Rs = np.where(R > 0, R, np.nan)
    U, Lw = (h - np.maximum(o, c)) / Rs, (np.minimum(o, c) - l) / Rs
    m3 = (rv + shift(rv, 1) + shift(rv, 2)) / 3
    seqv = (m3 >= 1.5) & (rv > shift(rv, 2)) & (Bd_ < shift(Bd_, 2))
    SV = seqv & ((Lw + shift(Lw, 1) + shift(Lw, 2)) / 3 >= 0.40) & (shift(st.astype(float), 3) < 0)
    dem = (Bd_ / Rs <= 0.35) & (U >= 0.5) & (h > shift(h, 1)) & (shift(st.astype(float), 1) < 0)
    fin = np.isfinite(rv)
    add("SEQ_SV", "15m", SV & fin, 1)
    # the item that PASSED part 1 as "seq DT" is DT or DTx: part 1's parser accepted the 'x' suffix (880 flags, 455 in 2016-19)
    add("SEQ_DT", "15m", dem & ((rv <= 0.7) | (rv >= 1.4)) & fin, -1)

    # ---------- part 2: daily book rules (Connors, Davey, Giot) on the panel's daily bars
    B = Bd; c = B["c"]; days = P.DAYS
    vc = vix.CLOSE.reindex(days).values; vo = vix.OPEN.reindex(days).values

    def rsi_(x, p):
        q = pd.Series(x); dd = q.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn_ = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
        return (100 * u / (u + dn_)).values
    r2, s200 = rsi_(c, 2), pd.Series(c).rolling(200).mean().values; above = c > s200
    low7, low10 = pd.Series(c).rolling(7).min().values, pd.Series(c).rolling(10).min().values
    vr2 = rsi_(vc, 2); pc = shift(c, 1); up_, dn_ = c > pc, c < pc
    p90 = pd.Series(vc).shift(1).rolling(504).quantile(0.90).values
    add("CONNORS_R2", "daily", above & (r2 + shift(r2, 1) < 35), 1)
    add("CONNORS_R3", "daily", above & (c <= low7), 1)
    add("CONNORS_R5", "daily", above & (vr2 > 90) & (vo > shift(vc, 1)) & (r2 < 30), 1)
    add("CONNORS_R6", "daily", above & (c <= low10), 1)
    add("CONNORS_R9", "daily", c <= low10, 1)
    add("DAVEY_2bar_L", "daily", dn_ & shift(dn_.astype(float), 1).astype(bool), 1)
    add("DAVEY_2bar_S", "daily", up_ & shift(up_.astype(float), 1).astype(bool), -1)
    add("GIOT_VIX90", "daily", vc >= p90, 1)

    # ---------- part 3: Crabel upthrust / spring (15m, 1h), Shannon AVWAP cross entry B (15m L/S, 1h S)
    s50 = pd.Series(Bd["c"]).rolling(50).mean().values
    stage = np.where((Bd["c"] > s50) & (s50 > shift(s50, 1)) & (Bd["st"] > 0), 1,
                     np.where((Bd["c"] < s50) & (s50 < shift(s50, 1)) & (Bd["st"] < 0), -1, 0))
    stage_prev = np.r_[0, stage[:-1]]
    for tf in ("15m", "1h"):
        B = P.bars(tf)
        for t, d in upthrust_spring(B):
            ev.append(("CRABEL_spring" if d > 0 else "CRABEL_upthrust", tf, int(t), int(d)))
        n = B["n"]; h, l, c = B["h"], B["l"], B["c"]
        t4 = (B["o"] + h + l + c) / 4; C1, C0 = np.cumsum(t4 * B["v"]), np.cumsum(B["v"])
        Bx = {1: np.zeros(n, bool), -1: np.zeros(n, bool)}
        for known, p, kind, price in B["piv"]:
            d = 1 if kind == "H" else -1
            if stage_prev[B["day"][known]] != d:
                continue
            b1, b0 = (C1[p - 1], C0[p - 1]) if p > 0 else (0.0, 0.0)
            a_idx = -1
            for t in range(known, min(known + 50, n)):
                if (d > 0 and h[t] > price) or (d < 0 and l[t] < price):
                    break
                av = (C1[t] - b1) / (C0[t] - b0)
                below = (c[t] < av) if d > 0 else (c[t] > av)
                if a_idx < 0 and below:
                    a_idx = t
                elif a_idx >= 0 and not below:
                    Bx[d][t] = True; break
        if tf == "15m":
            add("AVWAP_B_L", tf, Bx[1], 1)
        add("AVWAP_B_S", tf, Bx[-1], -1)

    # ---------- part 4: Tharp (1h), Bulkowski 3rd-ed harmonics (4h, 1h, 15m), V-top (15m)
    B = B1h; h, l, c = B["h"], B["l"], B["c"]
    pc = shift(c, 1); tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
    atr10 = wilder(tr, 10); s50h = pd.Series(c).rolling(50).mean().values
    rng = lambda k: pd.Series(h).rolling(k).max().values - pd.Series(l).rolling(k).min().values
    comp = pd.Series((rng(5) / rng(50) <= 0.60).astype(float)).rolling(5).max().values > 0
    add("THARP_T1_L", "1h", comp & (c > pc + 0.8 * atr10) & (c > s50h), 1)
    add("THARP_T1_S", "1h", comp & (c < pc - 0.8 * atr10) & (c < s50h), -1)
    V = (c - shift(c, 20)) / 20
    add("THARP_V1b_L", "1h", (V > 0) & (shift(V, 1) <= 0), 1)
    for tf in ("4h", "1h", "15m"):
        B = P.bars(tf); seq = alternating(B["piv"])
        for bull in (True, False):
            S = harmonic(B, seq, bull); d = 1 if bull else -1; side = "bull" if bull else "bear"
            allh = np.zeros(B["n"], bool)
            for k in HARM:
                allh |= S[k]
            if tf == "4h":
                if bull:
                    add("BULK_ABCD_bull", tf, S["AB=CD"], d)
                continue
            add(f"BULK_XABCD_{side}", tf, allh, d)
            add(f"BULK_ABCD_{side}", tf, S["AB=CD"], d)
            if tf == "15m":
                for k in (("Bat", "Crab") if bull else ("Bat", "Gartley")):
                    add(f"BULK_{k}_{side}", tf, S[k], d)
    B = B15; c, h, l, atr = B["c"], B["h"], B["l"], B["atr"]; n = B["n"]; seq = alternating(B["piv"])
    vt = np.zeros(n, bool)
    for jj in range(1, len(seq)):
        a_, b_ = seq[jj - 1], seq[jj]
        if b_[2] != "H" or b_[1] - a_[1] > 60 or b_[0] >= n:
            continue
        leg = abs(a_[3] - b_[3]); lvl = b_[3] - 0.382 * leg
        if leg < 5 * atr[b_[1]]:
            continue
        for t in range(b_[0], min(b_[0] + 40, n)):
            if h[t] > b_[3]:
                break
            if c[t] <= lvl:
                vt[t] = True; break
    add("BULK_Vtop", "15m", vt, -1)

    # ---------- part 5: Grimes failure test (1h, 15m), MACD hook short / Anti (15m), Bulkowski flags (15m)
    for tf in ("1h", "15m"):
        B = P.bars(tf); n = B["n"]; h, l, c = B["h"], B["l"], B["c"]
        lastH, lastL = np.full(n, np.nan), np.full(n, np.nan)
        for known, i, kind, p in sorted(B["piv"]):
            (lastH if kind == "H" else lastL)[known:] = p
        LH, LL = shift(lastH, 1), shift(lastL, 1)
        add("GRIMES_FT1_top", tf, (h > LH) & (c < LH), -1)
        add("GRIMES_FT1_bot", tf, (l < LL) & (c > LL), 1)
        add("GRIMES_FT2_top", tf, (shift(c, 1) > LH) & (c < LH), -1)
        add("GRIMES_FT2_bot", tf, (shift(c, 1) < LL) & (c > LL), 1)
    B = B15; n = B["n"]; h, l, c, atr = B["h"], B["l"], B["c"], B["atr"]
    sma = lambda x, k: pd.Series(x).rolling(k).mean().values
    fast = sma(c, 3) - sma(c, 10); slow = sma(fast, 16)
    ema = pd.Series(c).ewm(span=20, adjust=False).mean().values; up_b, lo_b = ema + 2.25 * atr, ema - 2.25 * atr
    free = (l > up_b) | (h < lo_b)
    q10 = pd.Series(fast).rolling(40).quantile(0.1).values
    popD, nofree = roll_any(fast <= q10, 10), ~roll_any(free, 10)
    f1, f2, f3 = shift(fast, 1), shift(fast, 2), shift(fast, 3)
    hookU = (fast > f1) & (f1 < f2) & (f2 < f3); hookD = (fast < f1) & (f1 > f2) & (f2 > f3)
    s1, s2 = shift(slow, 1), shift(slow, 2); srise, sfall = slow > s1, slow < s1
    add("GRIMES_hook_S", "15m", popD & nofree & sfall & hookD, -1)
    turnU, turnD = roll_any((slow > s1) & (s1 <= s2), 10), roll_any((slow < s1) & (s1 >= s2), 10)
    add("GRIMES_Anti_L", "15m", turnU & srise & hookU, 1)
    add("GRIMES_Anti_S", "15m", turnD & sfall & hookD, -1)

    def flags(pole_atr, pole_max, fmin, fmax, retr):
        fu, fd = np.zeros(n, bool), np.zeros(n, bool)
        for t in range(260, n):
            for f in range(fmin, fmax + 1):
                k1 = t - f; fl = slice(k1 + 1, t)
                if c[t] > h[k1] >= c[t - 1] and h[k1] >= h[fl].max():
                    k0 = k1 - np.arange(3, pole_max + 1); base = l[k0].min()
                    if (c[k1] - c[k0] >= pole_atr * atr[k0]).any() and l[fl].min() >= h[k1] - retr * (h[k1] - base):
                        fu[t] = True
                if c[t] < l[k1] <= c[t - 1] and l[k1] <= l[fl].min():
                    k0 = k1 - np.arange(3, pole_max + 1); top = h[k0].max()
                    if (c[k0] - c[k1] >= pole_atr * atr[k0]).any() and h[fl].max() <= l[k1] + retr * (top - l[k1]):
                        fd[t] = True
        return fu, fd
    fu, fd = flags(2.5, 15, 3, 15, 0.5)
    add("BULK_flag_up", "15m", fu, 1)
    add("BULK_flag_down", "15m", fd, -1)
    _, hd = flags(4.0, 20, 5, 25, 0.35)
    add("BULK_HTflag_down", "15m", hd, -1)

    # ---------- part 6: Carver EWMAC forecast reaches +/-10 (15m passes: 2:8 L/S, 4:16 L/S, 8:32 S, combined L/S)
    c = B15["c"]; s = pd.Series(c); sg = c * s.pct_change().ewm(span=36, adjust=False).std().values; FC = {}
    for f_, sl_, sc in ((2, 8, 10.6), (4, 16, 7.5), (8, 32, 5.3), (16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)):
        FC[f"{f_}:{sl_}"] = np.clip(sc * (s.ewm(span=f_, adjust=False).mean() - s.ewm(span=sl_, adjust=False).mean()).values / sg, -20, 20)
    FC["combined"] = np.clip(1.3 * np.mean([FC[k] for k in list(FC)], 0), -20, 20)
    for name, sides in (("2:8", (1, -1)), ("4:16", (1, -1)), ("8:32", (-1,)), ("combined", (1, -1))):
        f = FC[name]; fp = np.r_[np.nan, f[:-1]]
        for d in sides:
            x = ((f >= 10) & ~(fp >= 10)) if d > 0 else ((f <= -10) & ~(fp <= -10))
            add(f"CARVER_EWMAC_{name.replace(':', '_')}_{'L' if d > 0 else 'S'}", "15m", x, d)

    E = pd.DataFrame(ev, columns=["setup", "tf", "bar", "dir"])
    WARM = {"15m": 260, "1h": 260, "4h": 260, "daily": 260}
    E = E[E.bar >= E.tf.map(WARM)].drop_duplicates(["setup", "tf", "bar"]).reset_index(drop=True)
    return E
