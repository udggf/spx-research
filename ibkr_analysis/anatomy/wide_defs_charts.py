"""Layer 3 step 3b - 'what is a wide candle?' - five definitions side by side for the owner's eye check (no outcomes used).
Strips under each chart, shade = how wide (>= 1.3x light, >= 1.6x medium, >= 2.0x dark):
  1 body  vs same time of day (median body at that slot, last 20 days)        - used so far
  2 body  vs last 20 candles on the chart (median body of the previous 20 bars) - owner's dashboard / platforms
  3 range vs same time of day
  4 range vs last 20 candles
  5 true range vs ATR(14) of the previous bars (Wilder)
python -I wide_defs_charts.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close"]); A["d"] = A["d"].astype(str)
A = A[A.d <= "2023-12-31"]
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
DEFS = ["1 body vs same time of day", "2 body vs last 20 candles", "3 range vs same time of day", "4 range vs last 20 candles",
        "5 true range vs ATR(14)"]


def slot_median(x):
    out = np.full(x.shape, np.nan)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def roll_median(x):
    return pd.Series(x.ravel()).rolling(20).median().shift(1).values.reshape(x.shape)


def build(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts]; c = G["close"][:, ends]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    B, R = np.abs(c - o), h - l
    pc = np.r_[np.nan, c.ravel()[:-1]].reshape(c.shape)
    TR = np.maximum(R, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    atr = pd.Series(TR.ravel()).ewm(alpha=1 / 14, adjust=False).mean().shift(1).values.reshape(c.shape)
    ratios = [B / slot_median(B), B / roll_median(B), R / slot_median(R), R / roll_median(R), TR / atr]
    return dict(o=o, h=h, l=l, c=c, ratios=ratios)


TF = {tf: build(tf) for tf in TF_ENDS}
SHADE = lambda r: "#0d47a1" if r >= 2.0 else "#1e88e5" if r >= 1.6 else "#90caf9" if r >= 1.3 else "#f4f4f4"


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; nb = T["c"].shape[1]
    rows = [(i, k) for i in range(d_lo, d_hi + 1) for k in range(nb)]; n = len(rows)
    W = 1180; top, pbot, s0, sh = 26, 230, 240, 13; Hh = s0 + 5 * (sh + 3) + 30
    g = lambda a: np.array([a[i, k] for i, k in rows])
    o, h, l, c = g(T["o"]), g(T["h"]), g(T["l"]), g(T["c"]); R = [g(r) for r in T["ratios"]]
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.05; pmin -= pad; pmax += pad
    xw = (W - 230) / n; X = lambda j: 225 + (j + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<text x="170" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    for k_, name in enumerate(DEFS):
        y = s0 + k_ * (sh + 3)
        s.append(f'<text x="6" y="{y + 10}" font-size="10" fill="#333">{name}</text>')
    for j, (i, k) in enumerate(rows):
        if tf != "daily" and j and rows[j - 1][0] != i:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{s0 + 5 * (sh + 3)}" stroke="#ccc" stroke-dasharray="3,3"/>')
        up = c[j] >= o[j]; cc = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        for k_ in range(5):
            r = R[k_][j]
            if np.isfinite(r) and r >= 1.3:
                s.append(f'<rect x="{X(j) - xw / 2:.1f}" y="{s0 + k_ * (sh + 3)}" width="{xw + 0.3:.1f}" height="{sh}" fill="{SHADE(r)}"/>')
    for k_ in range(5):
        s.append(f'<rect x="225" y="{s0 + k_ * (sh + 3)}" width="{W - 230}" height="{sh}" fill="none" stroke="#e0e0e0"/>')
    s.append(f'<text x="225" y="{Hh - 8}" font-size="10" fill="#555">strip shade = how much wider than the comparison: '
             f'<tspan fill="#64b5f6" font-weight="700">light 1.3x+</tspan>, <tspan fill="#1e88e5" font-weight="700">medium 1.6x+</tspan>, '
             f'<tspan fill="#0d47a1" font-weight="700">dark 2.0x+</tspan>; blank = not wide</text>')
    s.append("</svg>")
    return "\n".join(s)


lines = ["HOW OFTEN EACH DEFINITION CALLS A CANDLE WIDE (>= 1.3x / 1.6x / 2.0x), SPY 2022-2023",
         "and how much the definitions agree (share of 'wide at 1.3x' candles that definition 2 - last 20 candles - also calls wide)", ""]
for tf, T in TF.items():
    ok = np.all([np.isfinite(r) for r in T["ratios"]], axis=0) & (np.arange(D) >= 20)[:, None]
    parts = []
    for k_, name in enumerate(DEFS):
        r = T["ratios"][k_][ok]
        parts.append(f"{name[:1]}: {100 * (r >= 1.3).mean():4.1f}/{100 * (r >= 1.6).mean():4.1f}/{100 * (r >= 2.0).mean():4.1f}%")
    w = [T["ratios"][k_][ok] >= 1.3 for k_ in range(5)]
    agree = " ".join(f"{k_ + 1}:{100 * (w[k_] & w[1]).sum() / max(w[k_].sum(), 1):3.0f}%" for k_ in range(5) if k_ != 1)
    lines.append(f"{tf:6s} " + " | ".join(parts) + f" || also wide under def 2: {agree}")
txt = "\n".join(lines); print(txt)
SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Wide Candle Check</title><style>body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;margin:0;padding:16px;"
        "max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}p,li{font-size:14px;line-height:1.5}"
        "pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto}</style></head><body>",
        "<h1>Which candles would YOU call wide? Five definitions side by side</h1>",
        "<p>Each strip under a chart is one definition of a wide candle. A shaded cell means that definition calls the candle above it wide "
        "(light = 1.3x or more wider than its comparison, medium = 1.6x+, dark = 2.0x+). Look at the candles you would call wide and see "
        "which strip lights up for them - and which strip lights up for candles you would NOT call wide.</p><ul>"
        "<li><b>1 body vs same time of day</b> - body (open to close) against the typical body at that time of day over the last 20 days (what step 3b used).</li>"
        "<li><b>2 body vs last 20 candles</b> - body against the typical body of the 20 candles just before it on the chart (your dashboard, chart platforms).</li>"
        "<li><b>3 range vs same time of day</b> - whole candle (high to low) against the typical range at that time of day.</li>"
        "<li><b>4 range vs last 20 candles</b> - whole candle against the 20 candles before it.</li>"
        "<li><b>5 true range vs ATR(14)</b> - whole candle including any gap, against the average true range of the last 14 candles.</li></ul>",
        "<pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 120), ("4h", 40), ("1h", 12), ("15m", 4), ("1m", 1)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(21, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("</body></html>")
open(os.path.join(OUT, "wide_candle_defs.html"), "w", encoding="utf-8").write("\n".join(html))
print("written wide_candle_defs.html")
