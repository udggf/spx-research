r"""Layer 3 step 3c part 1 v2 - volume SEQUENCES with the owner's CAUTION checks for reversals (owner 22 Nov, confirm within 3 candles):
  confirmed (a close beyond the opposite end of the sequence within 3 candles; 1m / 15m same day) -> code + "c" on that candle
  against the bigger trend (next timeframe up is in a CONFIRMED trend against the signal, Weis guideline 4) -> "!"
  climax failure (volume >= 2.5x in the sequence and the next candle closes beyond the sequence in the OLD direction, Coulling) -> "x"
Earlier description: volume SEQUENCES over several candles (identification only, for the owner's eye check).
Rules from research\books\BOOKS_L3_momentum_volume.md; [s] = the extraction's suggested number where the book gives none.
  SV  stopping volume (3.13, Coulling): in a Layer 1 DOWN state, 3 candles [s] with average relative volume >= 1.5, volume rising
      (candle 3 > candle 1), bodies narrowing (candle 3 < candle 1), lower wicks averaging >= 40% of the range           -> book: bottoming
  TV  topping-out volume (3.13): mirror in an UP state with upper wicks                                                -> book: topping
  ST  successful test of supply (3.14): UP state, narrow body (<= 35% of range), lower wick >= 50%, low below the previous low,
      LOW volume (<= 0.7x)                                                                                               -> book: go higher
  STx failed test of supply: same candle on HIGH volume (>= 1.4x)                                                       -> book: back into the range
  DT / DTx test of demand / failed test (mirror: DOWN state, upper wick, high above the previous high)
  WV- / WV+  wave volume divergence (3.11, Coulling): a new higher high (WV-) / lower low (WV+) made on LOWER average relative
      volume than the previous leg in the same direction (legs = frozen Layer 1 swings)                                   -> book: trend tiring
  SOT- / SOT+ shortening of the thrust (3.21, Weis): 3rd higher high gained less than the 2nd (SOT-), or 3rd lower low less than
      the 2nd (SOT+); 'h' = on heavier wave volume, 'l' = on lighter                                                    -> book: exhaustion
Everything is flagged on the bar where it is KNOWN (swings: when confirmed, N bars after the swing).
python -I sequences_v1.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}
CODES = {"SV": ("stopping volume", 1), "TV": ("topping-out volume", -1), "ST": ("successful test of supply (low volume)", 1),
         "STx": ("FAILED test of supply (high volume)", -1), "DT": ("successful test of demand (low volume)", -1),
         "DTx": ("FAILED test of demand (high volume)", 1), "WV-": ("higher high on lower wave volume", -1),
         "WV+": ("lower low on lower wave volume", 1), "SOT-h": ("up-thrust shortening, heavier wave volume", -1),
         "SOT-l": ("up-thrust shortening, lighter wave volume", -1), "SOT+h": ("down-thrust shortening, heavier wave volume", 1),
         "SOT+l": ("down-thrust shortening, lighter wave volume", 1)}


def slot_median(x):
    out = np.full(x.shape, np.nan)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def swings_and_state(h, l, c, N):
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, i, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, i, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            (Hs if piv[j][2] == "H" else Ls).append(piv[j][3]); j += 1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return piv, st


TF = {}
STATE = {}
EVENTS = {}
lines = ["STEP 3c (part 1) - VOLUME SEQUENCES RECORDED, SPY 2016-2023, average number per year", ""]
for tf, ends in TF_ENDS.items():
    print(f"recording {tf} ...", flush=True)
    starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    rv = (v / slot_median(v)).ravel(); n = len(c)
    piv, st = swings_and_state(h, l, c, N_OF[tf])
    B, R = np.abs(c - o), h - l; Rs = np.where(R > 0, R, np.nan)
    U, Lw = (h - np.maximum(o, c)) / Rs, (np.minimum(o, c) - l) / Rs
    sh = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]
    F = {k: np.zeros(n, bool) for k in CODES}
    W0 = {k: np.full(n, -1) for k in CODES}   # first bar of each event's sequence window
    m3 = (rv + sh(rv, 1) + sh(rv, 2)) / 3
    seq = (m3 >= 1.5) & (rv > sh(rv, 2)) & (B < sh(B, 2))
    F["SV"] = seq & ((Lw + sh(Lw, 1) + sh(Lw, 2)) / 3 >= 0.40) & (sh(st.astype(float), 3) < 0)
    F["TV"] = seq & ((U + sh(U, 1) + sh(U, 2)) / 3 >= 0.40) & (sh(st.astype(float), 3) > 0)
    W0["SV"][:] = np.arange(n) - 2; W0["TV"][:] = np.arange(n) - 2
    narrow = B / Rs <= 0.35
    sup = narrow & (Lw >= 0.5) & (l < sh(l, 1)) & (sh(st.astype(float), 1) > 0)
    dem = narrow & (U >= 0.5) & (h > sh(h, 1)) & (sh(st.astype(float), 1) < 0)
    F["ST"], F["STx"] = sup & (rv <= 0.7), sup & (rv >= 1.4)
    F["DT"], F["DTx"] = dem & (rv <= 0.7), dem & (rv >= 1.4)
    for k in ("ST", "STx", "DT", "DTx"):
        W0[k][:] = np.arange(n)
    # legs between consecutive confirmed pivots of opposite type, wave volume = mean relative volume over the leg
    P = sorted([(p[1], p[0], p[2], p[3]) for p in piv])        # (pivot bar, known bar, kind, price) in time order
    alt = []
    for p in P:                                                 # keep alternating H / L (keep the more extreme of repeats)
        if alt and alt[-1][2] == p[2]:
            if (p[2] == "H" and p[3] > alt[-1][3]) or (p[2] == "L" and p[3] < alt[-1][3]):
                alt[-1] = p
            continue
        alt.append(p)
    rv0 = np.nan_to_num(rv, nan=1.0)
    legs = {"H": [], "L": []}; piv_bar = {"H": [], "L": []}                                   # list of (end price, wave vol, known bar) per leg ending at H / L
    for a, b in zip(alt[:-1], alt[1:]):
        wvol = rv0[a[0] + 1:b[0] + 1].mean() if b[0] > a[0] else rv0[b[0]]
        legs[b[2]].append((b[3], wvol, b[1], a[3])); piv_bar[b[2]].append(b[0])
    for kind, sgn in (("H", 1), ("L", -1)):
        L_ = legs[kind]; b_pivot = piv_bar[kind]
        for k in range(1, len(L_)):
            pe, wv, kb, start = L_[k]; pe0, wv0, _, _ = L_[k - 1]
            if kb >= n:
                continue
            if sgn * (pe - pe0) > 0 and wv < wv0:
                F["WV-" if kind == "H" else "WV+"][kb] = True; W0["WV-" if kind == "H" else "WV+"][kb] = b_pivot[k]
            if k >= 2:
                pe00 = L_[k - 2][0]
                if sgn * (pe0 - pe00) > 0 and sgn * (pe - pe0) > 0 and sgn * (pe - pe0) < sgn * (pe0 - pe00):
                    code = ("SOT-" if kind == "H" else "SOT+") + ("h" if wv > wv0 else "l")
                    F[code][kb] = True; W0[code][kb] = b_pivot[k]
    valid = np.isfinite(rv)
    for k in F:
        F[k] &= valid
    day = np.repeat(np.arange(D), nb); bar = np.tile(np.arange(nb), D)
    STATE[tf] = (st, day * 1000 + np.tile(np.array(ends), D))
    EV = []
    for k, (name, dsg) in CODES.items():
        for t in np.where(F[k])[0]:
            w0 = max(int(W0[k][t]), 0)
            hi_, lo_ = h[w0:t + 1].max(), l[w0:t + 1].min(); vmax = np.nanmax(rv[w0:t + 1])
            conf = -1
            for u in range(t + 1, min(t + 4, n)):
                if tf in ("1m", "15m") and day[u] != day[t]:
                    break
                if (dsg > 0 and c[u] > hi_) or (dsg < 0 and c[u] < lo_):
                    conf = u
                    break
            nxt = t + 1 if t + 1 < n and (tf not in ("1m", "15m") or day[t + 1] == day[t]) else -1
            climax = bool(vmax >= 2.5 and nxt >= 0 and ((dsg > 0 and c[nxt] < lo_) or (dsg < 0 and c[nxt] > hi_)))
            EV.append((t, k, dsg, conf, climax))
    EVENTS[tf] = EV
    lab = np.full(n, "", dtype=object)
    for k in CODES:
        idx = np.where(F[k])[0]; lab[idx] = [x + ("|" if x else "") + k for x in lab[idx]]
    has = lab != ""
    pd.DataFrame({"date": DAYS[day[has]], "bar": bar[has], "end_minute": np.array(ends)[bar[has]] + 571, "codes": lab[has]}).to_csv(
        os.path.join(OUT, f"sequences_flags_{tf}.csv.gz"), index=False)
    TF[tf] = dict(o=o, h=h, l=l, c=c, v=v.ravel(), rv=rv, lab=lab, day=day)
    lines.append(f"{tf:6s}: " + " | ".join(f"{k} {F[k].sum() / 8:.0f}" for k in CODES))
UPTF = {"1m": "15m", "15m": "1h", "1h": "4h", "4h": "daily", "daily": None}
lines.append("\nCAUTION CHECKS (owner 22 Nov): share confirmed within 3 candles | share against a confirmed bigger-timeframe trend | climax failures")
for tf in TF_ENDS:
    st, key = STATE[tf]; up = UPTF[tf]; rows = []
    for t, k, dsg, conf, climax in EVENTS[tf]:
        against = False
        if up:
            sh_, kh = STATE[up]; j = np.searchsorted(kh, key[t], side="right") - 1
            against = bool(j >= 0 and sh_[j] == -2 * dsg)
        rows.append(dict(tf=tf, date=DAYS[TF[tf]["day"][t]], bar_index=t, code=k, direction=dsg, confirmed_index=conf,
                         against_bigger_tf=against, climax_failure=climax))
        if conf >= 0:
            tag = k + "c" + ("!" if against else "")
            TF[tf]["lab"][conf] = TF[tf]["lab"][conf] + ("|" if TF[tf]["lab"][conf] else "") + tag
        if climax and t + 1 < len(TF[tf]["lab"]):
            TF[tf]["lab"][t + 1] = TF[tf]["lab"][t + 1] + ("|" if TF[tf]["lab"][t + 1] else "") + k + "x"
    R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, f"sequences_events_{tf}.csv.gz"), index=False)
    if len(R):
        g = R.groupby("code").agg(n=("code", "size"), conf=("confirmed_index", lambda x: (x >= 0).mean()),
                                  ag=("against_bigger_tf", "mean"), cx=("climax_failure", "sum"))
        lines.append(f"{tf:6s}: " + " | ".join(f"{k} {100 * r.conf:.0f}% conf, {100 * r.ag:.0f}% against, {int(r.cx)} climax-fail" for k, r in g.iterrows()))
lines.append("\nCodes: " + "; ".join(f"{k} = {v[0]}" for k, v in CODES.items()) + ". Suffix c = confirmed (on the confirming candle), "
             "! = confirmed but against a confirmed bigger-timeframe trend, x = climax failure (on the next candle).")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "sequences_counts_v2.txt"), "w", encoding="utf-8").write(txt)

VCOL = lambda r: "#d32f2f" if r >= 2.5 else "#fb8c00" if r >= 1.5 else "#b0bec5" if r <= 0.7 else "#78909c"


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; idx = np.where((T["day"] >= d_lo) & (T["day"] <= d_hi))[0]; n = len(idx)
    W, Hh, top, pbot, vtop, vbot = 1180, 380, 26, 250, 262, 360
    o, h, l, c, v, rv, lab, day = (T[k][idx] for k in ("o", "h", "l", "c", "v", "rv", "lab", "day"))
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.12; pmin -= pad; pmax += pad; vmax = v.max() * 1.05
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top); YV = lambda x: vbot - x / vmax * (vbot - vtop)
    fs = 9 if xw >= 6 else 7
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    for j in range(n):
        if tf != "daily" and j and day[j] != day[j - 1]:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{vbot}" stroke="#ccc" stroke-dasharray="3,3"/>')
        cc = "#26a69a" if c[j] >= o[j] else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        s.append(f'<rect x="{X(j) - max(xw * 0.4, 0.4):.1f}" y="{YV(v[j]):.1f}" width="{max(xw * 0.8, 0.8):.1f}" height="{vbot - YV(v[j]):.1f}" fill="{VCOL(rv[j]) if np.isfinite(rv[j]) else "#eee"}"/>')
        if lab[j]:
            codes = lab[j].split("|")
            base = lambda k: k if k in CODES else k.rstrip("!").rstrip("x").rstrip("c")
            ups = [k for k in codes if CODES[base(k)][1] > 0]; dns = [k for k in codes if CODES[base(k)][1] < 0]
            for grp, y0_, step, col in ((ups, Y(l[j]) + fs + 2, fs + 1, "#1b5e20"), (dns, Y(h[j]) - 4, -(fs + 1), "#b71c1c")):
                for r, k in enumerate(grp):
                    sfx = k not in CODES
                    cl = "#9e9e9e" if (sfx and k.endswith("x")) else ("#ef6c00" if k.endswith("!") else col)
                    op = "1" if sfx else "0.4"
                    s.append(f'<text x="{X(j):.1f}" y="{y0_ + r * step:.1f}" font-size="{fs}" text-anchor="middle" fill="{cl}" opacity="{op}" font-weight="700">{k}</text>')
    s.append("</svg>")
    return "\n".join(s)


SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
legend = "".join(f"<tr><td><b style='color:{'#1b5e20' if v[1] > 0 else '#b71c1c'}'>{k}</b></td><td>{v[0]}</td></tr>" for k, v in CODES.items())
doc = __doc__.split("Everything is flagged")[0].split("\n", 2)[2].replace("<", "&lt;")
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Volume Sequence Caution</title><style>:root{color-scheme:light}body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}"
        "p{font-size:14px;line-height:1.5}table{font-size:12px;border-collapse:collapse;background:#fff}td{padding:2px 10px;border-bottom:1px solid #eee}"
        "pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto;white-space:pre-wrap}</style></head><body>",
        "<h1>Step 3c - volume sequences over several candles: do these look right?</h1>",
        "<p><b>Caution checks (your rule):</b> a FAINT code = the sequence appeared but is not confirmed yet; the same code ending in <b>c</b> "
        "(solid) = confirmed, placed on the candle that closed beyond the other end of the sequence within 3 candles; "
        "<b style='color:#ef6c00'>orange, ending in !</b> = confirmed but against a confirmed trend on the next bigger timeframe; "
        "<b style='color:#9e9e9e'>grey, ending in x</b> = climax failure (very heavy volume and the next candle kept going the old way). "
        "Green codes (below candles) are sequences the books call bullish, red (above) bearish. Each code sits on the candle where the "
        "sequence is complete and known (swing-based codes appear when the swing is confirmed, a few candles after the turn). Volume bars "
        "coloured as in step 3a.</p><table><tr><th>code</th><th>meaning</th></tr>" + legend + "</table>",
        "<pre>" + doc + "</pre><pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 120), ("4h", 40), ("1h", 12), ("15m", 4), ("1m", 1)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(25, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("</body></html>")
open(os.path.join(OUT, "sequences_charts_v2.html"), "w", encoding="utf-8").write("\n".join(html))
print("written sequences_charts_v2.html")
