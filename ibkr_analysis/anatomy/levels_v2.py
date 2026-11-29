"""Layer 2 v2 - support / resistance levels drawn the way a trader draws them, for the owner's eye check (no testing here).
Levels (all known live: only past data):
  swing levels  - confirmed swing highs (resistance) / lows (support) from Layer 1 (N: 15m 5, 1h 4, 4h 3, daily 3), drawn from
                  the swing bar until a close of that timeframe goes through them ("broken")
  watched       - prior day high / low / close, opening range (9:30-10:00) high / low, prior week high / low, prior month high / low
  volume        - prior day and prior week volume profile: POC (price with most volume), value area high / low (70% of volume
                  around the POC)
python -I levels_v2.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}                 # Layer 1 frozen
WEEK = pd.PeriodIndex(pd.to_datetime(DAYS), freq="W-FRI"); MONTH = pd.PeriodIndex(pd.to_datetime(DAYS), freq="M")


def make_bars(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    c = G["close"][:, ends].ravel()
    day = np.repeat(np.arange(D), len(ends)); end = np.tile(np.array(ends), D); st = np.tile(np.array(starts), D)
    return dict(o=o, h=h, l=l, c=c, day=day, end=end, start=st, kend=day * 1000 + end, kstart=day * 1000 + st)


def swing_points(b, N):
    h, l = b["h"], b["l"]; piv = []
    for i in range(N, len(h) - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i, "L", l[i]))
    return piv


BARS = {tf: make_bars(tf) for tf in TF_ENDS}
# swing levels: (tf, kind, price, key_from, key_broken_or_inf)
SWING_LV = []
for tf in ("15m", "1h", "4h", "daily"):
    b = BARS[tf]; N = N_OF[tf]
    for i, k, p in swing_points(b, N):
        after = b["c"][i + N + 1:]                                     # breaks only count once the swing is known
        hit = np.where(after > p)[0] if k == "H" else np.where(after < p)[0]
        kb = b["kend"][i + N + 1 + hit[0]] if len(hit) else 10 ** 9
        SWING_LV.append((tf, k, p, b["kstart"][i], kb))


def profile(day_list):
    tp = np.concatenate([(G["high"][i] + G["low"][i] + G["close"][i]) / 3 for i in day_list])
    v = np.concatenate([G["volume"][i] for i in day_list])
    s = pd.Series(v).groupby(np.round(tp, 1)).sum().sort_index()
    if s.sum() <= 0:
        return None
    px, vol = s.index.values, s.values; p = int(np.argmax(vol)); lo = hi = p; tot = vol[p]
    while tot < 0.70 * vol.sum():                                     # standard value area: grow from the POC
        up = vol[hi + 1] if hi + 1 < len(vol) else -1; dn = vol[lo - 1] if lo - 1 >= 0 else -1
        if up >= dn:
            hi += 1; tot += up
        else:
            lo -= 1; tot += dn
    return px[p], px[hi], px[lo]


def day_levels(i):
    """watched + volume levels that apply DURING day i, with the key they become known."""
    if i == 0:
        return []
    out = []; k0, k1 = i * 1000, i * 1000 + 389
    pH, pL, pC = G["high"][i - 1].max(), G["low"][i - 1].min(), G["close"][i - 1, -1]
    out += [("PDH", pH, k0), ("PDL", pL, k0), ("PDC", pC, k0)]
    out += [("ORH", G["high"][i, :30].max(), k0 + 29), ("ORL", G["low"][i, :30].min(), k0 + 29)]
    pw = np.where(WEEK < WEEK[i])[0]
    if len(pw):
        wd = np.where(WEEK == WEEK[pw[-1]])[0]
        out += [("PWH", G["high"][wd].max(), k0), ("PWL", G["low"][wd].min(), k0)]
        vp = profile(list(wd))
        if vp:
            out += [("wPOC", vp[0], k0), ("wVAH", vp[1], k0), ("wVAL", vp[2], k0)]
    pm = np.where(MONTH < MONTH[i])[0]
    if len(pm):
        md = np.where(MONTH == MONTH[pm[-1]])[0]
        out += [("PMH", G["high"][md].max(), k0), ("PML", G["low"][md].min(), k0)]
    vp = profile([i - 1])
    if vp:
        out += [("POC", vp[0], k0), ("VAH", vp[1], k0), ("VAL", vp[2], k0)]
    return [(n, p, kf, k1) for n, p, kf in out]


STY = {"15m": (1.0, 0.55), "1h": (1.6, 0.65), "4h": (2.4, 0.75), "daily": (3.4, 0.85)}


def watched_style(name):
    if name in ("POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"):
        return "#ef6c00", "2,3", 1.3
    if name in ("ORH", "ORL"):
        return "#7b1fa2", "6,3", 1.4
    return "#1565c0", "6,3", 1.4


def chart(tf, d_lo, d_hi, show_swing_tfs, show_watched, title):
    b = BARS[tf]; sel = np.where((b["day"] >= d_lo) & (b["day"] <= d_hi))[0]; lo, hi = sel[0], sel[-1] + 1
    keys = b["kend"][lo:hi]; n = hi - lo
    pmin, pmax = b["l"][lo:hi].min(), b["h"][lo:hi].max(); pad = (pmax - pmin) * 0.06; pmin -= pad; pmax += pad
    W, Hh, top = 1180, 420, 30
    xw = (W - 120) / n; X = lambda j: 50 + (j + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (Hh - top - 30)
    xi = lambda key: int(np.clip(np.searchsorted(keys, key, side="left"), 0, n - 1))
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="18" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 5):
        s.append(f'<line x1="50" x2="{W - 70}" y1="{Y(q):.1f}" y2="{Y(q):.1f}" stroke="#f0f0f0"/><text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    if tf in ("1m", "15m", "1h"):
        for j in range(1, n):
            if b["day"][lo + j] != b["day"][lo + j - 1]:
                s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{Hh - 30}" stroke="#ccc" stroke-dasharray="3,3"/>')
    lines, labels = [], []
    for ltf, k, p, kf, kb in SWING_LV:
        if ltf not in show_swing_tfs or not (pmin < p < pmax) or kb < keys[0] or kf > keys[-1]:
            continue
        x0, x1 = X(xi(kf)) - xw / 2, X(xi(min(kb, keys[-1]))) + xw / 2
        w, op = STY[ltf]; col = "#c62828" if k == "H" else "#2e7d32"
        lines.append(f'<line x1="{x0:.1f}" x2="{x1:.1f}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="{col}" stroke-width="{w}" opacity="{op}"/>')
        labels.append((x1, Y(p), f"{ltf} {'R' if k == 'H' else 'S'}", col))
    if show_watched:
        for dd in range(d_lo, d_hi + 1):
            for name, p, kf, kt in day_levels(dd):
                if name not in show_watched or not (pmin < p < pmax):
                    continue
                col, dash, w = watched_style(name)
                x0, x1 = X(xi(kf)) - xw / 2, X(xi(kt)) + xw / 2
                lines.append(f'<line x1="{x0:.1f}" x2="{x1:.1f}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" opacity="0.9"/>')
                if dd == d_hi or tf in ("1m", "15m"):
                    labels.append((x1, Y(p), name, col))
    for j in range(n):
        k = lo + j; up = b["c"][k] >= b["o"][k]; col = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(b["h"][k]):.1f}" y2="{Y(b["l"][k]):.1f}" stroke="{col}" stroke-width="1"/>')
        y0, y1 = sorted((Y(b["o"][k]), Y(b["c"][k])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.5):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 1):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{col}"/>')
    s += lines
    for x, y, t, c in labels:
        s.append(f'<text x="{min(x + 2, W - 68):.1f}" y="{y + 3:.1f}" font-size="9" fill="{c}" font-weight="600">{t}</text>')
    s.append(f'<text x="50" y="{Hh - 8}" font-size="10" fill="#555">'
             f'<tspan fill="#c62828" font-weight="700">red solid = resistance</tspan> (swing high) / '
             f'<tspan fill="#2e7d32" font-weight="700">green solid = support</tspan> (swing low), thicker = higher timeframe, line stops where a close breaks it | '
             f'<tspan fill="#1565c0">blue dashed = prior day / week / month high, low, close</tspan> | <tspan fill="#7b1fa2">purple = opening range</tspan> | '
             f'<tspan fill="#ef6c00">orange dotted = volume POC / value area</tspan></text>')
    s.append("</svg>")
    return "\n".join(s)


def level_table(i):
    """all levels active at 10:00 on day i, sorted by price, for checking numbers."""
    k = i * 1000 + 30; rows = []
    for ltf, kind, p, kf, kb in SWING_LV:
        if kf <= k < kb and ltf != "15m":
            rows.append((p, f"{ltf} swing {'high (resistance)' if kind == 'H' else 'low (support)'}"))
    for name, p, kf, kt in day_levels(i):
        rows.append((p, name))
    px = G["close"][i, 29]; rows = sorted([r for r in rows if abs(r[0] / px - 1) < 0.03], reverse=True)
    t = [f"<table style='font-size:12px;border-collapse:collapse;margin:6px 0 20px'><tr><th style='text-align:left;padding:2px 10px'>price</th>"
         f"<th style='text-align:left;padding:2px 10px'>level (active at 10:00 on {DAYS[i]}, within 3% of price {px:.2f})</th></tr>"]
    shown = False
    for p, name in rows:
        if not shown and p < px:
            t.append(f"<tr><td style='padding:2px 10px;color:#000'><b>{px:.2f}</b></td><td style='padding:2px 10px'><b>price at 10:00</b></td></tr>"); shown = True
        t.append(f"<tr><td style='padding:2px 10px'>{p:.2f}</td><td style='padding:2px 10px'>{name}</td></tr>")
    t.append("</table>")
    return "".join(t)


NAMES = {"PDH": "prior day high", "PDL": "prior day low", "PDC": "prior day close", "ORH": "opening range high (9:30-10:00)",
         "ORL": "opening range low", "PWH": "prior week high", "PWL": "prior week low", "PMH": "prior month high",
         "PML": "prior month low", "POC": "prior day point of control (most volume)", "VAH": "prior day value area high",
         "VAL": "prior day value area low", "wPOC": "prior week POC", "wVAH": "prior week value area high", "wVAL": "prior week value area low"}
SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Support Resistance Check</title><style>body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:30px}h3{font-size:14px;margin:14px 0 4px}"
        "p,li{font-size:14px;line-height:1.5}</style></head><body>",
        "<h1>Layer 2 - support and resistance on SPY: are these the levels you would draw?</h1>",
        "<p><b>Swing levels</b> come from Layer 1's swings: every confirmed swing high is a resistance line (red), every swing low a "
        "support line (green). Thicker line = higher timeframe (15m thin, 1h, 4h, daily thickest). A line starts at the swing and stops "
        "where a candle of that timeframe closes through it. <b>Watched levels</b> (blue dashed): prior day high / low / close (PDH, PDL, PDC), "
        "prior week (PWH, PWL), prior month (PMH, PML). <b>Opening range</b> (purple): high and low of 9:30-10:00, drawn from 10:00. "
        "<b>Volume levels</b> (orange dotted): from the prior day's (and week's) volume at each price: POC = the price with the most "
        "volume, VAH / VAL = the edges of the zone holding 70% of the volume. Each chart only shows the levels that matter at that zoom.</p>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    html.append("<h3>Daily (150 days): daily swing levels + prior month high / low</h3>")
    html.append(chart("daily", max(0, e - 149), e, {"daily"}, {"PMH", "PML"}, f"daily bars to {snap}"))
    html.append("<h3>1-hour (20 days): daily, 4h and 1h swing levels + prior week high / low</h3>")
    html.append(chart("1h", max(0, e - 19), e, {"daily", "4h", "1h"}, {"PWH", "PWL"}, f"1h bars to {snap}"))
    html.append("<h3>15-minute (5 days): swing levels of all timeframes + prior day high / low / close + opening range + prior day volume levels</h3>")
    html.append(chart("15m", max(0, e - 4), e, {"daily", "4h", "1h", "15m"}, {"PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL"}, f"15m bars to {snap}"))
    html.append(f"<h3>1-minute ({snap}): every level in play that day</h3>")
    html.append(chart("1m", e, e, {"daily", "4h", "1h", "15m"}, set(NAMES), f"1m bars, {snap}"))
    html.append(level_table(e))
html.append("<p>Abbreviations: " + "; ".join(f"<b>{k}</b> {v}" for k, v in NAMES.items()) + ".</p></body></html>")
open(os.path.join(OUT, "levels_charts.html"), "w", encoding="utf-8").write("\n".join(html))
print(f"swing levels: {len(SWING_LV)} | written levels_charts.html")
