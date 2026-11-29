"""Layer 2 - how price behaves at each approved level type vs random levels. PREREG_2026-11-21_layer2-level-behaviour.md.
python -I layer2_behaviour.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
A = A[A.d <= "2023-12-31"]
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
O, H, L, C = G["open"], G["high"], G["low"], G["close"]
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}
N_OF = {"15m": 5, "1h": 4, "4h": 3, "daily": 3}
WEEK = pd.PeriodIndex(pd.to_datetime(DAYS), freq="W-FRI"); MONTH = pd.PeriodIndex(pd.to_datetime(DAYS), freq="M")
rng = np.random.default_rng(5)


def make_bars(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    h = np.stack([H[:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([L[:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    c = C[:, ends].ravel(); day = np.repeat(np.arange(D), len(ends)); end = np.tile(np.array(ends), D)
    return dict(h=h, l=l, c=c, kend=day * 1000 + end)


SW = []                                                   # (type, price, key_known, key_broken)
for tf in TF_ENDS:
    b = make_bars(tf); N = N_OF[tf]; h, l = b["h"], b["l"]
    for i in range(N, len(h) - N):
        for kind, ok, p in (("R", h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max(), h[i]),
                            ("S", l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min(), l[i])):
            if not ok:
                continue
            after = b["c"][i + N + 1:]
            hit = np.where(after > p)[0] if kind == "R" else np.where(after < p)[0]
            kb = b["kend"][i + N + 1 + hit[0]] if len(hit) else 10 ** 9
            SW.append((f"swing {tf} {kind}", p, b["kend"][i + N], kb))
SW = pd.DataFrame(SW, columns=["type", "px", "kk", "kb"])


def profile(day_list):
    tp = np.concatenate([(H[i] + L[i] + C[i]) / 3 for i in day_list]); v = np.concatenate([G["volume"][i] for i in day_list])
    s = pd.Series(v).groupby(np.round(tp, 1)).sum().sort_index()
    if s.sum() <= 0:
        return None
    px, vol = s.index.values, s.values; p = int(np.argmax(vol)); lo = hi = p; tot = vol[p]
    while tot < 0.70 * vol.sum():
        up = vol[hi + 1] if hi + 1 < len(vol) else -1; dn = vol[lo - 1] if lo - 1 >= 0 else -1
        if up >= dn:
            hi += 1; tot += up
        else:
            lo -= 1; tot += dn
    return px[p], px[hi], px[lo]


def day_levels(i):
    out = [("PDH", H[i - 1].max(), 0), ("PDL", L[i - 1].min(), 0), ("PDC", C[i - 1, -1], 0),
           ("ORH", H[i, :30].max(), 30), ("ORL", L[i, :30].min(), 30)]
    pw = np.where(WEEK < WEEK[i])[0]
    if len(pw):
        wd = np.where(WEEK == WEEK[pw[-1]])[0]
        out += [("PWH", H[wd].max(), 0), ("PWL", L[wd].min(), 0)]
        vp = profile(list(wd))
        if vp:
            out += [("wPOC", vp[0], 0), ("wVAH", vp[1], 0), ("wVAL", vp[2], 0)]
    pm = np.where(MONTH < MONTH[i])[0]
    if len(pm):
        md = np.where(MONTH == MONTH[pm[-1]])[0]
        out += [("PMH", H[md].max(), 0), ("PML", L[md].min(), 0)]
    vp = profile([i - 1])
    if vp:
        out += [("POC", vp[0], 0), ("VAH", vp[1], 0), ("VAL", vp[2], 0)]
    return out


# ---------- normal-sized move M60 (Layer 1 volatility measure, scaled on 2022) ----------
lr = np.diff(np.log(np.c_[O[:, :1], C]), axis=1)
cs = np.cumsum(lr ** 2, axis=1)
rv = np.empty_like(cs)
for t in range(NM):
    a = cs[:, t] - (cs[:, t - 60] if t >= 60 else 0); rv[:, t] = np.sqrt(a * 60 / min(60, t + 1)) * 1e4
JB = np.arange(29, 330, 5)
act = np.abs(C[:, JB + 60] / C[:, JB] - 1) * 1e4
y22 = YEAR == "2022"
prof_s = np.nanmean(act[y22], axis=0) / np.nanmean(act[y22])
prof = np.interp(np.arange(NM), JB, prof_s)                          # time-of-day factor per minute
pred = rv * prof[None, :]
scale = np.median(act[y22]) / np.median(pred[y22][:, JB])
M60 = np.maximum(pred * scale, 3.0)                                  # bp, floor 3 bp
print(f"days {D} | swing levels {len(SW)} | M60 scale {scale:.2f} | median M60 {np.median(M60[:, 30:331]):.1f} bp")

# ---------- touches and outcomes ----------
REC = []                                                             # (day, type, fresh, side, out30, out60, minute, level)


def scan(i, typ, Lv, t0, t1, prior_touches):
    if not (t0 <= t1):
        return prior_touches
    c, hi, lo = C[i], H[i], L[i]
    band = Lv * 0.1 * M60[i] / 1e4
    t, lock = max(t0, 30), -1
    n_prev = prior_touches
    while t <= min(t1, 330):
        if t <= lock:
            t += 1; continue
        b = band[t]
        side = 1 if (c[t - 1] > Lv + b and lo[t] <= Lv + b) else -1 if (c[t - 1] < Lv - b and hi[t] >= Lv - b) else 0
        if side:
            res = []
            for Hz in (30, 60):
                m = Lv * M60[i, t] * np.sqrt(Hz / 60) / 1e4
                seg = side * (c[t:min(t + Hz, NM - 1) + 1] - Lv)
                a, bb = np.where(seg >= m)[0], np.where(seg <= -m)[0]
                fa, fb = (a[0] if len(a) else 10 ** 6), (bb[0] if len(bb) else 10 ** 6)
                res.append("hold" if fa < fb else "break" if fb < fa else "none")
            REC.append((i, typ, n_prev == 0, side, res[0], res[1], t, Lv))
            n_prev += 1; lock = t + 30
        t += 1
    return n_prev


touch_count = {}
for i in range(1, D):
    op = O[i, 0]; k0 = i * 1000
    for typ, Lv, t0 in day_levels(i):
        scan(i, typ, Lv, t0, 389, 0)
    s = SW[(SW.kk < k0 + 389) & (SW.kb > k0) & (np.abs(SW.px / op - 1) < 0.03)]
    for r in s.itertuples():
        t0 = max(0, r.kk - k0 + 1) if r.kk >= k0 else 0
        t1 = min(389, r.kb - k0 - 1) if r.kb < k0 + 1000 else 389
        key = (r.type, r.px, r.kk)
        touch_count[key] = scan(i, r.type, r.px, t0, t1, touch_count.get(key, 0))
    for Lv in rng.uniform(op * 0.985, op * 1.015, 200):
        scan(i, "RANDOM", Lv, 0, 389, 0)
R = pd.DataFrame(REC, columns=["day", "type", "fresh", "side", "o30", "o60", "minute", "level"])
R["year"] = YEAR[R.day]
R.to_csv(os.path.join(OUT, "layer2_touches_v2.csv.gz"), index=False)
print(f"touches recorded: {len(R):,} (random {int((R.type == 'RANDOM').sum()):,})")


def rates(df, col):
    return {k: (df[col] == k).mean() * 100 for k in ("hold", "break", "none")}


def day_t(df_t, df_r, col, what):
    a = df_t.groupby("day")[col].apply(lambda s: (s == what).mean())
    b = df_r.groupby("day")[col].apply(lambda s: (s == what).mean())
    d = (a - b.reindex(a.index)).dropna()
    return 100 * d.mean(), d.mean() / (d.std(ddof=1) + 1e-12) * np.sqrt(len(d)), len(d)


ORDER = ["PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL",
         "swing 15m R", "swing 15m S", "swing 1h R", "swing 1h S", "swing 4h R", "swing 4h S", "swing daily R", "swing daily S"]
lines = []
for col, hz in (("o60", 60), ("o30", 30)):
    lines.append(f"\n=============== HORIZON {hz} MINUTES ===============")
    for y in ("2022", "2023"):
        Ry = R[R.year == y]; rr = Ry[Ry.type == "RANDOM"]; rb = rates(rr, col)
        lines.append(f"\n{y}: RANDOM levels: {len(rr):,} touches | hold {rb['hold']:.1f}% | break {rb['break']:.1f}% | nothing clear {rb['none']:.1f}%")
        lines.append(f"  {'level':15s} {'touches':>7s} | {'hold':>6s} {'break':>6s} {'none':>6s} | hold vs random (t, days) | break vs random (t)")
        for typ in ORDER:
            tt = Ry[Ry.type == typ]
            if len(tt) < 20:
                lines.append(f"  {typ:15s} {len(tt):7d} | too few"); continue
            r_ = rates(tt, col); dh, th, nd = day_t(tt, rr, col, "hold"); db, tb, _ = day_t(tt, rr, col, "break")
            lines.append(f"  {typ:15s} {len(tt):7d} | {r_['hold']:5.1f}% {r_['break']:5.1f}% {r_['none']:5.1f}% | "
                         f"{dh:+5.1f} pts (t {th:+5.1f}, {nd} d) | {db:+5.1f} pts (t {tb:+5.1f})")
lines.append("\n=============== VERDICT (60 min; needs >= 3 pts and t >= 2 in the same direction in BOTH years) ===============")
VER = {}
for typ in ORDER:
    out = []
    for what in ("hold", "break"):
        ok = True; sgn = None; vals = []
        for y in ("2022", "2023"):
            Ry = R[R.year == y]; tt = Ry[Ry.type == typ]; rr = Ry[Ry.type == "RANDOM"]
            if len(tt) < 20:
                ok = False; break
            d_, t_, _ = day_t(tt, rr, "o60", what); vals.append((d_, t_))
            s_ = np.sign(d_)
            if abs(d_) < 3 or abs(t_) < 2 or (sgn is not None and s_ != sgn):
                ok = False
            sgn = s_
        if ok:
            out.append(f"{'MORE' if sgn > 0 else 'LESS'} {what.upper()} than random ({vals[0][0]:+.1f} / {vals[1][0]:+.1f} pts)")
    VER[typ] = "; ".join(out) if out else "no consistent difference from random"
    lines.append(f"  {typ:15s}: {VER[typ]}")
lines.append("\n=============== FRESH (first touch) vs TESTED (touched before), 60 min, both years pooled ===============")
rr = R[R.type == "RANDOM"]; rb = rates(rr, "o60")
for typ in ORDER:
    tt = R[R.type == typ]
    if len(tt) < 40:
        continue
    f_, s_ = tt[tt.fresh], tt[~tt.fresh]
    if len(f_) >= 20 and len(s_) >= 20:
        a, b = rates(f_, "o60"), rates(s_, "o60")
        lines.append(f"  {typ:15s} fresh {len(f_):5d}: hold {a['hold']:5.1f}% break {a['break']:5.1f}% | tested {len(s_):5d}: hold {b['hold']:5.1f}% break {b['break']:5.1f}%"
                     f"   (random: hold {rb['hold']:.1f}% break {rb['break']:.1f}%)")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer2_behaviour_report.txt"), "w", encoding="utf-8").write(
    "LAYER 2 - LEVEL BEHAVIOUR vs RANDOM, SPY 2022 / 2023 (PREREG_2026-11-21_layer2-level-behaviour.md)\n" + txt)
