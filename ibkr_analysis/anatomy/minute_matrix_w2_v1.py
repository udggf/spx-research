"""Minute input matrix v1 - Wave 2 blocks (same rows / key as Wave 1A; MINUTE_MATRIX_COLUMNS_v1.md section 7):
  L3b  40 frozen Nison codes (nison_patterns.detect, unchanged) on 1m / 15m / 1h / 4h / daily + extra symmetric three white soldiers
  L3c  causal volume sequences and Crabel states (added below when built)
  L4s  the 72 kit setups (added below when built)
Every value: the age in completed bars of that timeframe since the code last fired (0 = it fired on the last completed bar);
9999 = has not fired since the series start; NaN = warm-up (detector not computable yet). No outcome column.
python -I minute_matrix_w2_v1.py build <panel> <spy_daily> <vix> <dividends> <out dir> --blocks L3b [--workers 8] [--variants ...]"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import minute_matrix_v1 as mm  # noqa: E402
from nison_patterns import CODES, detect, sh  # noqa: E402

np.seterr(all="ignore")
NEVER = 9999.0


def safe(code):
    return code.replace("+", "p")


def ages(flag, valid):
    """per bar: bars since the last True at or before it; NEVER if none yet; NaN where not valid (warm-up)."""
    n = len(flag); idx = np.arange(n)
    last = np.maximum.accumulate(np.where(flag, idx, -1))
    a = np.where(last >= 0, idx - last, NEVER).astype(float)
    a[~valid] = np.nan
    return a


def sym_3ws(o, h, l, c, state):
    """EXTRA (not frozen): three white soldiers mirrored exactly on the frozen three black crows - prior trend DOWN (st2 < 0)
    instead of the frozen 'not up' (st2 <= 0). Everything else as the frozen 3WS."""
    B = np.abs(c - o); R = h - l; Rs = np.where(R > 0, R, np.nan)
    bh, bl = np.maximum(o, c), np.minimum(o, c)
    typB = pd.Series(B).rolling(20).median().shift(1).values
    long_ = B >= 1.3 * typB; bull = c > o
    S = lambda x, k: sh(x.astype(float), k, 0).astype(bool)  # noqa: E731
    V = lambda x, k: sh(x, k)  # noqa: E731
    st2 = sh(state.astype(float), 2, 0)
    wht = bull & long_ & ((h - c) <= 0.2 * Rs)
    in_prev = (V(o, 1) < V(bh, 2)) & (V(o, 1) > V(bl, 2))
    f = S(wht, 2) & S(wht, 1) & wht & in_prev & (o < V(bh, 1)) & (o > V(bl, 1)) & (V(c, 1) > V(c, 2)) & (c > V(c, 1)) & (st2 < 0)
    return np.nan_to_num(f.astype(float)).astype(bool) & np.isfinite(typB)


def part_L3b(tf):
    def f(P, I, T, ctx):
        B = P.bars(tf); o, h, l, c, st = B["o"], B["h"], B["l"], B["c"], B["st"]
        F = detect(o, h, l, c, st)
        valid = np.isfinite(pd.Series(np.abs(c - o)).rolling(20).median().shift(1).values)
        j = mm.asof(B, I, T); out = {}
        for k in CODES:
            out[f"L3b_{safe(k)}_{tf}_age"] = mm.take(ages(F[k], valid), j)
        out[f"L3b_x_3WSsym_{tf}_age"] = mm.take(ages(sym_3ws(o, h, l, c, st), valid), j)
        return out
    return f


# ======================================================================= L3c: volume sequences (sequences_v2.py rules, causal stream)
SEQ = {"SV": 1, "TV": -1, "ST": 1, "STx": -1, "DT": -1, "DTx": 1, "WV-": -1, "WV+": 1, "SOT-h": -1, "SOT-l": -1, "SOT+h": 1, "SOT+l": 1}
UPTF = {"1m": "15m", "15m": "1h", "1h": "4h", "4h": "daily", "daily": None}


def sname(code):
    return code.replace("-", "m").replace("+", "p")


def seq_bar_arrays(P, tf):
    """per bar of tf: event / confirmed / confirmed-against / climax-failure flags and the pending state for each sequence code.
    Bar-local codes (SV TV ST STx DT DTx) exactly as sequences_v2.py. Swing codes (WV, SOT) rebuilt as a STREAM: each pivot is
    processed when it becomes known (pivot bar + N) against the alternating swing list AS IT STOOD THEN; a later, more extreme
    pivot of the same kind replaces the last one from its own known bar on, and nothing is removed retroactively."""
    B = P.bars(tf); o, h, l, c, rv, st, day = B["o"], B["h"], B["l"], B["c"], B["rv"], B["st"], B["day"]; n = B["n"]
    shf = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]  # noqa: E731
    Bd, R = np.abs(c - o), h - l; Rs = np.where(R > 0, R, np.nan)
    U, Lw = (h - np.maximum(o, c)) / Rs, (np.minimum(o, c) - l) / Rs
    F = {k: np.zeros(n, bool) for k in SEQ}; W0 = {k: np.full(n, -1) for k in SEQ}
    m3 = (rv + shf(rv, 1) + shf(rv, 2)) / 3; sq = (m3 >= 1.5) & (rv > shf(rv, 2)) & (Bd < shf(Bd, 2))
    F["SV"] = sq & ((Lw + shf(Lw, 1) + shf(Lw, 2)) / 3 >= 0.40) & (shf(st.astype(float), 3) < 0)
    F["TV"] = sq & ((U + shf(U, 1) + shf(U, 2)) / 3 >= 0.40) & (shf(st.astype(float), 3) > 0)
    W0["SV"][:] = np.arange(n) - 2; W0["TV"][:] = np.arange(n) - 2
    narrow = Bd / Rs <= 0.35
    sup = narrow & (Lw >= 0.5) & (l < shf(l, 1)) & (shf(st.astype(float), 1) > 0)
    dem = narrow & (U >= 0.5) & (h > shf(h, 1)) & (shf(st.astype(float), 1) < 0)
    F["ST"], F["STx"], F["DT"], F["DTx"] = sup & (rv <= 0.7), sup & (rv >= 1.4), dem & (rv <= 0.7), dem & (rv >= 1.4)
    for k in ("ST", "STx", "DT", "DTx"):
        W0[k][:] = np.arange(n)
    rv0 = np.nan_to_num(rv, nan=1.0); alt = []; legs = {"H": [], "L": []}
    for known, i, kind, p in sorted(B["piv"]):
        q = (i, known, kind, p)
        if alt and alt[-1][2] == kind:
            if not ((kind == "H" and p > alt[-1][3]) or (kind == "L" and p < alt[-1][3])):
                continue
            alt[-1] = q
            if len(alt) >= 2:
                legs[kind].pop()
        else:
            alt.append(q)
        if len(alt) < 2 or known >= n:
            continue
        a, b = alt[-2], alt[-1]
        wv = rv0[a[0] + 1:b[0] + 1].mean() if b[0] > a[0] else rv0[b[0]]
        legs[kind].append((p, wv, known, i)); Lg = legs[kind]; sgn = 1 if kind == "H" else -1
        if len(Lg) >= 2:
            pe, wv1, kb, ib = Lg[-1]; pe0, wv0 = Lg[-2][0], Lg[-2][1]
            if sgn * (pe - pe0) > 0 and wv1 < wv0:
                cd = "WV-" if kind == "H" else "WV+"; F[cd][kb] = True; W0[cd][kb] = ib
            if len(Lg) >= 3:
                pe00 = Lg[-3][0]
                if sgn * (pe0 - pe00) > 0 and sgn * (pe - pe0) > 0 and sgn * (pe - pe0) < sgn * (pe0 - pe00):
                    cd = ("SOT-" if kind == "H" else "SOT+") + ("h" if wv1 > wv0 else "l"); F[cd][kb] = True; W0[cd][kb] = ib
    valid = np.isfinite(rv)
    up = UPTF[tf]
    if up:
        Bu = P.bars(up); ju = np.searchsorted(Bu["key"], B["key"], side="right") - 1; st_up = np.where(ju >= 0, Bu["st"][np.clip(ju, 0, None)], 0)
    out = {}
    same_day = tf in ("1m", "15m")
    for k, dsg in SEQ.items():
        ev = F[k] & valid; cf = np.zeros(n, bool); ca = np.zeros(n); cx = np.zeros(n, bool); pend_last = np.zeros(n)
        evs = np.where(ev)[0]
        for idx_e, t in enumerate(evs):
            w0 = max(int(W0[k][t]), 0); hi_, lo_ = h[w0:t + 1].max(), l[w0:t + 1].min(); vmax = np.nanmax(rv[w0:t + 1])
            lc = min(t + 3, n - 1)                                              # last bar that can confirm (1m / 15m: same day)
            if same_day:
                while lc > t and day[lc] != day[t]:
                    lc -= 1
            conf = -1
            for u in range(t + 1, lc + 1):
                if (dsg > 0 and c[u] > hi_) or (dsg < 0 and c[u] < lo_):
                    conf = u; break
            against = bool(up and st_up[t] == -2 * dsg)                         # known at the event bar's close
            if conf >= 0:
                cf[conf] = True; ca[conf] = float(against)
            # pending = awaiting confirmation, from the event bar until the bar that resolves it (confirms, or is the last chance
            # and does not); it always refers to the MOST RECENT event of the code (a newer event takes over)
            end = conf if conf >= 0 else lc
            stop = evs[idx_e + 1] if idx_e + 1 < len(evs) else n
            pend_last[t:min(end, stop)] = 1
            nx = t + 1 if t + 1 < n and (not same_day or day[t + 1] == day[t]) else -1
            if vmax >= 2.5 and nx >= 0 and ((dsg > 0 and c[nx] < lo_) or (dsg < 0 and c[nx] > hi_)):
                cx[nx] = True
        last_ev = np.maximum.accumulate(np.where(ev, np.arange(n), -1))
        last_cf = np.maximum.accumulate(np.where(cf, np.arange(n), -1))
        ca_last = np.where(last_cf >= 0, ca[np.clip(last_cf, 0, None)], np.nan)
        out[k] = dict(age=ages(ev, valid), c_age=ages(cf, valid), cA=np.where(valid, ca_last, np.nan), x_age=ages(cx, valid),
                      pend=np.where(valid, pend_last, np.nan), n_events=int(ev.sum()), n_conf=int(cf.sum()), last_ev=last_ev)
    return out


def part_L3c_seq(tf):
    def f(P, I, T, ctx):
        B = P.bars(tf); A = seq_bar_arrays(P, tf); j = mm.asof(B, I, T); out = {}
        for k in SEQ:
            for col in ("age", "c_age", "cA", "x_age", "pend"):
                out[f"L3c_{sname(k)}_{tf}_{col}"] = mm.take(A[k][col], j)
        return out
    return f


CRABEL = ["NR4", "NR7", "ID", "IDNR4", "2NR", "3NR", "4NR", "8NR", "WS4", "WS7"]


def contraction(h, l):
    """frozen contraction_v1.contraction, copied unchanged (that script cannot be imported)."""
    R = h - l; Rs = pd.Series(R); F = {}
    F["NR4"] = R < Rs.rolling(3).min().shift(1).values
    F["NR7"] = R < Rs.rolling(6).min().shift(1).values
    F["ID"] = (h < np.r_[np.nan, h[:-1]]) & (l > np.r_[np.nan, l[:-1]])
    F["IDNR4"] = F["ID"] & F["NR4"]
    for k, look, name in ((2, 20, "2NR"), (3, 20, "3NR"), (4, 30, "4NR"), (8, 40, "8NR")):
        span = (pd.Series(h).rolling(k).max() - pd.Series(l).rolling(k).min()).values
        F[name] = span <= pd.Series(span).rolling(look).min().values
    F["WS4"] = R > Rs.rolling(3).max().shift(1).values
    F["WS7"] = R > Rs.rolling(6).max().shift(1).values
    return {k: np.nan_to_num(v.astype(float)).astype(bool) for k, v in F.items()}


def part_L3c_crabel(P, I, T, ctx):
    out = {}
    for tf in mm.HTF:
        B = P.bars(tf); F = contraction(B["h"], B["l"]); j = mm.asof(B, I, T); valid = np.arange(B["n"]) >= 1
        for k in CRABEL:
            out[f"L3c_{k}_{tf}_age"] = mm.take(ages(F[k], valid), j)
    return out


def tf_grid(P, ends):
    G = P.G; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts]; c = G["close"][:, ends]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    return o, h, l, c


def part_L3c_eetd(P, I, T, ctx):
    """Crabel early entry (5m) and live trend day (30m), contraction_v1.py rules (manual-review status), each placed on the
    exact row where it is decidable: EE2 needs only the first 5m bar (row 574, 09:35); EE1 the second (row 579, 09:40); a failure
    at 5m bar k is known at the close of row 574 + 5k; the trend-day state of 30m bar k at the close of row 599 + 30k (from 11:00)."""
    D = P.D; o5, h5, l5, c5 = tf_grid(P, mm.TF_ENDS["5m"]); R1 = h5[:, 0] - l5[:, 0]
    avg10 = pd.Series(R1).rolling(10).mean().shift(1).values; max20 = pd.Series(R1).rolling(20).max().shift(1).values
    ibo = (o5[:, 0] - l5[:, 0]) / np.where(R1 > 0, R1, np.nan); ibc = (c5[:, 0] - l5[:, 0]) / np.where(R1 > 0, R1, np.nan)
    bull1 = (ibo <= 0.15) & (ibc >= 0.80); bear1 = (ibo >= 0.85) & (ibc <= 0.20); body1 = np.abs(c5[:, 0] - o5[:, 0])
    tu = (c5[:, 1] - c5[:, 0]) >= 0.75 * body1; td = (c5[:, 0] - c5[:, 1]) >= 0.75 * body1
    EE2 = np.where((R1 > max20) & bull1, 1, np.where((R1 > max20) & bear1, -1, 0)).astype(float)
    EE1 = np.where((R1 > avg10) & bull1 & tu, 1, np.where((R1 > avg10) & bear1 & td, -1, 0)).astype(float); EE1[EE2 != 0] = 0
    EE2[np.isnan(max20)] = np.nan; EE1[np.isnan(avg10) | np.isnan(max20)] = np.nan
    ee = np.where(EE2 != 0, EE2, EE1); fail_t = np.full(D, 10 ** 6)
    for i in np.where(np.nan_to_num(ee) != 0)[0]:
        for k in range(2, 12):
            r = h5[i, k] - l5[i, k]; ag = (c5[i, k] < o5[i, k]) if ee[i] > 0 else (c5[i, k] > o5[i, k])
            brk = l5[i, k] < l5[i, 0] if ee[i] > 0 else h5[i, k] > h5[i, 0]
            if ag and r >= R1[i] and brk:
                fail_t[i] = 5 * k + 4; break
    o30, h30, l30, c30 = tf_grid(P, mm.TF_ENDS["30m"]); TDu = np.full(h30.shape, np.nan); TDd = TDu.copy()
    for i in range(D):
        for k in range(2, 13):
            sl, shh = l30[i, 1:k + 1], h30[i, 1:k + 1]
            hod = np.maximum.accumulate(np.r_[h30[i, 0], h30[i, 1:k + 1]]); lod = np.minimum.accumulate(np.r_[l30[i, 0], l30[i, 1:k + 1]])
            TDu[i, k] = float(np.all(sl[1:] >= sl[:-1]) and (hod[-1] > hod[-3] if len(hod) >= 3 else True))
            TDd[i, k] = float(np.all(shh[1:] <= shh[:-1]) and (lod[-1] < lod[-3] if len(lod) >= 3 else True))
    out = {"L3c_EE2_dir": np.where(T >= 4, EE2[I], np.nan),
           "L3c_EE1_dir": np.where(T >= 9, EE1[I], np.nan)}
    eei = ee[I]; known_ee = np.where(EE2[I] != 0, T >= 4, T >= 9)
    out["L3c_EEF"] = np.where(known_ee & np.isfinite(eei) & (np.nan_to_num(eei) != 0), (T >= fail_t[I]).astype(float), np.nan)
    k30 = np.where(T >= 89, (T - 29) // 30, -1); kc = np.clip(k30, 0, 12)
    out["L3c_TDu"] = np.where(k30 >= 2, TDu[I, kc], np.nan); out["L3c_TDd"] = np.where(k30 >= 2, TDd[I, kc], np.nan)
    return out


# ======================================================================= L4s: the 72 kit setups (a100_signals_v1.build_events)
# LOCAL ONLY: a100_signals_v1 holds the owner's confidential rule, so this block is built on the laptop; only event ages leave it.
def stream_alternating(piv):
    """yield the alternating H / L list AS IT STANDS each time a pivot becomes known (known order)."""
    seq = []
    for p in sorted(piv):
        if seq and seq[-1][2] == p[2]:
            if not ((p[2] == "H" and p[3] > seq[-1][3]) or (p[2] == "L" and p[3] < seq[-1][3])):
                continue
            seq[-1] = p
        else:
            seq.append(p)
        yield seq


def harmonic_stream(B, _seq_ignored, bull):
    """a100_signals_v1.harmonic with the X-A-B-C quadruple taken from the swing list as it stood when C became known
    (the frozen code used the final list, which drops a C later replaced by a more extreme pivot). Body otherwise unchanged."""
    import a100_signals_v1 as A1
    h, l, n = B["h"], B["l"], B["n"]
    hh, ll = (h, l) if bull else (-l, -h)
    K = ("L", "H") if bull else ("H", "L")
    sig = {k: np.zeros(n, bool) for k in list(A1.HARM) + ["AB=CD"]}
    for seq in stream_alternating(B["piv"]):
        if len(seq) < 4:
            continue
        X, Ap, Bp, Cp = seq[-4], seq[-3], seq[-2], seq[-1]
        if X[2] != K[0]:
            continue
        x, a, b, cc = [(p[3] if bull else -p[3]) for p in (X, Ap, Bp, Cp)]
        bi, ci = Bp[1], Cp[1]
        rb = ((a - hh[bi]) / (a - x), (a - ll[bi]) / (a - x)) if a != x else (np.nan, np.nan)
        rc = ((ll[ci] - b) / (a - b), (hh[ci] - b) / (a - b)) if a != b else (np.nan, np.nan)
        if not A1.spans(*rc, A1.CSET) or not (a > x and a > b and cc > b):
            continue
        start = Cp[0]
        for name, (bset, cdset, dr) in A1.HARM.items():
            if not A1.spans(*rb, bset):
                continue
            dpx = a - dr * (a - x)
            for t in range(start, min(start + 130, n)):
                if t > start and hh[t] > cc:
                    break
                if ll[t] <= dpx:
                    if A1.spans((cc - hh[t]) / (cc - b), (cc - ll[t]) / (cc - b), cdset):
                        sig[name][t] = True
                    break
        first = cc - A1.ABCD_EXT[0] * (cc - b)
        for t in range(start, min(start + 130, n)):
            if t > start and hh[t] > cc:
                break
            if ll[t] <= first:
                sig["AB=CD"][t] = True; break
    return sig


def vtop_stream(B):
    """a100_signals_v1 BULK_Vtop block with the (A, B) swing pair taken from the list as it stood when B became known."""
    c, h, atr = B["c"], B["h"], B["atr"]; n = B["n"]; vt = np.zeros(n, bool)
    for seq in stream_alternating(B["piv"]):
        if len(seq) < 2:
            continue
        a_, b_ = seq[-2], seq[-1]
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
    return vt


VIX_DAILY = {"CONNORS_R5", "GIOT_VIX90"}                                 # use the VIX close of day t: usable from the next session


def kit_events(P, ctx):
    import a100_signals_v1 as A1
    A1.alternating = lambda piv: []                                     # V-top is rebuilt below; harmonics use the stream
    A1.harmonic = harmonic_stream
    V = pd.read_csv(ctx["vix_csv"]); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V = V[V.d <= ctx["cut_official"]].set_index("d")[["OPEN", "CLOSE"]].astype(float)
    E = A1.build_events(P, V)
    vt = vtop_stream(P.bars("15m")); k = np.where(vt)[0]
    E = pd.concat([E[E.setup != "BULK_Vtop"], pd.DataFrame({"setup": "BULK_Vtop", "tf": "15m", "bar": k, "dir": -1})], ignore_index=True)
    return E[E.bar >= 260].drop_duplicates(["setup", "tf", "bar"]).reset_index(drop=True)


def part_L4s(P, I, T, ctx):
    E = kit_events(P, ctx); out = {}
    for (setup, tf), g in E.groupby(["setup", "tf"]):
        B = P.bars(tf); fl = np.zeros(B["n"], bool); fl[g.bar.values] = True
        j = mm.asof(B, I, T)
        if setup in VIX_DAILY:                                          # today's daily bar is not usable until the VIX close is out
            jc = np.clip(j, 0, None); j = np.where((j >= 0) & (B["day"][jc] == I), j - 1, j)
        out[f"L4s_{setup}_{tf}_age"] = mm.take(ages(fl, np.arange(B["n"]) >= 260), j)
    return out


BLOCK_PARTS = {"L3b": {f"L3b_{tf}": part_L3b(tf) for tf in mm.TFS},
               "L3c": {**{f"L3c_seq_{tf}": part_L3c_seq(tf) for tf in mm.TFS}, "L3c_crabel": part_L3c_crabel, "L3c_eetd": part_L3c_eetd},
               "L4s": {"L4s_kit": part_L4s}}
for _b, _ps in BLOCK_PARTS.items():                                     # registered at import so spawned workers see them too
    for _p, _fn in _ps.items():
        mm.PARTS[_p] = (_b, _fn)


def register(blocks):
    order = []
    for b in blocks:
        for p, fn in BLOCK_PARTS[b].items():
            mm.PARTS[p] = (b, fn); order.append(p)
    return order


def merge(outdir, variant, blocks):
    base = os.path.join(outdir, variant)
    years = sorted(f[:4] for f in os.listdir(os.path.join(base, "_rows")))
    for blk in blocks:
        os.makedirs(os.path.join(base, blk), exist_ok=True)
        for y in years:
            K = pd.read_parquet(os.path.join(base, "_rows", f"{y}.parquet"))
            dfs = [pd.read_parquet(os.path.join(base, "parts", p, f"{y}.parquet")) for p in BLOCK_PARTS[blk]]
            assert all(len(x) == len(K) for x in dfs), (blk, y)
            pd.concat([K] + dfs, axis=1).to_parquet(os.path.join(base, blk, f"{y}.parquet"), index=False)


def build(args, outdir, workers, variants, blocks):
    t0 = time.time(); order = register(blocks)
    jobs = [(v, "_rows") for v in variants if not os.path.isdir(os.path.join(outdir, v, "_rows"))] + [(v, p) for v in variants for p in order]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fut = {ex.submit(mm.write_rows if p == "_rows" else mm.run_part, args, v, *(() if p == "_rows" else (p,)), outdir): (v, p) for v, p in jobs}
        for f in as_completed(fut):
            print("done", f.result(), f"{time.time() - t0:.0f}s", flush=True)
    for v in variants:
        merge(outdir, v, blocks)
    print(f"merged {blocks}; total {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        panel, daily, vix, div, outdir = sys.argv[2:7]
        w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
        vs = sys.argv[sys.argv.index("--variants") + 1].split(",") if "--variants" in sys.argv else list(mm.VARIANTS)
        bl = sys.argv[sys.argv.index("--blocks") + 1].split(",")
        build((panel, daily, vix, div), outdir, w, vs, bl)
