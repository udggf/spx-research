"""Layer 3 step 3a v2 (owner 21 Nov: MEDIAN of the same time slot over the last 20 periods) - volume baseline (relative volume by time of day) on 1m / 15m / 1h / 4h / daily SPY bars, for the owner's
eye check. Normal volume of a bar = average volume of the SAME time slot over the previous 20 trading days (books: Shannon 20-period
MA, Dormeier 20-period bands; done per time slot because of the intraday U-shape). Relative volume RVOL = volume / normal.
Classes: low <= 0.7 | normal | high >= 1.5 (Shannon) | ultra-high >= 2.5 (Coulling suggestion); surge flag = volume above
normal + 2 SD of that slot (Dormeier). Past data only.
python -I volume_v1.py <spy 1m parquet> <out dir>"""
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
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}


def tf_arrays(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    c = G["close"][:, ends]
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    norm = np.full_like(v, np.nan); sd = np.full_like(v, np.nan)
    for i in range(20, D):
        norm[i] = np.median(v[i - 20:i], 0); sd[i] = v[i - 20:i].std(0, ddof=1)
    rvol = v / norm; surge = v > norm + 2 * sd
    cls = np.where(rvol >= 2.5, 3, np.where(rvol >= 1.5, 2, np.where(rvol <= 0.7, 0, 1)))
    roll = pd.Series(v.ravel()).rolling(20).median().shift(1).values.reshape(v.shape)
    return dict(o=o, h=h, l=l, c=c, v=v, norm=norm, rvol=rvol, surge=surge, cls=cls, starts=starts, ends=ends, roll=roll)


TF = {tf: tf_arrays(tf) for tf in TF_ENDS}
COL = {0: "#b0bec5", 1: "#78909c", 2: "#fb8c00", 3: "#d32f2f"}
LAB = {0: "low (<= 0.7x)", 1: "normal", 2: "high (>= 1.5x)", 3: "ultra-high (>= 2.5x)"}


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; nb = len(T["ends"])
    rows = [(i, k) for i in range(d_lo, d_hi + 1) for k in range(nb)]
    n = len(rows); W, Hh = 1180, 400; top, pbot, vtop, vbot = 26, 230, 250, 372
    o = np.array([T["o"][i, k] for i, k in rows]); h = np.array([T["h"][i, k] for i, k in rows])
    l = np.array([T["l"][i, k] for i, k in rows]); c = np.array([T["c"][i, k] for i, k in rows])
    v = np.array([T["v"][i, k] for i, k in rows]); nm = np.array([T["norm"][i, k] for i, k in rows])
    cl = np.array([T["cls"][i, k] for i, k in rows]); sg = np.array([T["surge"][i, k] for i, k in rows])
    rl = np.array([T["roll"][i, k] for i, k in rows])
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.05; pmin -= pad; pmax += pad
    vmax = max(v.max(), np.nanmax(nm)) * 1.05
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    YV = lambda x: vbot - x / vmax * (vbot - vtop)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    s.append(f'<text x="4" y="{vtop + 10}" font-size="10" fill="#999">volume</text>')
    for j, (i, k) in enumerate(rows):
        if tf in ("1m", "15m", "1h", "4h") and j and rows[j - 1][0] != i:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{vbot}" stroke="#ccc" stroke-dasharray="3,3"/>')
        up = c[j] >= o[j]; cc = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        s.append(f'<rect x="{X(j) - max(xw * 0.4, 0.4):.1f}" y="{YV(v[j]):.1f}" width="{max(xw * 0.8, 0.8):.1f}" height="{vbot - YV(v[j]):.1f}" fill="{COL[cl[j]]}"/>')
        if sg[j]:
            s.append(f'<circle cx="{X(j):.1f}" cy="{YV(v[j]) - 4:.1f}" r="{2.2 if xw > 3 else 1.5}" fill="#6a1b9a"/>')
    pts = " ".join(f"{X(j):.1f},{YV(nm[j]):.1f}" for j in range(n) if np.isfinite(nm[j]))
    s.append(f'<polyline points="{pts}" fill="none" stroke="#1565c0" stroke-width="1.3" stroke-dasharray="4,2"/>')
    if tf != "daily":
        pr = " ".join(f"{X(j):.1f},{YV(min(rl[j], vmax)):.1f}" for j in range(n) if np.isfinite(rl[j]))
        s.append(f'<polyline points="{pr}" fill="none" stroke="#2e7d32" stroke-width="1" opacity="0.8"/>')
    s.append(f'<text x="55" y="{Hh - 8}" font-size="10" fill="#555">volume bars: '
             + " | ".join(f'<tspan fill="{COL[k]}" font-weight="700">{LAB[k]}</tspan>' for k in (0, 1, 2, 3))
             + ' | <tspan fill="#6a1b9a" font-weight="700">dot = above normal + 2 SD (surge)</tspan> | '
               '<tspan fill="#1565c0">blue dashed = normal for that time of day (median of the last 20 periods at that time)</tspan>'
               + (' | <tspan fill="#2e7d32">green = plain 20-bar median (platform style, for comparison only)</tspan>' if tf != "daily" else '') + '</text>')
    s.append("</svg>")
    return "\n".join(s)


# ---------------- summary numbers ----------------
lines = ["STEP 3a - VOLUME BASELINE (SPY 2022-2023; first 20 days have no baseline)", ""]
for tf, T in TF.items():
    ok = np.isfinite(T["rvol"])
    for y in ("2022", "2023"):
        m = ok & (YEAR == y)[:, None]
        sh = " | ".join(f"{LAB[k]} {100 * (T['cls'][m] == k).mean():4.1f}%" for k in (0, 1, 2, 3))
        lines.append(f"{tf:6s} {y}: {sh} | surge (+2 SD) {100 * T['surge'][m].mean():4.1f}% | median RVOL {np.median(T['rvol'][m]):.2f}")
lines.append("\nWhy per time slot: raw 15-minute volume by time of day vs the day's average (2022-23), and relative volume after the adjustment")
T = TF["15m"]; ok = np.isfinite(T["rvol"]).all(1)
raw = T["v"][ok] / T["v"][ok].mean(1, keepdims=True)
for k in range(0, 26, 2):
    hh, mm = divmod(570 + T["starts"][k], 60)
    lines.append(f"  {hh:02d}:{mm:02d}  raw volume {raw[:, k].mean():4.2f}x the day's average | relative volume (adjusted) average {np.nanmean(T['rvol'][ok][:, k]):4.2f}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "volume_summary_v2.txt"), "w", encoding="utf-8").write(txt)

SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Volume Baseline Check</title><style>body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;margin:0;"
        "padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}p{font-size:14px;line-height:1.5}"
        "pre{font-size:12px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto}</style></head><body>",
        "<h1>Layer 3 step 3a (v2, median baseline) - is 'big volume' marked where you would call it big?</h1>",
        "<p>Each volume bar is compared with the <b>normal volume for that time of day</b> (blue dashed line = median of the same time slot "
        "over the previous 20 periods; green line = plain 20-bar median as most chart platforms show it, for comparison only). That way the always-busy open and close are not automatically 'big'. Colours: "
        "<b style='color:#b0bec5'>light grey = low</b> (0.7x normal or less), <b style='color:#78909c'>grey = normal</b>, "
        "<b style='color:#fb8c00'>orange = high</b> (1.5x normal or more, Shannon's 'high-volume event'), "
        "<b style='color:#d32f2f'>red = ultra-high</b> (2.5x or more). <b style='color:#6a1b9a'>Purple dot</b> = above normal + 2 standard "
        "deviations (Dormeier's 'statistical surge').</p>",
        "<pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 150), ("4h", 40), ("1h", 15), ("15m", 5), ("1m", 1)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(20, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("<h2>Two news days at 1-minute (big scheduled events)</h2>")
for d, what in (("2023-12-13", "FOMC decision at 14:00, press conference 14:30"), ("2023-11-14", "CPI release at 08:30, before the open")):
    html.append(f"<h3>{d}: {what}</h3>" + chart("1m", di[d], di[d], f"1m bars, {d}"))
html.append("</body></html>")
open(os.path.join(OUT, "volume_charts_v2.html"), "w", encoding="utf-8").write("\n".join(html))
print("written volume_charts_v2.html")
